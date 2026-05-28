from datetime import date
from decimal import Decimal
from typing import List

from django.db.models import F
from django.utils import timezone

from apps.audit.services import AuditService
from apps.ingestion.models import IngestionRun, RawDataRow
from apps.normalization.models import NormalizedActivity


class NormalizationService:
    def normalize(self, raw_row_id: str):
        raw_row = RawDataRow.objects.get(id=raw_row_id)

        if raw_row.status == "INVALID":
            return

        try:
            normalized = self._normalize_by_source(raw_row)

            suspicions = self._detect_suspicious(normalized)
            if suspicions:
                raw_row.status = "SUSPICIOUS"
                raw_row.suspicion_reasons = suspicions
                raw_row.save(update_fields=["status", "suspicion_reasons"])
                normalized.delete()
                self._refresh_run_counters(raw_row.ingestion_run_id)
                return

            raw_row.status = "VALID"
            raw_row.save(update_fields=["status"])

            self._calculate_emissions(normalized)

            AuditService.log(
                action="NORMALIZE",
                entity_type="RawDataRow",
                entity_id=str(raw_row.id),
                after_state={"normalized_id": str(normalized.id)},
                tenant=raw_row.tenant,
            )
            self._refresh_run_counters(raw_row.ingestion_run_id)

        except Exception as e:
            raw_row.status = "INVALID"
            raw_row.validation_errors = {"error": str(e), "field": "normalization"}
            raw_row.save(update_fields=["status", "validation_errors"])
            self._refresh_run_counters(raw_row.ingestion_run_id)

    def approve_row(self, raw_row_id: str, *, user=None):
        raw_row = RawDataRow.objects.get(id=raw_row_id)
        if raw_row.status not in ("VALID", "SUSPICIOUS"):
            raise ValueError("Cannot approve row in this status")

        normalized = getattr(raw_row, "normalized", None)
        if normalized is None:
            normalized = self._normalize_by_source(raw_row)

        normalized.locked = True
        normalized.approved_at = timezone.now()
        if user is not None and hasattr(user, "id"):
            normalized.approved_by = user
        normalized.save(update_fields=["locked", "approved_at", "approved_by"])

        self._calculate_emissions(normalized)

        before_state = {"status": raw_row.status}
        raw_row.status = "APPROVED"
        raw_row.save(update_fields=["status"])

        AuditService.log(
            action="APPROVE",
            user=user if user is not None and hasattr(user, "id") else None,
            entity_type="RawDataRow",
            entity_id=str(raw_row.id),
            tenant=raw_row.tenant,
            before_state=before_state,
            after_state={"status": "APPROVED", "locked": True},
        )
        self._refresh_run_counters(raw_row.ingestion_run_id)
        return raw_row

    def _normalize_by_source(self, raw_row: RawDataRow) -> NormalizedActivity:
        if raw_row.source_type == "SAP":
            return self._normalize_sap(raw_row)
        if raw_row.source_type == "UTILITY":
            return self._normalize_utility(raw_row)
        if raw_row.source_type == "TRAVEL":
            return self._normalize_travel(raw_row)
        raise ValueError(f"Unknown source type: {raw_row.source_type}")

    def _parse_activity_date(self, value):
        if value is None:
            return None
        if isinstance(value, date):
            return value
        if isinstance(value, str):
            return date.fromisoformat(value[:10])
        return None

    def _normalize_sap(self, raw_row: RawDataRow) -> NormalizedActivity:
        data = raw_row.raw_data
        material = str(data.get("material_desc", "")).lower()
        quantity = Decimal(str(data.get("quantity", 0)))
        unit = str(data.get("unit", "")).lower()

        if any(x in material for x in ["diesel", "petrol", "gasoline", "fuel", "oil"]):
            if "vehicle" in material or "fleet" in material:
                activity_type = "FUEL_MOBILE"
                scope = "1"
            else:
                activity_type = "FUEL_STATIONARY"
                scope = "1"
        elif "electricity" in material or "power" in material:
            activity_type = "ELECTRICITY"
            scope = "2"
            unit = "kWh"
        else:
            activity_type = "PROCUREMENT"
            scope = "3"

        if unit in ("to", "t"):
            quantity = quantity * Decimal("1000")
            unit = "kg"

        return NormalizedActivity.objects.create(
            tenant=raw_row.tenant,
            raw_row=raw_row,
            activity_date=self._parse_activity_date(data.get("posting_date")),
            activity_type=activity_type,
            scope_category=scope,
            quantity=quantity,
            unit=unit,
            original_quantity=Decimal(str(data.get("quantity", 0))),
            original_unit=str(data.get("unit", "")),
            facility_code=str(data.get("plant_code", "")),
            vendor=str(data.get("vendor_name", "")),
            description=material,
        )

    def _normalize_utility(self, raw_row: RawDataRow) -> NormalizedActivity:
        data = raw_row.raw_data
        usage = Decimal(str(data.get("usage", 0)))
        unit = str(data.get("unit", "kWh")).lower()

        if unit == "mwh":
            usage = usage * Decimal("1000")
            unit = "kWh"
        elif unit == "gj":
            usage = usage * Decimal("277.778")
            unit = "kWh"

        activity_date = self._parse_activity_date(
            data.get("read_date") or data.get("period_end")
        )

        return NormalizedActivity.objects.create(
            tenant=raw_row.tenant,
            raw_row=raw_row,
            activity_date=activity_date,
            activity_type="ELECTRICITY",
            scope_category="2",
            quantity=usage,
            unit="kWh",
            original_quantity=Decimal(str(data.get("usage", 0))),
            original_unit=str(data.get("original_unit", data.get("unit", ""))),
            facility_code=str(data.get("facility_code", "")),
            description=f"Meter {data.get('meter_id', 'unknown')}",
        )

    def _normalize_travel(self, raw_row: RawDataRow) -> NormalizedActivity:
        data = raw_row.raw_data
        category = str(data.get("category", "")).upper()

        if category == "FLIGHT":
            activity_type = "FLIGHT"
            scope = "3"
            distance = Decimal(str(data.get("distance", 0)))
            unit = str(data.get("distance_unit", "km")).lower()
            if unit == "mi":
                distance = distance * Decimal("1.60934")
                unit = "km"
        elif category == "HOTEL":
            activity_type = "HOTEL"
            scope = "3"
            distance = Decimal(str(data.get("amount", 0)))
            unit = "night"
        else:
            activity_type = "GROUND_TRANSPORT"
            scope = "3"
            distance = Decimal(str(data.get("distance", 0)))
            unit = "km"

        return NormalizedActivity.objects.create(
            tenant=raw_row.tenant,
            raw_row=raw_row,
            activity_date=self._parse_activity_date(data.get("start_date")),
            activity_type=activity_type,
            scope_category=scope,
            quantity=distance,
            unit=unit,
            original_quantity=Decimal(
                str(data.get("distance", data.get("amount", 0)))
            ),
            original_unit=str(
                data.get("distance_unit", data.get("currency", ""))
            ),
            vendor=str(data.get("vendor", "")),
            description=f"{data.get('origin', '')} -> {data.get('destination', '')}",
        )

    def _detect_suspicious(self, activity: NormalizedActivity) -> List[str]:
        reasons = []

        from django.db.models import Avg

        historical = (
            NormalizedActivity.objects.filter(
                tenant=activity.tenant,
                activity_type=activity.activity_type,
                locked=True,
            )
            .aggregate(avg=Avg("quantity"))["avg"]
        )

        if historical and activity.quantity > (historical * Decimal("5")):
            reasons.append(
                f"Quantity {activity.quantity} is >5x historical average {historical}"
            )

        if activity.activity_type == "ELECTRICITY" and activity.unit != "kWh":
            reasons.append(f"Electricity with non-kWh unit: {activity.unit}")

        if activity.activity_date and activity.activity_date > timezone.now().date():
            reasons.append("Activity date is in the future")

        if activity.quantity == 0:
            reasons.append("Zero quantity")

        return reasons

    def _calculate_emissions(self, activity: NormalizedActivity):
        from apps.emissions.services import EmissionCalculator

        calculator = EmissionCalculator()
        calculator.calculate(activity)

    def _refresh_run_counters(self, ingestion_run_id):
        run = IngestionRun.objects.get(id=ingestion_run_id)
        rows = RawDataRow.objects.filter(ingestion_run=run)
        run.valid_rows = rows.filter(status="VALID").count()
        run.invalid_rows = rows.filter(status="INVALID").count()
        run.suspicious_rows = rows.filter(status="SUSPICIOUS").count()
        run.approved_rows = rows.filter(status="APPROVED").count()
        run.save(
            update_fields=[
                "valid_rows",
                "invalid_rows",
                "suspicious_rows",
                "approved_rows",
            ]
        )

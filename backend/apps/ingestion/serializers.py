from rest_framework import serializers

from apps.ingestion.models import IngestionRun, RawDataRow


class IngestionRunSerializer(serializers.ModelSerializer):
    class Meta:
        model = IngestionRun
        fields = "__all__"
        read_only_fields = (
            "status",
            "total_rows",
            "valid_rows",
            "invalid_rows",
            "suspicious_rows",
            "approved_rows",
            "error_log",
            "tenant",
        )


class RawDataRowSerializer(serializers.ModelSerializer):
    normalized = serializers.SerializerMethodField()
    suspicion_reasons = serializers.JSONField()
    validation_errors = serializers.JSONField()

    class Meta:
        model = RawDataRow
        fields = [
            "id",
            "row_number",
            "source_type",
            "status",
            "raw_data",
            "row_hash",
            "validation_errors",
            "suspicion_reasons",
            "file_name",
            "ingested_at",
            "normalized",
        ]

    def get_normalized(self, obj):
        if hasattr(obj, "normalized"):
            return {
                "id": str(obj.normalized.id),
                "activity_type": obj.normalized.activity_type,
                "scope_category": obj.normalized.scope_category,
                "quantity": str(obj.normalized.quantity),
                "unit": obj.normalized.unit,
                "co2e_kg": str(obj.normalized.co2e_kg) if obj.normalized.co2e_kg else None,
                "facility_code": obj.normalized.facility_code,
            }
        return None

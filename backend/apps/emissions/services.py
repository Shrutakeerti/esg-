from decimal import Decimal

from apps.emissions.models import EmissionFactor
from apps.normalization.models import NormalizedActivity


class EmissionCalculator:
    def calculate(self, activity: NormalizedActivity):
        factor = EmissionFactor.objects.filter(
            tenant=activity.tenant,
            activity_type=activity.activity_type,
            unit=activity.unit,
        ).first()

        if factor:
            activity.co2e_kg = activity.quantity * factor.factor_kg_co2e
            activity.emission_factor_used = {
                "factor_id": str(factor.id),
                "kg_co2e_per_unit": str(factor.factor_kg_co2e),
                "source": factor.source_document,
            }
            activity.save(update_fields=["co2e_kg", "emission_factor_used"])

from django.db import models
from apps.core.models import TenantAwareModel
from apps.core.constants import ACTIVITY_TYPES

class EmissionFactor(TenantAwareModel):
    """
    Static lookup table seeded with open data (e.g., DEFRA 2023, GHG Protocol).
    """
    activity_type = models.CharField(max_length=30, choices=ACTIVITY_TYPES)
    unit = models.CharField(max_length=20)
    region = models.CharField(max_length=100, blank=True, default='Global')
    factor_kg_co2e = models.DecimalField(max_digits=20, decimal_places=10)
    factor_kg_ch4 = models.DecimalField(max_digits=20, decimal_places=10, null=True, blank=True)
    factor_kg_n2o = models.DecimalField(max_digits=20, decimal_places=10, null=True, blank=True)
    source_document = models.CharField(max_length=200)  # 'DEFRA 2023', 'GHG Protocol US Grid 2022'
    valid_from = models.DateField()
    valid_to = models.DateField(null=True, blank=True)

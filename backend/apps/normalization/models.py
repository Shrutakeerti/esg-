from django.db import models
from apps.core.models import TenantAwareModel, User
from apps.ingestion.models import RawDataRow
from apps.core.constants import SCOPE_CHOICES, ACTIVITY_TYPES

class NormalizedActivity(TenantAwareModel):
    """
    The single canonical shape that all sources collapse into.
    This is what auditors see.
    """

    raw_row = models.OneToOneField(
        RawDataRow, 
        on_delete=models.CASCADE, 
        related_name='normalized'
    )

    # --- Canonical Fields ---
    activity_date = models.DateField(null=True)
    activity_type = models.CharField(max_length=30, choices=ACTIVITY_TYPES)
    scope_category = models.CharField(max_length=2, choices=SCOPE_CHOICES)
    
    # Quantity (normalized to standard units)
    quantity = models.DecimalField(max_digits=24, decimal_places=8)
    unit = models.CharField(max_length=20)  # 'kWh', 'L', 'km', 'kg', 'pax-km', 'night'
    
    # Original values for audit trail
    original_quantity = models.DecimalField(max_digits=24, decimal_places=8)
    original_unit = models.CharField(max_length=20)
    
    # Context
    facility_code = models.CharField(max_length=100, blank=True, db_index=True)
    country_code = models.CharField(max_length=2, blank=True)
    vendor = models.CharField(max_length=200, blank=True)
    description = models.TextField(blank=True)
    
    # Emissions
    co2e_kg = models.DecimalField(max_digits=24, decimal_places=8, null=True, blank=True)
    emission_factor_used = models.JSONField(null=True, blank=True)  # Snapshot of factor at calc time
    
    # Approval Workflow
    approved_by = models.ForeignKey(User, null=True, blank=True, on_delete=models.SET_NULL)
    approved_at = models.DateTimeField(null=True, blank=True)
    locked = models.BooleanField(default=False)
    
    class Meta:
        indexes = [
            models.Index(fields=['tenant', 'activity_date', 'scope_category']),
            models.Index(fields=['tenant', 'facility_code']),
            models.Index(fields=['tenant', 'locked']),
        ]

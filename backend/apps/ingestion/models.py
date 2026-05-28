from django.db import models
from apps.core.models import TenantAwareModel, Tenant
import hashlib
import json

class IngestionRun(TenantAwareModel):
    SOURCE_TYPES = [
        ('SAP', 'SAP Fuel & Procurement'),
        ('UTILITY', 'Utility Electricity'),
        ('TRAVEL', 'Corporate Travel'),
    ]
    STATUS_CHOICES = [
        ('PENDING', 'Pending'),
        ('PROCESSING', 'Processing'),
        ('COMPLETED', 'Completed'),
        ('FAILED', 'Failed'),
    ]

    source_type = models.CharField(max_length=20, choices=SOURCE_TYPES)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PENDING')
    file = models.FileField(upload_to='uploads/%Y/%m/%d/')
    original_filename = models.CharField(max_length=255)
    total_rows = models.PositiveIntegerField(default=0)
    valid_rows = models.PositiveIntegerField(default=0)
    invalid_rows = models.PositiveIntegerField(default=0)
    suspicious_rows = models.PositiveIntegerField(default=0)
    approved_rows = models.PositiveIntegerField(default=0)
    error_log = models.JSONField(null=True, blank=True)
    started_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-started_at']

class RawDataRow(TenantAwareModel):
    STATUS_CHOICES = [
        ('PENDING', 'Pending'),
        ('VALID', 'Valid'),
        ('INVALID', 'Invalid'),
        ('SUSPICIOUS', 'Suspicious'),
        ('APPROVED', 'Approved'),
        ('LOCKED', 'Locked'),
    ]

    ingestion_run = models.ForeignKey(IngestionRun, on_delete=models.CASCADE, related_name='rows')
    source_type = models.CharField(max_length=20, choices=IngestionRun.SOURCE_TYPES)
    row_number = models.PositiveIntegerField()
    raw_data = models.JSONField()  # The exact row as-ingested
    row_hash = models.CharField(max_length=64, db_index=True)  # SHA256 for deduplication
    
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PENDING')
    validation_errors = models.JSONField(null=True, blank=True)
    suspicion_reasons = models.JSONField(null=True, blank=True)
    
    # Source-of-truth tracking
    file_name = models.CharField(max_length=255)
    ingested_at = models.DateTimeField(auto_now_add=True)
    ingested_by = models.CharField(max_length=255, default='system')  # Would be request.user

    def save(self, *args, **kwargs):
        if not self.row_hash:
            self.row_hash = hashlib.sha256(
                json.dumps(self.raw_data, sort_keys=True).encode()
            ).hexdigest()
        super().save(*args, **kwargs)

    class Meta:
        ordering = ['row_number']
        unique_together = ['tenant', 'ingestion_run', 'row_number']

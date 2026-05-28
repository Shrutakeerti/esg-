from django.db import models
from apps.core.models import TenantAwareModel, User

class AuditLog(TenantAwareModel):
    ACTIONS = [
        ('INGEST', 'Data Ingested'),
        ('NORMALIZE', 'Row Normalized'),
        ('FLAG_SUSPICIOUS', 'Flagged Suspicious'),
        ('APPROVE', 'Analyst Approved'),
        ('REJECT', 'Analyst Rejected'),
        ('LOCK', 'Locked for Audit'),
        ('CALCULATE', 'Emissions Calculated'),
    ]

    action = models.CharField(max_length=20, choices=ACTIONS)
    user = models.ForeignKey(User, null=True, blank=True, on_delete=models.SET_NULL)
    
    entity_type = models.CharField(max_length=50)  # 'RawDataRow', 'NormalizedActivity'
    entity_id = models.CharField(max_length=100)
    
    # Immutable snapshots
    before_state = models.JSONField(null=True, blank=True)
    after_state = models.JSONField(null=True, blank=True)
    reason = models.TextField(blank=True)
    
    timestamp = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        ordering = ['-timestamp']
        indexes = [
            models.Index(fields=['tenant', 'entity_type', 'entity_id']),
        ]

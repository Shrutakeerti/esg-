from django_filters.rest_framework import DjangoFilterBackend

from apps.audit.models import AuditLog
from apps.audit.serializers import AuditLogSerializer
from apps.core.views import TenantModelViewSet


class AuditLogViewSet(TenantModelViewSet):
    queryset = AuditLog.objects.all()
    serializer_class = AuditLogSerializer
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ["action", "entity_type", "entity_id"]
    http_method_names = ["get", "head", "options"]

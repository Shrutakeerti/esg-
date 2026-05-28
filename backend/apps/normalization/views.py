from django_filters.rest_framework import DjangoFilterBackend

from apps.core.views import TenantModelViewSet
from apps.normalization.models import NormalizedActivity
from apps.normalization.serializers import NormalizedActivitySerializer


class NormalizedActivityViewSet(TenantModelViewSet):
    queryset = NormalizedActivity.objects.select_related("raw_row")
    serializer_class = NormalizedActivitySerializer
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ["activity_type", "scope_category", "locked", "facility_code"]

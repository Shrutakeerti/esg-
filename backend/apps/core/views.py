from django.db.models import Sum
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.ingestion.models import RawDataRow
from apps.normalization.models import NormalizedActivity


class StatsView(APIView):
    def get(self, request):
        if not hasattr(request, "tenant"):
            return Response({"error": "Tenant not resolved"}, status=400)

        qs = RawDataRow.objects.filter(tenant=request.tenant)
        total_co2e = (
            NormalizedActivity.objects.filter(
                tenant=request.tenant, co2e_kg__isnull=False
            ).aggregate(total=Sum("co2e_kg"))["total"]
            or 0
        )

        return Response(
            {
                "total_ingested": qs.count(),
                "pending_review": qs.filter(status="PENDING").count(),
                "suspicious": qs.filter(status="SUSPICIOUS").count(),
                "invalid": qs.filter(status="INVALID").count(),
                "approved": qs.filter(status="APPROVED").count(),
                "locked": qs.filter(status="LOCKED").count(),
                "total_co2e": float(total_co2e),
            }
        )


from rest_framework import viewsets
from rest_framework.exceptions import PermissionDenied


class TenantModelViewSet(viewsets.ModelViewSet):
    """
    All API endpoints inherit this. Automatically filters by tenant
    and prevents cross-tenant data leakage.
    """

    def get_queryset(self):
        qs = super().get_queryset()
        if not hasattr(self.request, "tenant"):
            raise PermissionDenied("Tenant not resolved")
        return qs.filter(tenant=self.request.tenant)

    def perform_create(self, serializer):
        serializer.save(tenant=self.request.tenant)

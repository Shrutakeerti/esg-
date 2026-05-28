import logging

from django.conf import settings
from rest_framework.decorators import action
from rest_framework.parsers import MultiPartParser
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend

from apps.audit.services import AuditService
from apps.core.views import TenantModelViewSet
from apps.ingestion.models import IngestionRun, RawDataRow
from apps.ingestion.serializers import IngestionRunSerializer, RawDataRowSerializer
from apps.ingestion.tasks import enqueue_ingestion_run
from apps.normalization.services import NormalizationService

logger = logging.getLogger(__name__)


class IngestionRunViewSet(TenantModelViewSet):
    queryset = IngestionRun.objects.all()
    serializer_class = IngestionRunSerializer
    parser_classes = [MultiPartParser]

    def create(self, request):
        file_obj = request.FILES.get("file")
        source_type = request.data.get("source_type")

        if not file_obj or not source_type:
            return Response({"error": "file and source_type required"}, status=400)

        if source_type not in dict(IngestionRun.SOURCE_TYPES):
            return Response({"error": "invalid source_type"}, status=400)

        try:
            run = IngestionRun.objects.create(
                tenant=request.tenant,
                source_type=source_type,
                file=file_obj,
                original_filename=file_obj.name,
            )

            enqueue_ingestion_run(str(run.id))
            run.refresh_from_db()

            status_code = 200 if run.status in ("COMPLETED", "FAILED") else 202
            return Response(IngestionRunSerializer(run).data, status=status_code)
        except Exception as exc:
            logger.exception("Ingestion upload failed")
            payload = {"error": str(exc)}
            if settings.DEBUG:
                import traceback

                payload["traceback"] = traceback.format_exc()
            return Response(payload, status=500)


class RawDataRowViewSet(TenantModelViewSet):
    queryset = RawDataRow.objects.select_related("ingestion_run").prefetch_related(
        "normalized"
    )
    serializer_class = RawDataRowSerializer
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ["status", "source_type", "ingestion_run"]

    @action(detail=True, methods=["post"])
    def approve(self, request, pk=None):
        row = self.get_object()
        if row.status not in ["VALID", "SUSPICIOUS"]:
            return Response(
                {"error": "Only VALID or SUSPICIOUS rows can be approved"}, status=400
            )

        try:
            service = NormalizationService()
            service.approve_row(str(row.id), user=None)
        except ValueError as e:
            return Response({"error": str(e)}, status=400)

        return Response({"status": "approved"})

    @action(detail=True, methods=["post"])
    def reject(self, request, pk=None):
        row = self.get_object()
        reason = request.data.get("reason", "")
        before_state = {"status": row.status}
        row.status = "INVALID"
        row.validation_errors = {"rejection_reason": reason}
        row.save(update_fields=["status", "validation_errors"])

        AuditService.log(
            action="REJECT",
            user=None,
            entity_type="RawDataRow",
            entity_id=str(row.id),
            tenant=request.tenant,
            before_state=before_state,
            after_state={"status": "INVALID", "reason": reason},
            reason=reason,
        )

        NormalizationService()._refresh_run_counters(row.ingestion_run_id)
        return Response({"status": "rejected"})

    @action(detail=False, methods=["post"])
    def bulk_approve(self, request):
        ids = request.data.get("ids", [])
        service = NormalizationService()
        approved = 0
        errors = []

        for row in RawDataRow.objects.filter(id__in=ids, tenant=request.tenant):
            try:
                service.approve_row(str(row.id), user=None)
                approved += 1
            except Exception as e:
                errors.append({"id": str(row.id), "error": str(e)})

        return Response({"approved": approved, "errors": errors})

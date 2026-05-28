import os

from django.contrib import admin
from django.http import HttpResponse
from django.urls import include, path
from rest_framework.routers import DefaultRouter

# Vercel Services routePrefix `/api` strips that segment; PATH_INFO is `/v1/...`.
# Local runserver receives the full path `/api/v1/...`.
_API_ROOT = "" if os.getenv("VERCEL_REGION") else "api/"

from apps.audit.views import AuditLogViewSet
from apps.core.views import StatsView
from apps.ingestion.views import IngestionRunViewSet, RawDataRowViewSet
from apps.normalization.views import NormalizedActivityViewSet

router = DefaultRouter()
router.register(r"ingestion", IngestionRunViewSet, basename="ingestion")
router.register(r"raw-rows", RawDataRowViewSet, basename="raw-rows")
router.register(r"activities", NormalizedActivityViewSet, basename="activities")
router.register(r"audit", AuditLogViewSet, basename="audit")


def home(request):
    return HttpResponse("Breathe ESG Backend Running Successfully")


urlpatterns = [
    path("", home),
    path("admin/", admin.site.urls),
    path(f"{_API_ROOT}v1/stats/", StatsView.as_view()),
    path(f"{_API_ROOT}v1/", include(router.urls)),
]

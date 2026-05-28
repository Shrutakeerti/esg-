from django.http import JsonResponse
from apps.core.models import Tenant

class TenantMiddleware:
    EXEMPT_PREFIXES = ("/admin/", "/static/", "/media/")

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.path in ("", "/") or request.path.startswith(self.EXEMPT_PREFIXES):
            return self.get_response(request)

        tenant_slug = request.headers.get('X-Tenant-ID')
        if not tenant_slug:
            return JsonResponse({'error': 'X-Tenant-ID header required'}, status=400)
        
        try:
            request.tenant = Tenant.objects.get(slug=tenant_slug)
        except Tenant.DoesNotExist:
            return JsonResponse({'error': 'Invalid tenant'}, status=403)
        
        response = self.get_response(request)
        return response

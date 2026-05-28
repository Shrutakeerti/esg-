"""
WSGI config for config project.

It exposes the WSGI callable as a module-level variable named ``application``.
"""

import os

from django.core.wsgi import get_wsgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

application = get_wsgi_application()

# Runtime only: build introspects manage.py and expects JSON on stdout.
if os.getenv("VERCEL") == "1":
    from config.deployment import (
        ensure_demo_seed,
        is_vercel_runtime,
        log_deployment_config,
        run_migrations,
    )

    if is_vercel_runtime():
        from django.conf import settings

        log_deployment_config(databases=settings.DATABASES, debug=settings.DEBUG)
        run_migrations()
        ensure_demo_seed()

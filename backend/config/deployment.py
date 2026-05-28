"""Deployment helpers: config logging and schema setup on Vercel."""

from __future__ import annotations

import logging
import os
import sys

logger = logging.getLogger("breathe.deployment")

_CONFIGURED = False
_MIGRATED = False
_SEEDED = False


def configure_logging() -> None:
    global _CONFIGURED
    if _CONFIGURED:
        return
    # stderr only — Vercel reads JSON from manage.py on stdout during build.
    logging.basicConfig(
        level=logging.INFO,
        stream=sys.stderr,
        format="%(levelname)s %(name)s: %(message)s",
        force=True,
    )
    _CONFIGURED = True


def log_deployment_config(*, databases: dict, debug: bool) -> None:
    configure_logging()

    on_vercel = os.getenv("VERCEL") == "1"
    database_url_set = bool(os.getenv("DATABASE_URL"))

    logger.info("=== Breathe ESG deployment config ===")
    logger.info("Platform: %s", "Vercel" if on_vercel else "local/other")
    logger.info("SECRET_KEY configured: %s", bool(os.getenv("SECRET_KEY")))
    logger.info("DATABASE_URL configured: %s", database_url_set)
    logger.info("DEBUG env=%r -> active=%s", os.getenv("DEBUG"), debug)

    db = databases["default"]
    engine = db["ENGINE"]
    if "postgresql" in engine:
        logger.info(
            "Database backend: PostgreSQL (host=%s, db=%s, sslmode=%s)",
            db.get("HOST"),
            db.get("NAME"),
            db.get("OPTIONS", {}).get("sslmode", "not set"),
        )
    elif "sqlite" in engine:
        logger.info("Database backend: SQLite (path=%s)", db.get("NAME"))
    else:
        logger.info("Database backend: %s", engine)

    if on_vercel and not database_url_set:
        logger.error(
            "DATABASE_URL is missing on Vercel; the app cannot use PostgreSQL."
        )
    elif on_vercel and "sqlite" in engine:
        logger.error(
            "Vercel deployment is using SQLite; set DATABASE_URL to a Postgres URL."
        )


def run_migrations() -> None:
    global _MIGRATED
    if _MIGRATED:
        return

    configure_logging()
    from django.core.management import call_command

    logger.info("Applying database migrations...")
    call_command("migrate", verbosity=0, interactive=False)
    logger.info("Database migrations applied.")
    _MIGRATED = True


def ensure_demo_seed() -> None:
    """Create demo tenant + emission factors if missing (production Neon DB)."""
    global _SEEDED
    if _SEEDED:
        return

    configure_logging()
    from io import StringIO

    from apps.core.models import Tenant
    from django.core.management import call_command

    if Tenant.objects.filter(slug="demo").exists():
        logger.info("Demo tenant already present.")
        _SEEDED = True
        return

    logger.info("Seeding demo tenant and emission factors...")
    quiet = StringIO()
    call_command(
        "seed_demo",
        stdout=quiet,
        stderr=quiet,
        verbosity=0,
    )
    logger.info("Demo tenant ready (X-Tenant-ID: demo).")
    _SEEDED = True


def is_vercel_runtime() -> bool:
    """True inside a deployed serverless function, false during `vercel build`."""
    return bool(os.getenv("VERCEL_REGION"))

from pathlib import Path

from django.core.files import File
from django.core.management import call_command
from django.core.management.base import BaseCommand

from apps.core.models import Tenant
from apps.ingestion.models import IngestionRun
from apps.ingestion.tasks import process_ingestion_run


SEED_DIR = Path(__file__).resolve().parents[4] / "seed_data"

SAMPLE_FILES = [
    ("SAP", "sap_sample.csv"),
    ("UTILITY", "utility_sample.csv"),
    ("TRAVEL", "travel_sample.csv"),
]


class Command(BaseCommand):
    help = "Seed demo tenant, emission factors, and optionally sample ingestion files"

    def add_arguments(self, parser):
        parser.add_argument(
            "--ingest-samples",
            action="store_true",
            help="Run sample file ingestion synchronously",
        )

    def handle(self, *args, **options):
        tenant, created = Tenant.objects.get_or_create(
            slug="demo",
            defaults={"name": "Demo Corp"},
        )
        if created:
            self.stdout.write(self.style.SUCCESS("Created demo tenant"))

        call_command("seed_factors", tenant="demo")

        if options["ingest_samples"]:
            for source_type, filename in SAMPLE_FILES:
                path = SEED_DIR / filename
                if not path.exists():
                    self.stdout.write(self.style.WARNING(f"Missing {path}"))
                    continue

                with path.open("rb") as f:
                    run = IngestionRun.objects.create(
                        tenant=tenant,
                        source_type=source_type,
                        file=File(f, name=filename),
                        original_filename=filename,
                    )
                process_ingestion_run(str(run.id))
                self.stdout.write(
                    self.style.SUCCESS(
                        f"Ingested {filename} as {source_type} run {run.id}"
                    )
                )

        self.stdout.write(
            self.style.SUCCESS(
                "Demo ready. Use X-Tenant-ID: demo for API requests."
            )
        )

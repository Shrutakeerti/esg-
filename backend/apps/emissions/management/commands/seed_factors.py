from datetime import date
from decimal import Decimal

from django.core.management.base import BaseCommand

from apps.core.models import Tenant
from apps.emissions.models import EmissionFactor


FACTORS = [
    ("ELECTRICITY", "kWh", "0.20707", "DEFRA 2023 UK grid average"),
    ("FUEL_STATIONARY", "L", "2.687", "DEFRA 2023 diesel (100% mineral)"),
    ("FUEL_MOBILE", "L", "2.687", "DEFRA 2023 diesel (100% mineral)"),
    ("FLIGHT", "km", "0.25534", "DEFRA 2023 domestic flight"),
    ("HOTEL", "night", "30.0", "DEFRA 2023 hotel stay UK"),
    ("GROUND_TRANSPORT", "km", "0.17082", "DEFRA 2023 average car petrol"),
    ("PROCUREMENT", "kg", "3.0", "GHG Protocol spend proxy (illustrative)"),
]


class Command(BaseCommand):
    help = "Seed emission factors for a tenant"

    def add_arguments(self, parser):
        parser.add_argument(
            "--tenant",
            default="demo",
            help="Tenant slug to seed factors for",
        )

    def handle(self, *args, **options):
        tenant, _ = Tenant.objects.get_or_create(
            slug=options["tenant"],
            defaults={"name": "Demo Corp"},
        )

        created = 0
        for activity_type, unit, factor, source in FACTORS:
            _, was_created = EmissionFactor.objects.get_or_create(
                tenant=tenant,
                activity_type=activity_type,
                unit=unit,
                defaults={
                    "factor_kg_co2e": Decimal(factor),
                    "source_document": source,
                    "valid_from": date(2023, 1, 1),
                    "region": "Global",
                },
            )
            if was_created:
                created += 1

        self.stdout.write(
            self.style.SUCCESS(
                f"Seeded {created} emission factors for tenant '{tenant.slug}'"
            )
        )

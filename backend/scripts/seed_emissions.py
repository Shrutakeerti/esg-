from apps.emissions.models import EmissionFactor
from datetime import date

factors = [
    # Scope 1
    {'activity_type': 'FUEL_STATIONARY', 'unit': 'L', 'factor_kg_co2e': Decimal('2.680'), 'source_document': 'DEFRA 2023 Diesel'},
    {'activity_type': 'FUEL_MOBILE', 'unit': 'L', 'factor_kg_co2e': Decimal('2.680'), 'source_document': 'DEFRA 2023 Diesel'},
    # Scope 2
    {'activity_type': 'ELECTRICITY', 'unit': 'kWh', 'factor_kg_co2e': Decimal('0.5707'), 'source_document': 'GHG Protocol India Grid 2022'},
    # Scope 3
    {'activity_type': 'FLIGHT', 'unit': 'km', 'factor_kg_co2e': Decimal('0.255'), 'source_document': 'DEFRA 2023 Short Haul'},
    {'activity_type': 'HOTEL', 'unit': 'night', 'factor_kg_co2e': Decimal('20.9'), 'source_document': 'GHG Protocol Hotel Night'},
    {'activity_type': 'GROUND_TRANSPORT', 'unit': 'km', 'factor_kg_co2e': Decimal('0.12'), 'source_document': 'DEFRA 2023 Taxi'},
]
for f in factors:
    EmissionFactor.objects.create(valid_from=date(2023, 1, 1), **f)

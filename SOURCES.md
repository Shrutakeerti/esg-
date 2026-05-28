# Sources

Research and sample data rationale for each ingestion source.

## 1. SAP — fuel & procurement

### Real-world format researched
- SAP SE16N / ALV Grid Excel exports from ECC/S4HANA
- Common German headers: WERKS (plant), MATNR (material), MENGE (quantity), MEINS (unit), BUDAT (posting date)
- Units: L, KG, M3, ST (Stück), TO (tonne)
- Date formats: YYYYMMDD, DD.MM.YYYY

### What we learned
- Sustainability teams rarely have direct SAP API access
- Material description (`MAKTX`) is used heuristically to infer fuel vs electricity vs procurement
- Plant codes (`WERKS`) map to facilities but require a client-specific lookup table we don't have

### Sample data: `backend/seed_data/sap_sample.csv`
| Row | Rationale |
|-----|-----------|
| Diesel generator 500 L | Scope 1 stationary fuel |
| Fleet diesel 1200 L | Scope 1 mobile fuel (keyword "fleet") |
| Electricity 2.5 MWh | Scope 2; tests MWh→kWh conversion |
| Natural gas 800 M3 | Scope 1 stationary; procurement fallback |
| Office supplies 50 ST | Scope 3 procurement; may fail strict validation |

### What breaks at scale
- No material master lookup → misclassification of ambiguous materials
- Duplicate report reruns → need dedup via `row_hash` (implemented)
- 50k+ row files → requires Celery workers + batch inserts (implemented)

---

## 2. Utility — electricity

### Real-world format researched
- Utility portal CSV exports (PG&E, National Grid style column naming)
- Fields: account number, meter ID, billing period start/end, usage, unit, tariff, facility
- Units vary: kWh, MWh, GJ, therms

### What we learned
- Billing periods rarely align with calendar months
- Estimated vs actual reads affect audit confidence (column present, not yet flagged)
- PDF bills are common but CSV export is the pragmatic 80% case

### Sample data: `backend/seed_data/utility_sample.csv`
| Row | Rationale |
|-----|-----------|
| 45000 kWh commercial | Baseline Scope 2 |
| 12.5 MWh industrial | Tests ×1000 conversion |
| 180 GJ | Tests ×277.778 conversion to kWh |

### What breaks at scale
- Multi-meter aggregation per facility
- Time-of-use tariff splits (single usage number insufficient)
- Missing `facility_code` → emissions attributed to wrong site

---

## 3. Corporate travel

### Real-world format researched
- Concur / Navan expense report CSV exports
- Categories: Flight, Hotel, Car/Rail
- Flights often have IATA origin/destination without distance
- Hotels may report nights or spend amount

### What we learned
- All travel is Scope 3
- Distance in miles vs km requires conversion (implemented)
- Missing distance from airport pairs needs great-circle calculation (not implemented — would use `airportsdata` library)

### Sample data: `backend/seed_data/travel_sample.csv`
| Row | Rationale |
|-----|-----------|
| LHR→CDG flight 344 km | Short-haul Scope 3 |
| Paris hotel 3 nights | Hotel stay factor |
| Uber 25 km | Ground transport |
| JFK→LAX 2475 mi | Tests mile→km conversion |

### What breaks at scale
- Class of travel (economy vs business) affects emission factors
- Multi-leg itineraries split across rows
- Spend-based hotel factors vs nights-based — method must match client policy

---

## References
- [DEFRA 2023 GHG Conversion Factors](https://www.gov.uk/government/collections/government-conversion-factors-for-company-reporting)
- [GHG Protocol Corporate Standard](https://ghgprotocol.org/corporate-standard)
- SAP ALV export documentation (community forums)
- Concur Reporting module CSV export (SAP Concur help center)

# Data Model

## Philosophy

We treat **raw data** and **normalized data** as separate layers. Raw rows preserve the exact source payload (JSONB) for audit defensibility. Normalized activities collapse all sources into one canonical shape that analysts and auditors review.

## Entity Overview

```mermaid
erDiagram
    Tenant ||--o{ IngestionRun : has
    Tenant ||--o{ RawDataRow : has
    Tenant ||--o{ NormalizedActivity : has
    Tenant ||--o{ EmissionFactor : has
    Tenant ||--o{ AuditLog : has
    IngestionRun ||--o{ RawDataRow : contains
    RawDataRow ||--o| NormalizedActivity : normalizes_to
    User ||--o{ AuditLog : performs
```

## Core entities

### Tenant
Row-level multi-tenancy. Every business table carries a `tenant_id` FK. API requests require `X-Tenant-ID` header matching `Tenant.slug`.

### IngestionRun
One uploaded file per run. Tracks source type (SAP / UTILITY / TRAVEL), processing status, row counts, and error log.

### RawDataRow
- **Source-of-truth**: `raw_data` JSONField stores the row exactly as parsed
- **Provenance**: `file_name`, `ingested_at`, `ingestion_run`, `source_type`
- **Integrity**: `row_hash` (SHA256 of sorted JSON) for deduplication
- **Workflow**: `status` — PENDING → VALID | INVALID | SUSPICIOUS → APPROVED

### NormalizedActivity
Canonical activity record:
- **Scope**: `scope_category` — 1, 2, or 3 (GHG Protocol)
- **Activity type**: FUEL_STATIONARY, ELECTRICITY, FLIGHT, etc.
- **Units**: `quantity` + `unit` normalized (e.g. all electricity → kWh); `original_quantity` + `original_unit` retained
- **Emissions**: `co2e_kg`, `emission_factor_used` (snapshot at calculation time)
- **Approval**: `approved_at`, `approved_by`, `locked` — locked rows are audit-ready

### EmissionFactor
Tenant-scoped lookup table seeded from DEFRA 2023 / GHG Protocol reference values.

### AuditLog
Immutable event log with `before_state` / `after_state` JSON snapshots. Survives row mutations.

## Design decisions

| Concern | Approach |
|---------|----------|
| Multi-tenancy | Row-level `tenant_id` FK (not schema-per-tenant) |
| Raw schema flexibility | JSONField per row, not 15+ source-specific tables |
| Financial precision | `DecimalField(24,8)` for quantities and CO2e |
| Suspicious rows | Normalized preview deleted until analyst approves; recreated on approval |
| Deduplication | SHA256 hash on canonical JSON of raw row |

## Indexes

- `RawDataRow.row_hash` — dedup lookups
- `NormalizedActivity (tenant, activity_date, scope_category)` — reporting
- `AuditLog (tenant, entity_type, entity_id)` — entity history

# Decisions

Every ambiguity resolved during the prototype, what we chose, and why.

## Architecture

| Decision | Choice | Why | Alternative rejected |
|----------|--------|-----|---------------------|
| Python env | uv | Fast, lockfile, reproducible | pip (slow), conda (heavy) |
| Backend | Django 6 + DRF | ORM, admin, migrations, PostgreSQL JSONB | FastAPI (no admin/migrations out of box) |
| Frontend | React + TypeScript + Vite | Type-safe API contracts, fast HMR | CRA (deprecated) |
| Database | PostgreSQL (prod) / SQLite (local) | JSONB, ACID for audit trail | MongoDB (weak relational integrity) |
| Background jobs | In-process threading (no broker) | 202 response without Redis/worker; fits free-tier deploy | Celery + Redis (extra service), sync in HTTP (timeouts) |
| Multi-tenancy | Row-level `tenant_id` | Simple queries, easy backup | django-tenants schema-per-tenant (migration complexity) |
| Deployment | Fly.io + Docker | Single URL, Postgres addon, free tier | Separate frontend host (CORS overhead) |
| Frontend serving | Built into Django static + Whitenoise | One deployment URL | Separate CDN (more moving parts) |

## Source formats

### SAP — fuel & procurement
**Chose:** CSV/Excel export from SAP SE16N / ALV Grid  
**Why:** Sustainability teams receive Excel from SAP analysts; no BASIS access for IDoc/OData  
**Subset handled:** Material postings with quantity, unit, plant, vendor, posting date  
**Ignored:** IDoc, OData, BAPI, real-time RFC

### Utility — electricity
**Chose:** Portal CSV export  
**Why:** Facilities teams manually download CSVs; utility APIs rare in deregulated markets  
**Subset handled:** Account, meter, billing period, usage, unit (kWh/MWh/GJ/therms → kWh)  
**Ignored:** PDF bill OCR, tariff engine, interval (15-min) data

### Travel — flights, hotels, ground
**Chose:** Concur/Navan-style CSV report export  
**Why:** Concur API v4 requires OAuth + partner approval (weeks); CSV is what travel admins provide during onboarding  
**Subset handled:** Category, origin/destination, distance, dates, vendor  
**Ignored:** Live Concur OAuth, automatic great-circle distance from IATA codes

## Ingestion mechanism
**Chose:** File upload for all three sources  
**Why:** Realistic first step for enterprise onboarding; APIs come later

## Suspicious detection
**Chose:** Hybrid — statistical outlier (>5× locked historical average) + business rules (future date, zero qty, wrong unit)  
**Behavior:** Suspicious rows delete normalized preview; analyst must approve, which re-normalizes and locks

## Authentication
**Chose:** Simplified — tenant header only, no login UI  
**Why:** 4-day scope; demonstrates tenant isolation without fighting Django auth  
**PM question:** Do analysts need SSO (Okta/SAML) before go-live?

## Questions for PM
1. Should suspicious rows show a normalized preview before approval, or only raw data?
2. Are plant codes mapped to facilities via a lookup table the client maintains?
3. Which emission factor library is authoritative (DEFRA, EPA, client-specific)?
4. Is approval single-analyst or dual-control (maker/checker)?

# Tradeoffs

Three things deliberately **not** built, and why.

## 1. No real-time API integrations (SAP OData, Concur OAuth, utility APIs)

**Ignored:** Live connectors to SAP Gateway, Concur v4, utility company APIs  
**Why:** Each integration alone could consume the full 4-day sprint (OAuth flows, sandbox access, error handling, rate limits)  
**Impact:** Analysts upload CSV/Excel exports — the realistic Day-1 onboarding path anyway  
**Future work:** Add connector framework once file-based pipeline is proven

## 2. No PDF bill parsing for utility data

**Ignored:** OCR / Camelot extraction from PDF utility bills  
**Why:** Error-prone, slow, hard to demo reliably; most facilities teams can export CSV from portals  
**Impact:** Clients who only receive PDFs must manually transcribe or request CSV from utility  
**Future work:** Optional PDF parser behind a feature flag with human confirmation step

## 3. No charts / dashboard visualizations

**Ignored:** Pie charts, trend lines, carbon footprint graphics  
**Why:** Assignment UX weight is on **review workflow** (see, flag, approve) not executive reporting  
**Impact:** Dashboard shows numeric stat cards only — functional for analysts, less "demo flashy"  
**Future work:** Scope breakdown chart once normalized data volume justifies it

## Honorable mention: No durable job queue

**Ignored:** Celery, Redis, or a separate worker process  
**Why:** Free-tier deployment (Fly/Railway/Render) should not require extra services; sample files are small  
**Impact:** Jobs run in daemon threads inside gunicorn; if the process crashes or the machine stops mid-job, work is lost. Not suitable for 50k-row SAP files without a real queue.  
**Future work:** Add Redis + Celery (or hosted task queue) when ingestion volume requires it

## Honorable mention: Full Django auth / RBAC

We use a simplified `User` model and tenant header instead of login, roles, and permissions. Defensible for a prototype; not production-ready.

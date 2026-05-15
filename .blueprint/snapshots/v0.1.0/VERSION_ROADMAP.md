# VERSION_ROADMAP.md

# Blueprint v11 | Version Roadmap

# Generated during SCOPE CONFIRMED phase

---

## ESTIMATION METHODOLOGY

**Calibration multiplier applied:** 2.0x (default for fresh projects with <3 prior ESTIMATION entries)

Raw estimates are based on:

- Complexity of government site DOM structures
- CloakBrowser learning curve (new tool)
- Integration risk with existing AeroIntel schema
- Railway deployment quirks

Near-term gates (v0.0.0–v0.2.0) have single-number estimates.
Later gates have ranges with uncertainty drivers noted.

---

## BUILD TYPE

**INTERNAL** — Standalone data service with its own database, exposing REST APIs that AeroIntel can optionally call.
Final version: **v1.0 Internal GA**

Success criteria: SkySigint APIs return data from all three sources (FAA NOTAM, N-Number, NWS Aviation). Bonus: AeroIntel successfully calls SkySigint APIs and displays the data (optional integration).

---

## ROADMAP

| Version            | Gate Name                        | Goal                                                                                                     | Estimate (calibrated) | Status  | Actual Hours |
| ------------------ | -------------------------------- | -------------------------------------------------------------------------------------------------------- | --------------------- | ------- | ------------ |
| v0.0.0             | Foundation + Contract            | Copy foundation files, document AeroIntel schema in DATA_CONTRACT.md, grab Railway connection strings    | 6h                    | pending | -            |
| v0.1.0             | Schema Lock                      | Write complete scraper_schema.py with Pydantic models, write model tests                                 | 6h                    | DONE    | [from git]   |
| v0.2.0             | Base Scraper + Health Check      | Write BaseScraper class with CDP connection wrapper, add CDP health check, write config.py               | 6h                    | pending | -            |
| v0.3.0             | First Scraper + Storage          | FAA NOTAM scraper, storage layer (postgres_writer.py, redis_writer.py), APScheduler with one job, tests  | 8-12h                 | pending | -            |
| v0.4.0             | Remaining Government Scrapers    | N-Number + NWS Aviation scrapers, scheduler jobs for both, tests for both                                | 10-16h                | pending | -            |
| v0.5.0             | API Endpoints                    | /health endpoint (CDP status), /status endpoint (last scrape times), FastAPI main.py wiring              | 4-6h                  | pending | -            |
| v0.6.0             | Docker Build                     | Dockerfile for skysigint-api, Dockerfile.cloak for cloakserve, test docker-compose locally               | 4-6h                  | pending | -            |
| v1.0.0 Internal GA | Railway Deployment + Integration | Deploy both services to Railway, wire reference variables, verify AeroIntel sees data from all 3 sources | 6-10h                 | pending | -            |

**Total estimate:** 44-68 hours

---

## GATE DETAILS

### v0.0.0 — Foundation + Contract

**Entry:** SCOPE CONFIRMED received
**Tasks:**

- Copy CONTRACT.md, SPEC.md, VERSION_ROADMAP.md, ERRORS.md, PLANS.md from foundation templates
- ~~Open AeroIntel codebase and document schema in DATA_CONTRACT.md~~ (OBSOLETE: AeroIntel has no database layer; SkySigint owns its own DB per DEC-006)
- Copy DATABASE_URL from Railway Postgres Variables tab → local .env
- Copy REDIS_URL from Railway Redis Variables tab → local .env
- Verify .env is in .gitignore
- Document architecture decision (DEC-006: SkySigint owns its own database, exposes APIs)

**Exit criteria:**

- ~~DATA_CONTRACT.md complete~~ (no longer needed - no shared schema)
- .env populated with real Railway connection strings (not committed)
- Foundation files exist in core/
- Architecture decision documented (DEC-006)

---

### v0.1.0 — Schema Lock

**Entry:** v0.0.0 closed + GO received
**Tasks:**

- Write app/models/scraper_schema.py with complete Pydantic models:
  - ScraperResult (envelope all scrapers return)
  - NotamRecord, AircraftRecord, WeatherRecord (per-source models)
  - No NotImplemented stubs, no pass statements, no ... placeholders
- Write tests/test_models/test_scraper_schema.py
- Run pytest, verify all model tests pass

**Exit criteria:**

- scraper_schema.py complete (Gate 2 hook validates no stubs)
- pytest passes for model tests

**Why this gate exists:** Scraper code written before schema is locked causes integration bugs. Schema defines what every scraper must produce.

---

### v0.2.0 — Base Scraper + Health Check

**Entry:** v0.1.0 closed + GO received
**Tasks:**

- Write app/scrapers/base.py:
  - BaseScraper class with CDP connection wrapper (playwright.chromium.connect_over_cdp)
  - CDP health check method (ping http://localhost:9222/json/version)
  - Fingerprint seed handling (pass seed to CloakBrowser context)
- Write app/config.py:
  - Load env vars (CLOAK_CDP_URL, DATABASE_URL, REDIS_URL)
  - Define fingerprint seeds per source (FAA_NOTAM_SEED = 42001, etc.)
- Write tests/test_scrapers/test_base_scraper.py

**Exit criteria:**

- BaseScraper class complete
- Health check method tested and working
- pytest passes

---

### v0.3.0 — First Scraper + Storage

**Entry:** v0.2.0 closed + GO received
**Tasks:**

- Write app/scrapers/faa_notam.py:
  - Inherits from BaseScraper
  - Navigates to notams.aim.faa.gov
  - Extracts NOTAM/TFR data
  - Returns ScraperResult with NotamRecord list
- Write app/storage/postgres_writer.py:
  - Upsert records into SkySigint's own Postgres tables
- Write app/storage/redis_writer.py:
  - Write records to SkySigint's own Redis keys (for caching)
- Write app/scheduler.py:
  - APScheduler AsyncIOScheduler
  - One job: run FAA NOTAM scraper every 15 minutes
  - Call storage writers after scrape
- Write tests/test_scrapers/test_faa_notam.py
- Write tests/test_storage/test_postgres_writer.py, test_redis_writer.py

**Exit criteria:**

- FAA NOTAM scraper working (manual test: run locally, see records in Postgres/Redis)
- APScheduler job runs on interval
- pytest passes for all new tests

**Uncertainty drivers (8-12h range):** FAA NOTAM site DOM structure might be complex; storage layer might need retries for connection failures.

---

### v0.4.0 — Remaining Government Scrapers

**Entry:** v0.3.0 closed + GO received
**Tasks:**

- Write app/scrapers/aircraft_reg.py (FAA N-Number lookup)
- Write app/scrapers/nws_aviation.py (SIGMET/AIRMET/TAF from aviationweather.gov)
- Add scheduler jobs for both (N-Number on-demand trigger, NWS every 10 min)
- Write tests/test_scrapers/test_aircraft_reg.py, test_nws_aviation.py
- Manual test: run all three scrapers, verify records in Postgres/Redis

**Exit criteria:**

- All three government scrapers working
- APScheduler running all jobs on correct intervals
- pytest passes

**Uncertainty drivers (10-16h range):** Government sites have unpredictable DOM structures; NWS Aviation might serve data via API instead of HTML scraping.

---

### v0.5.0 — API Endpoints

**Entry:** v0.4.0 closed + GO received
**Tasks:**

- Write app/api/health.py:
  - GET /health endpoint
  - Check CDP server is responding (call BaseScraper health check method)
  - Return 200 with {"status": "ok", "cloakserve": "connected"} or 503 if down
- Write app/api/status.py:
  - GET /status endpoint
  - Return last scrape time per source (query Postgres for most recent record timestamps)
- Write app/api/notams.py:
  - GET /api/notams endpoint
  - Return recent NOTAMs from Postgres
- Write app/api/aircraft.py:
  - GET /api/aircraft/{n_number} endpoint
  - Return FAA N-Number registration data
- Write app/api/weather.py:
  - GET /api/weather/{facility} endpoint
  - Return aviation weather for an airport
- Write app/main.py:
  - FastAPI app initialization
  - Include health and status routers
  - APScheduler lifespan (start on app startup, shutdown on app teardown)
- Manual test: curl http://localhost:8000/health, curl http://localhost:8000/status

**Exit criteria:**

- /health returns 200 when CDP is up, 503 when down
- /status shows last scrape times for all sources
- FastAPI runs locally with scheduler embedded

**Uncertainty drivers (4-6h range):** APScheduler lifespan integration might need debugging; health check might need retry logic.

---

### v0.6.0 — Docker Build

**Entry:** v0.5.0 closed + GO received
**Tasks:**

- Write docker/Dockerfile (skysigint-api image):
  - FROM python:3.11-slim
  - COPY requirements.txt, pip install
  - COPY app/, CMD uvicorn with --loop asyncio
- Update docker/docker-compose.yml (already exists, verify it's correct):
  - cloakserve service (cloakhq/cloakbrowser image, port 9222)
  - skysigint-api service (build from Dockerfile, port 8000, depends_on cloakserve health check)
- Test docker-compose locally:
  - docker-compose up --build
  - curl http://localhost:8000/health (should return 200)
  - curl http://localhost:8000/status (should show scrape times)
  - Watch logs, verify scrapers run on schedule
  - docker-compose down

**Exit criteria:**

- Both services build and run via docker-compose
- /health and /status endpoints work in containerized environment
- Scrapers execute on schedule in containers

**Uncertainty drivers (4-6h range):** Docker networking (skysigint-api connecting to cloakserve via internal DNS); Railway-specific quirks might surface.

---

### v1.0.0 Internal GA — Railway Deployment + Integration

**Entry:** v0.6.0 closed + GO received
**Tasks:**

- Push Docker images to Railway:
  - Connect sigint GitHub repo to Railway project
  - Configure cloakserve service (use cloakhq/cloakbrowser:latest, internal port 9222)
  - Configure skysigint-api service (build from repo, public port 8000)
- Wire up Railway reference variables:
  - skysigint-api needs DATABASE_URL, REDIS_URL, CLOAK_CDP_URL
  - CLOAK_CDP_URL should reference cloakserve's internal Railway URL (not localhost)
- Deploy and verify:
  - Check Railway logs for both services
  - curl https://skysigint-api.railway.app/health (or whatever Railway URL)
  - Wait 15-30 minutes for scrapers to run
  - Open AeroIntel dashboard, verify it shows at least one record from each source:
    - One NOTAM from SkySigint
    - One N-Number aircraft registration from SkySigint
    - One weather record (SIGMET/AIRMET/TAF) from SkySigint
  - Verify records have `source: "skysigint"` field or similar identifier
- Document deployment config in DEPLOYMENT.md (Railway URLs, service names, env var setup)

**Exit criteria:**

- Both Railway services running (green status in Railway dashboard)
- /health returns 200 from Railway URL
- AeroIntel dashboard shows SkySigint-sourced data from all 3 sources
- DEPLOYMENT.md complete

**Uncertainty drivers (6-10h range):** Railway reference variable wiring can be tricky; API response formatting and error handling; CDP server might need memory limits tuned on Railway; optional AeroIntel integration adds variability.

---

## POST-v1.0 ROADMAP (future scope, not in this build)

**v2.0+ — Commercial Sources (FlightAware, Flightradar24)**

- Requires proxy infrastructure (residential proxies, credential rotation)
- Requires random fingerprint seeds (high bot detection risk)
- Requires retry logic with exponential backoff (CDP crash handling)
- Estimated 20-30 additional hours

**v3.0+ — Monetization Path**

- Requires auth layer (API keys for external access)
- Requires rate limiting (per-user quotas)
- Requires billing integration (Stripe or similar)
- Requires public API documentation
- Estimated 40-60 additional hours

---

## VARIANCE TRACKING

Variance will be tracked in MEMORY_CORRECTIONS.md at each gate close via the calibration hook. If median variance exceeds ±30% across 3+ gates, roadmap estimates for future projects will be recalibrated automatically.

This roadmap is LOCKED after SCOPE CONFIRMED. Changes to scope, gate count, or final version trigger a re-interrogation phase (return to SCOPE CONFIRMED).

---

**Roadmap generated:** 2026-05-15
**Build type:** INTERNAL
**Final version:** v1.0 Internal GA
**Total estimated effort:** 44-68 hours (calibrated 2.0x)

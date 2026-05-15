# CONTRACT.md
# Blueprint v11 | Project Contract
# Fill this out during SCOPE CONFIRMED phase. Lock all fields before GO.
# Once LOCKED, fields only change via new DECISIONS.md entry, which
# also triggers re-doing SCOPE CONFIRMED.

---

## PROJECT IDENTITY

PROJECT_NAME:          SkySigint
PROJECT_VERSION:       v0.0.0
BUILD_TYPE:            INTERNAL
FINAL_VERSION:         v1.0 Internal GA
CLIENT_TYPE:           PERSONAL
CLIENT_CODE:           N/A
TEAM_MODE:             false
START_DATE:            2026-05-15
TARGET_LAUNCH_DATE:    TBD (portfolio build, not hard deadline)

---

## TECH STACK (locked after SCOPE CONFIRMED)

FRONTEND:              None (microservice only)
SCRAPER_RUNTIME:       CloakBrowser (Chromium CDP) + Playwright async
API_FRAMEWORK:         FastAPI (Python 3.11+)
SCHEDULER:             APScheduler (AsyncIOScheduler, embedded in FastAPI lifespan)
DATABASE:              Postgres (shared with AeroIntel, Railway-provisioned)
CACHE:                 Redis (shared with AeroIntel, Railway-provisioned)
MIGRATIONS:            None (writes to AeroIntel's schema, does not own it)
AUTH:                  None (internal service, no public API)
AI_INTEGRATION:        None
OBSERVABILITY:         Logs via Railway + ERRORS.md
BILLING:               None (portfolio build)

---

## DEPLOYMENT (locked after SCOPE CONFIRMED)

PLATFORM:              Railway (two Docker services in one project)
SERVICE_1:             cloakserve (persistent CDP server, port 9222 internal)
SERVICE_2:             skysigint-api (FastAPI service, port 8000 public)
DATABASE_URL:          From Railway Postgres plugin
REDIS_URL:             From Railway Redis plugin
LOCAL_CDP_URL:         http://localhost:9222
LOCAL_API_PORT:        8000

---

## DATA SOURCES (prioritized)

### Phase 1 (v1.0 scope — government sources)
| Source | Type | Interval | Bot Risk |
|--------|------|----------|----------|
| FAA NOTAM (notams.aim.faa.gov) | NOTAM/TFR | 15 min | Low |
| FAA N-Number (registry.faa.gov) | Aircraft registration | On-demand | Low |
| NWS Aviation (aviationweather.gov) | SIGMET/AIRMET/TAF | 10 min | Low |

### Phase 2 (post-v1.0 — commercial sources)
| Source | Type | Interval | Bot Risk | Proxy Required |
|--------|------|----------|----------|----------------|
| FlightAware | Track data | 30 min | High | Yes |
| Flightradar24 | Live positions | 30 min | High | Yes |

---

## RELATIONSHIP TO AEROINTEL

SkySigint is a **one-way dependency** into AeroIntel:
- SkySigint writes enriched aviation records into shared Postgres/Redis
- AeroIntel reads from that shared data layer (has no knowledge SkySigint exists)
- If SkySigint goes down, AeroIntel degrades gracefully to existing open API feeds

**DATA_CONTRACT.md** in AeroIntel repo defines the schema SkySigint must write.
SkySigint does not own the schema. Any schema changes happen in AeroIntel first,
then SkySigint updates to match.

---

## CONSTRAINTS (hard limits that never change)

RAILWAY_COMPUTE_BUDGET:  $20/month (CloakBrowser is compute-heavy)
MIN_TEST_COVERAGE:       80% line coverage on scraper + model code
CDP_HEALTH_CHECK:        Required in base scraper class before Gate 3
SCHEMA_LOCK_GATE:        Gate 2 (scraper_schema.py complete before any scraper code)
INTEGRATION_GATE:        Gate 7 (AeroIntel shows data from all 3 sources)

---

## BANNED TECHNOLOGIES / PATTERNS

The following are explicitly banned on this project:

| Pattern | Use Instead | Reason |
|---------|-------------|--------|
| Per-request browser launches | Persistent cloakserve CDP server | Too slow (5-10s startup), wastes compute |
| Importing AeroIntel code | Read AeroIntel's DATA_CONTRACT.md | One-way dependency, zero coupling |
| Skipping Gate 2 schema lock | Write scraper_schema.py first | Prevents integration bugs |
| Committing .env | Use .env.example | Credentials safety |
| Random fingerprint per run (gov sources) | Fixed seed per source | Gov sites don't care, fixed is simpler |
| Fixed fingerprint (commercial sources) | Random seed per run | High detection risk, need escape hatches |

---

## HOOKS STATUS

CO_AUTHOR_HOOK:        INSTALLED (Syntaris global)
ENFORCE_TESTS_HOOK:    INSTALLED (Syntaris global)
BLOCK_DANGEROUS_HOOK:  INSTALLED (Syntaris global)
CONTEXT_CHECK_HOOK:    INSTALLED (Syntaris global)
WRITETHRU_HOOK:        INSTALLED (Syntaris global)

---

## VISUAL VERIFICATION

VISUAL_CHECKS_ENABLED: false (no frontend)
DEV_SERVER_URL:        http://localhost:8000 (FastAPI, for /health and /status endpoints)

---

## STATUS

Contract status: SCOPE CONFIRMED
Last updated: 2026-05-15
Updated by: build-rules skill

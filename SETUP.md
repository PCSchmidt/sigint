# SkySigint — First Session Setup

Complete these steps **in order** before opening Claude Code or writing any application code.
Each step is a hard prerequisite for the next. Do not skip ahead.

---

## Step 1 — Clone CloakBrowser

CloakBrowser must be available locally before any scraper can be tested.

```bash
# Navigate to wherever you keep project repos (not inside skysigint/)
git clone https://github.com/PCSchmidt/CloakBrowser.git
cd CloakBrowser
```

Follow the CloakBrowser README to build and verify `cloakserve` runs on port 9222.
You do not need it running yet — just confirmed buildable.

**Checkpoint:** `cloakserve --version` returns a version string without error.

---

## Step 2 — Install Syntaris into This Project

From the root of this project directory (the `skysigint/` folder):

```bash
# Windows (Git Bash or WSL)
bash C:\Users\pchri\Syntaris\install.sh

# This copies:
# - .claude/ (hooks, skills, subagents)
# - core/ (foundation file templates)
# - into your current project directory
```

Then verify the install:

```bash
bash C:\Users\pchri\Syntaris\syntaris-doctor.sh
```

All checks should pass. If any fail, resolve before proceeding.

**Checkpoint:** `syntaris-doctor.sh` exits with no errors.

---

## Step 3 — Copy CLAUDE.md into Project Root

`CLAUDE.md` is the primary context file Claude Code reads at session start.
It is already written — copy it from wherever you saved it into the project root
alongside this file and README.md.

The file tells Claude Code:
- What SkySigint is and its relationship to AeroIntel
- The full tech stack and deployment targets
- All architectural decisions already made
- The gate model and what artifacts each gate requires
- Known failure modes pre-seeded into ERRORS.md
- The first session checklist

**Checkpoint:** `CLAUDE.md` exists at project root.

---

## Step 4 — Create .env.example

Create this file at project root. Do **not** create `.env` yet — that comes after
DATABASE_URL and REDIS_URL are confirmed from the AeroIntel deployment.

```bash
# .env.example

# CloakBrowser CDP server
CLOAK_CDP_URL=http://localhost:9222

# SkySigint's own database (Railway URLs from Railway dashboard)
DATABASE_URL=postgresql://postgres:...@yamanote.proxy.rlwy.net:20101/railway
REDIS_URL=redis://default:...@yamabiko.proxy.rlwy.net:17381

# Proxy credentials (required for FlightAware, Flightradar24)
# Leave blank until government sources are proven
PROXY_URL=
PROXY_USER=
PROXY_PASS=

# Scraper behavior
SCRAPE_ENABLED=true
LOG_LEVEL=INFO
```

Commit `.env.example`. Add `.env` to `.gitignore`.

**Checkpoint:** `.env.example` committed, `.env` in `.gitignore`.

---

## Step 5 — Architecture Decision (DEC-006)

**IMPORTANT ARCHITECTURE CHANGE:** After discovering that AeroIntel stores all data
in-memory (no database layer), the architecture was changed to DEC-006:

**SkySigint owns its own database** (Postgres + Redis). It exposes REST APIs that
AeroIntel can optionally call for enrichment:
- `GET /api/notams` — recent NOTAMs and TFRs
- `GET /api/aircraft/{n_number}` — FAA aircraft registration lookup
- `GET /api/weather/{facility}` — aviation weather (SIGMET, AIRMET, TAF)

This is a true microservice pattern with zero coupling. Each service owns its own
data. If SkySigint is down, AeroIntel continues to work normally with its in-memory
state.

**Checkpoint:** Architecture documented in [core/DECISIONS.md](core/DECISIONS.md) as DEC-006.

---

## Step 6 — Open Claude Code in VSCode

With Steps 1–5 complete, open this project in VSCode and start Claude Code.

Your first message must be:

```
/start
```

Syntaris will:
1. Load `MEMORY_SEMANTIC.md`, `MEMORY_EPISODIC.md`, `MEMORY_CORRECTIONS.md`
2. Detect this is a fresh project (no prior gate closes)
3. Prompt you to confirm the recipe and fill out `core/CONTRACT.md`

When prompted for recipe, select: **bring-your-own**
(The `nextjs-fastapi-supabase` recipe does not apply — SkySigint has no frontend.)

---

## Step 7 — Fill Out CONTRACT.md (Gate 1 Entry)

Syntaris will scaffold `core/CONTRACT.md`. Fill it out with:

```
Project name: SkySigint
Stack: FastAPI / CloakBrowser / APScheduler / Postgres / Redis / Docker / Railway
Purpose: Stealth aviation data ingestion microservice feeding AeroIntel
Repo: https://github.com/PCSchmidt/sigint
Related repos: AeroIntel (consumer), CloakBrowser (runtime), Syntaris (framework)
Deploy target: Railway (two services: cloakserve + skysigint-api)
Cost ceiling per month: [set your Railway budget]
Banned approaches:
  - Per-request CloakBrowser launches (use persistent cloakserve)
  - Any import or dependency on AeroIntel codebase
  - Committing .env or any credentials
  - Skipping Gate 2 schema lock before writing scraper code
```

Then run:
```
/build-rules
```

This interrogates your constraints and generates the roadmap before any code is written.

---

## Step 8 — Invoke Key Skills Before Gate 1 Closes

Before typing CONFIRMED, run these in Claude Code:

```
/costs
```
Set a per-scrape-run cost estimate and a monthly Railway budget ceiling.
CloakBrowser is compute-heavy. Know the numbers before you build.

```
/critical-thinker
```
Challenge the architecture. Specifically ask it to pressure-test:
- The persistent CDP server assumption (what if cloakserve crashes mid-scrape?)
- The one-way dependency contract (how do you detect schema drift in AeroIntel?)
- The fingerprint seed strategy (is a fixed seed actually safer than random?)

```
/security
```
Run a pre-build security pass. A stealth browser handling proxy credentials
and writing to a shared production database has real attack surface.
Get the OWASP checklist before Gate 1 closes.

---

## Step 9 — Produce Gate 1 Exit Artifacts

Gate 1 does not close until these three files exist and are complete:

**`core/CONTRACT.md`** — filled out as above

**`core/SPEC.md`** — full project specification including:
- Scraper module list (base, faa_notam, aircraft_reg, airport_atis, nws_aviation)
- API endpoint list (/health, /status, /scrape/{source})
- Scheduler job definitions (interval per source)
- Storage write patterns (upsert vs append per record type)

**`core/DATA_SOURCES.md`** — the source table from README.md expanded with:
- Exact URLs and URL patterns per source
- CSS selectors or API endpoints used for extraction
- Expected record volume per scrape run
- Specific bot protection mechanisms observed

When all three exist, provide the CONFIRMED token in Claude Code.
Gate 1 hook validates file existence before allowing forward progress.

---

## Step 10 — Gate 1 COMPLETE ✅

**Gate 1 (v0.1.0 - Schema Lock) is now DONE.**

Deliverables:
- ✅ [app/models/scraper_schema.py](app/models/scraper_schema.py) — Complete Pydantic models
- ✅ [tests/test_models/test_scraper_schema.py](tests/test_models/test_scraper_schema.py) — 33 passing tests
- ✅ No stubs, no placeholders, no `NotImplemented`
- ✅ All models have comprehensive field validation

The schema defines what every scraper must produce:

```python
class ScraperResult(BaseModel):
    source: SourceType
    scraper_name: str
    fetched_at: datetime
    records: list[NotamRecord | AircraftRecord | WeatherRecord]
    errors: list[str]
    detection_events: int

class NotamRecord(BaseRecord): ...
class AircraftRecord(BaseRecord): ...
class WeatherRecord(BaseRecord): ...
```

**Next Gate (v0.2.0):** Base Scraper + Health Check
- Write `app/scrapers/base.py` with CDP connection wrapper
- Write `app/config.py` for environment configuration
- CDP health check method

---

## Quick Reference: Gate Checklist

**Current Status:** ✅ Gate 1 DONE | Gate 2 AWAITING GO

| Version | Gate Name | Exit Criteria | Status |
|---|---|---|---|
| v0.0.0 | Foundation + Contract | Foundation files, Railway env vars configured | ✅ DONE |
| v0.1.0 | Schema Lock | scraper_schema.py complete, 33 tests passing | ✅ DONE |
| v0.2.0 | Base Scraper + Health Check | BaseScraper class, CDP health check working | NEXT |
| v0.3.0 | First Scraper + Storage | FAA NOTAM scraper, storage layer, scheduler | Pending |
| v0.4.0 | Remaining Gov Scrapers | N-Number + NWS Aviation scrapers | Pending |
| v0.5.0 | API Endpoints | /health, /status, /api/* endpoints | Pending |
| v0.6.0 | Docker Build | Both services build via docker-compose | Pending |
| v1.0.0 | Internal GA | Railway deployment live, APIs verified | Pending |

**Total estimate:** 44-68 hours

---

## Files That Must Exist Before First Claude Code Session

- [x] `README.md` — project overview
- [x] `CLAUDE.md` — Claude Code session context
- [x] `SETUP.md` — this file
- [ ] `.env.example` — environment variable template (Step 4)
- [ ] `.gitignore` — must include `.env` (Step 4)
- [ ] Syntaris installed → `.claude/` and `core/` directories exist (Step 2)
- [ ] `aerointel/docs/DATA_CONTRACT.md` — in AeroIntel repo (Step 5)

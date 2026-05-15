# SkySigint — Claude Code Session Context

## What This Project Is

SkySigint is a stealth aviation intelligence ingestion microservice. It is a
**standalone FastAPI service** that runs CloakBrowser on a scheduler, scrapes
protected aviation data portals, normalizes output into a shared schema, and
writes to a shared Postgres/Redis data layer that AeroIntel consumes.

SkySigint has **zero coupling back to AeroIntel** — it only knows AeroIntel's
data schema. AeroIntel has no knowledge that SkySigint exists. This one-way
dependency is a deliberate architectural decision and must not be violated.

## Relationship to AeroIntel

- AeroIntel is a separate deployed repo (Next.js 14 frontend + FastAPI backend)
- SkySigint writes enriched records into the same Postgres/Redis store AeroIntel reads
- AeroIntel degrades gracefully to its existing open API feeds if SkySigint is down
- Do not import, reference, or create dependencies on AeroIntel's codebase from here

## Relationship to CloakBrowser

- CloakBrowser repo is forked at https://github.com/PCSchmidt/CloakBrowser
- It must be cloned locally before any scraper code can be tested
- CloakBrowser runs as a persistent `cloakserve` CDP server on port 9222
- All scrapers connect via `playwright.chromium.connect_over_cdp("http://localhost:9222")`
- Never launch a new CloakBrowser process per scraper request — always use the persistent CDP server

## Relationship to Syntaris

- Syntaris is installed at `C:\Users\pchri\Syntaris`
- Syntaris gates are mechanically enforced via shell hooks — do not skip or work around them
- Memory files (MEMORY_SEMANTIC.md, MEMORY_EPISODIC.md, MEMORY_CORRECTIONS.md) must be
  updated at every gate close
- If Syntaris is not yet installed into this project directory, run:
  `bash C:\Users\pchri\Syntaris\install.sh` from this project root before proceeding

## Tech Stack

| Layer | Technology |
|---|---|
| Scraper runtime | CloakBrowser (Chromium CDP) + Playwright async |
| API framework | FastAPI (Python 3.11+) |
| Scheduler | APScheduler (AsyncIOScheduler, embedded in FastAPI lifespan) |
| Data store | Postgres (shared with AeroIntel) + Redis (shared with AeroIntel) |
| Containerization | Docker — two services: `cloakserve` + `skysigint-api` |
| Deployment | Railway (both services on same Railway project) |
| Framework | Syntaris (bring-your-own recipe) |

## Deployment Target

- Both Docker services deploy to Railway as a single project
- `cloakserve`: persistent CloakBrowser CDP server, internal port 9222
- `skysigint-api`: FastAPI service, public port 8000
- Environment variables managed via Railway environment config (never committed)

## Directory Structure (Target State)

```
skysigint/
├── .claude/                    # Syntaris hooks and skills (installed by Syntaris)
├── core/                       # Syntaris foundation files
│   ├── CONTRACT.md
│   ├── SPEC.md
│   ├── SPEC_GATES.md
│   ├── DATA_SOURCES.md         # Gate 1 exit artifact
│   ├── DECISIONS.md
│   ├── ERRORS.md
│   ├── MEMORY_SEMANTIC.md
│   ├── MEMORY_EPISODIC.md
│   └── MEMORY_CORRECTIONS.md
├── app/
│   ├── main.py                 # FastAPI entrypoint
│   ├── scheduler.py            # APScheduler job definitions
│   ├── config.py               # Env vars, proxy config, CDP URL
│   ├── scrapers/
│   │   ├── base.py             # BaseScraper — CDP connection wrapper
│   │   ├── faa_notam.py
│   │   ├── aircraft_reg.py
│   │   ├── airport_atis.py
│   │   └── nws_aviation.py
│   ├── models/
│   │   └── scraper_schema.py   # Pydantic models — Gate 2 exit artifact
│   ├── storage/
│   │   ├── redis_writer.py
│   │   └── postgres_writer.py
│   └── api/
│       ├── health.py           # /health — Gate 4 exit artifact
│       └── status.py           # /status — last scrape time per source
├── tests/
│   ├── test_scrapers/
│   ├── test_models/
│   └── test_storage/
├── docker/
│   ├── Dockerfile              # skysigint-api image
│   ├── Dockerfile.cloak        # cloakserve image
│   └── docker-compose.yml
├── docs/
│   └── ARCHITECTURE.md
├── .env.example
├── pyproject.toml
├── requirements.txt
├── CLAUDE.md                   # This file
└── README.md
```

## Gate Model (Syntaris)

Gates are mechanically enforced. Do not proceed past a gate without the exit
artifact existing on disk and human CONFIRMED token provided.

```
CONFIRMED
    ↓
[Gate 1: CONTRACT + DATA_SOURCES]
    Exit artifacts: core/CONTRACT.md, core/SPEC.md, core/DATA_SOURCES.md
    ↓
[Gate 2: SCHEMA LOCKED]
    Exit artifact: app/models/scraper_schema.py (complete Pydantic models, no implementation gaps)
    Hook: fails if scraper_schema.py does not exist or has NotImplemented stubs
    ↓
[Gate 3: SCRAPER UNIT TESTS PASS]
    Exit artifact: pytest passes for all test_scrapers/ modules
    Hook: fails if any test file is missing or pytest exit code != 0
    ↓
[Gate 4: CDP SERVER RUNNING]
    Exit artifact: /health endpoint returns 200 with cloakserve status
    Hook: fails if health check does not respond
    ↓
[Gate 5: INTEGRATION — AEROINTEL SEES DATA]
    Exit artifact: AeroIntel dashboard shows SkySigint-sourced records
    ↓
GO — deploy to Railway
```

## Architectural Decisions (Do Not Revisit Without Updating DECISIONS.md)

1. **Separate repo from AeroIntel** — AeroIntel is a working deployed MVP; SkySigint
   has a fundamentally different compute profile (heavy Chromium, proxy egress,
   persistent scheduler). Embedding it in AeroIntel would introduce breakage risk.

2. **Persistent CDP server, not per-request browser launch** — CloakBrowser runs as
   `cloakserve` continuously. Scrapers connect via `connect_over_cdp`. One process
   serves all scraper modules. Per-request launches are too slow and resource-heavy.

3. **Fixed fingerprint seed per source** — each scraper target gets a deterministic
   seed (e.g. FAA=42001, NWS=42002). Target sees a consistent returning visitor,
   not a new device on every run. This is the CloakBrowser recommendation for
   repeated-visit scraping patterns.

4. **Government sources first** — FAA NOTAM, N-Number registry, NWS Aviation Weather
   are low bot-protection, publicly accessible, and zero ethical ambiguity. Commercial
   sources (FlightAware, Flightradar24) come after the pipeline is proven.

5. **One-way schema contract** — SkySigint writes `ScraperResult` envelopes into the
   shared data layer. AeroIntel reads from that layer with no knowledge of SkySigint.
   If SkySigint goes down, AeroIntel falls back to its existing open API feeds.

## Known Failure Modes (Pre-seeded in ERRORS.md)

- **Bot detection cascade**: CloakBrowser blocked mid-scrape → scraper returns
  `detection_events > 0`, scheduler backs off with exponential delay, logs to ERRORS.md
- **Schema drift**: AeroIntel updates its data model → SkySigint writes records that
  AeroIntel can't consume. Mitigation: DATA_CONTRACT.md in AeroIntel repo defines the
  stable read interface; SkySigint tests validate against it.
- **CDP server crash**: `cloakserve` goes down → all scrapers fail simultaneously.
  Mitigation: Railway restart policy + health check on /health endpoint.
- **Proxy credential expiry**: residential proxy auth fails → commercial source scrapers
  return 407. Mitigation: proxy health check in scheduler startup.

## Data Sources (Priority Order)

| Source | URL | Data Type | Interval | Bot Risk | Proxy |
|---|---|---|---|---|---|
| FAA NOTAM | notams.aim.faa.gov | NOTAM/TFR | 15 min | Low | No |
| FAA N-Number | registry.faa.gov/aircraftinquiry | Aircraft registration | On-demand | Low | No |
| NWS Aviation | aviationweather.gov | SIGMET/AIRMET/TAF | 10 min | Low | No |
| AirNav | airnav.com | Airport/FBO data | 4 hr | Medium | Optional |
| FlightAware | flightaware.com | Track data | 30 min | High | Yes |
| Flightradar24 | flightradar24.com | Live positions | 30 min | High | Yes |

## Environment Variables Required

```
# CDP
CLOAK_CDP_URL=http://localhost:9222

# Database (shared with AeroIntel)
DATABASE_URL=postgresql://...
REDIS_URL=redis://...

# Proxy (for high bot-risk sources)
PROXY_URL=
PROXY_USER=
PROXY_PASS=

# Scraper config
SCRAPE_ENABLED=true
LOG_LEVEL=INFO
```

## First Session Checklist

Before writing any application code, verify these are complete:

- [ ] Syntaris installed into this directory (`bash C:\Users\pchri\Syntaris\install.sh`)
- [ ] CloakBrowser cloned (`git clone https://github.com/PCSchmidt/CloakBrowser.git`)
- [ ] `/start` run in Claude Code and recipe selected
- [ ] `core/CONTRACT.md` filled out and CONFIRMED token provided
- [ ] `core/DATA_SOURCES.md` exists (Gate 1 exit artifact)
- [ ] `app/models/scraper_schema.py` complete before any scraper code written (Gate 2)
- [ ] `.env.example` committed (never `.env`)
- [ ] `docs/ARCHITECTURE.md` written before Gate 3

## Session Start Command

When opening a new Claude Code session in this project, always begin with:
```
/start
```
Syntaris will load memory files, reconstruct state, and tell you where the
last session ended. Do not begin writing code before running /start.

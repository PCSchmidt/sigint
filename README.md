# SkySigint

Stealth aviation intelligence pipeline. CloakBrowser-powered FastAPI microservice that scrapes protected aviation portals (NOTAM, ATIS, aircraft registry, live tracks) with bot-detection resistance, fingerprint-stable sessions, and scheduled ingestion into a shared data layer feeding AeroIntel.

---

## Architecture Overview

**SkySigint owns its own database** (DEC-006). It exposes REST APIs that AeroIntel can optionally call. This is a true microservice pattern with zero coupling — each service owns its own data, AeroIntel stores data in-memory, and SkySigint provides enrichment APIs on-demand.

```
┌─────────────────────────────────────────┐
│              Railway Project            │
│                                         │
│  ┌─────────────┐    ┌────────────────┐  │
│  │  cloakserve │    │  skysigint-api │  │
│  │  CDP :9222  │◄───│  FastAPI :8000 │  │
│  └─────────────┘    └───────┬────────┘  │
│                             │           │
│                    ┌────────▼────────┐  │
│                    │  SkySigint DB   │  │
│                    │ Postgres+Redis  │  │
│                    └────────┬────────┘  │
│                             │           │
└─────────────────────────────┼───────────┘
                              │ API calls
                    ┌─────────▼──────────┐
                    │     AeroIntel      │
                    │  (separate repo)   │
                    │  (in-memory data)  │
                    └────────────────────┘
```

**SkySigint APIs:**
- `GET /api/notams` — recent NOTAMs and TFRs
- `GET /api/aircraft/{n_number}` — FAA aircraft registration lookup
- `GET /api/weather/{facility}` — aviation weather (SIGMET, AIRMET, TAF)

**CloakBrowser** runs as a persistent `cloakserve` CDP server. All scraper modules connect via `playwright.chromium.connect_over_cdp("http://localhost:9222")` — never per-request browser launches.

---

## Data Sources

| Source | Data Type | Interval | Bot Risk | Proxy Required |
|---|---|---|---|---|
| FAA NOTAM (notams.aim.faa.gov) | NOTAM / TFR records | 15 min | Low | No |
| FAA N-Number (registry.faa.gov) | Aircraft registration | On-demand | Low | No |
| NWS Aviation (aviationweather.gov) | SIGMET / AIRMET / TAF | 10 min | Low | No |
| AirNav (airnav.com) | Airport / FBO data | 4 hr | Medium | Optional |
| FlightAware (flightaware.com) | Track data / delays | 30 min | High | Yes |
| Flightradar24 (flightradar24.com) | Live positions | 30 min | High | Yes |

Government sources are built first (low bot risk, zero ethical ambiguity). Commercial sources are added after the pipeline is proven.

---

## Tech Stack

| Layer | Technology |
|---|---|
| Scraper runtime | CloakBrowser + Playwright async API |
| API framework | FastAPI (Python 3.11+) |
| Scheduler | APScheduler (AsyncIOScheduler) |
| Data store | Postgres + Redis (shared with AeroIntel) |
| Containerization | Docker (cloakserve + skysigint-api) |
| Deployment | Railway |
| Build framework | Syntaris (gate-enforced, reflexion-backed) |

---

## Prerequisites

Before running anything locally:

### 1. Clone CloakBrowser

```bash
git clone https://github.com/PCSchmidt/CloakBrowser.git
cd CloakBrowser
# Follow CloakBrowser install instructions to build cloakserve
```

### 2. Install Syntaris into this project

```bash
# From this project root (Windows)
bash C:\Users\pchri\Syntaris\install.sh

# Verify install
bash C:\Users\pchri\Syntaris\syntaris-doctor.sh
```

### 3. Configure environment

```bash
cp .env.example .env
# Fill in DATABASE_URL, REDIS_URL, CLOAK_CDP_URL, and proxy credentials
```

### 4. Start the CDP server

```bash
# From CloakBrowser directory
cloakserve --port 9222
```

### 5. Start the API

```bash
cd skysigint
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

### 6. Verify

```bash
curl http://localhost:8000/health
# Should return {"status": "ok", "cloakserve": "connected"}
```

---

## Docker (Recommended for Deployment)

```bash
cd docker
docker-compose up --build
```

This starts both `cloakserve` (internal port 9222) and `skysigint-api` (port 8000).

---

## Environment Variables

```bash
# CDP connection
CLOAK_CDP_URL=http://localhost:9222

# SkySigint's own database (Railway URLs configured)
DATABASE_URL=postgresql://postgres:...@yamanote.proxy.rlwy.net:20101/railway
REDIS_URL=redis://default:...@yamabiko.proxy.rlwy.net:17381

# Proxy (required for high bot-risk sources, post-v1.0)
PROXY_URL=
PROXY_USER=
PROXY_PASS=

# Scraper behavior
SCRAPE_ENABLED=true
LOG_LEVEL=INFO
```

---

## Build Framework — Blueprint v11 Gates

This project uses [Blueprint v11](https://github.com/PCSchmidt/Syntaris) for gate-enforced,
reflexion-backed development. Gates are mechanically enforced via shell hooks — not suggestions.

**Current Status:** ✅ Gate 1 (v0.1.0 - Schema Lock) **DONE**

```
SCOPE CONFIRMED
    ↓
[Gate 0] v0.0.0 — Foundation + Contract ✅ DONE
    ↓
[Gate 1] v0.1.0 — Schema Lock ✅ DONE (scraper_schema.py complete, 33 tests passing)
    ↓
[Gate 2] v0.2.0 — Base Scraper + Health Check (NEXT)
    ↓
[Gate 3] v0.3.0 — First Scraper + Storage
    ↓
[Gate 4] v0.4.0 — Remaining Government Scrapers
    ↓
[Gate 5] v0.5.0 — API Endpoints
    ↓
[Gate 6] v0.6.0 — Docker Build
    ↓
[Gate 7] v1.0.0 Internal GA — Railway Deployment + Integration
```

**Total estimated effort:** 44-68 hours (2.0x calibration multiplier)

When working in Claude Code (VSCode), always begin a session with `/start`.
Blueprint reconstructs state from memory files and tells you where the last session ended.

---

## Project Structure

```
skysigint/
├── .claude/                    # Syntaris hooks and skills
├── core/                       # Blueprint v11 foundation files
│   ├── CONTRACT.md
│   ├── SPEC.md
│   ├── VERSION_ROADMAP.md
│   ├── DECISIONS.md
│   ├── TESTS.md
│   ├── CHANGELOG.md
│   ├── TIMELOG.md
│   ├── ERRORS.md
│   ├── PLANS.md
│   └── MEMORY_*.md
├── app/
│   ├── main.py                 (Gate 5)
│   ├── scheduler.py            (Gate 3)
│   ├── config.py               (Gate 2)
│   ├── scrapers/
│   │   ├── base.py             ✅ (Gate 2)
│   │   ├── faa_notam.py        (Gate 3)
│   │   ├── aircraft_reg.py     (Gate 4)
│   │   └── nws_aviation.py     (Gate 4)
│   ├── models/
│   │   └── scraper_schema.py   ✅ (Gate 1 complete)
│   ├── storage/
│   │   ├── redis_writer.py     (Gate 3)
│   │   └── postgres_writer.py  (Gate 3)
│   └── api/
│       ├── health.py           (Gate 5)
│       ├── status.py           (Gate 5)
│       ├── notams.py           (Gate 5)
│       ├── aircraft.py         (Gate 5)
│       └── weather.py          (Gate 5)
├── tests/
│   └── test_models/
│       └── test_scraper_schema.py ✅ (33 tests passing)
├── docker/
│   ├── Dockerfile
│   ├── Dockerfile.cloak
│   └── docker-compose.yml
├── docs/
│   └── ARCHITECTURE.md
├── .env.example
├── pyproject.toml
├── requirements.txt
├── CLAUDE.md                   # Claude Code session context
└── README.md
```

---

## Related Projects

| Project | Role |
|---|---|
| [AeroIntel](https://github.com/PCSchmidt/aerointel) | Consumer of SkySigint's data layer |
| [CloakBrowser](https://github.com/PCSchmidt/CloakBrowser) | Stealth Chromium runtime |
| [Syntaris](https://github.com/PCSchmidt/Syntaris) | Build framework |
| GhostResearcher *(planned)* | Agentic research engine — shares CDP infrastructure pattern |

---

## License

MIT

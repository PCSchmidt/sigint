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

# Shared data layer — must match AeroIntel's connection strings exactly
DATABASE_URL=postgresql://user:pass@host:5432/dbname
REDIS_URL=redis://host:6379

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

## Step 5 — Retrieve AeroIntel Data Contract

Before Gate 1 can close, you need the exact Postgres table names, column schemas,
and Redis key patterns that AeroIntel currently reads from.

Go to your AeroIntel repo and create `docs/DATA_CONTRACT.md` there with:
- Every table SkySigint will write to
- Column names, types, and which columns are currently null/placeholder
- Redis key patterns AeroIntel polls
- Any enums or constants AeroIntel expects in those records

This document is the source of truth for Gate 2 (schema lock). Without it,
`scraper_schema.py` cannot be written correctly.

**Checkpoint:** `aerointel/docs/DATA_CONTRACT.md` exists and is complete.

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

## Step 10 — Gate 2: Lock the Schema Before Any Scraper Code

This is the most important gate enforcement in the project.

`app/models/scraper_schema.py` must be **complete** before any file in
`app/scrapers/` is created. The schema defines what every scraper must produce.
Writing scraper code before the schema is locked guarantees integration bugs.

The schema file must define at minimum:

```python
# Every scraper returns one of these
class ScraperResult(BaseModel):
    source: str
    fetched_at: datetime
    records: list[BaseRecord]
    errors: list[str]
    detection_events: int  # how many times bot detection fired this run

# Per-source record models
class NotamRecord(BaseRecord): ...
class AircraftRecord(BaseRecord): ...
class AtisRecord(BaseRecord): ...
class WeatherRecord(BaseRecord): ...
```

Run `/testing` in Claude Code to generate tests for these models before Gate 2 closes.

Gate 2 hook will fail if `scraper_schema.py` does not exist or contains
`NotImplemented`, `pass`, or `...` stubs in required fields.

**After Gate 2: you may begin writing `app/scrapers/base.py`.**

---

## Quick Reference: Gate Checklist

| Gate | Entry Condition | Exit Artifacts | Human Token |
|---|---|---|---|
| 1 | Fresh project, /start run | CONTRACT.md, SPEC.md, DATA_SOURCES.md | CONFIRMED |
| 2 | Gate 1 closed | scraper_schema.py (complete) | SCHEMA CONFIRMED |
| 3 | Gate 2 closed | pytest passes, all test_scrapers/ | TESTS CONFIRMED |
| 4 | Gate 3 closed | /health returns 200, cloakserve connected | CDP CONFIRMED |
| 5 | Gate 4 closed | AeroIntel shows SkySigint records | INTEGRATION CONFIRMED |
| GO | Gate 5 closed | Railway deployment live | DEPLOY CONFIRMED |

---

## Files That Must Exist Before First Claude Code Session

- [x] `README.md` — project overview
- [x] `CLAUDE.md` — Claude Code session context
- [x] `SETUP.md` — this file
- [ ] `.env.example` — environment variable template (Step 4)
- [ ] `.gitignore` — must include `.env` (Step 4)
- [ ] Syntaris installed → `.claude/` and `core/` directories exist (Step 2)
- [ ] `aerointel/docs/DATA_CONTRACT.md` — in AeroIntel repo (Step 5)

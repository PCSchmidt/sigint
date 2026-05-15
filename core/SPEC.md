# SPEC.md
# Blueprint v11 | Current Gate Specification
# Updated at the start of each gate

---

## CURRENT GATE

**Version:** v0.2.0  
**Gate Name:** Base Scraper + Health Check  
**Status:** AWAITING GO

---

## GOAL

Build BaseScraper class with CDP connection wrapper and health check before any specific scrapers are written.

---

## TASKS

- [ ] Write [app/scrapers/base.py](../app/scrapers/base.py)
  - [ ] BaseScraper class with CDP connection wrapper (`playwright.chromium.connect_over_cdp`)
  - [ ] CDP health check method (ping `http://localhost:9222/json/version`)
  - [ ] Fingerprint seed handling (pass seed to CloakBrowser context)
- [ ] Write [app/config.py](../app/config.py)
  - [ ] Load env vars (`CLOAK_CDP_URL`, `DATABASE_URL`, `REDIS_URL`)
  - [ ] Define fingerprint seeds per source (FAA_NOTAM_SEED = 42001, etc.)
- [ ] Write [tests/test_scrapers/test_base_scraper.py](../tests/test_scrapers/test_base_scraper.py)
- [ ] Run pytest, verify all tests pass

---

## EXIT CRITERIA

1. BaseScraper class complete
2. Health check method tested and working
3. pytest passes

---

## WHAT SHIPS IN THIS GATE

- BaseScraper abstract class with CDP connection handling
- CDP health check mechanism
- Configuration loader for environment variables
- Fingerprint seed definitions per source

---

## WHAT DOES NOT SHIP IN THIS GATE

- No concrete scrapers yet (FAA NOTAM scraper starts at Gate 3)
- No storage layer yet (postgres_writer.py, redis_writer.py at Gate 3)
- No scheduler yet (APScheduler at Gate 3)

---

## COMPLETED GATES

### v0.1.0 — Schema Lock (DONE 2026-05-15)

**Accomplishments:**
- ✓ Complete Pydantic schema models in [app/models/scraper_schema.py](../app/models/scraper_schema.py)
- ✓ 33 passing tests in [tests/test_models/test_scraper_schema.py](../tests/test_models/test_scraper_schema.py)
- ✓ No stubs, no placeholders (Gate 2 hook validated)
- ✓ Pydantic V2 ConfigDict used

**Exit criteria met:** Schema locked before scraper code, all model tests passing.

### v0.0.0 — Foundation + Contract (DONE 2026-05-15)

**Accomplishments:**
- ✓ Foundation files created (CONTRACT.md, VERSION_ROADMAP.md, DECISIONS.md, TESTS.md, etc.)
- ✓ Railway env vars configured in .env
- ✓ Architecture decision (DEC-006): SkySigint owns its own database, exposes APIs
- ✓ Critical thinking applied to architecture

**Exit criteria met:** Foundation established, architecture decisions locked.

---

## NEXT GATE

**v0.3.0 — First Scraper + Storage**

Write FAA NOTAM scraper (inherits from BaseScraper), storage layer (postgres_writer.py, redis_writer.py), APScheduler with one job, tests for all components.

---

**Last updated:** 2026-05-15  
**Updated by:** Claude Code (Gate 1 close)

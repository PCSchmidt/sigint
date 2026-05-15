# SPEC.md
# Blueprint v11 | Current Gate Specification
# Updated at the start of each gate

---

## CURRENT GATE

**Version:** v0.0.0  
**Gate Name:** Foundation + Contract  
**Status:** SCOPE CONFIRMED (proceeding to TESTS APPROVED)

---

## GOAL

Set up project foundation and document AeroIntel's schema contract so Gate 1 (Schema Lock) can write `scraper_schema.py` correctly.

---

## TASKS

- [x] Copy foundation files (CONTRACT.md, VERSION_ROADMAP.md, SPEC.md, DECISIONS.md, ERRORS.md, PLANS.md) from Blueprint templates
- [x] Document architectural decisions in DECISIONS.md (CDP server pattern, fingerprint strategy, schema drift detection, retry logic)
- [x] Run /critical-thinker to pressure-test architecture
- [ ] Create DATA_CONTRACT.md (document AeroIntel's Postgres tables, Redis keys, expected schema)
- [ ] Copy DATABASE_URL from Railway Postgres Variables → local .env
- [ ] Copy REDIS_URL from Railway Redis Variables → local .env
- [ ] Verify .env is in .gitignore
- [ ] Receive SCOPE CONFIRMED approval token from user

---

## EXIT CRITERIA

1. DATA_CONTRACT.md complete and committed (documents AeroIntel's schema)
2. .env populated with real Railway connection strings (not committed)
3. Foundation files exist in core/ directory
4. User types **SCOPE CONFIRMED**

---

## WHAT SHIPS IN THIS GATE

- Foundation files (CONTRACT.md, VERSION_ROADMAP.md, SPEC.md, DECISIONS.md, ERRORS.md, PLANS.md)
- DATA_CONTRACT.md (defines what SkySigint must write to match AeroIntel's expectations)
- .env file locally configured (not committed)

---

## WHAT DOES NOT SHIP IN THIS GATE

- No application code (app/ directory created at Gate 1)
- No scraper_schema.py yet (Gate 1)
- No Docker images deployed to Railway (Gate 7)

---

## NEXT GATE

**v0.1.0 — Schema Lock**

Write complete `scraper_schema.py` with Pydantic models (ScraperResult, NotamRecord, AircraftRecord, WeatherRecord). No stubs, no placeholders. Tests for all models. This locks the schema before any scraper code is written.

---

**Last updated:** 2026-05-15  
**Updated by:** build-rules skill

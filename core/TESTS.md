# TESTS.md
# Blueprint v11 | Test Strategy and Registry
# Updated at every gate close

---

## TEST STRATEGY

### Test Runners

- **pytest** — All Python unit and integration tests
- **pytest-asyncio** — Async test support for FastAPI/APScheduler
- **pytest-cov** — Coverage reporting
- **No frontend tests** — SkySigint is a backend-only microservice

### Coverage Targets

- **Minimum:** 80% line coverage on new code (enforced by hook)
- **Focus areas:** Scraper logic, schema validation, storage layer, CDP health check
- **Exclusions:** Test files themselves, config.py (env var loading tested manually)

### Test Layers

| Layer | What Gets Tested | Tools |
|-------|-----------------|-------|
| **Unit** | Pydantic models (scraper_schema.py), BaseScraper class methods, config loading | pytest |
| **Integration** | Scrapers hitting live government sites (or mocked), storage writers hitting Postgres/Redis | pytest + docker-compose (local DB) |
| **E2E** | Full pipeline: scheduler triggers scraper → extracts data → writes to storage → verify in DB | pytest + docker-compose |

### Critical Paths Requiring Explicit Coverage

1. **CDP connection and health check**
   - BaseScraper can connect to CDP server on port 9222
   - Health check returns success when CDP is up, failure when down
   - Test in: `tests/test_scrapers/test_base_scraper.py`

2. **Scraper extraction logic**
   - Each scraper (FAA NOTAM, N-Number, NWS Aviation) extracts data correctly
   - Returns valid ScraperResult with typed records
   - Test in: `tests/test_scrapers/test_faa_notam.py`, etc.

3. **Storage layer upserts**
   - postgres_writer.py upserts records without duplicates
   - redis_writer.py writes to correct keys
   - Test in: `tests/test_storage/test_postgres_writer.py`, `test_redis_writer.py`

4. **Scheduler execution**
   - APScheduler runs jobs on correct intervals
   - Jobs retry on transient failures (once retry logic is added at Gate 4)
   - Test in: `tests/test_scheduler.py`

### Failure Modes Requiring Regression Tests

| Failure Mode | Test Coverage | Gate |
|--------------|---------------|------|
| CDP server down | Health check returns 503, scraper logs error and skips run | Gate 2 (Base Scraper) |
| Government site changes DOM | Scraper extraction returns empty list, logs warning | Gate 3+ (per scraper) |
| Postgres connection failure | Storage writer raises exception, scheduler logs error | Gate 3 (Storage) |
| Schema mismatch with AeroIntel | Integration test at Gate 5 validates SkySigint writes match AeroIntel's expected schema | Gate 5 (Integration) |

---

## MOCKING STRATEGY

### What Gets Mocked

- **Government sites:** Mock HTTP responses for scraper unit tests (fast, no external dependencies)
- **CDP server:** Use real `cloakserve` in docker-compose for integration tests (catches real browser issues)
- **Postgres/Redis:** Use real databases in docker-compose for integration tests (catches real query issues)

### What Doesn't Get Mocked

- CDP connection (test against real cloakserve)
- Database writes (test against real Postgres/Redis in docker-compose)
- Schema validation (test against real AeroIntel schema at Gate 5)

---

## TEST REGISTRY

Updated at each gate close with test counts and coverage.

| Gate | Unit | Integration | E2E | Total | Coverage | Status |
|------|------|-------------|-----|-------|----------|--------|
| v0.1.0 | 5 | 0 | 0 | 5 | 85%+ | Target: scraper_schema.py models |
| v0.2.0 | 8 | 2 | 0 | 10 | 85%+ | Target: BaseScraper + health check |
| v0.3.0 | 12 | 5 | 1 | 18 | 85%+ | Target: FAA NOTAM scraper + storage |
| v0.4.0 | 18 | 8 | 2 | 28 | 85%+ | Target: All 3 scrapers + scheduler |
| v0.5.0 | 22 | 10 | 3 | 35 | 85%+ | Target: API endpoints |
| v0.6.0 | 22 | 12 | 4 | 38 | 85%+ | Target: Docker build (run tests in containers) |
| v1.0.0 | 22 | 15 | 5 | 42 | 85%+ | Target: Railway deployment + AeroIntel integration |

**Test count targets are estimates.** Actual counts will be updated at each gate close.

---

## GATE 5 INTEGRATION TEST SPEC

At Gate 5 (v1.0.0 Internal GA), an integration test must validate:

1. SkySigint writes at least one record from each source (FAA NOTAM, N-Number, NWS Aviation)
2. Records appear in AeroIntel's Postgres tables with correct schema (columns, types, constraints match DATA_CONTRACT.md)
3. Records appear in AeroIntel's Redis keys with correct format
4. AeroIntel dashboard displays the records (manual verification)

This test runs AFTER Railway deployment, not before. It's the final gate exit criterion.

---

## TEST EXECUTION

### Local Development

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=app --cov-report=html

# Run specific test file
pytest tests/test_scrapers/test_faa_notam.py

# Run tests in docker-compose (integration tests need real Postgres/Redis)
docker-compose -f docker/docker-compose.test.yml up --abort-on-container-exit
```

### CI (Future — post-v1.0)

- GitHub Actions workflow runs pytest on every PR
- Fails if coverage < 80%
- Fails if any test fails
- Integration tests run against Railway preview environment

---

## RULES

1. **No code without tests** — Every gate that writes application code must also write tests for that code
2. **Tests written from spec, not implementation** — Use DATA_CONTRACT.md and VERSION_ROADMAP.md to write tests, not by reading the scraper code (prevents tautological tests)
3. **Gate cannot close if tests fail** — pytest exit code must be 0
4. **Coverage enforced by hook** — enforce-tests hook blocks gate close if coverage < 80%

---

**Test strategy approved:** Awaiting TESTS APPROVED token  
**Last updated:** 2026-05-15  
**Updated by:** build-rules skill

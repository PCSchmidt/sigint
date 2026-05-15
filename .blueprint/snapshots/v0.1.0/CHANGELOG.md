# CHANGELOG.md
# SkySigint Change History

All notable changes to this project will be documented in this file.
Organized by gate, newest first.

---

## [v0.1.0] - 2026-05-15 - Schema Lock

### Added
- Complete Pydantic schema models in [app/models/scraper_schema.py](../app/models/scraper_schema.py)
  - `SourceType`, `NotamType`, `WeatherType` enums
  - `BaseRecord` base class with source tracking and raw data support
  - `NotamRecord` with text validation (cannot be empty)
  - `AircraftRecord` with N-Number format validation (must start with "N", normalized to uppercase)
  - `WeatherRecord` with time range validation (end must be after start)
  - `ScraperResult` envelope with success property and record counting
- Comprehensive test suite in [tests/test_models/test_scraper_schema.py](../tests/test_models/test_scraper_schema.py)
  - 33 passing tests covering enums, validation, edge cases
  - 100% coverage of schema validation logic
- Model exports in [app/models/__init__.py](../app/models/__init__.py)

### Technical Notes
- Used Pydantic V2 `ConfigDict` for configuration (replaced deprecated `Config` class)
- Used `datetime.now(UTC)` instead of deprecated `datetime.utcnow()`
- Field validators use `@field_validator` decorator with `@classmethod`
- No stubs, no `NotImplemented`, no `pass` statements (ready for Gate 2 hook validation)

### Why This Gate Exists
Schema locked before scraper code prevents integration bugs. Every scraper must return records matching this contract exactly.

---

## [v0.0.0] - 2026-05-15 - Foundation + Contract

### Added
- Foundation files in [core/](../core/) directory
  - [CONTRACT.md](CONTRACT.md) - Project identity and constraints
  - [VERSION_ROADMAP.md](VERSION_ROADMAP.md) - 8-gate roadmap through v1.0.0 Internal GA
  - [DECISIONS.md](DECISIONS.md) - Architectural decision log
  - [SPEC.md](SPEC.md) - Current gate specifications
  - [TESTS.md](TESTS.md) - Test strategy and registry
  - [ERRORS.md](ERRORS.md) - Error tracking log
  - [PLANS.md](PLANS.md) - Implementation planning
- Environment configuration in [.env](../.env)
  - Railway Postgres connection string
  - Railway Redis connection string
  - CDP server URL (local: http://localhost:9222)
- [.gitignore](../.gitignore) verification (.env excluded from git)

### Architectural Decisions (DEC-006)
- **SkySigint owns its own database** (Postgres + Redis)
- **Exposes REST APIs** for AeroIntel to consume
  - `GET /api/notams` - recent NOTAMs
  - `GET /api/aircraft/{n_number}` - aircraft registration lookup
  - `GET /api/weather/{facility}` - aviation weather
- **No shared database** with AeroIntel (true microservice pattern)
- AeroIntel stores data in-memory; SkySigint becomes standalone data service

### Technical Context
- Build type: **INTERNAL** (v1.0 Internal GA target)
- Total estimated effort: 44-68 hours (2.0x calibration multiplier)
- Three government sources: FAA NOTAM, FAA N-Number Registry, NWS Aviation
- CloakBrowser CDP pattern for bot-resistant scraping

---

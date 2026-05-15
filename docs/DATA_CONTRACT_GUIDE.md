# DATA_CONTRACT.md Guide for AeroIntel

This guide explains what you need to document in `aerointel/docs/DATA_CONTRACT.md` so SkySigint knows what schema to write.

---

## Why This Exists

SkySigint writes enriched aviation records into the same Postgres/Redis data layer that AeroIntel reads from. For this to work, SkySigint needs to know **exactly** what AeroIntel expects:

- Which Postgres tables to write to
- What columns exist, their types, and constraints
- Which Redis keys to write to and their expected format
- Any enums or constants AeroIntel uses

This contract lives in **AeroIntel's repo** (not SkySigint), because AeroIntel owns the schema.

---

## Template for aerointel/docs/DATA_CONTRACT.md

Copy this template into `aerointel/docs/DATA_CONTRACT.md` and fill it out by examining your AeroIntel backend code:

```markdown
# DATA_CONTRACT.md
# AeroIntel → SkySigint Schema Contract
# SkySigint writes to this schema. AeroIntel reads from it.

---

## POSTGRES TABLES

### Table: aviation_intel
**Purpose:** [What this table stores — e.g., "Live flight tracking data"]

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | UUID | PRIMARY KEY | Unique record ID |
| source | VARCHAR(50) | NOT NULL | Data source identifier (e.g., "skysigint", "opensky") |
| icao | VARCHAR(10) | NOT NULL | Aircraft ICAO hex code |
| callsign | VARCHAR(20) | | Flight callsign |
| latitude | DECIMAL(9,6) | | Current latitude |
| longitude | DECIMAL(9,6) | | Current longitude |
| altitude | INTEGER | | Altitude in feet |
| ground_speed | INTEGER | | Ground speed in knots |
| track | INTEGER | | Track angle (0-360 degrees) |
| vertical_rate | INTEGER | | Vertical rate in feet/min |
| fetched_at | TIMESTAMPTZ | NOT NULL | When this record was fetched |
| created_at | TIMESTAMPTZ | DEFAULT NOW() | When record was inserted |

**Indexes:**
- `idx_aviation_intel_icao` on `icao`
- `idx_aviation_intel_source` on `source`
- `idx_aviation_intel_fetched_at` on `fetched_at`

**Upsert Strategy:**
- ON CONFLICT (icao, fetched_at) DO UPDATE
- Keep most recent record per aircraft per fetch time

---

### Table: notam_records
**Purpose:** [What this table stores — e.g., "NOTAM and TFR data"]

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | UUID | PRIMARY KEY | Unique NOTAM ID |
| source | VARCHAR(50) | NOT NULL | Data source (always "skysigint" for SkySigint-sourced) |
| notam_number | VARCHAR(50) | NOT NULL | FAA NOTAM number |
| facility | VARCHAR(10) | | Facility code (e.g., "KORD") |
| notam_type | VARCHAR(20) | | Type (NOTAM, TFR, etc.) |
| effective_start | TIMESTAMPTZ | NOT NULL | When NOTAM becomes effective |
| effective_end | TIMESTAMPTZ | | When NOTAM expires (NULL if indefinite) |
| text | TEXT | NOT NULL | Full NOTAM text |
| raw_data | JSONB | | Raw scraped data |
| fetched_at | TIMESTAMPTZ | NOT NULL | When this was scraped |
| created_at | TIMESTAMPTZ | DEFAULT NOW() | When record was inserted |

**Indexes:**
- `idx_notam_records_notam_number` on `notam_number`
- `idx_notam_records_facility` on `facility`
- `idx_notam_records_effective_start` on `effective_start`

**Upsert Strategy:**
- ON CONFLICT (notam_number) DO UPDATE
- Update existing NOTAMs if text or effective dates change

---

### Table: aircraft_registrations
**Purpose:** [What this table stores — e.g., "FAA N-Number aircraft registration data"]

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | UUID | PRIMARY KEY | Unique record ID |
| source | VARCHAR(50) | NOT NULL | Always "skysigint" |
| n_number | VARCHAR(10) | NOT NULL UNIQUE | FAA N-Number (e.g., "N12345") |
| serial_number | VARCHAR(50) | | Aircraft serial number |
| manufacturer | VARCHAR(100) | | Manufacturer name |
| model | VARCHAR(100) | | Aircraft model |
| aircraft_type | VARCHAR(50) | | Type (e.g., "Fixed Wing Single-Engine") |
| owner_name | VARCHAR(200) | | Registered owner name |
| owner_street | VARCHAR(200) | | Owner address |
| owner_city | VARCHAR(100) | | Owner city |
| owner_state | VARCHAR(2) | | Owner state code |
| owner_zip | VARCHAR(10) | | Owner ZIP code |
| registration_date | DATE | | Date aircraft was registered |
| expiration_date | DATE | | Registration expiration date |
| status | VARCHAR(50) | | Registration status |
| fetched_at | TIMESTAMPTZ | NOT NULL | When this was scraped |
| created_at | TIMESTAMPTZ | DEFAULT NOW() | When record was inserted |

**Indexes:**
- `idx_aircraft_registrations_n_number` on `n_number`
- `idx_aircraft_registrations_owner_name` on `owner_name`

**Upsert Strategy:**
- ON CONFLICT (n_number) DO UPDATE
- Update existing registrations if any fields change

---

### Table: weather_aviation
**Purpose:** [What this table stores — e.g., "SIGMET, AIRMET, TAF from NWS"]

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | UUID | PRIMARY KEY | Unique record ID |
| source | VARCHAR(50) | NOT NULL | Always "skysigint" |
| weather_type | VARCHAR(20) | NOT NULL | Type (SIGMET, AIRMET, TAF, METAR) |
| facility | VARCHAR(10) | | Airport/facility code (e.g., "KORD") |
| valid_time_start | TIMESTAMPTZ | NOT NULL | Validity period start |
| valid_time_end | TIMESTAMPTZ | | Validity period end |
| text | TEXT | NOT NULL | Full weather text |
| raw_data | JSONB | | Raw scraped data |
| fetched_at | TIMESTAMPTZ | NOT NULL | When this was scraped |
| created_at | TIMESTAMPTZ | DEFAULT NOW() | When record was inserted |

**Indexes:**
- `idx_weather_aviation_facility` on `facility`
- `idx_weather_aviation_valid_time_start` on `valid_time_start`
- `idx_weather_aviation_weather_type` on `weather_type`

**Upsert Strategy:**
- ON CONFLICT (weather_type, facility, valid_time_start) DO UPDATE
- Update if text changes

---

## REDIS KEYS

### Key Pattern: `aerointel:live_tracks:{icao}`
**Type:** HASH  
**TTL:** 300 seconds (5 minutes)  
**Fields:**

| Field | Type | Description |
|-------|------|-------------|
| source | string | Data source ("skysigint", "opensky") |
| icao | string | Aircraft ICAO hex |
| callsign | string | Flight callsign |
| latitude | float | Current latitude |
| longitude | float | Current longitude |
| altitude | int | Altitude in feet |
| ground_speed | int | Ground speed in knots |
| track | int | Track angle (0-360) |
| vertical_rate | int | Vertical rate in ft/min |
| fetched_at | ISO8601 timestamp | When this was fetched |

**Write Strategy:**
- HSET (overwrite existing fields)
- EXPIRE 300 (5 minutes)

---

### Key Pattern: `aerointel:notam:{facility}`
**Type:** LIST  
**TTL:** 3600 seconds (1 hour)  
**Value:** JSON string with:

```json
{
  "notam_number": "FDC 1/2345",
  "facility": "KORD",
  "notam_type": "NOTAM",
  "effective_start": "2026-05-15T10:00:00Z",
  "effective_end": "2026-05-20T10:00:00Z",
  "text": "Full NOTAM text...",
  "fetched_at": "2026-05-15T09:30:00Z"
}
```

**Write Strategy:**
- LPUSH (prepend new NOTAMs to list)
- LTRIM 0 99 (keep only 100 most recent)
- EXPIRE 3600 (1 hour)

---

### Key Pattern: `aerointel:weather:{facility}:{type}`
**Type:** STRING  
**TTL:** 1800 seconds (30 minutes)  
**Value:** JSON string with:

```json
{
  "weather_type": "TAF",
  "facility": "KORD",
  "valid_time_start": "2026-05-15T12:00:00Z",
  "valid_time_end": "2026-05-16T12:00:00Z",
  "text": "Full TAF text...",
  "fetched_at": "2026-05-15T11:00:00Z"
}
```

**Write Strategy:**
- SET (overwrite)
- EXPIRE 1800 (30 minutes)

---

## ENUMS AND CONSTANTS

### source enum
Values: `"skysigint"`, `"opensky"`, `"adsbexchange"`, `"manual"`

SkySigint always writes `"skysigint"` so AeroIntel can distinguish SkySigint-sourced records from other sources.

### notam_type enum
Values: `"NOTAM"`, `"TFR"`, `"FDC"`, `"INTERNATIONAL"`

### weather_type enum
Values: `"SIGMET"`, `"AIRMET"`, `"TAF"`, `"METAR"`

### aircraft_type enum
Values: `"Fixed Wing Single-Engine"`, `"Fixed Wing Multi-Engine"`, `"Rotorcraft"`, `"Glider"`, etc.

---

## VALIDATION RULES

1. **All timestamps must be UTC** (TIMESTAMPTZ, not TIMESTAMP)
2. **source field is required** on all records
3. **fetched_at is required** on all records
4. **Upsert, don't duplicate** — use ON CONFLICT clauses
5. **JSONB raw_data is optional** — only include if useful for debugging

---

## HOW SKYSIGINT USES THIS

At Gate 1 (Schema Lock), SkySigint will write `app/models/scraper_schema.py` with Pydantic models that match this contract exactly. If AeroIntel changes its schema, SkySigint's integration tests (added at Gate 5) will fail, alerting us to the drift.

**This file is the source of truth.** If AeroIntel's schema changes, update this file first, then update SkySigint to match.
```

---

## How to Fill This Out

1. **Open your AeroIntel backend code** (wherever your FastAPI models, SQLAlchemy models, or database queries live)

2. **Find the table definitions** — look for:
   - SQLAlchemy models (if using ORM)
   - SQL migration files (if using Alembic or raw SQL)
   - Database query strings (SELECT/INSERT statements)

3. **Document each table:**
   - Table name
   - Every column (name, type, constraints)
   - Any indexes
   - Upsert strategy (how should SkySigint avoid duplicates?)

4. **Find Redis usage** — look for:
   - redis.set(), redis.hset(), redis.lpush() calls
   - Key patterns (what format are the keys?)
   - TTL values (how long do keys live?)
   - Value format (string? JSON? hash?)

5. **Document any enums or constants** — if AeroIntel expects specific values for `source`, `notam_type`, `weather_type`, etc., document them

6. **Save and commit** `aerointel/docs/DATA_CONTRACT.md`

---

## What Happens Next

Once you've filled out DATA_CONTRACT.md in AeroIntel:

1. SkySigint's Gate 1 (Schema Lock) will write `app/models/scraper_schema.py` to match it
2. SkySigint's Gate 3+ (scrapers) will write to these exact tables/keys
3. SkySigint's Gate 5 (integration test) will validate that AeroIntel can actually read the data

If you're unsure about any field, document your best guess and flag it with `# TODO: verify` — we can refine it during integration testing.

---

**Estimated time to fill out DATA_CONTRACT.md:** 1-3 hours (depends on how well-documented AeroIntel's schema currently is)

**Where this file lives:** `aerointel/docs/DATA_CONTRACT.md` (in AeroIntel repo, NOT SkySigint repo)

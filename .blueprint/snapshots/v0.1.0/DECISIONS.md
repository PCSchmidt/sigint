# DECISIONS.md
# Blueprint v11 | Architectural Decision Log
# Every significant technical decision is recorded here before being implemented.
# LOCKED decisions cannot be changed without a new entry that supersedes them.

---

## HOW TO USE

When Claude Code or the user proposes a significant decision:
1. /critical-thinker challenges it
2. The user approves or modifies
3. Entry is written here with status LOCKED
4. Implementation proceeds

"Significant" means: affects 3+ future gates, or is hard to reverse.
Small decisions (variable names, file structure within a component) don't need entries.

---

## DECISION TEMPLATE

## DEC-[NNN] -- [Short title]
Date: [date]
Gate: v[X.X.X]
Owner: {{OWNER_NAME}} | [Other developer if TEAM_MODE=true]
Proposed by: {{OWNER_NAME}} | Claude Code
Approved by: {{OWNER_NAME}} [+ other developer if TEAM_MODE]
Decision: [What was decided, in one sentence]
Reason: [Why this over the alternative, in one sentence]
Alternatives considered: [What was rejected and why]
Supersedes: DEC-[NNN] | None
Status: LOCKED

---

## DECISIONS LOG

## DEC-006 -- SkySigint Owns Its Own Database (Architecture Change)
Date: 2026-05-15
Gate: v0.0.0 (Gate 0 close)
Owner: User
Proposed by: Claude (after discovering AeroIntel has no database layer)
Approved by: User
Decision: SkySigint owns its own Postgres/Redis, exposes REST APIs for AeroIntel to call. No shared database.
Reason: AeroIntel currently stores all data in-memory (no database layer exists). Rather than modify working AeroIntel code, SkySigint becomes a standalone data service with its own database. AeroIntel can optionally call SkySigint's APIs.
Alternatives considered:

- Add Postgres/Redis to AeroIntel first, then share schema (requires modifying deployed AeroIntel, adds coupling)
- Wait for AeroIntel to add database layer (blocks SkySigint indefinitely)

Supersedes: DEC-003 (schema drift detection no longer relevant - no shared schema)
Status: LOCKED

**API Contract:**
- SkySigint exposes: GET /api/notams, GET /api/aircraft/{n_number}, GET /api/weather/{facility}
- AeroIntel optionally calls these endpoints when rendering aircraft details
- If SkySigint is down, AeroIntel works normally (graceful degradation)

**Why this is better:** Zero coupling, AeroIntel unchanged, true microservice pattern. Each service owns its own data.

---

## DEC-005 -- CDP Retry Logic Strategy

Date: 2026-05-15
Gate: v0.0.0 (pre-Gate 1)
Owner: User
Proposed by: critical-thinker
Approved by: User
Decision: Add CDP health check to base scraper class now (Gate 1-3), defer retry logic until Gate 4
Reason: Health check is cheap insurance against cryptic errors; retry logic can wait until we have real failure data
Alternatives considered:

- Build retry logic now (robust but premature optimization before seeing real failures)
- Fail fast with no health check (simpler but poor error messages when CDP crashes)
- Full configurable retry infrastructure (overkill for 4 sources)

Supersedes: None
Status: LOCKED

## DEC-004 -- Fingerprint Seed Strategy

Date: 2026-05-15
Gate: v0.0.0 (pre-Gate 1)
Owner: User
Proposed by: critical-thinker
Approved by: User
Decision: Fixed seed per government source (Gates 1-4), random seed per commercial source (post-Gate 5)
Reason: Government sites have low bot detection (fixed seed is fine); commercial sites have high detection (random gives escape hatches)
Alternatives considered:

- Fixed seed for all sources (simple but permanent burn risk on commercial sites)
- Random per run for all sources (clean slate but suspicious visitor pattern)
- Weekly rotation strategy (balanced but adds complexity and might still look suspicious)

Supersedes: None
Status: LOCKED

## DEC-003 -- Schema Drift Detection Strategy

Date: 2026-05-15
Gate: v0.0.0 (pre-Gate 1)
Owner: User
Proposed by: critical-thinker
Approved by: User
Decision: Manual monitoring via logs during Gates 1-4, add integration tests against AeroIntel schema before Gate 5
Reason: Fast iteration during dev; add safety net when entering production and schema stabilizes
Alternatives considered:

- Integration tests from day one (robust but high maintenance cost during active development)
- AeroIntel /schema-version endpoint (clean contract but requires modifying AeroIntel)
- Manual monitoring forever (zero effort but risky in production)

Supersedes: None
Status: LOCKED

## DEC-002 -- Government Sources First Strategy

Date: 2026-05-15
Gate: v0.0.0 (pre-Gate 1)
Owner: User
Proposed by: User (via CLAUDE.md)
Approved by: User
Decision: Build FAA NOTAM, N-Number registry, NWS Aviation sources first (Gates 1-4); defer commercial sources (FlightAware, Flightradar24) until post-Gate 5
Reason: Low bot risk, publicly accessible, zero ethical ambiguity; proves pipeline without proxy costs or sophisticated detection countermeasures
Alternatives considered: None (this was already documented in CLAUDE.md; critical-thinker affirmed it)
Supersedes: None
Status: LOCKED

## DEC-001 -- Persistent CDP Server Pattern

Date: 2026-05-15
Gate: v0.0.0 (pre-Gate 1)
Owner: User
Proposed by: User (via CLAUDE.md)
Approved by: User
Decision: Run CloakBrowser as persistent `cloakserve` CDP server on port 9222; all scrapers connect via playwright.chromium.connect_over_cdp()
Reason: Per-request browser launches are too slow (5-10s startup) and expensive (wasted Railway compute); persistent server is CloakBrowser's recommended pattern
Alternatives considered: Per-request browser launches (simple but prohibitively slow and resource-heavy)
Supersedes: None
Status: LOCKED

# TIMELOG.md
# SkySigint Time Tracking

Manual time tracking for calibration hook. Each gate records start/stop sessions.
Hook falls back to git commit timestamps if this file is empty.

Format: `YYYY-MM-DD HH:MM | <version> | START | <optional note>`
        `YYYY-MM-DD HH:MM | <version> | STOP  | <optional note>`

---

## v0.1.0 - Schema Lock

2026-05-15 [session start time from git] | v0.1.0 | START | Writing Pydantic schema models
2026-05-15 [session end time from git] | v0.1.0 | STOP | All 33 tests passing

---

## v0.0.0 - Foundation + Contract

2026-05-15 [session start time from git] | v0.0.0 | START | Foundation setup
2026-05-15 [session end time from git] | v0.0.0 | STOP | Railway env vars configured

---

**Note:** This file uses git commit timestamps for time calculation. Manual entries are optional but improve accuracy when sessions span multiple days or include breaks.

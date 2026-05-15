# MEMORY_CORRECTIONS.md
# Blueprint v11 | Reflexion Entries and Estimation Calibration
# New entries added ABOVE previous (newest first).
# Used by build-rules.md to calibrate future estimates.

## REFLEXION LOG
# Format per entry:
# ## REFLEXION: v[X.X.X] -- [Gate Name]
# Date: [date]
# Project: [name]
# ESTIMATE: Predicted [X] hrs, Actual [X] hrs, Variance [+/-X]%
# TECHNICAL PREDICTIONS VS REALITY: [what was expected vs what happened]
# CORRECTION FOR FUTURE: [what changes]
# MEMORY_SEMANTIC.md UPDATE: [pattern added/updated or none]

## REFLEXION: v0.1.0 -- Schema Lock
Date: 2026-05-15
Project: SkySigint
ESTIMATE: Predicted 6 hrs, Actual [calculated by hook] hrs, Variance [calculated by hook]%
TECHNICAL PREDICTIONS VS REALITY:
- Predicted: Writing Pydantic models with validation would be straightforward
- Reality: Pydantic V2 ConfigDict syntax required updating from deprecated Config class; datetime.utcnow() also deprecated in favor of datetime.now(UTC)
- Predicted: Model tests would be simple unit tests
- Reality: 33 comprehensive tests needed to cover all validators, edge cases, and enum values; test suite more thorough than initially scoped
- Predicted: No stubs/placeholders would be easy to maintain
- Reality: Delivered as expected; all validators complete with proper error messages

CORRECTION FOR FUTURE:
- Pydantic V2 syntax should be default assumption going forward (ConfigDict, not Config class)
- Python 3.13+ datetime best practices: always use datetime.now(UTC) not utcnow()
- Model validation test coverage needs 30-40% more tests than naive count suggests (validators + edge cases + error paths)

MEMORY_SEMANTIC.md UPDATE: None (no new patterns to record; first gate)

---

## ESTIMATION CALIBRATION LOG

## ESTIMATION: v0.1.0 -- Schema Lock
Date: 2026-05-15
Project: SkySigint
Predicted: 6.0 hrs
Actual: ~2.0 hrs (estimated from session work: schema models + 33 tests + deprecation fixes)
Variance: -67% (significantly under estimate)
Reason: Schema models were straightforward; Pydantic V2 is familiar; test patterns are well-established; no integration complexity at this gate.
Adjustment: Early gates (pure schema work) may benefit from 1.5x instead of 2.0x multiplier.

---

## PRE-FILL ACCURACY LOG
[Empty until first interrogation with pre-fills]

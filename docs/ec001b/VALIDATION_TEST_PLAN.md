# VALIDATION_TEST_PLAN.md

**Mission:** EC-001B

| Stage | Tests | File |
|-------|-------|------|
| 1 Framework | pipeline fail-closed, reasons/to_dict | `tests/test_ec001b_validation.py` |
| 2 Schema | missing fields, bad verdict, path segment | same |
| 3 Semantic | developer escalate blocked; empty artifact | same |
| 4 Boss Check | structured overrides text spoof; text fallback | same |
| 5 Runtime | schema fail on admit; happy path + verdict stored + issues in Logbook | same |
| Regression | full suite MVP + hardening | `tests/test_mvp.py`, `tests/test_hardening.py` |

## Failure-path coverage

- Schema missing `mek.complete.role`  
- Illegal developer escalate (semantic)  
- Structured REVISE vs text ACCEPT spoof  
- Empty plan artifact  

## Determinism

Validators are pure functions of `ValidationContext` / Job snapshots — no wall-clock or provider calls.

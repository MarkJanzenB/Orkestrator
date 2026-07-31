# ADR-BUDGET-01 — Enforce MVP budgets

**Mission:** EC-HARDENING-02  
**Status:** Accepted / Implemented (EC-HARDENING-02)  
**Findings:** MS-01, MS-02, ST-12  
**Source:** `docs/qa/FINAL_VALIDATION_REPORT.md`

---

## Problem

Budget fields were documentary; Foreman proposal floods; no wall-clock gate.

## Current behavior (pre-fix)

Token/context unused; unbounded Foreman batches; `time_seconds` reserved only.

## Security / architecture impact

DoS/OOM; false Constitutional claim; log spam.

## Proposed solution (implemented)

1. UTF-8 byte meters for token + context on artifact commit.
2. `MAX_FOREMAN_PROPOSALS` (32) fail closed.
3. Wall-clock: `_check_time_budget` at phase boundaries (after Foreman, after each Mek).  
   # ponytail: no mid-adapter preempt; upgrade = hard cancel / thread interrupt

## Alternatives rejected

Remove budget fields; shared global rate limiter; full mid-call cancel this sprint.

## Migration plan

Done — meters + caps + phase-boundary timeout; defaults keep golden path green.

## Tests required

Context/token/time exhausted; Foreman cap — `test_hardening.py`, `test_ec_hardening_02.py`.

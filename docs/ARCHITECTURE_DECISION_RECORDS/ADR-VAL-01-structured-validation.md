# ADR-VAL-01 — Structured validation results

**Mission:** EC-HARDENING-02 (implemented via EC-001B + confirmed)  
**Status:** Accepted / Implemented (EC-001B; confirmed EC-HARDENING-02 Phase 6)  
**Findings:** Content-as-trust (Medium↑)  
**Source:** `docs/qa/FINAL_VALIDATION_REPORT.md`

---

## Problem

Boss Check trusted free-text `Verdict: ACCEPT` in `review.md`.

## Current behavior (pre-fix)

Substring scan only; spoofable ACCEPT.

## Security / architecture impact

False ACCEPT; weak audit; amplifies completion/identity gaps.

## Proposed solution (implemented)

1. Validation framework + pipelines (`orkestrator.validation`).
2. Structured `verdict` on reviewer `mek.complete` → `job.reviewer_verdict`.
3. Text fallback when structured absent (compat).
4. Structured `REVISE` wins over text ACCEPT.
5. `validate.result` includes structured `issues`.

## Alternatives rejected

Regex-only tighten; mandatory WarBoss interactive approval every Job.

## Migration plan

Done in EC-001B; regression retained in EC-HARDENING-02 tests.

## Tests required

`tests/test_ec001b_validation.py`, `test_val01_structured_revise_beats_text`.

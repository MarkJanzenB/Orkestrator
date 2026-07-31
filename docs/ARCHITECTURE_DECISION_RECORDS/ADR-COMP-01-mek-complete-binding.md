# ADR-COMP-01 — Bind MEK_COMPLETE; retire force_complete

**Mission:** EC-HARDENING-02  
**Status:** Accepted / Implemented (EC-HARDENING-02)  
**Findings:** SEC-05, ST-08  
**Source:** `docs/qa/FINAL_VALIDATION_REPORT.md`

---

## Problem

Cross-role `MEK_COMPLETE` + silent `force_complete` → false-green Jobs.

## Current behavior (pre-fix)

Payload role unbound; missing complete force-marked success.

## Security / architecture impact

Skip work; lie about pipeline progress.

## Proposed solution (implemented)

1. `from_role` (stamped) must match `mek:{payload.role}`.
2. No `force_complete` — missing complete → Job fail.
3. Duplicate complete is **idempotent** (safe).
4. Unknown role in payload → fail closed.

## Alternatives rejected

Keep force_complete behind flag; soft-warn but COMPLETE.

## Migration plan

Done — bind at validate; force path removed.

## Tests required

Cross-role reject; valid accept; duplicate idempotent; no force_complete.

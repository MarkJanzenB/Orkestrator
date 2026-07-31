# ADR-SEC-02 — Artifact sandbox and size limits

**Mission:** EC-HARDENING-02  
**Status:** Accepted / Implemented (EC-HARDENING-02)  
**Findings:** ST-01, SEC-02, SEC-03  
**Source:** `docs/qa/FINAL_VALIDATION_REPORT.md`

---

## Problem

Unsanitized artifact names + unbounded bodies → traversal / DoS.

## Current behavior (pre-fix)

Raw path join; no size cap; silent overwrite of duplicate names.

## Security / architecture impact

Escape session tree; disk/memory DoS; audit integrity loss.

## Proposed solution (implemented)

1. `safe_artifact_path` — single segment; reject `..`, absolute, nested.
2. Resolve must stay under `session_dir/artifacts/`.
3. `MAX_ARTIFACT_BYTES` (256 KiB) fail closed.
4. Duplicate artifact names rejected (fail closed).

## Alternatives rejected

OS chroot-only; nested allow-list; streaming huge payloads.

## Migration plan

Done — admit/execute gates; flat layout retained.

## Tests required

Traversal, absolute, oversized, valid, duplicate — `test_hardening.py`, `test_ec_hardening_02.py`.

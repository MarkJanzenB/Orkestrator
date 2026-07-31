# ADR-SEC-01 — Execution-bound ACP identity

**Mission:** EC-HARDENING-02  
**Status:** Accepted / Implemented (EC-HARDENING-02)  
**Findings:** SEC-01 (Critical), SEC-04 (High)  
**Source:** `docs/qa/FINAL_VALIDATION_REPORT.md`, `docs/qa/SECURITY_AUDIT.md`

---

## Problem

Admission authorizes the **claimed** `from_role` on provider ACP messages. The executing adapter/role binding is not the trust root.

## Current behavior (pre-fix)

Adapters freely set `from_role`; public `admit_and_execute` accepted forged runtime commits.

## Security / architecture impact

Privilege escalation, phase injection, trust-boundary collapse, API bypass.

## Proposed solution (implemented)

1. `admit_proposal(job, msg, *, expected_role)` — empty/missing `expected_role` fail closed.
2. Runtime **overwrites** `from_role` to `expected_role`.
3. Kernel commits via `_runtime_commit` only (`from_role=runtime`, `proposal=False`).
4. Public `admit_and_execute` rejects non-proposals / forged runtime authority.

## Alternatives rejected

Trust adapter claims; cryptographic attestation; soft “internal only” docs.

## Migration plan

Done — call sites pass `expected_role`; tests cover spoof / missing / correct.

## Tests required

`tests/test_hardening.py`, `tests/test_ec_hardening_02.py` (spoof, correct, missing, forged runtime).

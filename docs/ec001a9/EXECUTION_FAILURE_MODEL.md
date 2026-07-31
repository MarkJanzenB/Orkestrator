# EXECUTION_FAILURE_MODEL.md

**Contract:** XC-1.0  
**Aligns with:** Provider Error Taxonomy (`docs/ec001a75/PROVIDER_ERROR_TAXONOMY.md`)

## Failure domains

| Domain | Examples | Terminal? |
|--------|----------|-----------|
| Assign | Unknown/unhealthy crew, missing capability | Job failed |
| Provider call | TIMEOUT, VENDOR_5XX, AUTH, MALFORMED | Mek/Job failed (MVP no auto-retry) |
| Admission | ROLE_VIOLATION, SANDBOX, BUDGET, ACP_INVALID | Proposal rejected; may fail Job if unrecoverable |
| Completion | INCOMPLETE (no mek.complete) | Job failed |
| Validation | Boss Check fail | Job failed |
| Internal | Unhandled exception | Job failed |

## Semantics

| ID | Rule |
|----|------|
| XC-FAIL-1 | Failures MUST be explicit (`error` and/or reject reason). |
| XC-FAIL-2 | No silent success on provider error. |
| XC-FAIL-3 | On Job fail, mark non-completed Meks failed; dissolve Mob; destroy Foreman; persist. |
| XC-FAIL-4 | Partial committed artifacts MAY remain for audit; MUST NOT imply completion. |
| XC-FAIL-5 | Map provider failures to taxonomy codes when emitting notes/traffic (SHOULD). |

## Escalation semantics

| Aspect | Rule |
|--------|------|
| Who may propose | Foreman, Reviewer (Role Contracts); NOT planner/developer |
| Effect when admitted | Consume retry budget; Logbook `escalate` |
| Exhausted retries | Further escalate MUST reject (`retry budget exhausted`) |
| Meaning | Signal difficulty — MUST NOT approve Job or skip Boss Check |
| MVP recovery | No automatic replan loop |

**XC-ESC-1:** Escalate ≠ Job success.  
**XC-ESC-2:** Escalate-only adapter results MUST be treated as non-productive for Mek success criteria.

## Timeout semantics

| Layer | Rule | MVP |
|-------|------|-----|
| Provider call | Finite timeout MUST (PC-TIME-1) | Adapter-enforced |
| Job wall clock | SHOULD fail Job when exceeded | Field only; **not enforced** |
| Hang | MUST NOT block forever | Ops risk if adapter misconfigured |

## Retry semantics

| Layer | Rule | MVP |
|-------|------|-----|
| Runtime Job retry budget | For admitted escalate | Implemented |
| Automatic re-invoke Mek | SHOULD under budget on TIMEOUT/MALFORMED | **Not implemented** |
| WarBoss resubmit | Always allowed as new Job | Yes |
| Infinite loops | Forbidden | Yes |

## Cancellation

See JOB_LIFECYCLE_SPEC — target semantics; MVP: kill process / abandon session only (ops).

## Validation failure

Boss Check failure ⇒ Job `failed`, `validation_passed=false`, reasons listed.  
Artifacts remain for inspection.

# EXECUTION_STATE_MACHINE.md

**Contract:** XC-1.0  
**Composes:** Job states + Mek states + Proposal states + Provider invocation (PC) states

## 1. Job state machine

See `JOB_LIFECYCLE_SPEC.md`. Terminal: `completed` | `failed`.

## 2. Mek state machine

| State | Meaning |
|-------|---------|
| `proposed` | Exists on Mob; not assigned |
| `assigned` | Crew chosen; about to run |
| `executing` | `run_role` in progress / proposals being admitted |
| `completed` | `mek.complete` admitted for this role |
| `failed` | Error or Job failure marking |

```text
proposed → assigned → executing → completed
                              ↘ failed
any non-terminal → failed (on Job fail finalize)
```

**XC-MEK-1:** Only runtime MAY change MekStatus.  
**XC-MEK-2:** `mek.complete` payload.role MUST match bound Mek role (ADR-COMP-01).

## 3. Proposal state machine

```text
EMITTED (adapter) → BOUND (expected_role) → VALIDATED → EXECUTED
                                         ↘ REJECTED
```

| State | Audit |
|-------|-------|
| BOUND | Identity overwrite applied |
| VALIDATED | Contract/budget/sandbox checks |
| EXECUTED | `acp.admit` + side effects |
| REJECTED | `acp.reject` + reason; no side effects |

## 4. Review lifecycle machine

```text
reviewer assigned → executing → review.md COMMITTED → mek.complete
    → Job waiting_review → Boss Check → completed|failed
```

**REVISE path (target):** Boss Check fail or structured REVISE → bounded replan (not MVP).

## 5. Combined happy path

```text
Job draft
  → planned (Foreman)
  → executing
       Mek planner: proposed→…→completed (plan.md)
       Mek developer: …→completed (deliverable.md)
       Mek reviewer: …→completed (review.md)
  → waiting_review
  → completed
  → finalize (mob dissolved, foreman destroyed)
```

## 6. Failure collapse

Any FAILED proposal/Mek/provider invocation that is not recovered MUST eventually yield Job `failed` + dissolve + persist + destroy Foreman.

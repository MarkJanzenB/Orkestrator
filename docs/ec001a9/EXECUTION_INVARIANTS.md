# EXECUTION_INVARIANTS.md

**Contract:** XC-1.0  
All invariants are **MUST** unless marked SHOULD/TARGET.

## Authority

| ID | Invariant |
|----|-----------|
| XC-I-01 | Runtime is the sole writer of Job/Mob/Mek/artifact/budget authoritative state. |
| XC-I-02 | Providers/adapters never receive mutation handles. |
| XC-I-03 | ACP proposal identity is bound to `expected_role` (ADR-SEC-01). |
| XC-I-04 | Non-proposal messages from non-runtime paths are rejected. |
| XC-I-05 | Skins MUST NOT change outcomes or ACP semantics. |

## Admission

| ID | Invariant |
|----|-----------|
| XC-I-10 | Every state-changing provider message is admitted or rejected explicitly. |
| XC-I-11 | Reject ⇒ zero side effects. |
| XC-I-12 | Role Contracts allow/forbid are enforced at admit time. |
| XC-I-13 | Artifact path sandbox + size limits enforced (ADR-SEC-02). |
| XC-I-14 | Token/context budgets enforced on artifact commit (ADR-BUDGET-01). |
| XC-I-15 | Foreman proposal count ≤ `MAX_FOREMAN_PROPOSALS`. |

## Lifecycle

| ID | Invariant |
|----|-----------|
| XC-I-20 | MVP Mob roles MUST equal required set exactly. |
| XC-I-21 | Second `mob.create` on same Job MUST reject. |
| XC-I-22 | Mek execution order MVP: planner → developer → reviewer. |
| XC-I-23 | Productive Mek end-state requires admitted `mek.complete` for that role. |
| XC-I-24 | `mek.complete.role` MUST match bound role (ADR-COMP-01). |
| XC-I-25 | Job finalize MUST dissolve Mob and destroy Foreman. |
| XC-I-26 | Job snapshot MUST persist under `jobs/<id>.json`. |
| XC-I-27 | Incomplete Meks MUST be marked failed on Job failure. |

## Validation & completion

| ID | Invariant |
|----|-----------|
| XC-I-30 | Boss Check is runtime-owned; roles cannot approve Jobs. |
| XC-I-31 | Job `completed` ⇒ validation_passed true under rules in force. |
| XC-I-32 | Job `completed` ⇏ product semantic fitness (unless EC-001B says so). |

## Retry / time / escalate

| ID | Invariant |
|----|-----------|
| XC-I-40 | No infinite retry (Constitution I.8). |
| XC-I-41 | Escalation consumes retry budget when admitted. |
| XC-I-42 | Time budget field exists; enforcement is TARGET (not MVP). |
| XC-I-43 | Per-provider-call timeout is Provider Contract MUST (PC-TIME-1). |

## Audit

| ID | Invariant |
|----|-----------|
| XC-I-50 | Admissions/rejections MUST be observable in Logbook. |
| XC-I-51 | Job create/fail/persist, Mob create/destroy, Foreman launch/destroy MUST be shouted. |

## Violations

Any break of XC-I-* is an **Execution Contract violation**.  
Handling: fail Job (or reject proposal), audit reason, do not silently continue.

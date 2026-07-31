# JOB_LIFECYCLE_SPEC.md

**Contract:** XC-1.0  
**Implements (code today):** `JobStatus` in `state.py`, `OrkestratorRuntime.run_job`

## Job states

| State | Meaning |
|-------|---------|
| `draft` | Job object created; request accepted |
| `planned` | Foreman launched |
| `executing` | Mob exists; Meks running |
| `waiting_review` | Meks finished; Boss Check starting |
| `completed` | Boss Check passed; result composed |
| `failed` | Terminal failure |
| `shutdown` | Reserved (session-level) |

## Normative transitions

```text
draft → planned          : foreman.launch (runtime)
planned → executing      : Mob admitted + Mek work begins
executing → waiting_review : all required Meks completed productively
waiting_review → completed : Boss Check ok
waiting_review → failed  : Boss Check fail
* → failed               : admission error, unhealthy crew, exception, incomplete Mek
any terminal → (persist + dissolve + foreman.destroy)
```

**XC-JOB-1:** Illegal transitions MUST NOT occur; runtime is sole transitioner.

## Phases (detailed)

### J1 — Accept

- Input: WarBoss request string  
- Emit: `job.create` Shout  
- Status: `draft`

### J2 — Foreman

- Launch Foreman on configured crew (V0)  
- Status: `planned`  
- Admit Foreman proposals in order (cap `MAX_FOREMAN_PROPOSALS`)  
- MUST result in admitted Mob with exact required roles (MVP)

### J3 — Execute Meks

- Status: `executing`  
- Order MUST be planner → developer → reviewer (MVP)  
- Per Mek: assign crew → `run_role` → admit artifacts/completions  
- Context: later Meks MUST see prior committed artifacts

### J4 — Validate

- Status: `waiting_review`  
- Runtime Boss Check (V3)  
- Emit `validate.result`

### J5 — Complete or Fail

- Success: `completed`, `final_result`, `validation_passed=true`  
- Failure: `failed`, `error` set, incomplete Meks marked failed  

### J6 — Finalize

- Dissolve Mob (`dissolved=true`)  
- Persist `jobs/<id>.json` + index  
- Runtime `foreman.destroy`  
- Emit `job.persist`

## Cancellation semantics

| Aspect | XC-1.0 norm | MVP status |
|--------|-------------|------------|
| WarBoss cancel mid-Job | SHOULD stop further Mek assigns; mark `failed` with reason `cancelled` | **Not implemented** |
| Adapter cancel | SHOULD abort vendor call on cancel signal | **Not implemented** |
| Partial artifacts | MUST remain sandboxed under session; MUST NOT imply Job success | Persisted if already committed |

**XC-CANCEL-1 (target):** Cancel is runtime-owned; providers MUST NOT self-declare Job cancelled without admit.

## Completion semantics

**XC-COMP-1:** Job `completed` MUST imply Boss Check passed and required artifacts present (per validation rules in force).

**XC-COMP-2:** Job `completed` MUST NOT imply semantic product fitness unless EC-001B gates say so.

## MVP vs target

| Feature | MVP | Target |
|---------|-----|--------|
| Replanning on REVISE | No | Bounded Foreman replan under retry budget |
| Parallel Meks | No | Deferred (ADR-DEFER-01) |
| Interactive WarBoss Boss Check | No | Optional |
| Cancel API | No | Yes |

# PROVIDER_LIFECYCLE.md

**Mission:** EC-001A.75  
**Scope:** End-to-end Crew lifecycle across a Job (ops + runtime + adapter).

## Phases

### L0 — Registration

1. Adapter class instantiated into registry (`full` / `real` / `mock`).
2. `name` + `capabilities` published.
3. **Contract check (docs):** declare PC-1.0 compliance intent.

### L1 — Session boot

1. Runtime creates session/workshop.
2. Crew list exposed via `ork crews` (includes `healthy` flag).
3. Unhealthy crews remain registered but **not assignable**.

### L2 — Job routing

1. WarBoss / CLI selects crew names per role (`--foreman`, `--planner`, …).
2. Runtime `_require_crew(name, need_cap=…)`:
   - unknown → fail
   - unhealthy → fail
   - missing capability → fail
3. **No vendor if** in this step — names + caps only.

### L3 — Invocation

1. Build `AdapterContext` (request, role, artifacts, crews).
2. `run_role` with PC-TIME-1 timeout.
3. Traffic events SHOULD be recorded.
4. Return `AdapterResult` only.

### L4 — Admission

1. Runtime binds identity (`expected_role`).
2. Validate Role Contract + ACP allow-lists + budgets + sandbox.
3. Execute commits (Mob/artifact/complete/…).
4. Rejects: zero side effects + `acp.reject` Shout.

### L5 — Role completion

1. Mek productive path requires `mek.complete` (PC-DONE-1).
2. Incomplete → Mek/Job failure; dissolve rules apply (ADR-LIFE-01).

### L6 — Teardown

1. Mob dissolve, Foreman destroy, Job persist.
2. Crew returns to IDLE for next Job (stateless adapters preferred).
3. Session shutdown.

## Credentials & config lifecycle

| Step | Practice |
|------|----------|
| Inject | Env / secret store — never commit keys |
| Validate | Health probe includes auth/model (PC-HLTH-2) |
| Rotate | Ops; adapters re-read env per call or document cache TTL |
| Revoke | health flips false → assign fails |

## Ownership split (lifecycle concerns)

| Concern | Adapter | Runtime | Ops monitor | EC-001B |
|---------|---------|---------|-------------|---------|
| Register crew | ✓ | loads registry | ✓ | — |
| Health honesty | ✓ | enforces bool | alert flapping | — |
| Timeouts | ✓ | future Job time | alert | — |
| Admit/reject | — | ✓ | — | schema |
| Semantic accept | — | Boss Check today | — | ✓ |
| Quirks (NDJSON, etc.) | ✓ | — | — | — |

## Statelessness

Adapters SHOULD be stateless across Jobs. If caching models/clients, document invalidation and MUST NOT leak Job A context into Job B prompts accidentally.

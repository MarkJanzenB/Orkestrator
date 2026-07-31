# ALPHA012_ARCHITECTURE_ASSESSMENT.md

**Mission:** ALPHA-012  
**Date:** 2026-07-31  
**Question:** Can session retention / GC ship without changing frozen surfaces?

## Freeze checklist

| Surface | Changed by this implementation? | Rationale |
|---------|----------------------------------|-----------|
| Runtime Architecture | **NO** | Job propose→validate→execute unchanged; GC is ops over filesystem sessions |
| Provider Contract (PC-1.0) | **NO** | Adapters untouched |
| Execution Contract (XC-1.0) | **NO** | Lifecycle/admission unchanged |
| Semantic Validation | **NO** | Validators untouched |
| Runtime Hardening | **NO** | Budgets/sandbox/identity bind untouched |
| Security Model | **NO** | Fail-closed: non-terminal sessions never deleted |

## Decision

**ALL answers are NO → proceed with local retention/GC tooling.**

## Scope

- `{workspace}/retention.json` policy (all / last_n / max_age_days)
- Deterministic plan + optional delete of `sessions/<id>/` only
- Protect active (non-terminal) Jobs and explicit session ids (current runtime)
- Never delete `workspace/exports/` (audit pack convention)
- CLI `ork retention` / `ork gc`; optional `gc_on_shutdown` (default off)
- No daemons / schedulers / DBs

## Non-goals

- Background GC  
- Cloud retention  
- Redesigning persistence layout  
- Deleting files outside `sessions/`  

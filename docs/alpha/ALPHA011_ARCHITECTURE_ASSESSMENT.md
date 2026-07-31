# ALPHA011_ARCHITECTURE_ASSESSMENT.md

**Mission:** ALPHA-011  
**Date:** 2026-07-31  
**Question:** Can audit export + redaction ship without changing frozen surfaces?

## Freeze checklist

| Surface | Changed by this implementation? | Rationale |
|---------|----------------------------------|-----------|
| Runtime Architecture | **NO** | Still propose → validate → execute; export is read-only over existing Job snapshots |
| Provider Contract (PC-1.0) | **NO** | No adapter interface change |
| Execution Contract (XC-1.0) | **NO** | No lifecycle/admission change |
| Semantic Validation | **NO** | Validators untouched |
| Runtime Hardening | **NO** | Sandbox / budgets / identity bind untouched |
| Security Model | **NO** | Export redaction is additive; does not weaken trust boundaries |

## Decision

**ALL answers are NO → proceed with smallest export/redact implementation.**

## Scope

- `orkestrator.audit`: build pack from `Job.to_dict()` / persisted job JSON
- Deterministic redaction of secret keys + common credential substrings
- `OrkestratorRuntime.export_audit` thin wrapper
- CLI `ork export` (not a new execution mode)

## Non-goals

- New DB / cloud sync  
- Persistence redesign / full logbook re-export  
- Artifact body dump (omitted intentionally for leak surface)  
- Perfect secret detection (heuristic MVP)  

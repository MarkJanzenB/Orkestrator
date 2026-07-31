# ALPHA009_ARCHITECTURE_ASSESSMENT.md

**Mission:** ALPHA-009  
**Date:** 2026-07-31  
**Question:** Can Job timeline observability ship without changing frozen surfaces?

## Freeze checklist

| Surface | Changed by this implementation? | Rationale |
|---------|----------------------------------|-----------|
| Runtime Architecture | **NO** | Still propose → validate → execute; timeline is append-only observation of existing phases |
| Provider Contract (PC-1.0) | **NO** | No adapter interface change |
| Execution Contract (XC-1.0) | **NO** | No lifecycle/admission semantics change; observation only |
| Semantic Validation | **NO** | Boss Check unchanged; timeline records outcome |
| Runtime Hardening | **NO** | Sandbox, identity bind, budgets, caps unchanged |
| Security Model | **NO** | No new trust boundary; timeline is runtime-owned Job state |

## Decision

**ALL answers are NO → proceed with smallest implementation.**

## Scope of implementation

- `Job.timeline`: ordered list of `{ts, stage, event[, outcome]}`
- Runtime `_timeline()` appends + mirrors via existing `ExecutionLogger` (`job.timeline` shouts)
- Exposed through existing `Job.to_dict()` / session job JSON / `ork … --json`
- CLI prints `timeline_events` count (no parallel reporting system)

## Non-goals

- Metrics, OpenTelemetry, distributed tracing  
- Log redesign / new log formats beyond timeline entries  
- Session retention / GC (separate theme)  

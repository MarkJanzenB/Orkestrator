# ALPHA008_ARCHITECTURE_ASSESSMENT.md

**Mission:** ALPHA-008  
**Date:** 2026-07-31  
**Question:** Can cooperative Job cancellation ship without changing frozen surfaces?

## Freeze checklist

| Surface | Changed by this implementation? | Rationale |
|---------|----------------------------------|-----------|
| Runtime Architecture | **NO** | Still propose → validate → execute; cancel is runtime-owned at phase boundaries; providers still propose only |
| Provider Contract (PC-1.0) | **NO** | No adapter interface change; optional `AdapterContext.extras["cancel_requested"]` already allowed |
| Execution Contract (XC-1.0) | **NO** | Implements documented **XC Cancel API target** (cooperative stop; runtime-owned); does not amend XC text |
| Semantic Validation | **NO** | Boss Check / validators untouched |
| Runtime Hardening | **NO** | Identity bind, sandbox, caps, budgets unchanged; cancel uses existing finalize / dissolve / persist |
| Security Model | **NO** | Fail closed: discard post-cancel admits; incomplete Meks marked failed; no trust-boundary bypass |

## Decision

**ALL answers are NO → proceed with smallest cooperative implementation.**

## Scope of implementation

- `OrkestratorRuntime.request_cancel(job_id?, reason)` marks Job `cancelling`
- Phase-boundary checks (pre/post Foreman, pre/post Mek, pre-replan, pre-validate)
- Terminal status `cancelled` with reason, stage, `retries_used` via existing logbook + `Job.to_dict`
- CLI: first Ctrl+C → cooperative cancel; second → KeyboardInterrupt
- No thread/process kill; no mid-adapter forced preempt

## Non-goals

- Mid-adapter / subprocess hard kill  
- Async orchestration / background workers / job queue  
- PC/XC document edits  
- Distributed cancel  

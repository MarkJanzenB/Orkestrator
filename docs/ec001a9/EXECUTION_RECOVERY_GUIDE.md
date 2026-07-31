# EXECUTION_RECOVERY_GUIDE.md

**Contract:** XC-1.0  
**Audience:** Operators + future runtime implementers  
**Status:** Guidance — several recoveries are TARGET not MVP

## Principles

1. Prefer **fail closed** over speculative continue.  
2. Prefer **one shared runtime fix** over per-provider special cases.  
3. Respect budgets and Constitution I.8.  
4. Always leave an audit trail.

## Playbooks

### P1 — Unhealthy / AUTH crew at assign

- **Detect:** assign AdmissionError / taxonomy AUTH  
- **Recover:** fix credentials; `ork crews`; resubmit Job  
- **Do not:** bypass health in kernel  

### P2 — Provider TIMEOUT / hang

- **Detect:** adapter timeout notes; ops kill if hung  
- **Recover:** increase adapter timeout cautiously; shrink prompt; switch crew; resubmit  
- **Target runtime:** mark Mek failed; optional 1× retry under budget  

### P3 — MALFORMED envelope

- **Detect:** traffic `provider.malformed` / incomplete Mek  
- **Recover:** brace parser (done); improve prompts; switch model; resubmit  
- **Target:** 1× local retry; then fail  

### P4 — ROLE_VIOLATION / illegal escalate

- **Detect:** `acp.reject` reason  
- **Recover:** fix adapter `failure_result`; never widen Role Contracts casually  
- **Job:** fails if path required  

### P5 — INCOMPLETE (missing mek.complete)

- **Detect:** runtime error string  
- **Recover:** adapter normalization when artifact fields present; else treat as provider fail  
- **Resubmit** after adapter fix  

### P6 — Boss Check fail

- **Detect:** `validate.result` ok=false  
- **Recover:** inspect `review.md` / artifacts; fix providers or acceptance rules  
- **Target:** structured REVISE → bounded replan  

### P7 — BUDGET / SANDBOX reject

- **Detect:** admit reject  
- **Recover:** reduce artifact size; fix path; raise limits only via ADR  

### P8 — Mid-Job exception

- **Detect:** `job.fail`  
- **Recover:** read Logbook; confirm Mob dissolved; fix root cause; new Job  

## Recovery matrix (MVP vs target)

| Scenario | MVP recovery | Target recovery |
|----------|--------------|-----------------|
| Call timeout | Fail Job | Mek fail + optional retry |
| Malformed | Fail Job | Optional retry + then fail |
| REVISE | Fail Boss Check | Replan loop |
| Cancel | Ops kill | First-class cancel |
| Flaky ollama | Don’t route | Canary + health honesty |

## What not to do

- Don’t force_complete Meks (removed; ADR-COMP-01)  
- Don’t trust provider `from_role`  
- Don’t skip Boss Check  
- Don’t encode OpenCode-only branches in runtime to “recover”

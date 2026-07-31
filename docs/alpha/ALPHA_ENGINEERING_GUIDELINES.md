# ALPHA_ENGINEERING_GUIDELINES.md

**Mission:** ALPHA-000  
**Audience:** Anyone implementing ALPHA-001+

---

## 1. Frozen surfaces (touch only with ADR + mission)

| Surface | Do not |
|---------|--------|
| Propose → validate → execute | Invert or let providers execute kernel state |
| Runtime Authority Principle | Let workers own lifecycle, persistence, or final decisions (`docs/architecture/RUNTIME_AUTHORITY_PRINCIPLE.md`) |
| PC-1.0 | Rewrite contract; add kernel provider switches |
| XC-1.0 | Silent lifecycle changes |
| `admit_proposal` identity bind | Bypass for “DX” |
| Artifact sandbox | Widen paths for convenience |
| Role contracts | Add roles without ADR |
| Semantic validation framework | Rip out for stringly checks |

## 2. Allowed Alpha moves (typical)

- Docs, policy, operator guides  
- CLI flags, exit codes, inspect commands  
- Config for timeouts, supported crews, verdict strictness  
- Adapter behavior **inside** `ProviderAdapter`  
- Tests and cert playbooks  
- Workflow features that **preserve** budgets, identity, sandbox  

## 3. Mission discipline

1. No code without APPROVED mission order (ALPHA-00N).  
2. One primary objective per mission; park extras in `BACKLOG.md`.  
3. Map work to workstream IDs + roadmap item IDs.  
4. Close with final report citing `ALPHA_SUCCESS_METRICS.md` gates.  
5. Update `PROJECT_STATE.md` at mission end (facts only).

## 4. Diff rules (ponytail-aligned)

- Shortest working diff after tracing the real call path.  
- Reuse registry/adapters/validation — don’t parallel frameworks.  
- No new dependency if stdlib/native/installed covers it (`pyproject` deps empty by design).  
- One runnable check for non-trivial logic (pytest preferred here).  
- Mark deliberate ceilings with `ponytail:` comment + upgrade path.

## 5. Provider rules

- **Present** (in registry) ≠ **supported** (certified + policy).  
- Expanding supported set requires live evidence (Group B-style), not green mocks alone.  
- Fail closed on unhealthy assign (keep).  
- Quarantine historically false-healthy crews until productive canary.

## 6. Testing gates

| Change type | Minimum |
|-------------|---------|
| Any | `pytest` green |
| Trust / admission / validation | Security subset still rejects known attacks |
| Provider supported-set change | Cert matrix + limitations update |
| Lifecycle / REVISE / cancel | Dedicated tests + soak note |

## 7. Documentation gates

- Limitations that ship with a feature go in `KNOWN_LIMITATIONS` (or releases pack), not only chat.  
- Alpha plan changes amend `docs/alpha/` — don’t fork a third roadmap.  
- Root `ALPHA_ROADMAP.md` keeps item catalog; V2 keeps sequencing.

## 8. Explicit non-goals until CTO opens them

Enterprise multi-user, GUI-as-default, plugin marketplace, OS sandbox, nested Foremen, Workshop Brains store, job queue/parallel Meks, mid-adapter hard kill / process preempt (needs ADR if process model changes), thawing PC/XC for convenience.

Rejected patterns (god modules, infinite retry, domain DB as kernel state, UI-as-runtime, domain pipelines in the kernel): see [`docs/architecture/ARCHITECTURAL_LESSONS.md`](../architecture/ARCHITECTURAL_LESSONS.md).

## 9. When stuck

Prefer: document limitation + backlog ID over thawing architecture.  
Prefer: config flag over kernel special case.  
Prefer: ask CTO over speculative abstraction.

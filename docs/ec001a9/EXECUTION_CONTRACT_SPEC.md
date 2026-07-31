# EXECUTION_CONTRACT_SPEC.md

**Mission:** EC-001A.9  
**Contract ID:** XC-1.0  
**Status:** Spec (design) — documents normative execution; MVP gaps called out  
**Depends on:** Constitution, Architecture, PC-1.0, ACP MVP  
**Keywords:** MUST / SHOULD / MAY (RFC 2119)

---

## 1. Purpose

The **Execution Contract** defines provider-independent rules for how AgentOS runs a Job: propose → validate → execute, lifecycles, failures, retries, timeouts, escalation, validation checkpoints, human boundaries, and audit.

Semantic validation (EC-001B) MUST validate **against this model**, not invent a parallel lifecycle.

---

## 2. Authority model (locked)

| Actor | Authority |
|-------|-----------|
| WarBoss | Intent, consequential approval (constitutional target) |
| Orkestrator Runtime | Sole mutator of Job/Mob/Mek/artifact/budget/Logbook |
| Foreman / Meks (via Crews) | Propose ACP + artifact text only |
| Provider adapters | Translate vendor I/O; MUST obey PC-1.0 |

**Invariant XC-AUTH-1:** Providers MUST NEVER mutate authoritative state directly.

---

## 3. Normative pipeline

Every control-plane change MUST follow:

1. **Propose** — `proposal=True` ACP (or runtime-authored non-proposal commit)  
2. **Validate** — admission (identity, role, budgets, sandbox, future schema/semantic gates)  
3. **Execute** — runtime commits or rejects with zero side effects on reject  

**XC-PIPE-1:** Rejected proposals MUST have zero side effects and MUST be audited.

---

## 4. Scope of this contract

| In scope | Out of scope |
|----------|--------------|
| Job/Mob/Mek/Artifact/Proposal execution semantics | Provider vendor quirks (PC-1.0 / quirks docs) |
| Validation checkpoints placement | Semantic rule contents (EC-001B) |
| Retry/timeout/cancel/escalate semantics | GUI, multi-user, job queue (deferred ADRs) |
| Audit event requirements | Skin/Orky presentation |

---

## 5. Mandatory execution invariants (summary)

Full list: `EXECUTION_INVARIANTS.md`.

Core:

- Sole writer = runtime  
- Identity bound on admit (ADR-SEC-01)  
- Exact MVP Mob roles unless ADR expands  
- Mek order planner → developer → reviewer (MVP)  
- Productive Mek completion requires admitted `mek.complete`  
- Boss Check is runtime-owned; Meks cannot approve Jobs  
- Budgets enforced where implemented; time budget reserved  
- Mob dissolve + Foreman destroy on finalize  
- No infinite retry (Constitution I.8)

---

## 6. Responsibility split

| Concern | Runtime | Provider/Adapter | WarBoss | EC-001B |
|---------|---------|------------------|---------|---------|
| Job status transitions | MUST | — | observes | validates against |
| ACP admit/reject | MUST | proposes only | — | schema/semantic gates |
| Artifact sandbox/commit | MUST | supplies bytes | — | content rules |
| Health/timeout of call | enforces assign | MUST implement | — | — |
| Review verdict meaning | Boss Check today | emits text/payload | MAY approve | structured rules |
| Cancel Job | SHOULD (target) | stop work if notified | MAY request | — |
| Audit Logbook | MUST | SHOULD traffic | reads | consumes |

---

## 7. Validation checkpoints (normative placement)

| ID | When | Owner today | EC-001B target |
|----|------|-------------|----------------|
| V0 | Crew assign (health + capability) | Runtime | same |
| V1 | Each ACP admit | Runtime | + schema |
| V2 | After each Mek complete | Runtime (complete binding) | + per-role semantic |
| V3 | Boss Check pre-complete | Runtime text gate | structured + semantic |
| V4 | Human approval (consequential) | **Not implemented** (doc gap) | optional WarBoss gate |

---

## 8. Human approval boundaries

| Decision | MVP | Constitutional target |
|----------|-----|------------------------|
| Start Job | WarBoss via CLI | same |
| Admit ACP | Automated runtime | same |
| Boss Check | Automated | Automated + optional interactive WarBoss |
| Override failed Job | Re-submit new Job | MAY add resume/approve |
| Skip Boss Check | **Forbidden** | Forbidden |

**XC-HUMAN-1:** Foreman/Meks MUST NOT approve Jobs or skip Boss Check.

---

## 9. Versioning

- Execution Contract **XC-1.0**  
- Breaking changes require ADR  
- MVP deviations listed in each companion spec under “MVP status”

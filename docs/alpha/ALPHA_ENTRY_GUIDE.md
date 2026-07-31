# ALPHA_ENTRY_GUIDE.md

**Mission:** ALPHA-002  
**Status:** Authoritative for Alpha phase governance  
**Architecture:** FROZEN  
**Living companions:** `PROJECT_STATE.md` · `docs/alpha/ALPHA_ROADMAP_V2.md` · `docs/governance/CONTRIBUTION_WORKFLOW.md`

---

## 1. Purpose of the Alpha phase

Alpha turns a **certified MVP runtime** into a **maintainable product trajectory** under documented limits — without thawing the kernel.

Alpha is **not** a redesign of Orkestrator. It is mission-ordered expansion of operator honesty, provider evidence, DX, and (later) workflow depth on top of freeze.

**Certification stamp:** READY FOR ALPHA WITH LIMITATIONS (`docs/validation/ALPHA_READINESS_REPORT.md`).

---

## 2. Project goals

| Goal | Meaning |
|------|---------|
| Preserve trust boundaries | SEC-01 identity, SEC-02 sandbox, COMP-01, fail-closed admission |
| Honest provider claims | Supported ≠ present-in-registry |
| Mission discipline | No silent scope; every change traces to ALPHA-00N |
| Living documentation | Engineers can onboard from SoT without archaeology |
| Measurable progress | Gate metrics in `ALPHA_SUCCESS_METRICS.md` |

---

## 3. Explicit non-goals (Alpha)

- Redesigning propose → validate → execute  
- Rewriting PC-1.0 / XC-1.0 without ADR + mission  
- Claiming universal live-provider readiness  
- Enterprise multi-user / GUI-as-default / plugin marketplace  
- Job queue / parallel Meks until an explicit ADR reopen  
- Treating historical handoff docs as current status  

---

## 4. Supported personas

### Operator

Runs `ork` locally. Needs: install path, supported crews, failure playbook, clear limits.  
Primary docs: `README.md`, `docs/DEVELOPMENT_SETUP.md`, future operator guide (product mission).

### Developer

Extends or debugs the codebase under freeze. Needs: setup, tests, architecture map, engineering guidelines.  
Primary docs: `CONTRIBUTING.md`, `docs/DEVELOPMENT_SETUP.md`, `docs/ARCHITECTURE.md`, `docs/alpha/ALPHA_ENGINEERING_GUIDELINES.md`.

### Contributor

Submits mission-scoped changes. Needs: workflow, DoD, ADR rules, review gates.  
Primary docs: `docs/governance/CONTRIBUTION_WORKFLOW.md`, `CONTRIBUTING.md`.

---

## 5. Engineering philosophy

1. **Providers propose. Runtime validates. Runtime executes.**  
2. Shortest correct change after tracing the real path (ponytail / lazy-senior).  
3. Stdlib and existing adapters before new dependencies.  
4. Document limitations; do not paper over them with kernel special cases.  
5. Historical reports are evidence; living SoT is status.

---

## 6. Review workflow (summary)

Full detail: [`docs/governance/CONTRIBUTION_WORKFLOW.md`](../governance/CONTRIBUTION_WORKFLOW.md).

```text
Mission order (APPROVED) → branch → implement → pytest → docs/state → review gate → merge → STOP
```

Independent CTO (or designated reviewer) approves mission orders and closeout reports before the next mission starts.

---

## 7. Mission lifecycle

| Phase | Artifact |
|-------|----------|
| Order | Mission ID + constraints + deliverables |
| Execute | Code/docs only within order |
| Verify | Success criteria + pytest when relevant |
| Report | `ALPHA00N_FINAL_REPORT.md` (or pack equivalent) |
| STOP | Await CTO before `N+1` |

Missions may be **docs-only** (e.g. ALPHA-000…002) or **product** (later). Both require the same STOP gate.

---

## 8. Architecture Freeze policy

**Frozen without ADR + mission order:**

| Surface | Location |
|---------|----------|
| Runtime architecture | `docs/ARCHITECTURE.md`, `src/orkestrator/runtime.py` |
| PC-1.0 | `docs/ec001a75/` |
| XC-1.0 | `docs/ec001a9/` |
| Semantic validation | `src/orkestrator/validation/`, `docs/ec001b/` |
| Runtime hardening / security model | Hardening ADRs + SEC-* |

**Allowed without thawing freeze:** docs, governance, repo hygiene, config/CLI that does not weaken trust boundaries, adapter-internal behavior under PC, tests that assert existing invariants.

---

## 9. Documentation hierarchy

```text
1. Living SoT (status & navigation)
   PROJECT_STATE.md
   docs/alpha/*          (plan, entry guide, metrics, guidelines)
   docs/governance/*     (contribution workflow)
   docs/repository/*     (repo foundation)
   README.md / CONTRIBUTING.md / CHANGELOG.md / BACKLOG.md

2. Canon (principles & contracts)
   docs/CONSTITUTION.md, PHILOSOPHY.md, ARCHITECTURE.md
   PC-1.0 / XC-1.0 packs, role contracts

3. Decisions
   docs/ARCHITECTURE_DECISION_RECORDS/
   docs/ADR/
   docs/ADR/             (Alpha/governance ADRs; see ADR-ALPHA-01)
   docs/provider/        (certification framework — ALPHA-004)
   docs/configuration/   (CLI/env reference — ALPHA-006)

4. Evidence (immutable snapshots)
   docs/validation/, docs/hardening/, docs/qa/, docs/waaagh/
   SESSION_*, SPRINT_CLOSURE.md, mission FINAL_REPORTs once closed
```

Higher tiers win on **current** questions. Lower tiers win on **what was true when recorded**.

---

## 10. Living Source of Truth

| Question | Read |
|----------|------|
| Where are we now? | `PROJECT_STATE.md` |
| What is the Alpha sequence? | `docs/alpha/ALPHA_ROADMAP_V2.md` |
| What items exist? | `ALPHA_ROADMAP.md`, `BACKLOG.md` |
| How do I contribute? | `CONTRIBUTING.md` + `docs/governance/CONTRIBUTION_WORKFLOW.md` |
| What is frozen? | This guide §8 + engineering guidelines |

---

## 11. Historical vs current documentation

| Kind | Examples | Rule |
|------|----------|------|
| Living | `PROJECT_STATE.md`, V2 roadmap, this guide | Update on mission close |
| Historical | Session handoffs, cert packs, “23 passed” era reports | **Do not rewrite**; cite as dated evidence |
| Catalog | Root `ALPHA_ROADMAP.md` | Keep IDs; sequencing lives in V2 |

If a historical doc conflicts with living SoT, **believe living SoT** and leave history alone.

---

## 12. Milestone ID note

ALPHA-001 was executed as **Repository Foundation** (not the originally planned product “Alpha Entry”). See [`docs/ADR/ADR-ALPHA-01-milestone-renumbering.md`](../ADR/ADR-ALPHA-01-milestone-renumbering.md).  
ALPHA-002 established **Alpha Entry governance**.  
ALPHA-003 delivered **operator guide + product entry / provider policy** (docs). Runtime structured-verdict *requirement* remains deferred per ALPHA-003 constraints.

**Operator docs:** [`ALPHA_OPERATOR_GUIDE.md`](ALPHA_OPERATOR_GUIDE.md) · [`ALPHA_PRODUCT_ENTRY_POLICY.md`](ALPHA_PRODUCT_ENTRY_POLICY.md)

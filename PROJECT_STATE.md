# PROJECT_STATE.md

**Canonical engineering save file — AgentOS / Orkestrator**  
**As of:** 2026-08-01 (UX retry + presentation hotfixes)  
**Audience:** Engineers with zero prior conversation context  

> **Milestone:** MVP · Beta Hardening **CLOSED** · **UX retry / PRODUCTION-UX**  
> **Phase:** Production Readiness — conversation console / Job continue  
> **Handover:** `docs/product/PHASE_TRANSITION_01_HANDOVER.md`  
> **Report:** `docs/product/CTO_STATUS_REPORT_UX_RETRY_2026-08-01.md`  
> **Git:** `main` · tag `v0.1.0-MVP` · **working tree dirty**  
> **Next:** Await Independent CTO Review. **STOP.**  
> **pytest:** 160 passed

---

## Table of Contents

1. Project Overview  
2. Vision  
3. Mission  
4. Current Development Phase  
5. Project Status  
6. Architecture Summary  
7. Core Concepts  
8. Repository Structure  
9. Implemented Components  
10. Implemented Features  
11. Subsystem Status  
12. Architecture Decisions  
13. ADR Summary  
14. Validation History  
15. Hardening History  
16. Documentation Inventory  
17. Testing Status  
18. Repository Health  
19. Technical Debt  
20. Known Limitations  
21. Known Risks  
22. Outstanding TODOs  
23. Deferred Work  
24. Engineering Assumptions  
25. Recommended Next Phase  
26. Roadmap  
27. Session Statistics  
28. Project Metrics  
29. Lessons Learned  
30. Successor Session Briefing  
31. Repository Readiness  
32. Final Assessment  

---

## 1. Project Overview

**Name:** AgentOS (product) / Orkestrator (runtime package `orkestrator`)  
**Interface:** Local CLI (`ork`)  
**Language:** Python ≥3.11  
**Purpose:** Deterministic runtime that orchestrates interchangeable AI providers through role contracts and ACP (propose → validate → execute).

---

## 2. Vision

AgentOS is an **operating system for intelligent work**, not another AI assistant. The WarBoss commands; the Orkestrator coordinates; Meks build via Crews; Brains reason. Presentation may use Orky skin; protocol stays professional.

Source: `docs/PHILOSOPHY.md`, `docs/CONSTITUTION.md`.

---

## 3. Mission (this codebase)

Prove and harden:

> Can a deterministic runtime orchestrate multiple interchangeable AI providers through role contracts while remaining provider-agnostic?

MVP answer with mocks: **yes** on happy path. Adversarial gaps found then hardened (Critical=0 open).

---

## 4. Current Development Phase

| Phase | Status |
|-------|--------|
| Architecture discovery | Complete |
| MVP vertical slice | Complete |
| Documentation / constitution | Complete |
| Adversarial validation | Complete |
| Hardening (Critical/High) | Complete |
| Semantic validation (EC-001B) | Complete |
| Operational certification (EC-VALIDATION-01) | Complete |
| **MVP milestone** | **COMPLETE** — freeze docs in `docs/releases/`; intended tag `v0.1.0-MVP` |
| **Alpha planning (ALPHA-000)** | **COMPLETE** — `docs/alpha/` |
| **Repo foundation (ALPHA-001)** | **COMPLETE** — git, tag, `docs/repository/` |
| **Alpha Entry governance (ALPHA-002)** | **COMPLETE** — entry guide, contribution workflow, ADR-ALPHA-01 |
| **Alpha Entry product docs (ALPHA-003)** | **COMPLETE** — operator guide + provider/entry policy (docs-only) |
| **Provider cert framework (ALPHA-004)** | **COMPLETE** — standard, checklist, workflow (`docs/provider/`) |
| **Provider cert campaign (ALPHA-005)** | **COMPLETE** — packets + Remain Experimental (all); **no** class edits |
| **Config / DX docs (ALPHA-006)** | **COMPLETE** — `docs/configuration/` reference + examples |
| **REVISE replan (ALPHA-007)** | **COMPLETE** — bounded loop; assessment ALL NO |
| **Cooperative cancel (ALPHA-008)** | **COMPLETE** — phase-boundary; assessment ALL NO |
| **Job timeline (ALPHA-009)** | **COMPLETE** — Job.timeline + logbook mirror; assessment ALL NO |
| **Packaging (ALPHA-010)** | **COMPLETE** — `PACKAGING_GUIDE.md` + `ork --version`; runtime unchanged |
| **Audit export (ALPHA-011)** | **COMPLETE** — redacted `orkestrator.audit.v1` packs; assessment ALL NO |
| **Retention/GC (ALPHA-012)** | **COMPLETE** — `retention.json` + `ork gc`; assessment ALL NO |
| **Runtime Authority (ARCH-001)** | **COMPLETE** — docs only; `docs/architecture/` |
| **Workspace inspect (ALPHA-013)** | **COMPLETE** — jobs/doctor/export latest; ops-only |
| **ARCH-002 convergence** | **COMPLETE** — `ALPHA013_ARCH002_CONVERGENCE_REPORT.md` |
| **Beta Hardening (01–05 + product polish / TUI / transition)** | **COMPLETE — CLOSED** — `docs/product/PHASE_TRANSITION_01_HANDOVER.md` |
| **Production Readiness** | **ACTIVE** — operator experience / TUI / polish / Orkiness (presentation only) |
| **Hard cancel (ALPHA-008 hard kill)** | **NOT STARTED** — gated; not a Beta reopen; CTO + verified need |

Alpha readiness decision on file: **READY FOR ALPHA WITH LIMITATIONS** (`docs/validation/ALPHA_READINESS_REPORT.md`).  
Supported live pair (policy): **opencode + opencode-alt**. `opencode-ollama`: **Unsupported** (docs quarantine). Classifications **unchanged** through ALPHA-005.

**Engineering Canon (frozen):** Runtime · PC · XC · Runtime Authority · ACP · Semantic Validation · Adapters · Job lifecycle · CLI→Runtime · TUI→CLI→Runtime · Detected≠Selected · honest defaults. Redesign forbidden; verified defects only.

---

## 5. Project Status

| Dimension | Status |
|-----------|--------|
| Milestone | **MVP COMPLETE** · Alpha COMPLETE · **Beta Hardening CLOSED** · **Production Readiness ACTIVE** |
| Build / tests | **Stable** — pytest 136 (PHASE-TRANSITION-01 close) |
| Architecture | **Frozen** — Engineering Canon; presentation/polish only |
| Certification | READY FOR ALPHA WITH LIMITATIONS |
| Git | **YES** — `main` · tag `v0.1.0-MVP` · working tree dirty |
| Ownership | CTO mission assignment for Production Readiness |

**Classification legend used below:** Verified | Deferred | Proposed | Rejected

---

## 6. Architecture Summary

```
WarBoss → CLI (Orky skin) → OrkestratorRuntime
                              → Foreman (Crew adapter) proposes ACP
                              → admit_proposal(expected_role=…)
                              → Mob (planner/developer/reviewer)
                              → Meks on configured Crews
                              → Boss Check (automated)
                              → jobs/<id>.json + Logbook + artifacts
                              → mob.destroy + foreman.destroy
```

**Invariant:** Providers propose. Runtime validates. Runtime executes.

---

## 7. Core Concepts

| Term | Meaning |
|------|---------|
| WarBoss | Human user |
| Orkestrator | Deterministic kernel / source of truth |
| Foreman | Ephemeral AI planner; ACP proposals only |
| Mob | Temporary team for one Job |
| Mek | Role instance (planner / developer / reviewer) |
| Crew | Provider behind `ProviderAdapter` |
| ACP | Control protocol (`orkestrator/acp.py`) |
| Boss Check | Runtime validation gate |
| Logbook / Shout | Append-only session audit (`shouts.jsonl`) |
| Orky | Presentation skin only |

---

## 8. Repository Structure

```text
Orkestrator/
  README.md
  pyproject.toml
  .gitignore
  SPRINT_CLOSURE.md
  PROJECT_STATE.md          (this file)
  SESSION_SIGNOFF.md
  .cursor/rules/ponytail.mdc
  src/orkestrator/          # package
  tests/                    # pytest
  docs/                     # architecture, ADRs, qa, hardening, …
  .orkestrator*/            # runtime session artifacts (ephemeral)
  src/orkestrator.egg-info/ # install metadata
```

### Important folders

| Path | Purpose |
|------|---------|
| `src/orkestrator/` | Runtime implementation |
| `tests/` | MVP + hardening regressions |
| `docs/` | Canon docs |
| `docs/ARCHITECTURE_DECISION_RECORDS/` | Hardening ADRs |
| `docs/ADR/` | MVP ADRs |
| `docs/qa/` | Adversarial validation reports |
| `docs/hardening/` | Hardening plan/matrix/results |
| `docs/waaagh/` | **Present** — operational/acceptance materials (successor); includes probe scripts |

---

## 9. Implemented Components

| Component | Path | Status |
|-----------|------|--------|
| Runtime | `runtime.py` | Verified |
| ACP | `acp.py` | Verified |
| Role contracts | `contracts.py` | Verified |
| Provider adapter API | `adapters/base.py` | Verified |
| Mock crews | `adapters/mocks.py` | Verified |
| Artifact sandbox | `artifacts.py` | Verified |
| Limits | `limits.py` | Verified |
| State/Budget | `state.py` | Verified |
| Logger | `logging_exec.py` | Verified |
| Validation | `validation.py` | Verified |
| CLI | `cli.py` | Verified |
| Orky skin | `skin.py` | Verified |

**Not implemented:** Real OpenCode/CLI-Anything adapters, GUI, multi-user, Job queue, L1/L2 intent models.

---

## 10. Implemented Features

### 10.1 Job orchestration (CLI)

| Field | Value |
|-------|-------|
| Purpose | Run WarBoss request through Foreman → Mob → validate |
| Status | Verified |
| Dependencies | Mock or registered adapters |
| Tests | `test_mvp_happy_path`, `test_happy_path_still_green` |
| Docs | ARCHITECTURE, README |
| Limitations | Mocks only; automated Boss Check |

### 10.2 ACP admission with identity bind

| Field | Value |
|-------|-------|
| Purpose | Untrusted proposals bound to `expected_role` |
| Status | Verified (hardening) |
| Tests | `test_sec01_*`, `test_sec04_*` |
| Docs | ADR-SEC-01 |
| Limitations | — |

### 10.3 Artifact sandbox + budgets

| Field | Value |
|-------|-------|
| Purpose | Path safety, size, token/context meters, proposal cap |
| Status | Verified |
| Tests | `test_st01_*`, `test_sec03_*`, `test_ms01_*`, `test_ms02_*` |
| Docs | ADR-SEC-02, ADR-BUDGET-01 |
| Limitations | Time budget not enforced |

### 10.4 Multi-crew Mob

| Field | Value |
|-------|-------|
| Purpose | Planner/developer/reviewer on different crews via config |
| Status | Verified |
| Tests | MVP happy path crew set assertion |
| Limitations | Exact three roles required (MS-03) |

### 10.5 Persistence + lifecycle

| Field | Value |
|-------|-------|
| Purpose | Per-job JSON, mob dissolve, foreman.destroy |
| Status | Verified |
| Tests | `test_st02_*`, `test_st04_st05_*` |
| Docs | ADR-LIFE-01 |

---

## 11. Subsystem Status

### Orkestrator Runtime

| | |
|--|--|
| Purpose | Control plane |
| Status | Stable for mock MVP |
| Dependencies | adapters, contracts, acp, state |
| Implemented | Lifecycle, admission, budgets (partial), persistence |
| Pending | Real adapter integration, time budget, queue |
| Known issues | Session dirs unbounded; Boss Check text-based |
| Future | Alpha adapters under ADRs |

### Provider Adapters

| | |
|--|--|
| Purpose | Crew interchangeability |
| Status | Mocks only |
| Implemented | `ProviderAdapter`, mock-alpha/beta/fail |
| Pending | OpenCode, CLI-Anything |
| Known issues | None for mocks; real adapters unproven |

### Role Contracts

| | |
|--|--|
| Purpose | Allow/forbid actions per role |
| Status | Verified |
| Implemented | foreman, planner, developer, reviewer |
| Pending | Additional roles require ADR (Mob set locked to MVP three) |

### ACP

| | |
|--|--|
| Purpose | Control messages |
| Status | MVP catalog |
| Known issues | No schema versioning |
| Future | Expand only via ADR |

### Validation / Boss Check

| | |
|--|--|
| Purpose | Gate Job completion |
| Status | Automated artifact + review text |
| Pending | Structured verdict (ADR-VAL-01 Deferred) |

### Presentation (Orky)

| | |
|--|--|
| Purpose | CLI wording |
| Status | Verified templates |
| Constraint | Must not change ACP semantics |

### Documentation / Governance

| | |
|--|--|
| Purpose | Constitution + ADRs + QA |
| Status | Complete for this session’s scope |
| Note | `docs/waaagh/` exists separately |

---

## 12. Architecture Decisions

| Decision | Class |
|----------|-------|
| Native deterministic Orkestrator | Verified / Accepted |
| Foreman proposes only | Verified / Accepted |
| Reject provider-as-OS | Rejected (ADR-Actor-01) |
| Clarify propose/validate/execute | Accepted (ADR-Actor-01A) |
| Mocks for MVP providers | Accepted (ADR-MVP-01) |
| Execution-bound identity | Accepted (ADR-SEC-01) |
| Artifact sandbox | Accepted (ADR-SEC-02) |
| Job queue | Deferred (ADR-DEFER-01) |
| Structured validation | Deferred (ADR-VAL-01) |

---

## 13. ADR Summary

| Identifier | Status | Decision | Reason | Impact |
|------------|--------|----------|--------|--------|
| ADR-MVP-01 | Accepted | Use mock providers | Validate architecture without vendor SDKs | Interchangeability proven; real adapters TBD |
| ADR-MVP-02 | Accepted | GO “Orkestrator reasoning provider” → Foreman | Naming clash with kernel | Docs/code use Foreman |
| ADR-Actor-01 | REJECT | Provider is not the OS | Unreliable workers can’t own lifecycle | Kernel required |
| ADR-Actor-01A | MODIFY | Propose/validate/execute | Clarified intent | Kernel + Foreman |
| ADR-SEC-01 | Accepted | Bind expected_role; split runtime commit | Spoofing | Trust boundary |
| ADR-SEC-02 | Accepted | Sandbox + max bytes | Path traversal / DoS | Safe artifacts |
| ADR-BUDGET-01 | Accepted | Meter token/context; cap proposals | Decorative budgets | Partial enforcement |
| ADR-LIFE-01 | Accepted | Per-job persist; dissolve; destroy shout | Lifecycle gaps | Auditability |
| ADR-COMP-01 | Accepted | Bind MEK_COMPLETE; no force_complete | False greens | Stricter adapters |
| ADR-DEFER-01 | Deferred | No job queue this sprint | Feature freeze | Fail-fast remains |
| ADR-VAL-01 | Deferred | Structured validation later | Medium severity | Text Boss Check remains |

---

## 14. Validation History

1. **MVP tests** — happy path, crew swap, illegal foreman proposal, unhealthy crew (`docs/TEST_REPORT.md`).
2. **QA mob** — SYSTEM / STRESS / SECURITY → `FINAL_VALIDATION_REPORT.md` → Critical: identity, path, budgets.
3. **Hardening** — fixes + `TRACEABILITY_MATRIX.md` → Critical closed.
4. **Handoff re-run (historical)** — early hardening era `pytest` → **23 passed**.  
5. **EC-VALIDATION-01 / ALPHA-001 verify** — **48 passed**.

---

## 15. Hardening History

See `docs/hardening/HARDENING_SUMMARY.md` and `TRACEABILITY_MATRIX.md`.

Critical closed: SEC-01, ST-01, MS-01.  
High deferred with ADR: MS-04 only.

---

## 16. Documentation Inventory

| Doc | Role |
|-----|------|
| `README.md` | Quick start |
| `docs/ARCHITECTURE.md` | Architecture |
| `docs/CONSTITUTION.md` | Governance |
| `docs/PHILOSOPHY.md` | Why |
| `docs/ACP-MVP.md` | Protocol |
| `docs/KNOWN_LIMITATIONS.md` | Limits |
| `docs/NEXT_STEPS.md` | Older next-steps note |
| `docs/qa/*` | Validation |
| `docs/hardening/*` | Hardening |
| `docs/ARCHITECTURE_DECISION_RECORDS/*` | Hardening ADRs |
| `docs/ADR/*` | MVP ADRs |
| `docs/DOCUMENTATION_REVIEW.md` | Doc review |
| `docs/waaagh/*` | Present (successor/ops) |
| `docs/configuration/*` | **CLI/env configuration reference** (ALPHA-006) |
| `docs/provider/certifications/*` | ALPHA-005 certification packets |
| `docs/provider/ALPHA005_CERTIFICATION_SUMMARY.md` | Campaign summary |
| `docs/alpha/ALPHA_OPERATOR_GUIDE.md` | **Operator guide** (ALPHA-003) |
| `docs/alpha/ALPHA_PRODUCT_ENTRY_POLICY.md` | **Supported crew / entry policy** (ALPHA-003) |
| `docs/alpha/ALPHA_ENTRY_GUIDE.md` | **Alpha Entry governance** (ALPHA-002) |
| `docs/governance/*` | Contribution workflow |
| `docs/ADR/*` | Alpha/governance ADRs (ADR-ALPHA-01) |
| `docs/repository/*` | **Repo foundation** (ALPHA-001) |
| `CONTRIBUTING.md` / `docs/DEVELOPMENT_SETUP.md` | Contributor + setup |
| `docs/alpha/*` | **Alpha planning SoT** |
| `ALPHA_ROADMAP.md` / `BACKLOG.md` | Item catalog / deferred IDs |
| `SPRINT_CLOSURE.md` / `PROJECT_STATE.md` / `SESSION_SIGNOFF.md` | Handoff (historical snapshots vs living state) |

---

## 17. Testing Status

| Suite | File | Count |
|-------|------|-------|
| MVP | `tests/test_mvp.py` | (in suite) |
| Hardening | `tests/test_hardening.py` | (in suite) |
| **Total at EC-VALIDATION-01** | | **48 passed** |

Command: `python -m pip install -e ".[dev]"` then `python -m pytest -q`.  
CLI: `ork doctor`, `ork practice`, `ork run …`, `ork crews`.  
Note: older “23 passed” handoff figures are historical pre-cert.

---

## 18. Repository Health

| Check | Result |
|-------|--------|
| Tests execute | YES — 48 passed (ALPHA-001 verify) |
| Project builds / installs | YES — pyproject + editable install |
| Documentation present | YES |
| Git | YES — `main` · `v0.1.0-MVP` |
| Temporary artifacts | YES — `.orkestrator*`, `egg-info`, `docs/waaagh/_*.py` |
| Debugging code in package | No debug leftovers observed in `src/orkestrator/` |
| Incomplete committed work | N/A (no git) |

---

## 19. Technical Debt

- No version control.
- Actor ADRs not as standalone files under `docs/ADR/`.
- Ephemeral session directories in workspace.
- Dual ADR folders (`docs/ADR` vs `ARCHITECTURE_DECISION_RECORDS`).
- Boss Check string matching.
- `docs/waaagh` probe scripts mixed with reports.

---

## 20. Known Limitations

Authoritative: `docs/KNOWN_LIMITATIONS.md`.

Highlights: mocks only; time budget unused; no queue; text Boss Check; no interactive approval; no multi-user; session retention unbounded.

---

## 21. Known Risks

| Risk | Class |
|------|-------|
| Shipping real adapters without re-validating identity/sandbox | High |
| Weakening admission for convenience | High |
| Treating `docs/waaagh` recommended ADRs as accepted without process | Medium |
| Losing history without git | Medium |
| Text Boss Check spoof (`Verdict: ACCEPT` in review.md) | Medium (known; ADR-VAL-01) |

---

## 22. Outstanding TODOs

No formal `TODO` tracker file in repo. Outstanding items = Deferred Work + Recommendations below.

**DOCUMENTATION_REVIEW F-001:** File ADR-Actor-01 / 01A markdown. **(Recommendation)**

---

## 23. Deferred Work

| Item | ADR / note |
|------|------------|
| Job queue | ADR-DEFER-01 |
| Structured validation | ADR-VAL-01 |
| Time budget | ADR-BUDGET-01 partial |
| Session retention | Hardening plan Medium defer |
| Real providers | ADR-MVP-01 consequence |
| L1/L2 intent | Constitution target |
| Interactive Boss Check | Constitution / limitations |

---

## 24. Engineering Assumptions

1. Single-user local CLI.
2. Single-threaded Job execution.
3. Mocks are in-process (no OS process kill path yet).
4. MVP Mob = exactly planner, developer, reviewer.
5. UTF-8 byte counts proxy “tokens” for budgets.
6. Successor may already be editing — do not assume exclusive lock.

---

## 25. Recommended Next Phase

**PHASE-TRANSITION-01 COMPLETE.** Beta Hardening is **CLOSED**.

Active phase: **Production Readiness** — see `docs/product/PHASE_TRANSITION_01_HANDOVER.md`.

Priority order: Production Bugs → Operator Friction → Workflow → Documentation → Presentation → Orkiness.

Do **not** reopen Beta Hardening without verified Runtime evidence.

**Await Independent CTO mission assignment.**

---

## 26. Roadmap

**Canonical:** `docs/alpha/ALPHA_ROADMAP_V2.md`  
Sequence: `000–007 COMPLETE` → **008 cancel/preempt** → 009+ per V2.

---

## 27. Session Statistics (closing session)

| Item | Value |
|------|-------|
| Phases completed | Discovery, MVP, Docs, QA, Hardening, Ponytail install, Handoff |
| pytest at close | 23 passed (historical hardening handoff) |
| Critical findings open | 0 |
| High open (non-deferred) | 0 |

---

## 28. Project Metrics (verified)

| Metric | Value |
|--------|-------|
| Python packages | 1 (`orkestrator`) |
| Test files | 2 |
| Tests passing | 48 (EC-VALIDATION-01) |
| Mock crews | 3 (alpha, beta, fail) |
| Hardening ADRs on disk | 7 |
| MVP ADRs on disk | 2 |

---

## 29. Lessons Learned

See SPRINT_CLOSURE. Core: name trust boundaries; adversarial QA before “architecture validated”; keep MVP vs target labels honest.

---

## 30. Successor Session Briefing

### Current repository state

Hardened Python MVP + Alpha docs through ALPHA-005 cert campaign. Tests green (48). Git on `main` with tag `v0.1.0-MVP`.

### Current project maturity

MVP complete; Alpha governance + operator policy + cert framework + first evidence campaign complete. Not production. No Experimental promotions.

### Recommended first task

**(Recommendation)** CTO review `docs/alpha/ALPHA012_FINAL_REPORT.md`. No daemon GC; TUI only if UX is the next priority.

### Recommended priorities

1. Preserve SEC-01 / SEC-02 invariants.  
2. ALPHA-008 hard cancel (ADR likely).  
3. Live cert campaign when Experimental health + E5.  
4. Optional: timeout env/CLI exposure.

### Things NOT to change

- Propose → validate → execute  
- Orkestrator as kernel (not a Crew)  
- `admit_proposal` identity binding  
- Artifact sandbox  
- Role contract forbid lists without ADR  

### Architecture assumptions

See §24.

### Warnings

- No git → mitigated (ALPHA-001); still push remote when ready.  
- Successor materials under `docs/waaagh/` may conflict with older NEXT_STEPS — prefer Constitution + Hardening Summary + this file + `docs/alpha/`.  

### Open questions

- CLI-Anything: Crew vs Bitz-host?  
- Separate mission for runtime require-structured-verdict?  
- Authorize GitHub remote + CI?

### Success criteria for next session

**(Recommendation)** CTO-approved ALPHA-012; ALPHA-013 under freeze discipline.

---

## 31. Repository Readiness

| Question | Answer |
|----------|--------|
| MVP milestone complete? | **YES** — tag `v0.1.0-MVP` |
| Onboarding-01 + UX-001? | **YES** |
| Ready for PRODUCT-ONBOARDING-02? | **AWAITING CTO** |
| Ready for production? | **NO** |

---

## 32. Final Assessment

Alpha includes **bounded REVISE→Foreman replan** without thawing PC/XC/validation/security. BETA-HARDENING-03 closed operator friction without Runtime changes.

**Milestone classification:** **MVP COMPLETE** · **BETA HARDENING COMPLETE** · **PRODUCT-POLISH-01 COMPLETE** · **PRODUCT-ONBOARDING-01 COMPLETE** · **AWAITING CTO**.

**Handoff:** PRODUCT-ONBOARDING-01 + UX-001 converged. **STOP** until CTO approval of PRODUCT-ONBOARDING-02.

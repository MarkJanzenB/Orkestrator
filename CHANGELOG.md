# CHANGELOG.md

All notable evolution of AgentOS / Orkestrator through **MVP freeze (v0.1.0-MVP)**.

Format: thematic eras (repo historically without continuous semver tags).

---

## [Unreleased]

### BETA-HARDENING-02 — Runtime resilience & failure injection

- Combo regressions: REVISE/cancel/export/retention/malformed ACP/corrupt timeline
- Doctor corrupt reason codes + summary; timeline fail-closed on export
- Mock test hook `__EMPTY_DEVELOPER__` (fail closed)
- `docs/beta/BETA_HARDENING_02_CONVERGENCE_REPORT.md`

### BETA-HARDENING-01 — Doctor integrity & export validation

- `ork doctor` severity ok/warn/fail (exit 0/1/2), corrupt job scan, status counts
- Fail-closed audit export snapshot/pack validators
- `docs/beta/BETA_HARDENING_01_CONVERGENCE_REPORT.md`

### ALPHA-013 + ARCH-002 — Workspace inspect & architecture convergence

- `ork jobs`, `ork doctor`, `ork export latest|last`
- `docs/alpha/ALPHA013_ARCH002_CONVERGENCE_REPORT.md`
- Living ARCHITECTURE limitations table corrected (REVISE / adapters)

### ARCH-001 — Runtime Authority Principle & architectural lessons

- `docs/architecture/RUNTIME_AUTHORITY_PRINCIPLE.md`
- `docs/architecture/ARCHITECTURAL_LESSONS.md` (from ARCH-RECON-001)
- Navigation pointers only; **no runtime changes**

### ALPHA-012 — Session retention & garbage collection

- `orkestrator.retention` + `ork retention` / `ork gc` (dry-run default)
- Optional `gc_on_shutdown` (default off); protects active sessions + `exports/`
- Tests: `tests/test_alpha012_retention.py`
- Assessment: `docs/alpha/ALPHA012_ARCHITECTURE_ASSESSMENT.md` (freeze ALL NO)

### ALPHA-011 — Audit export & redaction

- `orkestrator.audit` + `ork export` / `Runtime.export_audit` (redacted `orkestrator.audit.v1`)
- Tests: `tests/test_alpha011_audit.py`
- Assessment: `docs/alpha/ALPHA011_ARCHITECTURE_ASSESSMENT.md` (freeze ALL NO)

### ALPHA-010 — Packaging, installation & MVP distribution

- `docs/releases/PACKAGING_GUIDE.md` — install commands, version map, pitfalls
- `ork --version` / `__version__` via importlib.metadata (runtime behavior unchanged)
- Tests: `tests/test_alpha010_packaging.py`
- Assessment: `docs/alpha/ALPHA010_ARCHITECTURE_ASSESSMENT.md` (freeze ALL NO)

### ALPHA-009 — Job timeline observability

- Runtime: `Job.timeline` + `_timeline()` mirrored to logbook `job.timeline`
- Tests: `tests/test_alpha009_timeline.py`
- Assessment: `docs/alpha/ALPHA009_ARCHITECTURE_ASSESSMENT.md` (freeze ALL NO)

### ALPHA-008 — Cooperative cancel (phase-boundary)

- Runtime: `request_cancel`; Job statuses `cancelling`/`cancelled`; barriers; SIGINT on CLI
- Tests: `tests/test_alpha008_cancel.py`
- Assessment: `docs/alpha/ALPHA008_ARCHITECTURE_ASSESSMENT.md` (freeze ALL NO)

### ALPHA-007 — Bounded REVISE → Foreman replan

- Runtime: on reviewer REVISE, replan under `Budget.retry` (Foreman pass without second `mob.create`)
- Tests: `tests/test_alpha007_revise_replan.py`
- Assessment: `docs/alpha/ALPHA007_ARCHITECTURE_ASSESSMENT.md` (freeze ALL NO)

### ALPHA-006 — Developer Experience & Configuration Surface Standardization

- `docs/configuration/CONFIGURATION_REFERENCE.md`
- `docs/configuration/CONFIGURATION_EXAMPLES.md`
- Terminology: crew / registry mode / workspace / WarBoss request
- No new config options or runtime changes

### ALPHA-005 — First Provider Certification Campaign

- Packets under `docs/provider/certifications/` for all Experimental crews
- Summary: `docs/provider/ALPHA005_CERTIFICATION_SUMMARY.md`
- Advisory: Remain Experimental (all); **no** classification changes

### ALPHA-004 — Provider Certification Framework & Evidence Standard

- `docs/provider/PROVIDER_CERTIFICATION_STANDARD.md`
- `docs/provider/PROVIDER_CERTIFICATION_CHECKLIST.md`
- `docs/provider/PROVIDER_CERTIFICATION_WORKFLOW.md`
- No provider reclassification; expansion deferred to ALPHA-005

### ALPHA-003 — Alpha Product Entry Policy & Operator Guide

- `docs/alpha/ALPHA_OPERATOR_GUIDE.md`
- `docs/alpha/ALPHA_PRODUCT_ENTRY_POLICY.md` (Supported / Experimental / Unsupported)
- Docs-only quarantine for `opencode-ollama`; no runtime / ADR-VAL-01 changes

### ALPHA-002 — Alpha Entry Framework & Governance Documentation

- `docs/alpha/ALPHA_ENTRY_GUIDE.md`
- `docs/governance/CONTRIBUTION_WORKFLOW.md`
- `docs/ADR/ADR-ALPHA-01-milestone-renumbering.md`
- V2 sequencing: product Alpha Entry → ALPHA-003

### ALPHA-001 — Repository Foundation & Developer Experience

- Git initialized on `main`; expanded `.gitignore`
- Annotated tag `v0.1.0-MVP` (MVP freeze record; no runtime change)
- `CONTRIBUTING.md`, `docs/DEVELOPMENT_SETUP.md`, `docs/repository/*`
- Living-doc consistency pass; Alpha V2 sequencing amended
- Item catalogs: see `docs/alpha/`

---

## [0.1.0-MVP] — 2026-07-31 — MVP Freeze

### Release engineering

- RELEASE-MVP-01: release notes, feature matrix, limitations, architecture summary
- Alpha roadmap, backlog, MVP tag intent documentation
- Project state: **MVP COMPLETE** / **ALPHA PLANNING**

### Certification

- EC-VALIDATION-01 operational certification
- Decision: **READY FOR ALPHA WITH LIMITATIONS**
- Mock pipeline, security, failure injection, stability 20×; live OpenCode multi-crew Job

---

## [0.0.9] — Hardening & validation stack (pre-tag)

### EC-HARDENING-02 / EC-HARDENING-01

- Execution-bound identity (ADR-SEC-01)
- Artifact sandbox + size + duplicates (ADR-SEC-02)
- Budget meters + proposal cap + phase-boundary time (ADR-BUDGET-01)
- Job/Mob lifecycle persist & dissolve (ADR-LIFE-01)
- MEK_COMPLETE bind; remove force_complete (ADR-COMP-01)
- Structured validation confirmation (ADR-VAL-01)

### EC-001B — Semantic validation

- Validation framework, ACP schema, role-aware semantic rules
- Boss Check via framework; structured `reviewer_verdict`

### EC-001A → A.9 — Providers & contracts

- Real provider adapters (OpenCode family, Ollama, Claude, Cursor) — ADR-EC-001A-01
- Characterization EC-001A.5 evidence pack
- Provider Contract PC-1.0 (EC-001A.75)
- Execution Contract XC-1.0 (EC-001A.9)

### Operation WAAAGH / OAT-001

- Architecture operational acceptance; Conditional Freeze
- Residual trust issues fed hardening ADRs

### Adversarial QA

- SYSTEM / STRESS / SECURITY → FINAL_VALIDATION_REPORT
- Critical: identity, path traversal, budgets

---

## [0.0.1] — MVP vertical slice (inception → first demo)

- Constitution, Philosophy, Architecture documentation
- OrkestratorRuntime + ACP + Role Contracts
- Mock-alpha / mock-beta interchangeability proof
- CLI `ork` WarBoss interface + Orky skin
- Foreman → Mob → Meks → Boss Check (text) → persist
- ADR-MVP-01 mock providers; ADR-MVP-02 Foreman naming

---

## Philosophy constants (unchanged through MVP)

- Providers propose; runtime validates; runtime executes
- Provider-agnostic kernel
- Fail closed at trust boundaries

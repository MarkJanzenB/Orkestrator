# CHANGELOG.md

All notable evolution of AgentOS / Orkestrator through **MVP freeze (v0.1.0-MVP)**.

Format: thematic eras (repo historically without continuous semver tags).

---

## [Unreleased]

### Naming

- Operator role renamed **WarBoss → Boss** (CLI/TUI copy, docs, `boss_request` field; reads legacy `warboss_request`)

### Job retry / resume-as-new-Job + UX hotfixes

- `ork bootstrap` / `ork connect --install`: install OpenCode if missing + bind Supported pair
- `ork retry` / `ork resume` (alias): NEW Job from prior request — not mid-flight resume
- TUI `/retry` `/resume` · NL “retry latest” / “try again”
- Failure presenter skips skin boot (“Orkestrator is ready”) — shows real reason
- RichLog: no path-highlight on `/connect`; escape presentation lines
- Mek genre phrase dictionary (web/security/docs/cli) for progress ticker
- **Live Agent log** in chat TUI: streams skin progress while Job runs + stage bar `[■■□□]`
- **Provider-agnostic Connect:** `ork connect [opencode|claude-code|cursor|ollama|…]`
- **Active Mek line:** `(Coder Mek - Claude Code - <id>: building…)` for any crew
- Practice Workshop demoted from production chrome (CI/Advanced only)
- Dev HTML Job test: set `ORKESTRATOR_LIVE_WORKSPACE` (`tests/test_dev_hello_html.py`)
- GitHub docs: `docs/repository/GITHUB.md` — subtitle *Provider-agnostic agent orchestration*
### PRODUCTION-UX-01 + TUI-PRODUCTION-02

- Conversation blocks: Finished / Quality / Created / Saved / Reference / Next (wraps CLI stdout)
- Progress beats (Thinking → Planner → Developer → Reviewer) from skin progress text
- Calmer splash: Workspace · Connected Helper · Runtime Health · Session · Jobs
- Next-action discoverability after doctor / jobs / export / run / connect / errors
- Terminology: Practice Workshop / Connected Helper in chrome; mock ids stay internal
- Converged: `docs/product/PRODUCTION_UX_01_TUI_PRODUCTION_02_CONVERGENCE_REPORT.md`

### PRODUCTION-READINESS-02 + PRODUCT-IDENTITY-01 + TUI-PRODUCTION-01

- Connected Helper via `ork connect` / `/connect` (alias `/live`); persists `helpers.json`
- Bare `ork run` blocked until connect or Practice Workshop
- Practice Workshop intentional (`ork practice` / `/practice`); mock ids hidden from chrome
- Production splash/status: Helper readiness, not development mode
- Converged: `docs/product/PRODUCTION_READINESS_02_CONVERGENCE_REPORT.md`

### PHASE-TRANSITION-01 — Beta Hardening → Production Readiness

- Beta Hardening program formally CLOSED
- Production Readiness phase ACTIVE (operator experience / polish)
- Engineering Canon freeze restated; patch policy HOTFIX / PATCH / POLISH
- Handover: `docs/product/PHASE_TRANSITION_01_HANDOVER.md`

### PRODUCT-TRANSITION-01 — Production-first experience

- Onboarding: doctor first → detect helpers → configure live; Practice Mode is fallback
- Detection-aware `build_onboard_text` (never auto-selects live)
- `ork practice` (alias `ork demo`); demo terminology renamed in living docs/TUI/CLI
- Mocks retained for tests/CI; no silent live auto-default
- Converged: `docs/product/PRODUCT_TRANSITION_01_CONVERGENCE_REPORT.md`

### TUI-UX-001 + ARCH-006 — Conversational TUI

- Intent mapper: NL → CLI (doctor/jobs/crews/export/demo); ambiguous → clarify
- Conversational present_result; `/json` keeps engineering dump
- Slash: /history /workspace /crew /session /settings
- Startup readiness checkmarks + Ready, Boss; status footer (Orkiness Lite)
- Sidebar deferred
- Converged: `docs/product/TUI_UX001_ARCH006_CONVERGENCE_REPORT.md`

### HOTFIX-TUI-001 — Textual worker thread SIGINT

- `cli.main`: install SIGINT handler only on main thread (Textual workers skip)
- Regression: `run_cli(demo)` from ThreadPoolExecutor
- Converged: `docs/product/HOTFIX_TUI_001_CONVERGENCE_REPORT.md`

### Field-test (post ONBOARDING-01) — Chat TUI, live session, branding

- `ork tui` Textual chat skin (optional `[tui]`); `--classic` / fallback REPL
- Session `/live` · `/practice`; one-shot `/live <request>` retained
- Package/CLI brand: Orkestrator (`ork --version` → `Orkestrator 0.1.0`)
- ~~OPEN: Textual live Job crashes~~ → **fixed** HOTFIX-TUI-001
- CTO rollup: `docs/product/CTO_STATUS_REPORT_2026-08-01.md`

### PRODUCT-ONBOARDING-01 + UX-001 — First-time operator experience

- Shared `ork onboard` + TUI `/onboard` (five-minute path)
- README rewritten for operators; journey map under docs/ux/
- Empty-line TUI nudge; empty jobs tip
- Converged: `docs/ux/PRODUCT_ONBOARDING01_UX001_CONVERGENCE_REPORT.md`

### PRODUCT-POLISH-01 + ARCH-005 — Product maturity & UX

- Canonical `docs/product/PRODUCT_PRINCIPLES.md`
- TUI `/onboard` + splash first-run tip; Orkiness Level 2 = Normal
- docs/ux cold-start review; repo map notes product/orkiness/ux (no mass move)
- Converged: `docs/product/PRODUCT_POLISH01_ARCH005_CONVERGENCE_REPORT.md`

### BETA-HARDENING-05 + ARCH-004 — Ops honesty + Orkiness + TUI wireframes

- Malformed retention.json: retention CLI fail-closed (match doctor/gc)
- Orkiness Design System + TUI wireframes under docs/orkiness/
- TUI: /palette + status tip strip (multi-pane still deferred)
- Converged: docs/beta/BETA05_ARCH004_CONVERGENCE_REPORT.md

### BETA-HARDENING-04 + ARCH-003 — Live confidence + Boss TUI skin

- BH-04: live Supported-pair evidence review; operator-loop doc/CLI honesty
- ARCH-003: `ork tui` splash + chat skin drives CLI only (stdlib; no Runtime ownership)
- Converged report: `docs/beta/BETA04_ARCH003_CONVERGENCE_REPORT.md`

### BETA-HARDENING-04 — Live runtime validation & end-to-end confidence

- Reviewed FIELD-TEST-01 + cert live Crew A + workspace live Job evidence
- Doc honesty: retention GC exists; plain result Timeline events / Logbook / ops-loop tips
- `docs/beta/BETA_HARDENING_04_CONVERGENCE_REPORT.md` (superseded for next-step by converged report)

### BETA-HARDENING-03 — Operator experience & CLI ergonomics

- Dual `--registry` / `--workspace` flag order (before or after subcommand)
- Help epilog: Supported-pair recipe, Detected≠selected, crew=helper glossary
- Doctor / crews plain tips; operator guide friction table
- `docs/beta/BETA_HARDENING_03_CONVERGENCE_REPORT.md`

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
- Terminology: crew / registry mode / workspace / Boss request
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
- CLI `ork` Boss interface + Orky skin
- Foreman → Mob → Meks → Boss Check (text) → persist
- ADR-MVP-01 mock providers; ADR-MVP-02 Foreman naming

---

## Philosophy constants (unchanged through MVP)

- Providers propose; runtime validates; runtime executes
- Provider-agnostic kernel
- Fail closed at trust boundaries

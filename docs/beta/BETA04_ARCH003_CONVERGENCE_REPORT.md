# BETA-HARDENING-04 + ARCH-003 — Convergence Report

**Date:** 2026-08-01  
**Status:** COMPLETE — await Independent CTO review  
**Workstreams:** BETA-HARDENING-04 (operator confidence) · ARCH-003 (WarBoss TUI skin)  
**Runtime Freeze:** HELD · **Runtime Authority:** INTACT  
**pytest:** **110 passed**  
**Runtime Impact:** NONE

============================================================

## 1. Executive Summary

Two parallel streams converged without thawing the kernel.

Workstream A (BETA-HARDENING-04) confirmed live Supported-pair confidence from cert + workspace evidence, closed remaining operator-doc drift, and kept the operator loop (jobs / doctor / export / gc) honest.

Workstream B (ARCH-003) shipped `ork tui`: a stdlib splash + chat WarBoss skin that only invokes `orkestrator.cli.main`. Flow is User → TUI → CLI → Runtime → ProviderAdapter → Provider. The TUI never owns Jobs, never commits state, never talks to providers.

CTO assessment: **PASS** (freeze held; presentation-only TUI; confidence increased).

============================================================

## 2. Beta Hardening Findings

| ID | Finding | Class | Disposition |
|----|---------|-------|-------------|
| F01 | Detected ≠ selected | Intentional Design | Kept |
| F02 | Supported-pair command length | Operator Experience | Recipe + `/live` in TUI |
| F03 | Flag-order friction | Operator Experience | BH-03 dual flags re-verified |
| F04 | Doc claimed no retention GC | Documentation Defect | Fixed in BH-04 |
| F05 | Plain result omitted Timeline/Logbook | Documentation Defect / UX | Restored in BH-04 |
| F06 | Live Job 410c49e1 COMPLETED | Intentional Design (success) | Confirms Runtime + Supported pair |
| F07 | FIELD-TEST-02 absent | Engineering Improvement | Optional; not blocking |
| F08 | Mid-adapter hang | Future ADR | Out of scope |
| F09 | Auto provider switching | Rejected | Forbidden |
| F10 | Multi-pane Claude/OpenCode panels | Engineering Improvement | Deferred; chat REPL MVP |

No Runtime Defect found in reviewed live/mock evidence this convergence.

============================================================

## 3. TUI Architecture Assessment

| Question | Answer |
|----------|--------|
| Is TUI a WarBoss Skin? | **YES** |
| Does TUI execute Jobs directly? | **NO** — builds CLI argv only |
| Does TUI own lifecycle / commit state? | **NO** |
| Does TUI bypass ACP / Runtime? | **NO** |
| Does TUI talk to providers? | **NO** — no adapter imports |
| Dependency added? | **NO** — stdlib only |
| Frozen PC/XC/Security touched? | **NO** |

Desired future layout (chat history pane, live timeline pane, helper status pane) is **supported by separation** (presentation vs controller) but **not built** as multi-pane UI yet. MVP is splash → readiness → chat REPL with slash commands. Advanced JSON stays behind `/json on` and CLI `--json`.

Splash: centered Braille artwork + ORK tagline (Runtime owns reality / Workers only propose / Runtime decides) + readiness rows (Workspace, Runtime, Registry, Crew, Provider, Session) via `ork doctor` plain output scrape.

============================================================

## 4. Runtime Assessment

| Surface | Change? |
|---------|---------|
| Runtime Architecture | **NO** |
| Runtime Authority | **INTACT** |
| Provider Contract | **NO** |
| Execution Contract | **NO** |
| Security model | **NO** |
| Semantic validation | **NO** |

Propose → validate → execute → commit unchanged.

============================================================

## 5. Engineering Assessment

- Ponytail: one `tui.py` module; lazy CLI import; no Textual/Rich/curses dependency
- Controller = `parse_line` → argv; execution = `cli.main`
- AST regression proves `tui.py` does not import `runtime` or adapters
- BH-04 honesty patches remain presentation/docs only

============================================================

## 6. Repository Impact

| Path | Role |
|------|------|
| src/orkestrator/tui.py | Splash + chat skin + CLI controller |
| src/orkestrator/cli.py | `ork tui` subcommand |
| tests/test_tui.py | Splash, parse, no-Runtime-import, doctor/quit loop |
| Operator guide / living SoT / changelog | Document skin + converge status |

No package dependency changes. `pyproject.toml` dependencies remain empty.

============================================================

## 7. Documentation Impact

| Doc | Action |
|-----|--------|
| ALPHA_OPERATOR_GUIDE.md | §F Terminal chat skin |
| KNOWN_LIMITATIONS.md | ARCH-003 note; multi-pane deferred |
| PROJECT_STATE / README / plans / roadmap / changelog | Converged milestone |
| Prior BH-04 report | Historical; next-step SoT is this converged report |

============================================================

## 8. Testing Summary

| Suite | Result |
|-------|--------|
| tests/test_tui.py | Splash, parse, import boundary, chat doctor/quit |
| Full pytest -q | **110 passed** |
| Prior BH-01…04 / Alpha suites | Green |

============================================================

## 9. Risks

| Risk | Mitigation |
|------|------------|
| Operators treat TUI as Runtime | Splash + docs: skin drives CLI only |
| Braille art fails on legacy code pages | UTF-8 reconfigure best-effort; tests assert ORK text |
| Chat REPL ≠ full OpenCode-like panels | Documented deferral; no fake multi-pane |
| `/live` fails if OpenCode unhealthy | Fail closed via existing CLI assign rules |

============================================================

## 10. Technical Debt

| Item | Status |
|------|--------|
| Multi-pane TUI (timeline/status columns) | Deferred — needs UX mission, still skin-only |
| Process supervision / hard kill | Future ADR |
| FIELD-TEST-02 formal packet | Optional |
| Doctor readiness scrape vs --json | ponytail ceiling; upgrade if fields expand |
| Heuristic audit redaction | Unchanged |

============================================================

## 11. Convergence Assessment

| Question | Answer |
|----------|--------|
| Streams conflict? | **No** — both presentation/confidence |
| Freeze held? | **Yes** |
| Runtime Authority held? | **Yes** |
| Capability creep? | **No** new orchestration capability |
| Operator confidence up? | **Yes** (live evidence + TUI entry path) |

**CTO assessment: PASS.**

============================================================

## 12. CTO Recommendations

1. Keep TUI as skin-only; never import Runtime into widgets.
2. Keep Detected ≠ selected; no auto OpenCode default.
3. Prefer slash-command expansion over new Job APIs.
4. Multi-pane TUI only under an explicit UX mission (still CLI-backed).

============================================================

## 13. Recommendation for next mission

Prefer one of:

1. Formal FIELD-TEST-02 live soak packet (evidence only), or
2. Skin UX mission: optional multi-pane layout still calling CLI only, or
3. Process-supervision ADR **only** if hung adapters dominate pain.

Do **not** auto-open ALPHA-014 feature expansion or thaw PC/XC.

============================================================

## STOP

Do not open another mission until Independent CTO Review.

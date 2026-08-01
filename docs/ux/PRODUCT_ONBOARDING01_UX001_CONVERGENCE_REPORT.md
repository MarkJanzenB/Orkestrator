# PRODUCT-ONBOARDING-01 + UX-001 — Convergence Report

**Date:** 2026-08-01  
**Status:** COMPLETE — await Independent CTO review  
**Phase:** First-time operator experience  
**Runtime Freeze:** HELD · **Runtime Authority:** NON-NEGOTIABLE  
**pytest:** **119 passed**  
**Runtime Impact:** NONE

============================================================

## 1. Executive Summary

Shifted perspective from engineering maturity to a first-time operator. Delivered a shared five-minute path (`ork onboard` / TUI `/onboard`), a journey map, a README rewritten for operators (architecture demoted below the fold), and small empty-state / empty-line nudges.

No Runtime thaw. No auto live helpers. Five-Minute Rule addressed for practice-mode first Job + export.

CTO assessment: **PASS**.

============================================================

## 2. User Journey Assessment

Journey map: docs/ux/FIRST_TIME_OPERATOR_JOURNEY.md

| Step | Friction | Fix |
|------|----------|-----|
| Install → first command | README led with architecture | Five-minute path first |
| Onboarding only in TUI | CLI users missed tips | `ork onboard` shared copy |
| Where are outputs? | Session tree opaque | Explicit paths in onboard + export step |
| Help discoverability | Empty Enter did nothing | TUI empty-line tip |
| Empty workspace | Weak empty jobs message | Points to demo / run / onboard |

Canonical happy path: install → demo → doctor → run → jobs → export latest.

============================================================

## 3. TUI Assessment

| Item | Result |
|------|--------|
| First impression / splash | Kept; tip emphasizes /onboard |
| /onboard content | Shared ONBOARD_TEXT (five-minute + what Orkestrator is) |
| Empty Enter | Tip: request / onboard / palette / quit |
| Command palette | /palette retained |
| Layering User→TUI→CLI→Runtime | Preserved |
| Multi-pane | Deferred |
| Workspace picker UI | Deferred (CLI --workspace sufficient) |

============================================================

## 4. Product UX Assessment

Principles check:

| Principle | Status |
|-----------|--------|
| Honest defaults | Practice mocks; Detected≠selected explained |
| Progressive disclosure | Five-minute path before architecture |
| Explain magic | PATH detection called out |
| Plain language | Level 1 Lite onboard copy |
| Details on demand | --json / export retained |
| Operator control | No auto-live |
| Runtime owns reality | Stated in onboard + splash |

============================================================

## 5. Orkiness Assessment

| Surface | Level | OK? |
|---------|-------|-----|
| README five-minute path | 1 | Yes |
| ork onboard text | 1 | Yes |
| Splash art | 3 + Canon lines | Yes |
| Errors | 1 | Unchanged |
| New engineering terms | None invented | Yes |

Daily Driver / Longevity / Clarity: pass for shared onboard copy.

============================================================

## 6. Documentation Assessment

| Doc | Action |
|-----|--------|
| README.md | Operator-first rewrite |
| FIRST_TIME_OPERATOR_JOURNEY.md | Created |
| ALPHA_OPERATOR_GUIDE §0 | Five-minute table + output locations |
| PRODUCT_PRINCIPLES | Unchanged (still SoT) |
| Architecture docs | Not required for first Job |

A new operator can be productive from README + `ork onboard` without reading ARCHITECTURE.md.

============================================================

## 7. Engineering Assessment

- Ponytail: one `onboard.py` shared by CLI + TUI; no new deps
- `ork onboard` is presentation-only (prints text; runs no Job)
- Skin empty-jobs tip only

============================================================

## 8. Runtime Impact

**NONE.** Lifecycle, admission, ACP, adapters, session model untouched.

============================================================

## 9. Testing Summary

| Suite | Result |
|-------|--------|
| onboard CLI / TUI / empty jobs / empty-line | Pass |
| Full pytest -q | **119 passed** |

============================================================

## 10. Risks

| Risk | Mitigation |
|------|------------|
| Operators still open ARCHITECTURE first | README demotes it under For engineers |
| Live path still long | Intentional; /live + guide recipe |
| Onboard text drifts | Single module onboard.py |

============================================================

## 11. Technical Debt

| Item | Status |
|------|--------|
| Interactive step-by-step wizard | Deferred |
| Shell completion | Deferred |
| Multi-pane TUI | Deferred |
| Process supervision ADR | Deferred |

============================================================

## 12. Convergence Decisions

### Accepted

- Shared five-minute onboard (CLI + TUI)
- Journey map
- README operator-first
- Empty-line nudge; empty jobs tip
- Operator guide five-minute table

### Modified

- TUI-only onboard → also `ork onboard`

### Rejected

- Runtime/PC/XC/security/session thaw
- Auto provider selection
- Interactive wizard this mission
- Architecture-first README

### Deferred

- PRODUCT-ONBOARDING-02
- Shell completion
- Multi-pane
- Guided live-pair wizard

============================================================

## 13. CTO Recommendations

1. Keep five-minute path as the public front door.
2. Keep Detected ≠ selected honesty.
3. Keep TUI as skin only.
4. Do not open PRODUCT-ONBOARDING-02 until Independent CTO review.

============================================================

## 14. Recommendation for PRODUCT-ONBOARDING-02

Prefer one theme after CTO choice:

1. Optional interactive onboard checklist (still presentation; no Runtime), or
2. Shell completion for `ork` subcommands, or
3. Live-pair guided copy-paste assistant (explicit flags only; no auto-select)

Avoid: feature expansion, provider matrix growth, process kill without ADR.

============================================================

## STOP

Do not begin PRODUCT-ONBOARDING-02.

Await Independent CTO Review.

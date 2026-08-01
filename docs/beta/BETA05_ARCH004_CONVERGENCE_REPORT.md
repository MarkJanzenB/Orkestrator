# BETA-HARDENING-05 + ARCH-004 — Convergence Report

**Date:** 2026-08-01  
**Status:** COMPLETE — await Independent CTO review  
**Workstreams:** A Beta Hardening · B TUI Evolution · C Orkiness Design System · D Product UX  
**Runtime Freeze:** HELD · **Runtime Authority:** NON-NEGOTIABLE  
**pytest:** **114 passed**  
**Runtime Impact:** NONE

============================================================

## 1. Executive Summary

Four parallel streams converged without thawing the kernel.

A — Production confidence: malformed retention.json no longer crashes `ork retention show`; doctor/gc already fail-closed; cancel+export still works when retention is broken.

B — TUI: multi-pane layout not justified yet; delivered wireframes + `/palette` command-palette alias + post-command skin tip strip. Layering User → TUI → CLI → Runtime held.

C — Orkiness Design System: Tiered Terminology (Canon / Labels / Flavor) + Orkiness Levels 0–3 with surface placement and Daily Driver / Longevity / Clarity tests.

D — Cold-start UX review: friction catalogued; no Runtime redesign proposed.

CTO assessment: **PASS**.

============================================================

## 2. Architecture Assessment

| Surface | Change? |
|---------|---------|
| Runtime Architecture | **NO** |
| Runtime Authority | **INTACT** |
| Provider Contract | **NO** |
| Execution Contract | **NO** |
| Security model | **NO** |
| TUI imports Runtime/adapters | **NO** (regression retained) |
| Speculative multi-pane app | **DEFERRED** (wireframes only) |

**Verdict:** ALL NO on frozen surfaces.

============================================================

## 3. Beta Hardening Findings

| ID | Finding | Class | Disposition |
|----|---------|-------|-------------|
| H01 | `ork retention show` raised on corrupt retention.json | Operator Experience / ops honesty | Fixed — catch + exit 1 + tip to doctor |
| H02 | Doctor already flags retention_invalid | Intentional Design (good) | Kept |
| H03 | GC already fail-closed on bad retention | Intentional Design (good) | Kept |
| H04 | Cancel + export latest survives bad retention | Intentional Design (good) | Regression added |
| H05 | Live OpenCode path | Intentional Design | Prior BH-04 evidence still authoritative; no re-soak required |
| H06 | Mid-adapter cancel gap | Future ADR | Deferred |
| H07 | Long-running Job hang | Future ADR | Deferred — cooperative cancel only |
| H08 | Auto provider switch | Rejected | Forbidden |

============================================================

## 4. TUI Assessment

| Item | Decision |
|------|----------|
| Chat REPL MVP | Kept |
| `/palette` | Accepted (alias of `/help`) |
| Status tip strip after CLI calls | Accepted |
| Multi-pane (history/status/helpers/timeline) | Deferred — wireframes in docs/orkiness/TUI_WIREFRAMES.md |
| Textual/curses dependency | Rejected (ponytail) |
| Bypass CLI | Rejected |

Inspiration studied (interaction only): OpenCode, Claude Code, lazygit, k9s, btop, tmux.

============================================================

## 5. Orkiness Assessment

Delivered docs/orkiness/ORKINESS_DESIGN_SYSTEM.md.

| Concept | Result |
|---------|--------|
| Tiered Terminology T0/T1/T2 | Accepted |
| Levels 0 Engineering → 3 WAAAGH | Accepted |
| Default production chrome | Level 1 Lite |
| Splash art | Level 3 art + Level 0 authority lines |
| Errors | Level 1 only |
| Daily Driver / Longevity / Clarity tests | Required for proposals |

No architecture discussion in Orkiness pack (per mission).

============================================================

## 6. Operator Experience Assessment

Cold-start friction (never-seen-Orkestrator lens):

| Area | Friction | Class |
|------|----------|-------|
| Documentation | Retention GC exists but operators may still fear disk growth | Documentation — guide points to retention/gc |
| Terminology | Crew vs provider vs helper | Orkiness T1 label: helper (crew) |
| Navigation | Multi-pane not present | Deferred wireframe |
| Discoverability | Slash commands easy to miss | `/palette` + tip strip |
| Defaults | Mocks while OpenCode on PATH | Intentional Design |
| Onboarding | Long live recipe | `/live` + help recipes |
| Configuration | Corrupt retention.json crashed show | Fixed |
| Copy-paste | Supported pair one-liner | Retained |
| CLI ergonomics | Dual flag order | Retained (BH-03) |
| TUI ergonomics | Chat-only vs assistant panes | Wireframe deferred |

============================================================

## 7. Engineering Assessment

- Ponytail: fail-closed CLI wrap; docs for Orkiness/wireframes; no new deps
- Smallest production-ready fix for H01
- TUI still lazy-imports CLI only

============================================================

## 8. Repository Impact

| Path | Role |
|------|------|
| src/orkestrator/cli.py | retention show/set fail-closed |
| src/orkestrator/tui.py | /palette + tip strip |
| tests/test_beta_hardening_05.py | malformed retention + cancel/export combo |
| tests/test_tui.py | /palette parse |
| docs/orkiness/* | Design system + wireframes |
| Living SoT / changelog / limitations / operator guide | Updated |

============================================================

## 9. Runtime Impact

**NONE.** Job lifecycle, admission, ACP, adapters unchanged.

============================================================

## 10. Documentation Impact

| Doc | Action |
|-----|--------|
| ORKINESS_DESIGN_SYSTEM.md | Created |
| TUI_WIREFRAMES.md | Created |
| ALPHA_OPERATOR_GUIDE.md | Orkiness + palette links |
| Living SoT / README / plans | BH-05 + ARCH-004 |
| Prior BH-04/ARCH-003 reports | Historical |

============================================================

## 11. Testing Summary

| Suite | Result |
|-------|--------|
| test_beta_hardening_05.py | Malformed retention + cancel/export |
| test_tui.py | Palette + prior skin tests |
| Full pytest -q | **114 passed** |

============================================================

## 12. Risk Assessment

| Risk | Mitigation |
|------|------------|
| Operators edit retention.json by hand | Doctor + retention CLI now both fail closed |
| WAAAGH flavor leaks into errors | Orkiness rule: errors Level 1 only |
| Multi-pane mission balloons deps | Wireframes first; stdlib skin until CTO orders otherwise |

============================================================

## 13. Technical Debt

| Item | Status |
|------|--------|
| Multi-pane TUI implementation | Deferred |
| Process supervision ADR | Deferred |
| FIELD-TEST-02 formal packet | Optional |
| Doctor readiness scrape in TUI | Ponytail ceiling |
| Dual ADR trees | Historical |

============================================================

## 14. Convergence Decisions

### Accepted

- Retention CLI fail-closed on malformed config
- Orkiness Tiered Terminology + Levels 0–3
- TUI `/palette` + tip strip
- TUI wireframes document
- BH-05 regression tests

### Modified

- Multi-pane TUI goal → wireframes this mission (not implementation)

### Rejected

- Runtime/PC/XC/security thaw
- Auto provider selection
- New TUI framework dependency
- Flavor Text on hard errors

### Deferred

- Multi-pane curses/Textual layout
- Process hard-kill ADR
- FIELD-TEST-02 in-repo packet
- Level 2/3 optional skin packs beyond splash art

============================================================

## 15. Recommendations

1. Keep default chrome at Orkiness Level 1.
2. Keep TUI → CLI → Runtime layering absolute.
3. Prefer wireframe-approved pane work under an explicit UX mission.
4. Do not auto-open ALPHA-014.

============================================================

## 16. Next Mission Recommendation

Prefer one of:

1. UX mission: implement wireframed panes still CLI-backed (stdlib or CTO-approved dep), or
2. FIELD-TEST-02 live soak evidence packet, or
3. Process-supervision ADR only if hung adapters dominate.

============================================================

## STOP

Do not open another mission until Independent CTO Review.

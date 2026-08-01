# TUI-UX-001 + ARCH-006 — Convergence Report

**Date:** 2026-08-01  
**Status:** COMPLETE — await Independent CTO review  
**Classification:** Product UX + Presentation Architecture  
**Runtime Impact:** NONE  
**Runtime Freeze:** HELD · **Runtime Authority:** NON-NEGOTIABLE  
**pytest:** **133 passed**

============================================================

## Executive Summary

Orkestrator TUI is now a **conversational operator interface**: natural language and slash shortcuts translate to CLI argv; CLI results are presented as Lite conversational blocks. Execution still flows exclusively through `cli.main()`. Runtime, PC, XC, and adapters are untouched.

First-time operators get splash → readiness checkmarks → `Ready, WarBoss.` → chat. Engineers still see `[→ ork …]` and can open `/json` for engineering dumps.

**Sidebar deferred** (Recent Jobs/Sessions/Exports) — no architecture compromise.

============================================================

## Interaction Architecture Assessment

```text
Operator
    ↓
Intent Translation (tui_intent / parse_line)
    ↓
CLI (cli.main via run_cli)
    ↓
Runtime
    ↓
CLI Result (stdout/stderr)
    ↓
Conversational Response (present_result)
```

| Rule | Status |
|------|--------|
| TUI never executes Jobs | **Held** |
| TUI never owns Runtime state | **Held** |
| TUI never talks to providers | **Held** |
| TUI never imports Runtime | **Held** (ast tests) |
| TUI never bypasses cli.main | **Held** |
| One execution path | **Held** |

============================================================

## User Experience Assessment

| Surface | Result |
|---------|--------|
| Startup | Splash + ✓ readiness + Ready, WarBoss — no menu |
| Natural language | health check → doctor; show jobs → jobs; show helpers → crews; export/reports → export latest |
| Job requests | Unmatched NL still → `ork run` (practice or LIVE) |
| Ambiguous verbs | Clarify prompt — never guess |
| Slash commands | Extended: /history /workspace /crew /session /settings (+ existing) |
| Presentation | Conversational frames; `/json` keeps raw engineering |
| Status bar | Workspace · Runtime · Jobs · Mode · Orkiness Lite |
| History | Append-only RichLog / REPL transcript — no full redraw |
| Orkiness | Lite default; humor does not hide fail reasons |

============================================================

## Engineering Assessment

| Surface | Change? |
|---------|---------|
| Runtime Architecture | **NO** |
| Provider Contract | **NO** |
| Execution Contract | **NO** |
| Semantic Validation | **NO** |
| Security / Hardening | **NO** |
| Runtime Authority | **INTACT** |

New presentation module: `src/orkestrator/tui_intent.py` (intent + present + status helpers).  
Updated: `tui.py`, `tui_chat.py`, wireframes, tests.

============================================================

## Repository Impact

| Path | Role |
|------|------|
| `src/orkestrator/tui_intent.py` | Intent mapper + conversational presenter |
| `src/orkestrator/tui.py` | Classic REPL + shared parse/run_cli |
| `src/orkestrator/tui_chat.py` | Textual chat skin |
| `tests/test_tui_ux_001.py` | NL → CLI, present, no Runtime imports |
| `docs/orkiness/TUI_WIREFRAMES.md` | Updated conversational MVP |
| This report | Convergence |

============================================================

## Testing Summary

| Check | Result |
|-------|--------|
| NL → CLI mapping | Pass |
| Slash shortcuts | Pass |
| Job NL still runs | Pass |
| Clarify on ambiguous | Pass |
| No Runtime/adapter imports in TUI modules | Pass |
| Conversational doctor/error present | Pass |
| Classic NL doctor path | Pass |
| Full suite | **133 passed** |

============================================================

## Risk Assessment

| Risk | Mitigation |
|------|------------|
| Ops phrase steals Job wording | Patterns exclude build/create; unmatched → run |
| Over-eager intent | Ambiguous short verbs → clarify |
| Presentation drifts from CLI truth | Always show `[→ ork …]`; `/json` for dump |
| Intent regex maintenance | Small phrase table; expand only when field-tested |

============================================================

## Technical Debt

| Item | Note |
|------|------|
| Sidebar | Deferred — YAGNI until CTO asks |
| Persistent settings | Session-only `/live` `/json` (documented) |
| Off-main SIGINT | HOTFIX-TUI-001 ceiling unchanged |
| `# ponytail:` doctor scrape | Regex on plain skin; upgrade if doctor JSON used for status |

============================================================

## Recommendations

1. Field-test: `ork tui` → health check → show jobs → describe practice Job.
2. Expand intent phrases only from real operator phrasing (no speculative NLP).
3. Sidebar only if operators demand glanceable lists without leaving chat.
4. Do not thaw Runtime for chat features.

============================================================

## STOP

Mission complete. No Runtime redesign. No parallel execution paths.

**Await Independent CTO Review.**

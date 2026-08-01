# PRODUCT-TRANSITION-01 — Convergence Report

**Date:** 2026-08-01  
**Status:** COMPLETE — await Independent CTO review  
**Classification:** Product UX + Operator Experience  
**Runtime Impact:** NONE  
**Runtime Freeze:** HELD · **Runtime Authority:** NON-NEGOTIABLE  
**pytest:** **136 passed**

============================================================

## Executive Summary

Orkestrator presentation is now **production-first**. First-time operators are guided: install → `ork doctor` → helper detection → configure real helpers → first live Job. **Practice Mode** (`ork practice`, alias `ork demo`) is a labeled fallback when no supported helpers are detected (or for offline/CI/tests). Onboarding text **branches on detection** without ever auto-selecting live crews.

Runtime, Provider Contract, Execution Contract, and adapters are untouched. Mock providers remain.

============================================================

## Architecture Assessment

| Surface | Change? | Notes |
|---------|---------|-------|
| Runtime Architecture | **NO** | Untouched |
| Provider Contract (PC-1.0) | **NO** | Untouched |
| Execution Contract (XC-1.0) | **NO** | Untouched |
| Runtime Authority | **INTACT** | Presentation only |
| Provider adapters | **NO** | Mocks preserved |
| Alternate execution paths | **NO** | Still `cli.main` only |
| Silent live auto-default | **REJECTED** | Detected ≠ selected held |

**Layering held:** User → TUI → CLI → Runtime → Adapter → Provider

============================================================

## Product Transition Assessment

| Objective | Result |
|-----------|--------|
| Remove Demo as primary onboarding | **Done** — doctor-first path |
| Doctor as recommended first command | **Done** — README, onboard, help, journey |
| Detect installed helpers during onboard | **Done** — `helpers_detected()` via doctor report |
| Guide toward configuring real helpers | **Done** — Supported-pair + `/live` when detected |
| Practice Mode only when no helpers | **Done** — branch recommends practice when undetected; still available when detected as offline option |
| Rename Demo → Practice Mode | **Done** in living product surfaces; `demo` alias kept |
| Preserve mocks for tests/dev | **Done** |

============================================================

## User Experience Assessment

Desired flow:

```text
Install → Doctor → Helper detection → Workspace confirmation
  → Configure helpers → Run first real Job → Conversation
```

| Touchpoint | Behavior |
|------------|----------|
| README | Production-first commands; Practice Mode section secondary |
| `ork onboard` / TUI `/onboard` | Same `build_onboard_text(workspace)` — live vs practice branch |
| TUI splash | Tip depends on helper detection; never auto `/live` |
| Empty jobs | Points to doctor / crews / practice |
| Doctor skin | Next: crews → select helpers; no helpers → practice |
| Conversation | Unchanged TUI-UX-001 translator over CLI |

Demo does not appear in the primary journey unless the operator asks for Practice Mode / uses the `demo` alias.

============================================================

## Documentation Assessment

| Doc | Update |
|-----|--------|
| README | Production-first |
| Operator Guide §0 / workflow | Doctor-first; Practice fallback |
| Product Principles | Production-first + honest defaults |
| Journey map / Cold start | Superseded demo-first |
| Config reference / examples | `ork practice` |
| Packaging / Development / Contributing | Practice Mode smoke |
| Historical convergence reports | Left as history |

============================================================

## Engineering Assessment

| Check | Result |
|-------|--------|
| Mock providers available | **Yes** |
| `ork practice` / alias `ork demo` | **Yes** — same mock Job path |
| Testing workflow | Unchanged — mocks + pytest |
| CI | Unaffected (presentation/docs + onboard branch) |
| Runtime imports in TUI | Still forbidden |

============================================================

## Repository Impact

| Path | Role |
|------|------|
| `src/orkestrator/onboard.py` | Dynamic `build_onboard_text` / `helpers_detected` |
| `src/orkestrator/cli.py` | `practice` (+ `demo` alias); onboard uses builder |
| `src/orkestrator/tui.py` / `tui_chat.py` | Splash + `/onboard` detection-aware |
| `src/orkestrator/skin.py` | Doctor/jobs tips |
| Living docs listed above | Terminology + path |
| `tests/test_tui.py` | Branch + production onboard asserts |

============================================================

## Testing Summary

| Proof | Status |
|-------|--------|
| Production onboard copy | Pass |
| Helper detection branch (live vs practice) | Pass |
| Practice Mode Job + `demo` alias | Pass |
| Doctor-first docs/commands | Pass (manual + copy asserts) |
| Mock workflow preserved | Pass |
| Full regression | **136 passed** |

============================================================

## Risk Assessment

| Risk | Mitigation |
|------|------------|
| Operators still think bare `ork run` is “production” | Principles + honest defaults table; Detected ≠ selected |
| Detection false negative | Practice branch; re-run doctor after install |
| Detection false positive | Still requires explicit `/live` or flags |
| Alias `demo` confuses | Help says Practice Mode; alias for scripts/tests only |

============================================================

## Technical Debt

| Item | Note |
|------|------|
| Detection = OpenCode on PATH only | Supported-pair signal; richer multi-helper probe later if needed |
| Historical docs still say `ork demo` | Acceptable archive |
| `# ponytail:` | No session auto-`/live` when detected — upgrade only with CTO order |

============================================================

## Production Readiness Review

### What still feels like a prototype?

- Bare `ork run` without role flags still uses mocks (safe, but easy to misread as “prod default”).
- Live setup still requires a long Supported-pair command or remembering `/live`.
- No guided multi-step wizard UI — onboard is text, not an interactive installer.
- Optional Textual TUI and classic REPL still feel like two skins.
- Working tree remains uncommitted / untagged beyond `v0.1.0-MVP`.

### What now feels production-ready?

- First commands and docs lead with **doctor** and **real helpers**.
- Practice Mode is explicitly a **fallback**, not the hero path.
- Detection-aware onboard without silent mode switching.
- Conversational TUI still routes through CLI → Runtime (Authority intact).
- Engineering honesty (Detected ≠ selected, `/json`) preserved.

### Remaining friction before a v1 release

1. Field-test live Job after `/live` on a clean machine.
2. Commit / release hygiene for the product-transition tree.
3. Optional: shorter “live recipe” card in TUI after detection (still explicit confirm).
4. Optional: expand helper detection beyond OpenCode PATH.
5. Do **not** thaw Runtime for polish.

============================================================

## Recommendations

1. Approve production-first presentation; keep Detected ≠ selected.
2. Operator field-test: install → doctor → onboard branch → `/live` → Job.
3. Next mission only after CTO review (do not invent PRODUCT-TRANSITION-02 here).
4. Prefer commit/split of dirty tree before v1 packaging.

============================================================

## Convergence Decisions

| Decision | Outcome |
|----------|---------|
| Primary journey | Production (doctor → detect → configure → run) |
| Practice Mode | Fallback / learning / CI — not primary |
| `ork demo` | Alias of `ork practice` only |
| Auto-select live helpers | **Forbidden** |
| Runtime / PC / XC | **Frozen** |

============================================================

## STOP

Mission complete. No further mission opened.

**Await Independent CTO Review.**

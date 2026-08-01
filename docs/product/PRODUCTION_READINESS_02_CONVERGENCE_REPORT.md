# PRODUCTION-READINESS-02 + PRODUCT-IDENTITY-01 + TUI-PRODUCTION-01 — Convergence Report

**Date:** 2026-08-01  
**Status:** COMPLETE — await Independent CTO review  
**Classification:** Product Convergence · Production Readiness  
**Runtime Impact:** NONE  
**Runtime Freeze:** HELD · **Runtime Authority:** NON-NEGOTIABLE  
**pytest:** **138 passed**  
**Team:** 4 workstreams (Identity/Docs · Helper selection · TUI/CLI · Engineering Guard)

============================================================

## Executive Summary

Orkestrator’s primary operator experience is now a production orchestration platform:

Install → Doctor → Detect Helpers → Connect Helper → Conversation

Practice Workshop is an intentional fallback. Internal crew ids (mock-alpha / mock-beta) stay in adapters and Runtime defaults for tests; they are no longer the product identity.

Connected Helper persists in `helpers.json` only after an explicit `ork connect` / TUI `/connect` (alias `/live`). Detected ≠ Selected is preserved. No silent auto-selection. Runtime, PC, XC, ACP, adapters unchanged.

============================================================

## Architecture Assessment

| Surface | Change? |
|---------|---------|
| Runtime Architecture | **NO** |
| Provider Contract | **NO** |
| Execution Contract | **NO** |
| Runtime Authority | **INTACT** |
| ACP / Semantic Validation | **NO** |
| Provider Adapters | **NO** (mocks retained) |
| Job lifecycle | **NO** |
| CLI single execution path | **YES** — still only `cli.main` |
| TUI → CLI → Runtime | **HELD** |
| Silent auto-select | **REJECTED** |

============================================================

## Implementation Summary

------------------------------------------------------------
Workstream A — Product Identity
------------------------------------------------------------

- Operator chrome uses Connected Helper / No Helper Configured / Practice Workshop
- Skin/crews/doctor/jobs tips no longer advertise mock-alpha as the product default
- Engineering names remain in adapters, Runtime constructor defaults, `--json`, tests

------------------------------------------------------------
Workstream B — Production Crew Selection
------------------------------------------------------------

- New `src/orkestrator/helpers.py` — `helpers.json` load/save
- `ork connect` persists Supported OpenCode pair
- `ork connect --show` / `--clear`
- `ork practice` enables Practice Workshop selection then runs offline Job
- Bare `ork run` without selection or role flags → exit 2 + Connect / Practice guidance
- Explicit `--foreman/…` still works (engineering / scripts)

------------------------------------------------------------
Workstream C — TUI Production Experience
------------------------------------------------------------

- Splash: Workshop Check + Helper status answers “Am I ready to work?”
- Status footer shows Helper label (not mock ids)
- `/connect` (alias `/live`) · `/practice` → Practice Workshop
- Natural language still maps to CLI argv

------------------------------------------------------------
Workstream D — Practice Workshop
------------------------------------------------------------

- Intentional via `ork practice` / `/practice`
- Not the front-page identity
- Mocks retained for CI/tests/offline

------------------------------------------------------------
Workstream E — CLI UX
------------------------------------------------------------

- `/connect` primary; `/live` alias
- `ork connect` command
- Help epilog production-first

------------------------------------------------------------
Workstream F — Documentation
------------------------------------------------------------

- README, Operator Guide, Journey, Cold Start, Principles, Config reference/examples
- Production path canonical; Practice Workshop secondary

------------------------------------------------------------
Workstream G — Engineering Guard
------------------------------------------------------------

- AST: TUI/helpers modules do not import Runtime/adapters
- Full regression green
- Layering verified

============================================================

## Operator Experience Assessment

| Question | Answer |
|----------|--------|
| What helper is connected? | Splash + status + `ork connect --show` |
| Need configuring? | No Helper Configured until connect/practice |
| How to connect? | `ork connect` / `/connect` |
| How to begin? | Describe a Job after connect (or practice) |
| See mock-alpha? | Not in default chrome |

============================================================

## TUI Assessment

| Item | Result |
|------|--------|
| Startup | Splash → readiness → Helper → conversation |
| /connect | Persists Connected Helper |
| /live | Alias of /connect |
| /practice | Practice Workshop |
| NL → CLI | Held |
| Runtime imports | None |

============================================================

## CLI Assessment

| Command | Role |
|---------|------|
| `ork doctor` | First readiness |
| `ork connect` | Persist Connected Helper |
| `ork run` | Uses helpers.json or explicit flags; blocks if none |
| `ork practice` | Workshop Job + persist practice |
| Role flags | Still available; win for that Job |

============================================================

## Documentation Assessment

Living operator docs updated to Connect Helper workflow. Historical Beta reports left as archive.

============================================================

## Engineering Assessment

| Check | Result |
|-------|--------|
| Mock providers available | **Yes** |
| CI / pytest | **138 passed** |
| Duplicate orchestration | **No** |
| helpers.json presentation-only | **Yes** |

============================================================

## Testing Summary

| Proof | Status |
|-------|--------|
| connect persists | Pass |
| run blocked without helper | Pass |
| practice / demo alias | Pass |
| /connect / /live alias | Pass |
| No Runtime imports in TUI/helpers | Pass |
| Full suite | **138 passed** |

============================================================

## Repository Impact

| Path | Role |
|------|------|
| `src/orkestrator/helpers.py` | Connected Helper persistence |
| `src/orkestrator/cli.py` | connect / run resolution / practice |
| `src/orkestrator/tui*.py` / `onboard.py` / `skin.py` | Production chrome |
| Operator docs | Connect Helper path |
| `tests/test_tui.py` / plain CLI | New asserts |

============================================================

## Runtime Impact

**NONE.** Runtime module unchanged. Crew ids for mocks remain internal defaults for tests and explicit flags.

============================================================

## Risk Assessment

| Risk | Mitigation |
|------|------------|
| Scripts relying on bare `ork run` mocks | Exit 2 + message; use `ork practice` or role flags |
| `/live` muscle memory | Alias preserved |
| helpers.json corruption | Fail closed with error; doctor path separate |

============================================================

## Technical Debt

| Item | Note |
|------|------|
| Only OpenCode Supported pair via `ork connect` | Expand crews when certified |
| `# ponytail:` | helpers.json is workspace-local; per-user global config if multi-workspace friction appears |
| Docs agent vs code | Config table aligned: No Helper Configured blocks run |

============================================================

## Recommendations

1. Approve product identity (Connected Helper / Practice Workshop).
2. Field-test: doctor → connect → run / tui conversation.
3. Do not reopen Beta Hardening.
4. Next polish only after CTO assignment.

============================================================

## STOP

Mission complete. No further mission opened.

**Await Independent CTO Review.**

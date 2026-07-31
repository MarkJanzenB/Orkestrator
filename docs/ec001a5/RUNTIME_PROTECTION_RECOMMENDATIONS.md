# RUNTIME_PROTECTION_RECOMMENDATIONS.md

Evidence-based recommendations for **future** work (EC-001B / small adapter ADRs).  
**Not implemented in EC-001A.5.** No kernel redesign in this mission.

| # | Recommendation | Evidence | Layer | Priority |
|---|----------------|----------|-------|----------|
| R1 | Keep brace-aware JSON extract; add golden tests for nested fences | F5/F8 EC-001A | Adapter parse | Done-ish; keep tests |
| R2 | Keep contract-aware `failure_result` (no developer escalate) | F7 | Adapter | Done; don’t regress |
| R3 | `health()` should probe **usable model**, not only binary | F2 `opencode-ollama` | Adapter | High |
| R4 | Hard per-call timeout always (no hang past N seconds) | F11 harness hang | Adapter | High |
| R5 | Optional 1-shot retry on timeout/malformed under Job retry budget | F4; no auto-retry today | Runtime ADR | Medium |
| R6 | Score escalate-only + error notes as Mek failure consistently | Ollama foreman ok_raw quirk | Adapter/runtime | Medium |
| R7 | Canary probe before assigning flaky local crews (ollama) | F3/F4 | Runtime config | Medium |
| R8 | Schema-validate ACP `type` + required payload keys before admit | F9 gap | Runtime/EC-001B | High for B |
| R9 | Structured reviewer verdict (ADR-VAL-01) | Weak Boss Check | Runtime/EC-001B | High for B |
| R10 | Traffic proxy pattern required for `--traffic` | EC-001A empty log bug | Adapter | Done |
| R11 | Do not enable OpenRouter/Claude/Cursor in default maps until health green | Skipped crews | CLI defaults | High |
| R12 | Document max recommended prompt size for local models | Ollama timeouts | Ops docs | Low |

## Explicit non-recommendations (from evidence)

- **Do not** add developer `escalate` to contracts just to make adapters convenient — hides failures.
- **Do not** redesign ACP message taxonomy for EC-001B — extend validation on existing types.
- **Do not** treat mock-green or escalate-green as product success.

## Enough for EC-001B?

**Yes, conditionally:** OpenCode envelope behavior + failure catalog are sufficient to **design** semantic/schema validation.  
**No live Claude/Cursor/OpenRouter traces** on this host — designs must allow provider-specific parsers without kernel forks, and re-characterize when keys appear.

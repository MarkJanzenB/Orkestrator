# PROVIDER_CHARACTERIZATION.md

**Mission:** EC-001A.5  
**Date:** 2026-07-31  
**Raw data:** `docs/ec001a5/characterization_raw.json`  
**Historical:** `docs/ec001a/ACP_TRAFFIC_REFERENCE.md`, Job `b14e6a94-…`

## Method

- Harness: `docs/ec001a5/_characterize.py` (+ `_finalize_raw.py` after Ollama hang)
- Per healthy crew: Foreman / Planner / Developer / Reviewer × 2 trials (OpenCode family)
- `opencode-ollama`: 1 trial/role (expect config failure)
- Ollama: log trials + 45s finalize retries after harness hang
- **Success definition (productive):** Mek needs `artifact` + `mek.complete`; HTTP errors / escalate-only / malformed ≠ success (even if naive harness `ok_raw` was true)
- Unavailable crews: health probe only; skip with reason

## Inventory

| Crew | Healthy at finalize | Characterized? | Skip / notes |
|------|---------------------|----------------|--------------|
| opencode | Yes | Yes (8/8 productive) | Free OpenCode model path |
| opencode-alt | Yes | Yes (8/8 productive) | Alternate OpenCode model |
| opencode-ollama | Yes (binary) | Yes (0/4 productive) | Model not in OpenCode registry |
| ollama | **No** at finalize | Partial (0/8 productive in this mission) | Was reachable mid-run then HTTP 500 / later unhealthy; EC-001A short PONG previously OK |
| opencode-openrouter | No | Skipped | `OPENROUTER_API_KEY` absent |
| opencode-openai | No | Skipped | Key missing/dummy |
| claude-code | No | Skipped | `ANTHROPIC_API_KEY` absent |
| cursor | No | Skipped | `CURSOR_API_KEY` / SDK absent |

## Per-provider characterization

### opencode

- **Startup / health:** ~instant; healthy
- **Behavior:** Stable ACP JSON envelopes across all four roles
- **Latency:** avg **9.5s**, p50 **8.6s**, max **15.5s** (planner)
- **Success rate:** **100%** (8/8)
- **Nested fences:** Seen in EC-001A developer artifact bodies; brace parser recovers
- **Tokens:** OpenCode NDJSON sometimes reports token fields on CLI smoke; not systematically captured in harness AdapterResult
- **Stable task size:** Small greet-style tasks reliable; EC-001A full Mob Job completed

### opencode-alt

- Same CLI stack, different model id
- Latency avg **9.2s**, p50 **8.7s**, max **12.0s**
- Success **100%** (8/8)
- Interchangeable with `opencode` at AgentOS routing layer

### opencode-ollama

- Health true (OpenCode binary present) but **all role trials failed** (~3s)
- Failure modes: `provider_failure` / `missing_mek_complete` (error path, no usable envelope)
- Root cause class: **model_not_found / backend misconfig** (EC-001A: `ProviderModelNotFoundError`)

### ollama (direct HTTP)

- EC-001A: short generate PONG OK; long ACP prompts timed out (~180s+)
- EC-001A.5: mid-run HTTP **500**; finalize: `health()==false`; all 8 trials **non-productive**
- Latency on failures: 2s (fast fail) to **59s** (slow 500)
- **Do not treat as production-ready Crew** until health+JSON ACP stable

### claude-code / cursor / openrouter / openai-via-opencode

- Not runnable on this host without credentials
- Adapters present; characterization = **blocked**, not **failed-at-work**

## Contract compliance (observed)

- OpenCode crews: proposals stayed within role allow-lists in successful trials
- EC-001A defect evidence: adapter once emitted `escalate` for **developer** → runtime correctly rejected (`contract developer forbids escalate`)
- Mitigation already in adapters: `failure_result()` respects contracts

## Limits / caveats

- Sample size small (n=2/role) — rates are indicative, not CI-grade SLOs
- Harness hang on Ollama planner#2 required kill + finalize pass
- Token/memory ceilings not metered from AdapterResult (provider telemetry incomplete)
- Markdown corruption rate: not counted as separate metric each trial; nested-fence class documented from EC-001A + parser fix

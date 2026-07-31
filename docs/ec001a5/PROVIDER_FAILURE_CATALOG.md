# PROVIDER_FAILURE_CATALOG.md

Every failure class observed in EC-001A and EC-001A.5.

| ID | Class | Where seen | Root cause | Freq (A.5 raw) | Recovery | Recommended runtime mitigation |
|----|-------|------------|------------|----------------|----------|--------------------------------|
| F1 | `provider_auth_or_network` | Claude (`ConnectionRefused`); OpenAI 401 dummy key | Missing/invalid credentials or API down | Skipped crews | Supply keys / fix network | Keep `health()` false; fail assign early |
| F2 | `model_not_found` | `opencode-ollama` | OpenCode lacks `ollama/<model>` | 4/4 opencode-ollama fails | Configure OpenCode models or disable crew | Tighten `health()` to probe model list, not binary only |
| F3 | `provider_failure` (HTTP 500) | `ollama` mid A.5 | Ollama server error / instability | 7 classified provider_failure on ollama | Restart Ollama; backoff | Treat non-2xx as failure; optional retry budget |
| F4 | `timeout` | EC-001A ollama long ACP | Large prompt + slow local model | 0 in finalize; historically yes | Raise timeout / smaller model / shorter prompt | Soft time budget per Mek; mark Mek failed |
| F5 | `malformed_json` | EC-001A OpenCode developer nested fences | Regex fence parse truncated at inner ``` | Fixed in parse.py; 0 in A.5 OpenCode | Brace-aware extract | Keep brace parser; log `provider.malformed` |
| F6 | `missing_mek_complete` | Ollama/OpenCode-ollama error paths; pre-normalize EC-001A | Error notes or incomplete envelope | 1 ollama + 3 opencode-ollama | Normalize when artifact fields present; else fail Job | Adapter normalize + runtime require complete |
| F7 | `unexpected_escalation_or_contract` | EC-001A developer escalate | Adapter used escalate; contract forbids | 0 in A.5 after fix | `failure_result()` | Do not widen developer escalate without ADR |
| F8 | `markdown_fence_corruption` | Nested ``` in artifact_body | Provider writes fenced code inside JSON string | Intermittent OpenCode | Brace parse | Document; optional strip in EC-001B |
| F9 | `hallucinated_ACP` | Not cleanly isolated in A.5 | N/A this sample | 0 confirmed | — | Schema validate types in EC-001B |
| F10 | `invalid_role` / spoof | Hardening tests / SEC-01 | Provider claim ignored | 0 in A.5 live | Runtime binds expected_role | Keep SEC-01 |
| F11 | `provider_crash` | Harness process hang on ollama | urllib hang beyond expectation | 1 ops incident (kill PID) | Kill + shorter timeout | Hard timeout always; no unbounded wait |
| F12 | `health_false_positive` | `opencode-ollama` healthy but unusable | health checks binary only | Structural | Probe model | Improve health semantics (adapter-only) |

## Frequency snapshot (A.5 trials, n=28)

| Class | Count |
|-------|------:|
| (success / no class) | 16 |
| provider_failure | 8 |
| missing_mek_complete | 4 |
| timeout | 0 (finalize) |

## Notes

- Catalog merges **empirical A.5** with **EC-001A traffic reference** so EC-001B sees the full set.
- “Hallucinated ACP” needs schema-level detection — deferred to EC-001B design, not implemented here.

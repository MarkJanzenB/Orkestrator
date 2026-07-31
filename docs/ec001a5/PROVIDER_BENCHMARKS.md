# PROVIDER_BENCHMARKS.md

**Source:** `characterization_raw.json` benchmarks (+ EC-001A Job wall times qualitative)

## Summary table (productive success)

| Crew | n | Success | Fail | Latency avg (s) | p50 | min | max | Timeouts |
|------|---|--------:|-----:|----------------:|----:|----:|----:|---------:|
| opencode | 8 | 100% | 0% | 9.527 | 8.582 | 7.112 | 15.496 | 0 |
| opencode-alt | 8 | 100% | 0% | 9.202 | 8.682 | 7.045 | 12.046 | 0 |
| opencode-ollama | 4 | 0% | 100% | 2.938 | 2.925 | 2.806 | 3.097 | 0 |
| ollama | 8 | 0% | 100% | 19.141 | 2.042 | 2.003 | 59.157 | 0* |

\*No classified `timeout` in finalize set; EC-001A separately observed ~180s urllib timeouts on long prompts.

## Health probe latency (finalize pass)

From raw `crews.*.health_latency_s` (order of milliseconds when binary/HTTP responds).

## Startup vs completion

| Phase | OpenCode family | Ollama (when broken) |
|-------|-----------------|----------------------|
| Health check | <0.1s typical | fail fast when down |
| Role completion | ~7–15s | 2s error or 27–59s 500 |

## EC-001A full Job (reference, not harness)

- Multi-crew Job `b14e6a94-…` completed with opencode + opencode-alt
- End-to-end wall clock dominated by 4 sequential provider calls (~tens of seconds)

## Retry frequency

- Runtime: **no automatic provider retry** on malformed/timeout (MVP)
- Operator retries only (this mission’s re-runs)

## Metrics not available / not measured cleanly

| Metric | Status |
|--------|--------|
| Token usage | Partial on OpenCode CLI JSON events; not aggregated in harness |
| Memory/context limits | Not observed as hard failures on tiny tasks |
| Max stable task size | Only small greet tasks exercised systematically |
| Parser recovery success | Qual: nested-fence case recovered after brace parser (EC-001A) |
| JSON validity rate | Implicit in productive success for OpenCode (100%); Ollama errors rarely yielded valid envelopes |

## Ranking (this host, tiny ACP tasks)

1. **opencode / opencode-alt** — production candidates for AgentOS Crew roles  
2. **opencode-ollama** — integrated, unusable until model registry fixed  
3. **ollama direct** — currently unreliable (500 / unhealthy)  
4. **claude / cursor / openrouter / openai** — not evaluated (auth)

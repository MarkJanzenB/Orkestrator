# MVP Limitations

**Version:** v0.1.0-MVP  
**Canonical live list also:** `docs/KNOWN_LIMITATIONS.md`, `docs/validation/KNOWN_LIMITATIONS_UPDATED.md`

These limitations are **accepted** for the MVP freeze. They are tracked in `BACKLOG.md` / `ALPHA_ROADMAP.md` — not silent debt.

## Trust & validation

| Limitation | Impact |
|------------|--------|
| Text Boss Check fallback if structured `verdict` omitted | Residual spoof class |
| Semantic rules evidence-based but not exhaustive product policy | Edge ACP payloads may only get structural checks |
| Permissions = contract allow-lists, not OS sandbox | Malicious local process still host-trusted |

## Budgets & reliability

| Limitation | Impact |
|------------|--------|
| Time budget phase-boundary only | Stuck adapter not preempted mid-call |
| Token meters = UTF-8 byte proxy | Not provider tokenizer truth |
| Cost budget deferred | No dollar metering |
| Fail-fast single Job; no queue | First AdmissionError aborts Job |

## Providers

| Limitation | Impact |
|------------|--------|
| Only OpenCode ↔ OpenCode-alt live-certified multi-crew | Do not claim universal provider readiness |
| Ollama / OpenRouter / Claude / Cursor not certified this host | Auth/health dependent |
| `opencode-ollama` historically unreliable | Not Alpha-supported without re-canary |

## Lifecycle & product

| Limitation | Impact |
|------------|--------|
| No auto-replan on REVISE | Job fails after retry budget; operator may still resubmit | **Alpha:** bounded replan under `Budget.retry` (ALPHA-007) |
| No interactive WarBoss approval | Automated Boss Check only |
| Session dirs unbounded | Disk growth over time |
| No Workshop long-term memory | Each session cold |
| Orky skin English-only | Presentation only |
| ACP JSON without schema version field | Evolution needs ADR |
| No parallel / nested Foremen | Fixed MVP Mob shape |

## Explicit non-goals of MVP

Enterprise multi-tenancy, GUI, marketplace, billing, cloud control plane.

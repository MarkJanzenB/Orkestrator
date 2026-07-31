# PROVIDER_RELIABILITY_MATRIX.md

Legend: **H** health · **S** productive success rate · **Stab** qualitative stability · **Rec** recommendation

| Crew | H | S (A.5) | Stab | Contract risk | Rec for AgentOS |
|------|---|--------:|------|---------------|-----------------|
| opencode | ✓ | 1.00 | High | Low | **Preferred** foreman/mek |
| opencode-alt | ✓ | 1.00 | High | Low | **Preferred** multi-crew peer |
| opencode-ollama | ✓* | 0.00 | Low | Low (fails closed) | Disable until model probe green |
| ollama | ✗† | 0.00 | Low | Med (escalate/timeout history) | Optional local; require health+canary |
| opencode-openrouter | ✗ | — | — | — | Enable when key present |
| opencode-openai | ✗ | — | — | — | Enable when real key present |
| claude-code | ✗ | — | — | — | Enable when Anthropic auth works |
| cursor | ✗ | — | — | — | Enable when SDK+key present |

\*Binary health only · †Unhealthy at finalize; briefly reachable with 500s during run

## Multi-crew interchangeability

| Pairing | Evidence | Reliable? |
|---------|----------|-----------|
| opencode ↔ opencode-alt | A.5 8/8 each; EC-001A Job completed | **Yes** |
| opencode ↔ ollama | EC-001A attempts; A.5 ollama failures | **No** (currently) |

## Role reliability (OpenCode family only)

All four roles succeeded in A.5 trials for `opencode` and `opencode-alt` (2 each).

## Confidence for EC-001B

Enough evidence to design validation for **OpenCode-shaped** envelopes and known failure classes; **insufficient** live evidence for Claude/Cursor/OpenRouter on this host.

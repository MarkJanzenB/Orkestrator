# PROVIDER_COMPATIBILITY_RESULTS.md

**Mission:** EC-VALIDATION-01  
**Live probe date:** 2026-07-31  
**Prior evidence:** `docs/ec001a5/`

## Health snapshot (this host)

| Crew | Healthy | Cert used |
|------|---------|-----------|
| mock-alpha / mock-beta | ✓ | Group A/C/D/E |
| mock-fail | ✗ (intentional) | Group C unhealthy |
| opencode | ✓ | Group B Crew A |
| opencode-alt | ✓ | Group B Crew A |
| opencode-ollama | ✓ | Not used (A.5 unreliable) |
| ollama | ✗ | Crew B skipped |
| opencode-openrouter | ✗ | Crew C skipped — credentials |
| opencode-openai | ✗ | Not in matrix — credentials |
| claude-code | ✗ | Not in matrix — auth |
| cursor | ✗ | Not in matrix — auth |

## Multi-provider Jobs

| Composition | Result | Latency | Artifacts |
|-------------|--------|--------:|-----------|
| Foreman/Planner/Reviewer=`opencode`, Developer=`opencode-alt` | **COMPLETED**, validation=true | 32.49 s | plan, deliverable, review |
| Developer=`ollama` | **SKIP** | — | reason: unhealthy |
| Planner=`opencode-openrouter` | **SKIP** | — | reason: unhealthy/credentials |

## Interoperability conclusion

| Claim | Supported? |
|-------|------------|
| Mock crews interchangeable under runtime | **Yes** (cert A/E) |
| OpenCode ↔ OpenCode-alt multi-crew Job | **Yes** (live cert + EC-001A/A.5) |
| Ollama as Developer this host | **No** (unhealthy) |
| OpenRouter / Claude / Cursor | **Not tested** — document reason: credentials/auth |

Mission rule honored: unavailable providers do **not** fail the mission; skips are documented.

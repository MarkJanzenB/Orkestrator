# PROVIDER_CAPABILITY_MATRIX.md

**Phase:** EC-001A  
**As of:** live probe on engineer workstation (2026-07-31)

| Crew | foreman | plan | code | review | Spawn | Notes |
|------|:-------:|:----:|:----:|:------:|-------|-------|
| mock-alpha | ✓ | ✓ | ✓ | ✓ | in-proc | Regression |
| mock-beta | ✓ | ✓ | ✓ | ✓ | in-proc | Regression |
| mock-fail | | ✓ | | | n/a | Always unhealthy |
| opencode | ✓ | ✓ | ✓ | ✓ | `opencode` CLI | Free OpenCode models |
| opencode-alt | ✓ | ✓ | ✓ | ✓ | same CLI | Alternate model |
| opencode-openrouter | ✓ | ✓ | ✓ | ✓ | same CLI | Needs OpenRouter key |
| opencode-ollama | ✓ | ✓ | ✓ | ✓ | same CLI | Needs OpenCode ollama model registry |
| opencode-openai | ✓ | ✓ | ✓ | ✓ | same CLI | Needs valid OpenAI key |
| ollama | ✓ | ✓ | ✓ | ✓ | HTTP | Local generate API |
| claude-code | ✓ | ✓ | ✓ | ✓ | `claude` CLI | Needs Anthropic auth |
| cursor | ✓ | ✓ | ✓ | ✓ | cursor-sdk | Needs Cursor API key + SDK |

Capabilities are declared identically for real coding crews so the runtime routes by **config**, not by special-casing vendors.

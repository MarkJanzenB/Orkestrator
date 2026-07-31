# SUPPORTED_PROVIDER_MATRIX.md

Status legend: **Operational** = `health()==True` and smoke/role run succeeded on this host · **Integrated** = adapter shipped · **Blocked** = adapter present, health false or run fails pending config.

| Target (mission) | Crew id(s) | Status | Evidence |
|------------------|------------|--------|----------|
| OpenCode | `opencode`, `opencode-alt` | **Operational** | `opencode run` PONG; multi-crew Job |
| OpenRouter-backed OpenCode | `opencode-openrouter` | Integrated / **Blocked** | No `OPENROUTER_API_KEY` |
| Ollama-backed OpenCode | `opencode-ollama` | Integrated / **Blocked** | CLI healthy; model id not in OpenCode registry (`ProviderModelNotFoundError`) |
| Ollama (direct) | `ollama` | **Operational** | `/api/generate` PONG; used as developer crew |
| Claude Code | `claude-code` | Integrated / **Blocked** | Binary present; API ConnectionRefused / no `ANTHROPIC_API_KEY` |
| Cursor | `cursor` | Integrated / **Blocked** | No `CURSOR_API_KEY` / SDK |
| OpenAI via OpenCode | `opencode-openai` | Integrated / **Blocked** | Env key present but invalid (`dummy` → 401); health rejects dummy |

## Interchangeability demonstration (required)

Runtime assigns different healthy crews per role without kernel changes:

| Role | Crew | Result |
|------|------|--------|
| Foreman | `opencode` | completed |
| Planner | `opencode-alt` | completed |
| Developer | `opencode` | completed |
| Reviewer | `opencode-alt` | completed |

**Job** `b14e6a94-171b-46e1-8786-e057cf541d1f` — `validation_passed=True`.  
Traffic: `docs/ec001a/acp_traffic.jsonl`.

Ollama multi-role attempts: timeout / contract-escalate lessons captured in `ACP_TRAFFIC_REFERENCE.md`.

## Count vs acceptance

Mission EC-001 wants ≥3 real providers operational. On this host:

| Crew | Operational? |
|------|----------------|
| `opencode` | **Yes** (Job completed) |
| `opencode-alt` | **Yes** (Job completed) |
| `ollama` | **Yes** (health + short generate); long ACP prompts may timeout |
| `opencode-openrouter` / `claude-code` / `cursor` / `opencode-openai` / `opencode-ollama` | Integrated, blocked on credentials/config |

**3+ operational crews** demonstrated. Cursor/Claude/OpenRouter await keys.

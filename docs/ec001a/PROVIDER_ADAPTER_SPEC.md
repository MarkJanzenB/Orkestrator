# PROVIDER_ADAPTER_SPEC.md

**Mission:** EC-001A  
**ADR:** ADR-EC-001A-01  
**Kernel:** unchanged (provisional freeze)

## Interface (locked)

All Crews implement `ProviderAdapter` (`adapters/base.py`):

| Member | Contract |
|--------|----------|
| `name` | Stable crew id used in routing |
| `capabilities` | Subset of `plan`, `code`, `review`, `foreman` |
| `health() -> bool` | Runtime refuses assign if false |
| `run_role(ctx) -> AdapterResult` | Proposals + optional artifact text only |

`AdapterContext` exposes job id, role contract, WarBoss request, prior artifacts, available crews. **No mutation handles.**

## Boundary translation

Providers do not speak AgentOS ACP natively. Adapters:

1. Build a role prompt (`prompting.py`) demanding a JSON ACP envelope.
2. Invoke the provider (CLI / HTTP / SDK).
3. Parse envelope (`parse.py`) into `AcpMessage` proposals.
4. Record traffic (`traffic.py`).
5. On failure/timeout/malformed JSON → `escalate` proposal (never silent commit).

OpenCode’s `opencode acp` subcommand is **Agent Client Protocol** — unrelated to AgentOS ACP. Not used.

## Crew implementations

| Crew | Module | Invoke |
|------|--------|--------|
| `opencode` | `opencode_crew.py` | `opencode run -m <model> --format json` |
| `opencode-alt` | same | Alternate OpenCode model |
| `opencode-openrouter` | same | OpenCode + OpenRouter model; requires `OPENROUTER_API_KEY` |
| `opencode-ollama` | same | OpenCode + `ollama/<model>` (needs OpenCode↔Ollama config) |
| `opencode-openai` | same | OpenCode + OpenAI model; requires non-dummy `OPENAI_API_KEY` |
| `ollama` | `ollama_crew.py` | `POST /api/generate` |
| `claude-code` | `claude_crew.py` | `claude -p` (health requires `ANTHROPIC_API_KEY`) |
| `cursor` | `cursor_crew.py` | `cursor_sdk.Agent.prompt` (requires `CURSOR_API_KEY` + package) |

Mocks remain for regression (`mock-alpha`, `mock-beta`, `mock-fail`).

## Routing

CLI: `--foreman`, `--planner`, `--developer`, `--reviewer`, `--registry full|mock|real`, `--traffic PATH`.

Runtime selects crews by **name from config**, checks `health()` + capability — no provider `if` branches in the kernel.

## Env knobs

| Variable | Effect |
|----------|--------|
| `ORKESTRATOR_OPENCODE_MODEL` | Default OpenCode model id |
| `ORKESTRATOR_OPENCODE_ALT_MODEL` | Alt OpenCode model |
| `ORKESTRATOR_OPENCODE_OPENROUTER_MODEL` | OpenRouter model id |
| `ORKESTRATOR_OPENCODE_OLLAMA_MODEL` | OpenCode→Ollama model id |
| `ORKESTRATOR_OPENCODE_OPENAI_MODEL` | OpenAI model id |
| `ORKESTRATOR_OLLAMA_MODEL` | Direct Ollama model |
| `OLLAMA_HOST` | Ollama base URL |
| `OPENROUTER_API_KEY` / `ANTHROPIC_API_KEY` / `CURSOR_API_KEY` / `OPENAI_API_KEY` | Health gates |

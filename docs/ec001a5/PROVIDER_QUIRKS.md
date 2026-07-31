# PROVIDER_QUIRKS.md

## OpenCode CLI

1. `opencode run --format json` emits **NDJSON events**; text must be concatenated from `type=text` parts.
2. Free `opencode/<model>` models work without vendor API keys on this host.
3. Models often wrap JSON in ` ```json ` fences and put ` ```python ` **inside** `artifact_body` → naive fence parsers break.
4. Models may omit `mek.complete` in `proposals` while filling `artifact_*` fields → adapter normalization helps.
5. `opencode acp` is a **different protocol** (Agent Client Protocol); do not confuse with AgentOS ACP.
6. Alternate model crew (`opencode-alt`) is the same adapter class — quirks shared.

## OpenCode → Ollama (`opencode-ollama`)

1. Health can be true while runs fail in ~3s with unusable output / model missing.
2. Model id must exist in OpenCode’s provider registry (`ProviderModelNotFoundError` in EC-001A).

## OpenCode → OpenRouter / OpenAI

1. Health gated on env keys; dummy OpenAI keys cause 401.
2. Not exercised in A.5 beyond health skip.

## Ollama HTTP

1. Short prompts can succeed; long ACP prompts historically **timeout**.
2. Server can return **HTTP 500** under load / bad state; later `health()` false.
3. `format: json` requested by adapter; still may return errors without envelope.
4. Foreman path may surface as `escalate` (allowed) while notes contain error — must not count as success.

## Claude Code

1. Binary present ≠ API usable.
2. Without `ANTHROPIC_API_KEY`, adapter stays unhealthy (avoids long hangs).

## Cursor

1. IDE `cursor.exe` is not the agent API.
2. Adapter expects `cursor_sdk` / `Agent.prompt` + `CURSOR_API_KEY`.

## AgentOS adapter layer (shared)

1. Developer/Planner **cannot** propose `escalate` — use empty proposals / missing complete.
2. Traffic logging must use a **proxy** so CLI `--traffic` path applies after imports.
3. No automatic retries in MVP runtime.

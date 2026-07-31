# ADR-EC-001A-01 — Real Provider Adapters (ecosystem)

## Status

Accepted (EC-001A)

## Context

ADR-MVP-01 deferred real adapters. Operation WAAAGH (architecture OAT) completed. Mission EC-001 asks whether the frozen kernel can govern real AI providers. Follow-up ADR required by ADR-MVP-01 when first real adapter lands.

## Decision

1. Add real Crews behind the existing `ProviderAdapter` interface only.
2. Adapters translate provider I/O → ACP proposals at the boundary (Constitution).
3. Do not add provider-specific branches to `OrkestratorRuntime`.
4. Keep mocks for regression; register real crews alongside them.
5. OpenCode model backends (default, OpenRouter, Ollama-via-OpenCode) are separate Crew **names** sharing one OpenCode runner implementation — routing stays by crew name/capability, not vendor ifs in the kernel.
6. Direct Ollama HTTP is a separate Crew (local models).
7. Claude Code and Cursor adapters ship with health gates; unhealthy crews fail assignment (existing runtime behaviour).

## Consequences

- Kernel remains provisionally frozen.
- Interchangeability proven when ≥3 healthy real crews run roles via `role_crew_map`.
- ACP traffic logged at adapter boundary for EC-001B design input.

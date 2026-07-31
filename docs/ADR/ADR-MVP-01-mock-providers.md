# ADR-MVP-01 — Mock providers for architecture validation

## Status

Accepted (MVP)

## Context

GO requires multi-provider orchestration and provider independence. Real OpenCode/CLI-Anything adapters are large and risk delaying the architecture experiment.

## Decision

Ship two healthy mock adapters (`mock-alpha`, `mock-beta`) and one failing adapter behind the same `ProviderAdapter` interface. Prove Mob roles can run on different crews via configuration.

## Consequences

- Architecture validation proceeds without vendor SDKs.
- Positive result does not yet prove real CLI session control.
- Follow-up ADR required when first real adapter lands.

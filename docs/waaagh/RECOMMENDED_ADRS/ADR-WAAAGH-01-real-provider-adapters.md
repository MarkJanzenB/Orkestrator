# ADR-WAAAGH-01 — Real Provider Adapters Before Alpha Claims

## Status

Proposed (from Operation WAAAGH)

## Context

OAT multi-provider test used mock-alpha / mock-beta only. Mission intended OpenCode / OpenRouter / Claude / Cursor distribution. ADR-MVP-01 deferred real adapters; that deferral now blocks any claim that AgentOS orchestrates real software projects.

## Decision

Architecture Freeze may lock the adapter **interface** and admission model. Alpha readiness requires at least one real `ProviderAdapter` (spawn/cancel/health) and a documented second-vendor path. Marketing/docs must not imply real multi-provider delivery until then.

## Consequences

+ Honest scope; freeze still meaningful for kernel  
− Alpha blocked on adapter work (expected)

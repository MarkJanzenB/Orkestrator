# ADR-WAAAGH-05 — Semantic Deliverable Gate (Optional Hardening)

## Status

Proposed (optional; can defer if ADR-WAAAGH-02 + real adapters land first)

## Context

stockpile inventory request completed with hello-world print stub. Artifact presence ≠ request satisfaction. Documentation-matches-implementation success criterion failed.

## Decision

Either:

1. Add a Runtime-owned semantic checklist (WarBoss-supplied acceptance strings / required headings), or  
2. Explicitly declare Boss Check non-semantic until Alpha and require WarBoss interactive approval for consequential Jobs.

## Consequences

Prevents false "COMPLETED" on mock/real garbage; may increase false negatives if checklist is naive.

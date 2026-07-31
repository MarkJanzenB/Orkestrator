# ADR-WAAAGH-03 — Mob Role Set vs Full SDLC Claims

## Status

Proposed

## Context

OAT mission required Testing, Documentation, Packaging, Architecture. MVP Mob is exactly `{planner, developer, reviewer}` (`REQUIRED_MOB_ROLES`). Runtime correctly rejects extra roles. Mocks cannot invent missing stages.

## Decision (pick one; document choice)

**Option A — Scope limit:** Freeze MVP as plan→build→review only. Update Constitution/docs so OAT-style "full software project" claims require a later Mob tier.

**Option B — Expand Mob:** Add RoleContracts for `tester`, `documenter`, `packager` (and optionally `architect`), update `REQUIRED_MOB_ROLES` / Foreman proposals, and sequence them in runtime.

Silent Foreman improvisation of roles remains forbidden.

## Consequences

A: smaller freeze surface; honest docs  
B: larger product surface; better OAT fit

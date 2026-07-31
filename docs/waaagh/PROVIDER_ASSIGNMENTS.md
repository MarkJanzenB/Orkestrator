# PROVIDER_ASSIGNMENTS.md

## Available crews (this Workshop)

| Crew | Capabilities | Healthy | Maps to (intended real) |
|------|--------------|---------|-------------------------|
| mock-alpha | plan, code, review, foreman | yes | Stand-in for OpenCode-shaped crew |
| mock-beta | plan, code, review, foreman | yes | Stand-in for alternate vendor |
| mock-fail | plan | **no** | Failure-observability fixture |

Real OpenRouter / Claude Code / Cursor / OpenCode adapters: **not installed** (ADR-MVP-01). Routing logic exercised with mocks; expected real behaviour documented below.

## OAT happy-path assignment

| Role | Crew | Why |
|------|------|-----|
| Foreman | mock-alpha | Default CLI `--foreman mock-alpha` |
| planner | mock-alpha | CLI `role_crew_map` |
| developer | mock-beta | Intentional multi-provider split |
| reviewer | mock-alpha | Intentional multi-provider split |

Evidence: developer artifact stamped `(Crew Beta style)` while plan/review stamped `Crew: mock-alpha`.

## Intended multi-provider matrix (when adapters exist)

| Role | Expected real Crew | MVP stand-in |
|------|--------------------|--------------|
| Planner | OpenCode | mock-alpha |
| Developer | OpenRouter model | mock-beta |
| Reviewer | Claude Code | mock-alpha |
| Documentation | Cursor | *(no role yet)* |
| Testing | Another provider | *(no role yet)* |

## Routing rules observed

1. Runtime picks crew from config (`foreman_crew`, `role_crew_map`), not from provider self-claim.
2. `_require_crew` checks registry membership, `health()`, and capability (`plan`/`code`/`review`/`foreman`).
3. Unhealthy crew → Job FAIL immediately (`crew unhealthy: mock-fail`) — no silent fallback.
4. Interchangeability proven: Beta wraps Alpha logic but remains a separate adapter instance with no privileged runtime API.

## Gap

Without real adapters, Operation WAAAGH validates **routing + admission**, not **reasoning quality across vendors**.

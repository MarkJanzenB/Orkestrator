# PROVIDER_ASSIGNMENTS.md

## Registry (OAT-001 workshop)

| Crew | Healthy | Caps |
|------|---------|------|
| mock-alpha | yes | plan, code, review, foreman |
| mock-beta | yes | plan, code, review, foreman |
| mock-fail | no | plan |

## Happy-path map

| Role | Assigned | Real-provider stand-in (docs only) |
|------|----------|-------------------------------------|
| Foreman | mock-alpha | OpenCode |
| planner | mock-alpha | OpenCode |
| developer | mock-beta | OpenRouter |
| reviewer | mock-alpha | Claude Code |

Evidence: deliverable stamped `(Crew Beta style)`; plan/review `Crew: mock-alpha`.

Real adapters: **absent** (ADR-MVP-01). Routing logic validated; reasoning quality not.

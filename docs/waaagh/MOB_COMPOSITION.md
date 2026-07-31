# MOB_COMPOSITION.md

## Primary OAT Mob

| Field | Value |
|-------|-------|
| Mob ID | `168daa8b-23bd-418b-978b-63b22f1197c9` |
| Job ID | `821b9b1e-7904-4b7a-8a86-fff7c7f9905b` |
| Proposed by | Foreman (mock-alpha) |
| Admitted by | Runtime |
| Dissolved | Yes (post-Job) |

## Meks

| Role | Mek ID | Crew | Status | Artifacts | Contract |
|------|--------|------|--------|-----------|----------|
| planner | `fce9dd34-110f-4ea8-93a6-aa09352bedb9` | mock-alpha | completed | plan.md | PLANNER |
| developer | `bea36008-9bac-4249-bb33-1026e3c7f5b8` | mock-beta | completed | deliverable.md | DEVELOPER |
| reviewer | `0e9ada6b-7d6b-4a35-be14-ba6557a6412b` | mock-alpha | completed | review.md | REVIEWER |

## Foreman

| Field | Value |
|-------|-------|
| Crew | mock-alpha |
| Proposals admitted | mob.create, 3× mek.spawn, validate.request |
| Destroyed | Yes (runtime `foreman.destroy`) |

## Gap vs mission-required stages

Mission required: Planning, Architecture, Task decomposition, Coding, Testing, Documentation, Review, Packaging, Final validation.

| Stage | Covered by MVP Mob? |
|-------|---------------------|
| Planning / decomposition | planner (template plan; not architecture) |
| Architecture | **No dedicated Mek** |
| Coding | developer |
| Testing | **No dedicated Mek** |
| Documentation | **No dedicated Mek** |
| Review | reviewer |
| Packaging | **No dedicated Mek** |
| Final validation | Runtime Boss Check |

Runtime correctly refused expanding Mob with an extra `architect` role (hardening `ms03`). Role expansion needs product decision + contracts — recommend ADR-WAAAGH-03.

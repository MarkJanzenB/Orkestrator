# AgentOS / Orkestrator — Constitution Rev 2

**Status:** Constitutional (target) with **MVP status** callouts where implementation lags  
**Supersedes:** Constitution Rev 1 (planning draft)  
**Incorporates:** ADR v1.0, ADR-Actor-01, ADR-Actor-01A, ADR-MVP-01, ADR-MVP-02

---

## Preamble

This document is the governing charter for AgentOS (product) and Orkestrator (runtime kernel). It defines what must remain true across versions, languages, providers, and presentation skins.

AgentOS is an **operating system for intelligent work** — not another AI assistant. The WarBoss commands. The Orkestrator coordinates. Workers propose; the kernel commits.

**Runtime Authority Principle:** Runtime owns lifecycle, execution, persistence, side effects, validation, and final decisions — see [`architecture/RUNTIME_AUTHORITY_PRINCIPLE.md`](architecture/RUNTIME_AUTHORITY_PRINCIPLE.md).

For the reasoning behind these rules, see [PHILOSOPHY.md](PHILOSOPHY.md). Cross-system lessons: [`architecture/ARCHITECTURAL_LESSONS.md`](architecture/ARCHITECTURAL_LESSONS.md).

---

## Core Principles

0. **Runtime Authority** — Orkestrator owns reality; workers only propose ([`architecture/RUNTIME_AUTHORITY_PRINCIPLE.md`](architecture/RUNTIME_AUTHORITY_PRINCIPLE.md)).
1. **OS, not assistant** — AgentOS schedules, routes, validates, and persists. It does not produce deliverables.
2. **Dumb kernel, smart workers** — Deterministic Orkestrator; reasoning belongs to Foreman, Meks, Crews, and Brains.
3. **Propose → validate → execute** — No untrusted party mutates authoritative state. All AI output is a proposal until admitted.
4. **Unreliable workers** — Providers fail, timeout, and malform. The architecture assumes this; recovery is designed in.
5. **Capability before brand** — Route by capability, never by vendor name.
6. **Workshops own knowledge** — Durable memory lives in the Workshop/Logbook, not in ephemeral conversation.
7. **Local first, WarBoss in control** — Single-user local V1; the human owns consequential decisions.
8. **Explicit over implicit** — Every admission, rejection, escalation, and commit is observable and replayable.
9. **Replace everything except principles** — Providers, Brains, Bitz, skins, validators, and memory backends are swappable.
10. **ACP everywhere** — Internal control-plane communication uses the Agent Communication Protocol.

---

## Immutable Rules

These rules cannot be overridden by configuration, skin, provider, or prompt.

| # | Rule | Source |
|---|------|--------|
| I.1 | **Orkestrator is a native deterministic kernel.** It is not a provider session, prompt, or model. | ADR-Actor-01 REJECT |
| I.2 | **Providers never mutate runtime state directly.** They return proposals and content; the runtime commits. | ADR-Actor-01A, MVP |
| I.3 | **Foreman proposes ACP only.** Foreman must not spawn processes, write state, skip Boss Check, or bypass permissions. | ADR-Actor-01A |
| I.4 | **Runtime admission is mandatory.** Rejected proposals are logged and have zero side effects. | MVP (`acp.reject`) |
| I.5 | **Role contracts define allow/forbid; runtime enforces.** Contracts are not suggestions. | MVP |
| I.6 | **Boss Check is runtime-owned.** Foreman/Meks may request validation; they cannot approve a Job. | ADR v1.0 |
| I.7 | **Skins change presentation only.** Orky never alters ACP semantics, outcomes, or authority. | ADR v1.0 |
| I.8 | **No infinite retry.** Escalation consumes budgets; exhaustion escalates to the next tier or WarBoss. | ADR v1.0 |
| I.9 | **Meks do not self-replicate.** Only Orkestrator (and admitted ACP) creates or destroys Meks. | ADR v1.0 |
| I.10 | **Forbidden phrasing:** “Provider becomes the Orkestrator.” **Required phrasing:** “Runtime delegates planning to a Foreman; Orkestrator remains authoritative.” | ADR-Actor-01A |

---

## Design Philosophy

AgentOS treats intelligent work like an operating system treats processes: lifecycle, scheduling, permissions, budgets, audit logs, and recoverable state — with AI as **untrusted workers** behind adapters.

The philosophical foundations — why the kernel stays dumb, why workers are assumed unreliable, why knowledge belongs to Workshops, and why Orky is skin-only — are expanded in **PHILOSOPHY.md**. Read that document before proposing architectural changes.

**North star (locked):**

> AgentOS is an operating system for intelligent work — not another AI assistant.  
> The Orkestrator coordinates. The Foreman manages. The Meks build. The Crews provide capabilities. The Brains reason. The WarBoss remains in command.

---

## Runtime Authority

### Authority model

```
WarBoss (intent, final say)
    ↓
CLI (presentation + ACP client)
    ↓
Orkestrator Kernel (authoritative)
    ↓ proposes admission only
Foreman / Meks / Crew adapters (untrusted proposers)
```

### Orkestrator owns (Constitutional)

- Job and session lifecycle
- ACP admission and execution
- Mob/Mek creation and assignment (via admitted ACP)
- Budget envelopes and escalation gates
- Boss Check routing and validation outcomes
- Workshop/Logbook persistence and Shout audit trail
- Crew health registry and capability routing
- Foreman launch and destroy per Job

### Orkestrator must not (Constitutional)

- Write code, debug software, generate documentation, research, design systems, or produce final deliverables
- Delegate commit authority to any provider or model
- Become the default reasoning scheduler (large Brains are escalation-only)

### Foreman owns (Constitutional)

- Single-Job decomposition and coordination **as proposals**
- Mob composition proposals, Mek spawn/assign proposals, validation requests, status, escalation requests
- First-pass reasoning about intra-Job progress

### Foreman must not (Constitutional)

- Commit state, spawn OS processes, mutate permissions, or skip Boss Check
- Survive beyond its Job (ephemeral per Job)

### Responsibility split (Orkestrator vs Foreman)

| Concern | Orkestrator | Foreman |
|---------|-------------|---------|
| Global Workshop policy | ✓ | ✗ |
| Job lifecycle commits | ✓ | proposes |
| Budget enforcement | ✓ | proposes within budget |
| Boss Check hard gates | ✓ | may request |
| Intra-Job task ordering | executes admitted plan | proposes plan |
| Mek step micro-management | ✗ (unless admitted) | proposes |
| Persistence / replay | ✓ | ✗ |

**MVP status:** Implemented for mock crews. Foreman proposals are executed eagerly in order; no interactive replanning loop. See `docs/KNOWN_LIMITATIONS.md`.

---

## Provider Independence

### Principle

All Crews implement the same adapter contract. The runtime holds no provider-specific privileged paths. Routing uses **capabilities**, not names.

### Constitutional requirements

- Every Crew exposes: `health()`, `capabilities`, `run_role(ctx) → proposals + optional artifact text`
- Adapters translate non-ACP provider I/O at the boundary
- Multiple Crews may serve different Meks on the same Job (proves interchangeability)
- Reference adapters for V1: **OpenCode** (AI Crew) and **CLI-Anything** (Crew or Bitz-host — ADR pending)

### MVP status

- Three mock adapters (`mock-alpha`, `mock-beta`, `mock-fail`) behind `ProviderAdapter`
- Real OpenCode / CLI-Anything adapters **not built** (ADR-MVP-01)
- CLI-Anything shape (Crew vs Bitz-host) **unresolved** — Constitutional (target) allows either via capability routing

### Anti-patterns (forbidden)

- Provider-specific branches in the kernel
- “This provider is special” registry privileges
- Prompt-as-policy (locked system prompt replacing admission control)

---

## Role Contract Philosophy

### What a role contract is

A **Role Contract** is a behavioral specification: mission, responsibilities, inputs, outputs, allowed actions, forbidden actions, communication format, and completion criteria. Contracts are **enforced by the runtime**, not self-reported by providers.

### Contract rules

1. **Contracts precede execution** — A Mek runs only under a named contract the runtime recognizes.
2. **Forbidden beats allowed** — Explicit denials win.
3. **Propose is not execute** — `propose_*` actions emit ACP; only admission executes.
4. **Contracts are versionable** — New roles and contract revisions require ADR when they change authority boundaries.
5. **Contracts are portable** — Any Crew with matching capabilities may execute a role; the contract does not name a vendor.

### MVP built-in contracts

| Role | Mission summary |
|------|-----------------|
| `foreman` | Propose Mob, assignments, validation; never mutate state |
| `planner` | Produce `plan.md` artifact |
| `developer` | Produce `deliverable.md` artifact |
| `reviewer` | Produce `review.md` with ACCEPT/REVISE verdict |

**MVP status:** Four contracts implemented in Python. Mob defaults to planner → developer → reviewer pipeline.

---

## Coding Standards

*For future contributors. MVP implementation is Python; principles are language-agnostic.*

### Architecture alignment

- **Kernel code stays deterministic** — No LLM calls in `OrkestratorRuntime` admission/execute paths.
- **Adapters are the only provider touchpoint** — No vendor SDK imports outside `adapters/`.
- **ACP types are the control vocabulary** — Add new control messages via ADR, not ad-hoc dict keys.
- **Artifacts are content; ACP is control** — Do not embed large bodies in Shouts; use `artifact.ref`.

### Code quality

- **Explicit over clever** — Prefer readable control flow over metaprogramming in the kernel.
- **Fail observably** — Rejections, unhealthy crews, and budget exhaustion must log Shouts and surface to the WarBoss.
- **Idempotent admission where safe** — Duplicate spawn proposals should not corrupt state.
- **No silent swallow** — MVP may catch broad exceptions into Job failure; production paths should classify errors.

### Testing

- **Prove invariants, not mocks** — Tests must cover: admission rejection, unhealthy crew failure, multi-crew routing, no privileged provider paths.
- **Golden replay fixtures** — Constitutional (target); MVP uses `shouts.jsonl` manually.

### Python MVP conventions

- Package: `orkestrator`
- CLI entry: `ork`
- Workspace default: `.orkestrator/`
- Type hints on public APIs
- `dataclass` / `Enum` for ACP and state; frozen contracts where possible
- `pytest` for tests; `pip install -e ".[dev]"` for dev setup

### Documentation

- Behavioral changes that touch authority → ADR required
- User-facing Orky strings live in `skin.py` (or successor); never in ACP payloads
- Professional terms in logs, ACP `from_role`, and code identifiers

---

## ADR Process

### When an ADR is required

- Changes to immutable rules or runtime authority
- New ACP message types that alter control-plane semantics
- Foreman/Orkestrator boundary shifts
- Provider adapter contract changes
- Escalation policy or Boss Check tier changes
- Anything that could reintroduce “provider as OS”

### ADR lifecycle

1. **Draft** — Context, decision, consequences, alternatives
2. **Review** — Architecture review mob or designated reviewers
3. **Status** — `Proposed` → `Accepted` | `Rejected` | `Superseded` | `Deprecated`
4. **Location** — `docs/ADR/ADR-<topic>-<nn>-<slug>.md`
5. **Constitution sync** — Accepted ADRs that change principles require Constitution revision

### Status meanings

| Status | Effect |
|--------|--------|
| **Accepted** | Binding until superseded |
| **REJECT** | Forbidden architecture; may include salvage path |
| **MODIFY** | Amends prior ADR without overturning core rejection |
| **Superseded** | Replaced by newer ADR; kept for history |

### Locked ADR index (V1)

| ADR | Status | Summary |
|-----|--------|---------|
| ADR v1.0 | Locked | Naming, single-user CLI, ACP everywhere, escalation, L0/L1/L2 intent, Foreman layer |
| ADR-Actor-01 | **REJECT** | Provider-as-OS / no native engine |
| ADR-Actor-01A | **MODIFY** | Propose/validate/execute; Orkestrator=kernel, Foreman=AI proposer |
| ADR-MVP-01 | Accepted | Mock providers for architecture validation |
| ADR-MVP-02 | Accepted | Foreman naming vs GO “Orkestrator reasoning provider” |

---

## Naming Standards

### Canonical glossary

Orky presentation names are **cosmetic**. ACP, code, logs, and audit trails use **professional internal terms**.

| Internal (canonical) | Orky presentation | Definition |
|----------------------|-------------------|------------|
| User | **WarBoss** | Human operator; intent, orders, final authority |
| Orchestrator Kernel | **Orkestrator** | Deterministic runtime / control plane |
| AI reasoning module | **Foreman** | Ephemeral per-Job planner; proposes ACP only |
| Agent / worker role instance | **Mek** | Role-bound worker (e.g. planner, developer, reviewer) |
| Temporary team | **Mob** | Mek team for one Job |
| AI Provider | **Crew** | Adapter-backed provider (OpenCode, mocks, etc.) |
| AI Model | **Brain** | Model inside a Crew |
| Tool | **Bitz** | Executable tool capability (may be hosted by CLI-Anything) |
| Project | **Workshop** | Durable project workspace |
| Task | **Job** | Unit of work from WarBoss request to Boss Check |
| Validation | **Boss Check** | Runtime-owned completion gate |
| Project memory | **Logbook** | Durable audit + artifact index |
| Event / log entry | **Shout** | Append-only execution event (`shouts.jsonl`) |
| Archive | Scrap Heap | Constitutional (target); not MVP |
| Roadmap | Big Plan | Constitutional (target); not MVP |

### Naming rules

1. **Orkestrator** = kernel only. Never name the Foreman or a Crew “Orkestrator.”
2. **Foreman** = AI proposer. GO text “Orkestrator reasoning provider” maps to Foreman (ADR-MVP-02).
3. **ACP fields** use professional roles: `foreman`, `mek:planner`, `runtime` — not Orky slang.
4. **Orky is skin only** — CLI stdout templates; does not appear in protocol or persistence.
5. **Capability strings** are professional: `plan`, `code`, `review`, `foreman` — not brand names.
6. **Product name** — AgentOS (product), Orkestrator (runtime). Both valid; be consistent per document section.

### ACP identity examples (MVP)

```json
{ "from_role": "foreman", "proposal": true, "type": "mob.create" }
{ "from_role": "mek:developer", "proposal": true, "type": "artifact.ref" }
{ "from_role": "runtime", "proposal": false, "type": "mek.assign" }
```

---

## V1 Scope (Constitutional)

| Topic | Decision |
|-------|----------|
| Product | Agent Operating System |
| Interface | CLI-first, single-user local |
| Users | One WarBoss |
| Protocol | ACP everywhere (internal) |
| Kernel | Native deterministic Orkestrator |
| Foreman | Ephemeral per Job |
| Routing | Capability-based |
| Retry | Progressive escalation + budgets |
| Intent | L0 rules; **L1 preferred**; L2 exceptional |
| Reference adapters | OpenCode + CLI-Anything |
| Personality | Orky skin only |

### V1 non-goals

- Multi-user, auth, collaboration, AgentOS cloud sync
- GUI (future consumes same engine)
- Orkestrator as coding agent
- Orkestrator as provider-played Actor (ADR-Actor-01)
- Infinite retry / silent autonomy on consequential actions
- Mek self-replication
- Many shallow provider wrappers

**Clarification:** “No networking” means **no AgentOS multiplayer control plane**. Crew/Brain adapters may use network I/O to reach vendor APIs.

---

## Escalation and Budgets

### Progressive escalation (Constitutional)

```
Attempt → Self Retry → Peer Review → Alternative Crew → Alternative Brain → WarBoss
```

Each stage attempts recovery before escalating. Every stage consumes budget.

### Per-Job budgets (Constitutional)

| Budget | MVP status |
|--------|------------|
| Retry | **Implemented** (counter) |
| Token | Constitutional (target) |
| Time | Constitutional (target) |
| Context | Constitutional (target) |
| Cost | Deferred |

**MVP status:** `escalate` ACP consumes retry budget. Full progressive ladder and peer-review actor **not implemented**.

---

## Intent Understanding (L0 / L1 / L2)

| Level | Mechanism | Use |
|-------|-----------|-----|
| **L0** | Rules, keywords, templates | Default fallback; no AI required |
| **L1** | Small local Brain (classify only) | **Preferred for V1** |
| **L2** | Large Brain | Ambiguity above threshold only; never default scheduler |

**MVP status:** L0 implicit via direct CLI `ork run` request string. L1/L2 Brains **not implemented**. Boot must fall back to L0 if no local Brain installed (Constitutional).

---

## Amendment

This Constitution is amended only by:

1. Accepted ADR that explicitly declares constitutional impact, and
2. Revision bump (Rev N → Rev N+1) with changelog entry.

Principles in **Core Principles** and **Immutable Rules** require unanimous architecture review mob or designated principal architect sign-off.

---

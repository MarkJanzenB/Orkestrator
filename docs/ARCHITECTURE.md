# Orkestrator / AgentOS — Architecture

This document describes the **MVP architecture** of Orkestrator (AgentOS): a deterministic runtime that orchestrates interchangeable AI providers through **role contracts** and the **Agent Communication Protocol (ACP)**.

**MVP question:** Can a deterministic runtime successfully orchestrate multiple interchangeable AI providers through role contracts while remaining provider-agnostic?

---

## Table of contents

1. [Design principles](#design-principles)
2. [Overall architecture](#overall-architecture)
3. [Project terminology](#project-terminology)
4. [Runtime (Orkestrator kernel)](#runtime-orkestrator-kernel)
5. [Role contracts](#role-contracts)
6. [Provider adapters (Crews)](#provider-adapters-crews)
7. [ACP overview](#acp-overview)
8. [Mob lifecycle](#mob-lifecycle)
9. [Session lifecycle](#session-lifecycle)
10. [Boss Check and validation](#boss-check-and-validation)
11. [Logbook, Shouts, and artifacts](#logbook-shouts-and-artifacts)
12. [CLI concepts](#cli-concepts)
13. [MVP scope and deferred work](#mvp-scope-and-deferred-work)
14. [Related documents](#related-documents)

---

## Design principles

### Runtime Authority Principle

**The Runtime owns reality. Workers only propose.**

Lifecycle, execution, persistence, side effects, validation, and final Job decisions are Runtime-owned. Providers and AI systems may propose artifacts and plans; only Runtime commits state.

Canonical statement: [`architecture/RUNTIME_AUTHORITY_PRINCIPLE.md`](architecture/RUNTIME_AUTHORITY_PRINCIPLE.md).  
Cross-project lessons: [`architecture/ARCHITECTURAL_LESSONS.md`](architecture/ARCHITECTURAL_LESSONS.md).

### Propose → validate → execute

All control-plane changes follow one pipeline:

| Phase | Actor | Responsibility |
|-------|--------|----------------|
| **Propose** | Foreman, Meks (via Crew adapters) | Emit ACP messages with `proposal: true` |
| **Validate** | Orkestrator runtime | Admission checks: role allow-list, contract allow/forbid, budgets |
| **Execute** | Orkestrator runtime | Mutate Job/Mob/Mek state, commit artifacts, write Logbook |

Providers **never** mutate runtime state directly.

### Dumb kernel, smart workers

The runtime is intentionally **deterministic and minimal**: lifecycle, state, logging, admission, budgets, sessions, and error surfacing. Reasoning lives in **Crew adapters** (Foreman and Mek roles). The kernel enforces contracts; workers supply intelligence.

### Progressive escalation with budgets

Jobs carry a **Budget** with retry, token, time, and context limits. In MVP, only the **retry counter** is enforced (e.g. on `escalate` proposals and Mek completion recovery). Token, time, and context fields exist for future metering but are **not** tied to real adapter telemetry in MVP.

### Provider-agnostic interchangeability

Every Crew implements the same `ProviderAdapter` interface. The runtime routes roles to crews by **configuration** (Foreman crew, per-role crew map), not by hard-coded provider names. No adapter receives privileged runtime APIs.

### Architectural decisions (actor model)

| ADR | Decision |
|-----|----------|
| **ADR-Actor-01** | **Reject** provider-as-OS — an AI vendor is not the operating system |
| **ADR-Actor-01A** | **Modify** to accept propose / validate / execute — AI proposes; runtime validates and executes |
| **ADR-MVP-01** | Ship mock adapters; defer real OpenCode / CLI-Anything adapters |
| **ADR-MVP-02** | Map GO “Orkestrator reasoning provider” → **Foreman**; **Orkestrator** remains the runtime |

---

## Overall architecture

Orkestrator is a **single-user local CLI** application (V1). ACP is used **everywhere internally** for control messages. There is no GUI, no multi-user server, and no cloud deployment in MVP.

### Control-plane flow

```
WarBoss
  │
  ▼
CLI (`ork`)
  │
  ▼
Orkestrator (runtime) ─────────────────────────────────────────┐
  │                                                            │
  ├─► Launch Foreman on configured Crew                        │
  ├─► Foreman proposes ACP (Mob, Mek spawn, validate request)  │
  ├─► Runtime admits / rejects each proposal                   │
  ├─► Runtime assigns Meks to Crews (may differ per role)      │
  ├─► Meks run on assigned Crews (planner → developer → reviewer)│
  ├─► Runtime commits artifacts after admitted proposals       │
  ├─► Runtime runs Boss Check (validation)                     │
  ├─► Runtime persists Job snapshot + Logbook                  │
  └─► Foreman destroyed, session shutdown                      │
                                                               │
Crew adapters (mock-alpha, mock-beta, mock-fail) ◄─────────────┘
  return proposals + artifact text only
```

### Layered view

| Layer | Components | Mutates state? |
|-------|------------|----------------|
| **Human** | WarBoss | Submits Job request via CLI |
| **Interface** | `ork` CLI, Orky skin strings | No (stdout presentation only) |
| **Kernel** | `OrkestratorRuntime`, admission, validation, persistence | Yes (sole writer) |
| **Contracts** | Role definitions (Foreman, Planner, Developer, Reviewer) | No (enforced by kernel) |
| **Protocol** | ACP message types and envelopes | No (carried in proposals) |
| **Providers** | `ProviderAdapter` implementations (Crews) | No (proposals only) |
| **Persistence** | Workshop workspace, session dir, Logbook, artifacts | Written by kernel only |

### Locked invariants (MVP + Hardening)

1. Providers never mutate runtime state directly.
2. Propose → validate → execute for all control changes.
3. All Crews use the same adapter interface.
4. Role contracts define allow/forbid; runtime enforces.
5. Skins (Orky) change wording only — never protocol or outcomes.
6. **ACP proposal identity is bound by the runtime** to the executing role (ADR-SEC-01) — provider `from_role` is not authoritative.
7. **Artifacts are sandboxed** under the session artifacts directory with size limits (ADR-SEC-02).

---

## Project terminology

Orkestrator uses **Orky-flavored names** in the CLI skin; protocol, Logbook, and ACP remain professional. Below is the canonical glossary.

| Term | Meaning | MVP status |
|------|---------|------------|
| **AgentOS** | Product name for the agent orchestration stack; MVP ships as the `orkestrator` Python package | Implemented |
| **WarBoss** | The human user who submits Jobs and receives results | Implemented (CLI user) |
| **Orkestrator** | Deterministic runtime / control plane / **source of truth** — **not** an AI provider | Implemented |
| **Foreman** | AI **reasoning module** that **proposes ACP only**; launched on a Crew; destroyed after Job | Implemented |
| **Mob** | Temporary team assembled for **one Job** (Planner, Developer, Reviewer in MVP) | Implemented |
| **Mek** | A worker **role instance** within a Mob (e.g. Mek:planner) | Implemented |
| **Crew** | A provider behind a `ProviderAdapter` (e.g. `mock-alpha`, `mock-beta`) | Implemented (mocks) |
| **Job** | A single WarBoss request from acceptance through validation and completion/failure | Implemented |
| **Workshop** | Local workspace root where sessions and artifacts live (default: `./.orkestrator`) | Implemented |
| **Boss Check** | Runtime-owned validation gate before Job completion | Implemented (automated rules) |
| **Logbook** | Append-only session log directory; primary file `shouts.jsonl` | Implemented |
| **Shout** | One append-only Logbook record (kind, message, timestamp, optional job_id, data) | Implemented |
| **ACP** | Agent Communication Protocol — JSON control messages between roles and runtime | Implemented |
| **Orky skin** | English template strings for CLI status (e.g. “OI WARBOSS”, “Mob built”) | Implemented |
| **Brain** | Conceptual term for AI reasoning capacity; in MVP realized as **Foreman + Mek roles on Crews**, not a separate component | Terminology only |
| **Bitz** | Conceptual term for CLI/tooling hosts (e.g. future CLI-Anything integration); **not** a separate runtime module in MVP | Terminology / future |

**GO mapping:** Documentation that says “launch an Orkestrator reasoning provider” means **launch Foreman** on a Crew. Orkestrator stays the kernel.

---

## Runtime (Orkestrator kernel)

The kernel is `OrkestratorRuntime` (`orkestrator.runtime`). It owns:

- **Session** creation and shutdown
- **Job** lifecycle and status transitions
- **Foreman** launch and proposal execution
- **Mob / Mek** creation, assignment, and execution order
- **ACP admission** (validate) and **state execution**
- **Artifact** commit to Job state and filesystem
- **Boss Check** invocation (`validate_job_outputs`)
- **Budget** gates (retry counter in MVP)
- **Persistence** (`job.json`, artifacts, Logbook)
- **Error recovery** — failures surface into Job status + Logbook; no silent provider bypass

### Job status model

| Status | Typical trigger |
|--------|-----------------|
| `draft` | Job created |
| `planned` | Foreman launched |
| `executing` | Mob admitted; Meks running |
| `waiting_review` | All Meks finished; validation starting |
| `completed` | Boss Check passed |
| `failed` | Admission error, unhealthy crew, validation failure, or unhandled exception |
| `shutdown` | Session ended (reserved in enum) |

### Configuration (MVP)

| Setting | Default | Purpose |
|---------|---------|---------|
| `workspace` | `./.orkestrator` | Workshop root |
| `foreman_crew` | `mock-alpha` | Crew for Foreman role |
| `role_crew_map` | planner→`mock-alpha`, developer→`mock-beta`, reviewer→`mock-alpha` | Per-Mek Crew assignment |
| `adapters` | `default_registry()` | Registered Crew adapters |

The default role→crew map **spreads roles across crews** to prove multi-provider orchestration in tests and demo.

### Mek execution order

Meks run in fixed order: **planner → developer → reviewer**. The runtime assigns each Mek to a Crew, calls `adapter.run_role`, admits artifact and completion proposals, then advances. Foreman proposals are executed **eagerly in order**; there is no interactive replanning loop in MVP.

---

## Role contracts

Role contracts (`orkestrator.contracts`) define **what a role may do**. Providers execute roles; the runtime enforces contracts during ACP admission.

Each `RoleContract` includes:

- **mission** — purpose of the role
- **responsibilities**, **inputs**, **outputs**
- **allowed_actions** / **forbidden_actions**
- **communication_format**
- **completion_criteria**

The `allows(action)` helper checks forbidden list first, then allowed list (plus generic `propose_acp`).

### MVP roles

| Role | Mission (summary) | May propose (via ACP) | Forbidden (examples) |
|------|-------------------|----------------------|----------------------|
| **foreman** | Propose Mob and coordination plan | `mob.create`, `mek.spawn`, `mek.assign`, `validate.request`, `status`, `escalate`, `job.complete` | `spawn_process`, `write_state`, `skip_boss_check`, `mutate_permissions`, `execute_privileged` |
| **planner** | Produce implementation plan artifact | `artifact.ref`, `mek.complete`, `status` | `spawn_process`, `write_state`, `approve_job` |
| **developer** | Produce primary deliverable artifact | `artifact.ref`, `mek.complete`, `status` | same as planner |
| **reviewer** | Review plan and deliverable; emit verdict | above + `escalate` | same as planner |

### MVP Mob composition

The default Mob contains three Meks: **Planner**, **Developer**, **Reviewer** (`MVP_MOB_ROLES`). Foreman may propose `mob.create` with an explicit role list; spawn proposals can add individual Meks. Different Meks may run on **different Crews** via `role_crew_map`.

---

## Provider adapters (Crews)

All Crews implement `ProviderAdapter` (`orkestrator.adapters.base`).

### Interface

```text
ProviderAdapter
├── name: str
├── capabilities: tuple[str, ...]   # e.g. plan, code, review, foreman
├── health() -> bool
└── run_role(ctx: AdapterContext) -> AdapterResult
```

**AdapterContext** — read-only view: `job_id`, `role` (contract), `warboss_request`, `artifacts`, `available_crews`, `extras`.

**AdapterResult** — `proposals` (ACP list), optional `artifact_name` / `artifact_body`, `notes`. Providers return content; the runtime commits artifacts only after admitted `artifact.ref` proposals.

### Capability routing

| Mek role | Required capability |
|----------|---------------------|
| foreman | `foreman` |
| planner | `plan` |
| developer | `code` |
| reviewer | `review` |

Before assignment, the runtime checks Crew **health** and **capability** match. Unhealthy crews cause observable Job failure.

### MVP adapters (ADR-MVP-01)

| Crew | Purpose |
|------|---------|
| `mock-alpha` | Healthy stand-in AI crew; full foreman + worker roles |
| `mock-beta` | Second healthy crew; same contract, different artifact stamping — proves interchangeability |
| `mock-fail` | Unhealthy crew (`health() → False`) for failure observability tests |

Real **OpenCode** and **CLI-Anything** adapters are **deferred**. Mocks validate the architecture experiment without vendor SDKs or process control.

---

## ACP overview

ACP (Agent Communication Protocol) is the **control message** layer. Payload content for work products lives in **artifacts** and Logbook refs, not in bulk ACP bodies.

Full type tables and admission rules: [ACP-MVP.md](ACP-MVP.md).

### Message envelope

```json
{
  "id": "uuid",
  "type": "mob.create",
  "job_id": "uuid",
  "from_role": "foreman",
  "proposal": true,
  "payload": {}
}
```

| Field | Meaning |
|-------|---------|
| `proposal: true` | Untrusted; must pass admission before execution |
| `proposal: false`, `from_role: runtime` | Runtime-authored; pre-trusted but typed |
| `from_role` | `foreman`, `mek:planner`, `runtime`, etc. |

### MVP message types

| Type | Typical proposer | Effect when admitted |
|------|------------------|----------------------|
| `foreman.launch` | runtime | Session notes Foreman crew |
| `foreman.destroy` | runtime | Foreman lifecycle end |
| `mob.create` | foreman | Runtime creates Mob |
| `mek.spawn` | foreman | Runtime adds Mek |
| `mek.assign` | runtime | Bind Mek → Crew (logged) |
| `mek.complete` | mek | Mark Mek completed |
| `artifact.ref` | mek | Commit artifact body to Job + filesystem |
| `validate.request` | foreman | Log validation request |
| `validate.result` | runtime | Record validation outcome |
| `escalate` | foreman / mek | Consume retry budget |
| `status` | any admitted role | Log status |
| `job.complete` | foreman | Logged; runtime still requires Boss Check |

Additional enum values exist (`job.create`, `shutdown`) for completeness; MVP flow centers on the types above.

### Admission pipeline

1. **Proposer role allow-list** — e.g. Foreman cannot propose `artifact.ref` in MVP.
2. **Role contract** — action mapped from ACP type must be allowed and not forbidden.
3. **Budget** — `escalate` rejected if retry budget exhausted.
4. **Schema / required fields** — minimal in MVP.

Rejected proposals are logged as `acp.reject` in the Logbook and **do not** mutate state. Failed admission during `admit_and_execute` raises `AdmissionError`.

---

## Mob lifecycle

A Mob exists for **one Job** and is created when an admitted `mob.create` proposal executes.

### States

```text
Foreman proposes mob.create (+ optional mek.spawn)
        │
        ▼
Mob created — Meks in PROPOSED
        │
        ▼
Runtime assigns each Mek to Crew (mek.assign) → ASSIGNED
        │
        ▼
adapter.run_role → EXECUTING
        │
        ▼
artifact.ref + mek.complete admitted → COMPLETED
        (or runtime force-complete if artifact present but complete missing, within retry budget)
```

### Creation

- Foreman typically proposes `mob.create` with roles `["planner", "developer", "reviewer"]`.
- Optional `mek.spawn` proposals add Meks; duplicate role spawn is idempotent.

### Execution

- Runtime iterates roles in order: planner, developer, reviewer.
- Each Mek receives artifacts accumulated from prior Meks (e.g. developer sees `plan.md`).
- Missing Mek for a required role → `AdmissionError`.

### Dissolution

- On Job terminal state the runtime emits `mob.destroy`, sets `mob.dissolved=True`, and commits `foreman.destroy` (ADR-LIFE-01).
- Session shutdown follows Job completion or failure.

---

## Session lifecycle

Each CLI invocation (or test run) creates one **session**.

### Directory layout

```text
<workspace>/                          # Workshop (default: .orkestrator)
  sessions/
    <session_id>/
      job.json                        # pointer to latest job (ADR-LIFE-01)
      jobs/
        index.json
        <job_id>.json                 # per-job snapshot
      logbook/
        shouts.jsonl                  # Append-only Shout stream
      artifacts/
        plan.md
        deliverable.md
        review.md
```

### Session phases

| Phase | Logbook / skin |
|-------|----------------|
| **Boot** | `session.start`; Orky: “Workshop awake” |
| **Job** | `job.create`, ACP admit/reject, artifact commits, validation |
| **Shutdown** | `session.shutdown`; Foreman `foreman.destroy` logged on persist; Orky: “Workshop quiet” |

`session_id` is generated at runtime init. Multiple Jobs per session are structurally possible in the runtime’s `_jobs` map, but the MVP CLI runs **one Job per invocation**.

---

## Boss Check and validation

**Boss Check** is the runtime gate that decides whether a Job may complete. It is **not** an interactive WarBoss approval prompt in MVP.

MVP implementation (`validate_job_outputs`):

- Required artifacts: `plan.md`, `deliverable.md`, `review.md`
- Review artifact must contain `Verdict: ACCEPT`
- Mob must exist with at least three Meks

Outcome is recorded via `validate.result` ACP and `validate.result` Shout. Foreman may propose `job.complete`, but the runtime **still requires** Boss Check to pass before `JobStatus.COMPLETED`.

---

## Logbook, Shouts, and artifacts

| Concept | Description |
|---------|-------------|
| **Logbook** | Session subdirectory `logbook/`; audit and replay trail |
| **Shout** | One JSON line in `shouts.jsonl`: `kind`, `message`, `ts`, `id`, optional `job_id`, `data` |
| **Artifact** | Work product (markdown in MVP); committed to `job.artifacts` and `artifacts/<name>` only after admitted `artifact.ref` |

Representative Shout kinds: `session.start`, `job.create`, `acp.admit`, `acp.reject`, `mob.create`, `artifact.commit`, `validate.result`, `job.fail`, `session.shutdown`.

ACP payloads and Shout `data` use JSON dicts — no protobuf or schema versioning in MVP.

---

## CLI concepts

The WarBoss interface is the `ork` command (`orkestrator.cli`).

### Commands

| Command | Purpose |
|---------|---------|
| `ork run <request...>` | Submit a Job; optional `--foreman <crew>`, `--json` for job snapshot |
| `ork demo` | Run the MVP validation scenario (fixed hello-world request) |
| `ork crews` | List registered crews, capabilities, and health |

### Global options

| Option | Default | Meaning |
|--------|---------|---------|
| `--workspace` | `./.orkestrator` | Workshop path |

### stdout layers

1. **Orky skin** — human-friendly status lines via `on_skin` callback
2. **Result block** — `status`, `validation`, `session`, `logbook` paths, `final_result` or `error`
3. **Optional JSON** — full `job.to_dict()` when `--json` is set

Protocol and Logbook remain professional; Orky wording is **presentation only**.

### Exit codes

- `0` — Job `completed`
- `1` — Job `failed` or validation failed
- `2` — CLI usage error

---

## MVP scope and deferred work

### Implemented (MVP)

- Single-user local CLI
- Deterministic runtime with ACP admission
- Foreman + Planner / Developer / Reviewer Mob
- Mock Crew adapters (`mock-alpha`, `mock-beta`, `mock-fail`)
- Multi-crew role assignment via config
- Session Logbook (`shouts.jsonl`) and artifact persistence
- Automated Boss Check
- Retry budget enforcement
- Orky skin (English templates)

### Not implemented (do not assume)

| Area | MVP limitation |
|------|----------------|
| GUI | CLI only |
| Multi-user / cloud | Local single user |
| Real OpenCode / CLI-Anything adapters | Present; Supported pair is policy-gated (see Alpha product entry) |
| Interactive Boss Check | Automated rules only |
| Token / context metering | UTF-8 byte proxy; not provider tokenizer truth |
| Time budget | Phase-boundary wall-clock enforced (not mid-adapter) |
| Workshop long-term memory | Session-scoped Logbook + artifacts |
| Bounded REVISE replan | **Implemented** (ALPHA-007) under `Budget.retry` |
| OS-level sandboxing | Contract allow-lists only |
| ACP schema versioning | JSON dicts |
| Mid-adapter hard kill | Cooperative cancel only (ALPHA-008); process preempt needs ADR |

See [KNOWN_LIMITATIONS.md](KNOWN_LIMITATIONS.md) and [NEXT_STEPS.md](NEXT_STEPS.md) for follow-ups.

---

## Related documents

| Document | Contents |
|----------|----------|
| [architecture/RUNTIME_AUTHORITY_PRINCIPLE.md](architecture/RUNTIME_AUTHORITY_PRINCIPLE.md) | Runtime owns reality; workers propose |
| [architecture/ARCHITECTURAL_LESSONS.md](architecture/ARCHITECTURAL_LESSONS.md) | Transferable / rejected patterns (ARCH-001) |
| [CONSTITUTION.md](CONSTITUTION.md) | Immutable rules and naming |
| [PHILOSOPHY.md](PHILOSOPHY.md) | Why the architecture exists |
| [ACP-MVP.md](ACP-MVP.md) | ACP types and admission detail |
| [DOCUMENTATION_REVIEW.md](DOCUMENTATION_REVIEW.md) | Doc consistency review |
| [hardening/HARDENING_SUMMARY.md](hardening/HARDENING_SUMMARY.md) | Phase 3 hardening outcome |
| [ARCHITECTURE_DECISION_RECORDS/](ARCHITECTURE_DECISION_RECORDS/) | Hardening ADRs |
| [qa/FINAL_VALIDATION_REPORT.md](qa/FINAL_VALIDATION_REPORT.md) | Adversarial MVP validation verdict |
| [ADR-MVP-01-mock-providers.md](ADR/ADR-MVP-01-mock-providers.md) | Mock adapter decision |
| [ADR-MVP-02-foreman-naming.md](ADR/ADR-MVP-02-foreman-naming.md) | Foreman vs Orkestrator naming |
| [KNOWN_LIMITATIONS.md](KNOWN_LIMITATIONS.md) | MVP gaps |
| [README.md](../README.md) | Quick start |

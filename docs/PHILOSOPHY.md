# AgentOS / Orkestrator — Design Philosophy

**Companion to:** [CONSTITUTION.md](CONSTITUTION.md) Rev 2  
**Audience:** Architects, contributors, and WarBosses who want to understand *why*, not just *what*

---

## 1. An OS for Intelligent Work, Not Another AI Assistant

Most “AI coding tools” are assistants: one model, one chat, one context window, one personality. You ask; it answers. Authority and memory live in the conversation. That model breaks down for real work — multi-step jobs, multiple specialists, provider outages, audit requirements, and a human who must stay in charge.

**AgentOS is different.** It is an operating system metaphor applied to intelligent work:

| Assistant mental model | AgentOS mental model |
|------------------------|----------------------|
| “Talk to the AI” | “Submit a Job to the Workshop” |
| Context = chat history | Context = Workshop + Logbook + artifacts |
| Model decides and acts | Workers propose; kernel commits |
| One brain does everything | Mob of Meks with role contracts |
| Failure = try again in chat | Failure = observable escalation ladder |
| User approves implicitly | WarBoss Boss Check explicitly |

The north star is not “smarter chat.” It is **reliable coordination of unreliable intelligence** under human command.

**MVP status:** Single CLI Job pipeline (planner → developer → reviewer) with mock Crews. Full Workshop memory and interactive Boss Check are Constitutional (target).

---

## 2. Dumb Kernel, Smart Workers

Operating system kernels are not supposed to be clever about application logic. They schedule, isolate, enforce permissions, and recover from faults. Application intelligence lives in processes.

AgentOS applies the same split:

- **Orkestrator (kernel)** — Deterministic. Same inputs → same admission decisions. Owns truth.
- **Foreman + Meks (workers)** — Replaceable reasoning. May be wrong, slow, or unavailable.
- **Crews + Brains (execution substrate)** — Vendor-specific; interchangeable behind adapters.

### Why the kernel must stay dumb

If the Orkestrator “thinks” about code, design, or research, it becomes another coding agent — competing with Meks, bloating the trust boundary, and hiding failures inside the component that is supposed to be trustworthy.

ADR v1.0 locked minimal kernel intelligence. ADR-Actor-01 **rejected** collapsing the kernel into a provider session. The salvage — and the clarified intent per ADR-Actor-01A — is:

> Native deterministic Orkestrator + optional ephemeral Foreman that **proposes** plans.

Intent classification (L0/L1/L2) is the **only** narrow exception: classify the WarBoss request, never execute the Job.

### Foreman is a worker, not a co-kernel

The Foreman feels like a “manager.” That is intentional UX. Architecturally, it is still an **untrusted proposer** running on a Crew adapter under a Role Contract. The runtime launches it, admits its ACP, executes admitted effects, and destroys it when the Job ends.

The greatest long-term risk is **Foreman scope creep** — re-absorbing spawn, budget, validation, or persistence into the planner session. The Constitution exists to push back.

---

## 3. Unreliable Workers

Traditional orchestration assumes workers are mostly reliable: they crash, but they don’t hallucinate policy, invent permissions, or “kind of” complete tasks.

AI providers violate that assumption constantly:

| Failure mode | System response (Constitutional) |
|--------------|----------------------------------|
| Timeout / crash | Shout + retry budget or escalate |
| Unhealthy Crew | Fail Job observably; do not route silently |
| Malformed ACP | Reject at admission; log `acp.reject` |
| Wrong artifact | Reviewer + Boss Check |
| Prompt drift | Irrelevant — policy is in kernel + contracts, not prompt |
| Provider swap mid-Job | Foreman destroyed per Job; kernel state survives |

**Design implication:** Never trust a provider’s claim that something happened. Trust only **runtime commits** after admission.

**MVP status:** `mock-fail` exercises unhealthy crew path. Malformed proposal rejection tested. Full escalation ladder and peer review **not implemented**.

---

## 4. Propose → Validate → Execute

This is the control-plane heartbeat of AgentOS.

```
┌─────────────┐     propose      ┌─────────────┐     admit/reject   ┌─────────────┐
│  Foreman /  │ ───────────────► │  Orkestrator │ ────────────────► │   Execute   │
│    Mek /    │   ACP message    │   validate   │                   │   commit    │
│   Crew      │   proposal:true  │   contracts  │                   │  state/IO   │
└─────────────┘                  │   budgets    │                   └─────────────┘
                                 └─────────────┘
                                        │
                                        ▼ reject
                                   Shout acp.reject
                                   (zero mutation)
```

### Validate means

1. **Proposer allow-list** — Is this role permitted to propose this ACP type?
2. **Role contract** — Does `allows(action)` pass and `forbidden` not trigger?
3. **Budget** — Retries, tokens, time, context (as implemented)
4. **Schema** — Required fields present (MVP: minimal)

### Execute means

Only the runtime writes Job state, creates Mobs, assigns Meks, commits artifacts to Logbook, and records validation results.

### Why ADR-Actor-01A matters

The original “Orkestrator as Actor” proposal used verbs like “becomes,” “creates,” and “coordinates” — which sound like commit authority. The clarified model uses the same verbs **only as proposals**. That single shift is the difference between an OS and a cosplay router.

**Forbidden:** Provider becomes Orkestrator.  
**Required:** Runtime delegates planning to Foreman; Orkestrator remains authoritative.

---

## 5. Capability Before Brand

WarBosses and developers naturally ask: “Should we use OpenCode or Cursor for this?” AgentOS asks instead: “Which **capability** satisfies this step?”

| Question | Answer |
|----------|--------|
| Who plans? | Role `foreman` on a Crew with `foreman` capability |
| Who codes? | Role `developer` on a Crew with `code` capability |
| Who reviews? | Role `reviewer` on a Crew with `review` capability |

Brand names appear only in adapter registration and WarBoss configuration — never in routing logic.

### Reference adapters (V1)

1. **OpenCode** — Reference AI Crew shape (spawn session, run role, health)
2. **CLI-Anything** — Reference tool/Crew shape (may be Bitz-host; ADR pending)

Additional providers (Cursor, Claude Code, Gemini CLI, Aider, LM Studio, etc.) integrate **without architectural change** by implementing the same capability surface.

**MVP status:** Capability routing proven across `mock-alpha` and `mock-beta`. Real adapters deferred.

---

## 6. Workshops Own Knowledge (Conversation Is Temporary)

Chat UIs treat the thread as memory. That is convenient and dangerous: context rots, details vanish, and “what the AI remembers” is not auditable.

AgentOS inverts this:

| Ephemeral | Durable |
|-----------|---------|
| Provider session / chat | Workshop directory |
| Foreman reasoning trace | Logbook (Shouts) |
| Mob | Artifacts (`plan.md`, `deliverable.md`, `review.md`) |
| Single Job context | Cross-session Workshop memory (Constitutional) |

**Philosophy:** Knowledge belongs to the **Workshop**, not the conversation. Conversations are execution exhaust; Logbook + artifacts are the record of truth.

### Logbook and Shouts

A **Shout** is an append-only event: ACP admissions, rejections, state transitions, validation, failures. Shouts enable replay, debugging, and future GUI timelines.

**MVP status:** Session-scoped Logbook under `.orkestrator/sessions/<id>/logbook/shouts.jsonl`. Workshop-wide durable layout **not implemented**.

---

## 7. Local First, WarBoss in Control

V1 is deliberately **single-user local CLI**:

- One WarBoss
- One workspace
- One configuration
- No AgentOS multiplayer networking

This is not a statement that AI must run offline. Crew adapters may call remote APIs. It means **the control plane is yours** — not a shared cloud OS with auth, sync, and conflict resolution.

### WarBoss authority

The WarBoss:

- Issues Jobs (intent)
- Owns the Workshop
- Is the final escalation target in the progressive ladder
- Holds consequential approval via **Boss Check** (Constitutional: interactive tiers; MVP: automated rules)

AgentOS **coordinates**. The WarBoss **decides**.

**MVP status:** No interactive Boss Check prompt. Automated validation checks required artifacts + reviewer ACCEPT verdict.

---

## 8. Explicit Over Implicit

Silent behavior is unacceptable in a system that must be trusted and replayed.

Everything important must be visible:

| Implicit (rejected) | Explicit (required) |
|---------------------|---------------------|
| “The AI created a Mob” | `mob.create` ACP admitted → Shout |
| “It probably finished” | `mek.complete` admitted or runtime force-complete Shout |
| “Validation passed” | `validate.result` with reasons |
| “Retry happened” | `escalate` Shout + budget decrement |
| “Job done” | Boss Check pass + `job.json` persisted |

### ACP vs presentation

- **ACP** — Professional, typed, auditable
- **Orky skin** — Short, personality, stdout-only

The WarBoss may see “Boss Check... Lookin' at loot.” The Logbook records `validate.result` with structured reasons.

---

## 9. Replace Everything Except Core Principles

AgentOS is designed for a 5-year horizon where today’s providers are tomorrow’s legacy.

| Replaceable | Immutable |
|-------------|-----------|
| Crews / adapters | Propose → validate → execute |
| Brains (models) | Native deterministic kernel |
| Bitz (tools) | Role contract enforcement |
| Foreman prompts / Crew | WarBoss final authority |
| Validation engines | ACP admission before commit |
| Logbook storage backend | Unreliable-worker assumption |
| Orky skin (or none) | Capability-before-brand routing |
| Schedulers / escalation policies | Core principles in Constitution |

If a proposed change requires breaking an immutable rule, it is not a feature — it is a **new product**.

---

## 10. Orky Personality Without Changing Protocol

Orky is inspired by a rough workshop crew: short sentences, strong verbs, Warhammer-adjacent flavor **without** importing trademarked army soup into core architecture.

### What Orky is

- A **presentation layer** on CLI stdout
- Tone: direct, slightly chaotic surface; engineered underneath
- Reduces corporate verbosity (“Initializing Provider Registry...”) in favor of human-scannable status

### What Orky is not

- Not roleplay that alters behavior
- Not ACP field names or log kinds
- Not an excuse to hide errors (failures must still be clear)
- Not the Orkestrator pretending to be the WarBoss

> The user sees personality. The system sees protocol.

### Skin rules

1. Skins map **event kinds → template strings** only.
2. Skins receive structured context (crew name, role, reason); they do not branch on business logic.
3. Multiple skins may exist; Orky is the default V1 skin.
4. Internal terms in ACP remain professional even when Orky says “Mob built.”

**Example (MVP):**

| Event | Orky (stdout) | Logbook (professional) |
|-------|---------------|------------------------|
| Boot | “OI WARBOSS. Workshop awake.” | `session.start` |
| Reject | “Foreman shout no fit. Orkestrator say no.” | `acp.reject` + reason |
| Success | “GOOD. Job done. Loot in Logbook.” | `validate.result` ok=true |

---

## 11. Progressive Escalation (Philosophy of Recovery)

Blind retry is how runaway cost and silent corruption happen. AgentOS escalates **through stages**, each consuming budget:

```
Attempt
  ↓ (failure, budget ok)
Self Retry
  ↓
Peer Review          ← actor definition: Constitutional (target)
  ↓
Alternative Crew
  ↓
Alternative Brain
  ↓
WarBoss
```

**Philosophy:** Recover at the cheapest competent layer first. Escalate evidence, not hope. When budgets exhaust, stop — do not loop forever.

**MVP status:** Retry counter + `escalate` ACP only. Peer review actor, alternative Crew/Brain routing, and WarBoss prompt **not implemented**.

---

## 12. The Foreman Layer (Why It Exists)

Without a Foreman, the Orkestrator must either:

- Micromanage every Mek step (kernel bloat), or
- Push all planning into Meks (coordination chaos)

The Foreman is the **ephemeral Job manager** — but architecturally subordinate:

```
WarBoss → Orkestrator → Foreman → Mob → Meks → Crew → Brains
```

It breaks work into tasks, proposes assignments, tracks progress **as proposals**, requests validation, and reports via ACP. When the Job ends, the Foreman is destroyed. The next Job may use a different Foreman Crew.

This prevents the monolithic “one AI runs everything” anti-pattern while keeping the kernel out of planning details.

---

## 13. Relationship to the MVP

The MVP exists to answer one question:

> Can a deterministic runtime orchestrate multiple interchangeable AI providers through role contracts while remaining provider-agnostic?

**Provisional answer (mock adapters):** Yes.

The MVP deliberately defers: real adapters, L1/L2 intent, full budgets, Workshop memory, interactive Boss Check, replanning loops, and ACP schema versioning. Those gaps do not weaken the philosophy — they mark the boundary between **proven architecture** and **Constitutional (target)**.

When implementation catches up, update MVP status callouts in CONSTITUTION.md — not the principles.

---

## 14. Reading Order

1. **PHILOSOPHY.md** (this document) — why
2. **CONSTITUTION.md** — what must hold
3. **docs/ARCHITECTURE.md** — MVP control-plane flow
4. **docs/ACP-MVP.md** — message catalog
5. **docs/ADR/** — decision history

---

## Closing

AgentOS does not try to be the smartest model in the room. It tries to be the **most trustworthy room** — where unreliable workers can propose, a deterministic kernel can refuse, a WarBoss can command, and every decision leaves a Shout in the Logbook.

That is intelligent work with an operating system — not another assistant.

[REDACTED]

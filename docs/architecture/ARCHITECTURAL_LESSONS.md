# Architectural Lessons

**Mission:** ARCH-001  
**Source:** Independent CTO reconnaissance `ARCH-RECON-001` (AI Job Scraper × Orkestrator)  
**Status:** Permanent engineering reference — **documentation only**  
**Runtime impact:** None  

Companion: [`RUNTIME_AUTHORITY_PRINCIPLE.md`](RUNTIME_AUTHORITY_PRINCIPLE.md)

---

## Purpose

Capture architectural knowledge validated across two different systems so future contributors do not:

- reinvent rejected patterns  
- confuse product pipelines with the Orkestrator kernel  
- silently drift from Runtime Authority  

This file is **not** a roadmap and **not** a mission queue.

---

## 1. Transferable Engineering Patterns

These patterns appear in the Job Scraper host/worker design and are **compatible** with Orkestrator’s frozen model when applied at the right layer.

### Host owns side effects

**Pattern:** Only the host/runtime writes files, DB rows, or authoritative state; the AI returns text/proposals.

**Why compatible:** Matches Runtime Authority and Constitution I.2. Orkestrator already enforces this via ACP admission.

### Disposable workers

**Pattern:** Treat the AI CLI/session as ephemeral compute behind retries; kill or abandon hung workers without trusting them to clean up.

**Why compatible:** Workers are unreliable by Constitution principle 4. Orkestrator already isolates via adapters; process-level kill remains a **future** concern (see §4), not a license for workers to own lifecycle.

### Prompt contracts

**Pattern:** Each step has a fixed stdout shape (often JSON); the host parses and validates; workers are instructed not to write files themselves.

**Why compatible:** Aligns with provider prompts + Runtime validation. Strengthens “propose is not execute.”

### Separation of acquisition and reasoning

**Pattern:** Fetching external data (search/scrape/API) is an adapter concern; the LLM judges or plans over inlined context rather than browsing ad hoc as the system of record.

**Why compatible:** Orkestrator already separates Crew I/O from kernel commits. Domain acquisition must stay **outside** the kernel (adapters or future Workshops), never inside Runtime authority.

### Worker isolation

**Pattern:** Restrict worker tools/permissions so the model cannot edit the world; force proposals through the host.

**Why compatible:** Same intent as ProviderAdapter boundaries and ACP `proposal=true` admission. Orkestrator’s identity bind (ADR-SEC-01) is the control-plane form of isolation.

---

## 2. Architecture Decisions Already Validated

Independent observation of a second host-owned pipeline **increases confidence** in existing Orkestrator decisions (no contract thaw required):

| Orkestrator decision | Why reconnaissance reinforces it |
|----------------------|----------------------------------|
| **Runtime Authority** | Scraper’s explicit rule: host is SoR; model is `context → text` |
| **Provider abstraction** | Scraper swaps models behind one CLI runner; Orkestrator swaps Crews behind one adapter interface — same layering idea |
| **Fail-closed validation** | Scraper clamps/discards bad JSON scores; Orkestrator rejects bad ACP — never trust the model’s shape blindly |
| **Deterministic execution** | Scraper’s ordered pipeline + Orkestrator’s stage barriers both keep control flow on the host |
| **Bounded retries** | Orkestrator’s budgets / REVISE bound; Scraper’s documented unbounded outer loop is a **negative** example that validates I.8 |
| **Separation of orchestration and providers** | Scraper keeps Firecrawl ≠ OpenCode; Orkestrator keeps Runtime ≠ Crew — do not collapse layers |

---

## 3. Explicitly Rejected Patterns

Orkestrator **intentionally rejects** the following, even when they appear in successful product code elsewhere.

### God modules

**Reject:** One file owning acquire + AI runner + pipeline + persistence.

**Why:** Undermines testability, freeze surfaces, and provider interchange. Orkestrator keeps Runtime, adapters, validation, and CLI as separate concerns.

### Infinite retry loops

**Reject:** Outer `while True` over model pools until something “works.”

**Why:** Constitution I.8 — no infinite retry. Budgets and terminal Job statuses exist so operators get a deterministic end.

### Domain databases as Runtime state

**Reject:** Product SQLite (or similar) as the kernel’s Job/Mob authority.

**Why:** Runtime state is session Job JSON + logbook under Runtime control. Domain stores belong to products/Workshops, not the freeze kernel.

### UI-driven Runtime

**Reject:** Making SSE/dashboard/locks the source of orchestration truth.

**Why:** Skins and UIs are presentation (Constitution I.7). CLI/API may *trigger* Jobs; they must not become the authority that commits ACP.

### Domain-specific orchestration

**Reject:** Baking job-hunt (or any vertical) pipelines into the Orkestrator kernel.

**Why:** AgentOS is an OS for intelligent work, not a single vertical agent. Domain logic lives in adapters, prompts, or external apps.

### Product-specific pipelines as architecture

**Reject:** Treating a fixed ETL (resume → scrape → score → letter) as the AgentOS architecture.

**Why:** Orkestrator’s architecture is propose → validate → execute with role contracts. Product pipelines are **applications** on top (or beside), not replacements for the kernel.

---

## 4. Future Inspiration

**Observations only — not roadmap commitments, not mission orders, not ADRs.**

| Observation | Note |
|-------------|------|
| Generic provider health cache | Scraper’s healthy-model TTL file may inspire Experimental-crew ops docs later |
| Runtime event streaming | SSE-style progress is an operator UX idea; must not invert Runtime Authority |
| Process supervision improvements | Dual timeout + process-tree kill for hung CLI adapters may deserve a future ADR if cooperative cancel remains insufficient |
| Stronger prompt contract documentation | Per-step stdout schemas as contributor guidance (already partially present) |
| Lite readiness CLI | **Adopted in ALPHA-013** as `ork doctor` (PATH/workspace counts only — not a model health probe) |

Any of the above would require a **separate CTO-approved mission** (and an ADR if a frozen surface is touched). Listing them here does **not** authorize work.

---

## References

- Reconnaissance: conversation / mission `ARCH-RECON-001` (target: AI Job Scraper)  
- Principle: [`RUNTIME_AUTHORITY_PRINCIPLE.md`](RUNTIME_AUTHORITY_PRINCIPLE.md)  
- Canon: [`../CONSTITUTION.md`](../CONSTITUTION.md), [`../ARCHITECTURE.md`](../ARCHITECTURE.md), [`../PHILOSOPHY.md`](../PHILOSOPHY.md)  
- Freeze discipline: [`../alpha/ALPHA_ENGINEERING_GUIDELINES.md`](../alpha/ALPHA_ENGINEERING_GUIDELINES.md)

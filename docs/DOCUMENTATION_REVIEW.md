# Documentation Review — AgentOS / Orkestrator

**Reviewer:** Agent 3 (Documentation Reviewer)  
**Scope:** `ARCHITECTURE.md`, `CONSTITUTION.md`, `PHILOSOPHY.md` (Agents 1–2 deliverables)  
**Mode:** Documentation only — recommendations only; no architecture or implementation changes  
**Status:** Provisional framework + risk analysis (pre-merge)

---

## 1. Review method

### 1.1 Purpose

This document gives the parent agent a **repeatable merge gate** for the Documentation Mob outputs. It was produced **before** Agents 1–2 final text was available. Use it to:

1. Verify all four deliverables are mutually consistent.
2. Verify docs match **approved ADRs** and the **implemented MVP** (without treating aspirational V1 targets as shipped).
3. Surface contradictions, gaps, and maintenance debt as **recommendations**, not silent edits.

### 1.2 Source-of-truth hierarchy

When documents conflict, resolve in this order (highest wins):

| Priority | Source | Role |
|----------|--------|------|
| 1 | Formal ADRs in `docs/ADR/` | Locked decisions |
| 2 | `CONSTITUTION.md` | Governance + immutable rules |
| 3 | `PHILOSOPHY.md` | Rationale and design intent |
| 4 | `ARCHITECTURE.md` | System structure and lifecycles |
| 5 | `docs/ACP-MVP.md`, `KNOWN_LIMITATIONS.md`, `TEST_REPORT.md` | Protocol detail and MVP truth |
| 6 | Implementation (`src/orkestrator/`) | Ground truth for what exists today |
| 7 | External GO / planning drafts | Legacy wording only; must be mapped, not copied verbatim |

If a lower layer contradicts a higher layer, **recommend a doc fix** — do not reinterpret ADRs.

### 1.3 Review procedure (parent merge checklist)

1. **Inventory** — List every normative claim in each doc (roles, invariants, lifecycles, naming).
2. **Cross-walk** — Build a terminology matrix (see §5) across all four docs + ADRs.
3. **ADR trace** — Every architectural claim must cite or align with an ADR or be labeled *aspirational*.
4. **MVP boundary pass** — Tag each feature as *implemented*, *partial*, or *constitutional target* using `KNOWN_LIMITATIONS.md` and code.
5. **Duplication scan** — Same rule stated in multiple places must be identical or explicitly scoped (see §6).
6. **Contradiction scan** — Run §2 checklist; record pass/fail in §8.
7. **Recommendation pass** — Use §9 format only; no architecture changes.

### 1.4 Severity scale

| Level | Meaning | Action |
|-------|---------|--------|
| **BLOCKER** | Contradicts a locked ADR or invents shipped behavior | Must fix before merge |
| **MAJOR** | Ambiguity likely to mislead implementers or future ADR authors | Fix or add explicit disambiguation |
| **MINOR** | Wording, cross-link, or duplication hygiene | Fix when convenient |
| **INFO** | Observation; no doc change required | Log only |

### 1.5 Reviewers and independence

- Agent 3 produced this framework **without** Agents 1–2 final prose.
- Parent should re-run §2–§7 after merge and complete §8.
- Any finding that implies an ADR change → **recommend new ADR**, not silent doc override.

---

## 2. Contradiction checklist

Verify each item **passes** across `ARCHITECTURE.md`, `CONSTITUTION.md`, `PHILOSOPHY.md`, and ADRs.

### 2.1 Kernel vs AI roles

| # | Check | Expected alignment |
|---|-------|-------------------|
| C-01 | Orkestrator is the **deterministic runtime** / source of truth | ADR-Actor-01A, ADR-MVP-02, `ARCHITECTURE.md` naming table |
| C-02 | Orkestrator is **not** an AI provider, Crew, or replaceable Actor that owns OS guarantees | ADR-Actor-01 REJECT |
| C-03 | Foreman is the **AI reasoning module** that **proposes** ACP only | ADR-Actor-01A, ADR-MVP-02 |
| C-04 | Control flow is **propose → validate → execute**; providers never commit runtime state | ADR v1.0, invariant #2 in current `ARCHITECTURE.md` |
| C-05 | No doc implies a provider "becomes Orkestrator" for lifecycle ownership | ADR-Actor-01 rejection rationale |
| C-06 | Foreman lifecycle is **ephemeral per Job** (launch → propose → destroy) | MVP runtime flow in `ARCHITECTURE.md` |

### 2.2 Naming and presentation layer

| # | Check | Expected alignment |
|---|-------|-------------------|
| C-07 | **WarBoss** = human user (intent, orders, final authority) | ADR v1.0 naming lock |
| C-08 | **Boss Check** = validation gate (Orky label); not a synonym for WarBoss | ADR v1.0; distinguish from user role |
| C-09 | GO phrase **"Orkestrator reasoning provider"** maps to **Foreman**, not Orkestrator | ADR-MVP-02 |
| C-10 | Orky terms (WarBoss, Boss Check, Workshop, Shout, etc.) are **skin only**; ACP/logs stay professional | Invariant #5; `skin.py` contract |
| C-11 | No revival of **Boss → Orchestrator kernel** mapping from early Constitution Rev 1 drafts | Superseded by WarBoss lock |
| C-12 | Spelling: **Orkestrator** (product), not generic "Orchestrator", unless quoting external text | ADR v1.0 presentation table |

### 2.3 Providers, crews, and independence

| # | Check | Expected alignment |
|---|-------|-------------------|
| C-13 | **Crew** = provider behind `ProviderAdapter`; interchangeability via shared interface | ADR-MVP-01, invariant #3 |
| C-14 | **Mek** = worker role instance; **Mob** = temporary team for one Job | ADR v1.0 |
| C-15 | Providers **never** mutate runtime state directly | Invariant #1 |
| C-16 | Role contracts define allow/forbid; **runtime enforces** | Invariant #4, `contracts.py` |
| C-17 | Mock adapters are **architecture validation**, not proof of real CLI session control | ADR-MVP-01 consequences |
| C-18 | Real OpenCode / CLI-Anything adapters are **deferred**, not described as shipped | ADR-MVP-01, `KNOWN_LIMITATIONS.md` |

### 2.4 ACP and authority

| # | Check | Expected alignment |
|---|-------|-------------------|
| C-19 | ACP = control messages; artifact bodies live in Logbook / artifact refs | `ACP-MVP.md` |
| C-20 | `proposal: true` = untrusted; admission required before state change | `ACP-MVP.md` admission section |
| C-21 | `from_role: runtime` + `proposal: false` = runtime-authored commits | `ACP-MVP.md` |
| C-22 | Rejected proposals logged; **no state mutation** | `ACP-MVP.md`, runtime behavior |
| C-23 | `job.complete` from Foreman does **not** bypass runtime validation | `ACP-MVP.md` table note |

### 2.5 Scope, MVP, and V1 targets

| # | Check | Expected alignment |
|---|-------|-------------------|
| C-24 | V1 = **single-user local CLI**; no multi-user/cloud control plane as product scope | ADR v1.0 (read "no networking" as no AgentOS multiplayer plane) |
| C-25 | Progressive escalation + budgets are **constitutional**; MVP may only implement **retry** slice | `KNOWN_LIMITATIONS.md`, `state.py` Budget |
| C-26 | Boss Check in MVP = **automated** rules, not interactive WarBoss prompt | `KNOWN_LIMITATIONS.md` |
| C-27 | Workshop / Logbook durability across sessions = **not MVP** unless explicitly partial | `KNOWN_LIMITATIONS.md`, `NEXT_STEPS.md` |
| C-28 | L0/L1/L2 intent levels: docs must not imply L1 Brain is implemented if it is not | ADR v1.0 intelligence tiers; boot fallback to L0 |

### 2.6 Philosophy vs constitution

| # | Check | Expected alignment |
|---|-------|-------------------|
| C-29 | PHILOSOPHY explains **why**; CONSTITUTION states **what must hold** | Division of labor |
| C-30 | "OS for intelligent work, not another AI assistant" does not contradict dumb-kernel design | ADR-Actor-01A |
| C-31 | "Unreliable workers" assumption reflected in admission, health checks, failure visibility | ADR-MVP-01, test report |
| C-32 | "Replace everything except core principles" does not license violating immutable rules | CONSTITUTION immutable section |

---

## 3. Known contradiction risks (provisional)

These risks are **already present** in the approved architecture record, legacy GO text, or pre-mob docs. Agents 1–2 must not reintroduce them.

### 3.1 GO text: "Orkestrator reasoning provider" vs Foreman

| Risk | Detail |
|------|--------|
| **Source** | GO / MVP success criteria wording |
| **Resolution** | ADR-MVP-02: map phrase → **Foreman** |
| **Failure mode** | New docs call Foreman "Orkestrator" or describe Orkestrator as "the reasoning provider" |
| **Provisional severity** | BLOCKER if unresolved |

### 3.2 Boss vs WarBoss vs Boss Check

| Risk | Detail |
|------|--------|
| **Source** | Early Constitution Rev 1 mapped Boss → Orchestrator kernel; Orky skin calls user "Boss" in places |
| **Resolution** | ADR v1.0: User = **WarBoss**; Validation = **Boss Check** |
| **Failure mode** | "Boss" used for kernel, Foreman, or user interchangeably; "WarBoss Check" invented |
| **Provisional severity** | MAJOR |

### 3.3 Orkestrator-as-Actor: rejected, then clarified

| Risk | Detail |
|------|--------|
| **Source** | ADR-Actor-01 REJECTED provider-played Orkestrator owning OS; ADR-Actor-01A MODIFY accepted **Foreman proposes / kernel executes** |
| **Resolution** | Two-name model: **Orkestrator** = kernel; **Foreman** = optional AI coordinator |
| **Failure mode** | Docs collapse the appeal into "Actor model approved" or reintroduce "provider becomes Orkestrator" |
| **Provisional severity** | BLOCKER |

### 3.4 "Orkestrator understands" vs dumb kernel (L0)

| Risk | Detail |
|------|--------|
| **Source** | Product metaphor: "Orkestrator understands and delegates" vs ADR v1.0 minimal kernel intelligence |
| **Resolution** | Understanding at L0 = deterministic parsing/routing; optional L1 Brain for intent — **not** Foreman owning lifecycle |
| **Failure mode** | ARCHITECTURE implies LLM-in-kernel is required for every Job |
| **Provisional severity** | MAJOR |

### 3.5 Foreman vs Orkestrator responsibility bleed

| Risk | Detail |
|------|--------|
| **Source** | ADR v1.0 Foreman layer + workshop notes on boundary matrix |
| **Resolution** | Orkestrator owns: admission, budgets, validation execution, persistence, session; Foreman owns: coordination **proposals** only |
| **Failure mode** | Foreman "approves" jobs, assigns crews without runtime, or skips Boss Check in prose |
| **Provisional severity** | MAJOR |

### 3.6 Brain / Bitz / Crew conflation

| Risk | Detail |
|------|--------|
| **Source** | ADR v1.0 naming table; open Workshop 2 question on CLI-Anything |
| **Resolution** | Brain = model; Bitz = tool; Crew = provider adapter — capability profiles may differ |
| **Failure mode** | Docs assume every Crew exposes free model selection; CLI-Anything forced into Crew shape without ADR |
| **Provisional severity** | MAJOR (aspirational); BLOCKER if stated as decided |

### 3.7 Duplicate architecture surfaces

| Risk | Detail |
|------|--------|
| **Source** | Existing `docs/ARCHITECTURE.md` (short), `docs/ACP-MVP.md`, `README.md` naming table |
| **Resolution** | Single expanded `ARCHITECTURE.md` should **subsume or cross-link** ACP overview; README stays quick-start |
| **Failure mode** | Three conflicting ACP type tables or lifecycle diagrams |
| **Provisional severity** | MAJOR |

### 3.8 Implemented vs constitutional feature drift

| Risk | Detail |
|------|--------|
| **Source** | `KNOWN_LIMITATIONS.md` vs ADR v1.0 full V1 vision |
| **Resolution** | Explicit **MVP status** labels in CONSTITUTION/ARCHITECTURE |
| **Failure mode** | Token metering, interactive Boss Check, replanning, Workshop memory documented as current |
| **Provisional severity** | BLOCKER for false shipped claims |

---

## 4. Missing concepts to verify are documented

Agents 1–2 should cover each item. Mark **Present / Partial / Missing** in §8.

### 4.1 Architecture (`ARCHITECTURE.md`)

- [ ] MVP north-star question (provider-agnostic orchestration via role contracts)
- [ ] Control-plane diagram: WarBoss → CLI → Orkestrator → Foreman → Mob/Meks → validation → Logbook
- [ ] Session lifecycle (boot, `session.start`, job run, shutdown)
- [ ] Job lifecycle states (`draft` → … → `completed` / `failed` / `shutdown`)
- [ ] Mob lifecycle (create, spawn Meks, assign crews, run, complete)
- [ ] Foreman lifecycle (`foreman.launch`, proposals, `foreman.destroy`)
- [ ] Role contracts: Foreman, Planner, Developer, Reviewer — allow/forbid lists
- [ ] `ProviderAdapter` contract (`health`, `run_role`, `AdapterContext`, `AdapterResult`)
- [ ] ACP envelope, proposal flag, admission pipeline (role allow-list → contract → budget → schema)
- [ ] Mock crews (`mock-alpha`, `mock-beta`, `mock-fail`) and what they prove
- [ ] Multi-crew Mob via `role_crew_map` (provider independence demonstration)
- [ ] Logbook / Shouts (`shouts.jsonl`, append-only, replay intent)
- [ ] Artifacts directory layout under session
- [ ] Orky skin boundaries (stdout wording vs protocol)
- [ ] CLI entry points (`ork run`, `ork demo`)

### 4.2 Terminology (full Orky table)

- [ ] WarBoss, Orkestrator, Foreman, Mek, Mob, Crew, Brain, Bitz, Workshop, Job, Boss Check, Logbook, Shout
- [ ] Aspirational terms: Scrap Heap, Big Plan (if mentioned, label non-MVP)
- [ ] Professional internal equivalents for ACP fields (`from_role`, etc.)

### 4.3 Constitution (`CONSTITUTION.md`)

- [ ] Core principles (determinism, provider independence, explicit authority)
- [ ] Immutable rules (aligned with §2 checklist)
- [ ] Runtime authority matrix (who may commit state)
- [ ] Provider independence requirements
- [ ] Role contract philosophy
- [ ] Coding standards (language-agnostic + Python MVP note)
- [ ] ADR process (when to write, status values, supersession)
- [ ] Naming standards with GO legacy mapping footnote

### 4.4 Philosophy (`PHILOSOPHY.md`)

- [ ] AgentOS as OS for intelligent work (not chatbot wrapper)
- [ ] Dumb kernel, smart workers
- [ ] Unreliable worker assumption (fail, timeout, malformed, refuse)
- [ ] Propose → validate → execute as trust model
- [ ] Capability before brand (routing)
- [ ] Workshop owns knowledge; conversation is ephemeral
- [ ] Local-first, WarBoss in control
- [ ] Explicit over implicit
- [ ] Replaceability of components
- [ ] Orky: personality without protocol mutation

### 4.5 Cross-cutting (often omitted)

- [ ] ADR-Actor-01 / ADR-Actor-01A narrative (reject vs modify) — **constitutional**, not optional history
- [ ] ADR-MVP-01 / ADR-MVP-02 references
- [ ] Progressive escalation (L0/L1/L2) and what MVP implements
- [ ] Peer Review concept (if mentioned in ADR v1.0 — clarify undefined or defer)
- [ ] CLI-Anything: Crew vs Bitz-host **open decision** (do not fake resolution)
- [ ] Constitution Rev 2 relationship (`NEXT_STEPS.md` item 8)
- [ ] Pointer to `KNOWN_LIMITATIONS.md` and `TEST_REPORT.md`

---

## 5. Ambiguous terminology watchlist

| Term | Ambiguity | Required clarification |
|------|-----------|------------------------|
| **Boss** | User vs validation vs generic Orky address | Use **WarBoss** (user) or **Boss Check** (validation); avoid bare "Boss" for kernel |
| **Orkestrator** | Kernel vs product name vs historical "actor" | Always qualify: "Orkestrator runtime" |
| **Orchestrator** | Generic English vs product | Product spelling is **Orkestrator** |
| **Provider** | Crew adapter vs model vendor vs "reasoning provider" | Prefer **Crew** + `ProviderAdapter` in architecture text |
| **Agent** | Mek vs Crew vs Foreman | Prefer **Mek** (role instance) in Orkestrator docs |
| **Runtime** | Orkestrator process vs Python module vs session | Define once: Orkestrator = runtime = kernel |
| **Workshop** | Project workspace vs session directory vs skin boot message | Distinguish MVP session dir vs future durable Workshop |
| **Logbook** | `shouts.jsonl` vs artifact store vs future cross-session memory | Scope per MVP |
| **Shout** | Log event vs ACP message type | Shout = logged event; not every ACP type is a Shout kind |
| **Brain** | Model slot vs Crew-internal model | Capability profile: fixed_model vs runs_models |
| **Bitz** | Tool vs CLI-Anything host | Defer binding until ADR |
| **Validation / Boss Check** | Automated MVP rules vs future WarBoss prompt | Label tier |
| **Job complete** | Foreman proposal vs runtime terminal state | Runtime validation required |
| **Admission / execute** | Parse proposal vs commit state | Keep verbs consistent with code |
| **Skin / Orky** | CLI stdout vs protocol | "Wording only" invariant |
| **Constitution** | Rev 1 planning draft vs new `CONSTITUTION.md` | Version or "Rev 2 target" label |

---

## 6. Duplicate rules watchlist

Same rule appearing in multiple docs must be **identical** or **scoped** (e.g. "MVP" vs "V1 target").

| Rule | Likely duplicate locations | Merge guidance |
|------|---------------------------|----------------|
| Propose → validate → execute | CONSTITUTION, PHILOSOPHY, ARCHITECTURE, README | Single canonical paragraph in CONSTITUTION; others link |
| Providers never mutate state | Invariants, PHILOSOPHY, ARCHITECTURE, contracts | CONSTITUTION immutable rule + ARCHITECTURE pointer |
| Orkestrator / Foreman split | ARCHITECTURE, CONSTITUTION naming, ADR-MVP-02 | ARCHITECTURE diagram + CONSTITUTION naming table |
| Orky skin scope | ARCHITECTURE, PHILOSOPHY, CONSTITUTION | PHILOSOPHY (why) + CONSTITUTION (rule) |
| ACP proposal semantics | ARCHITECTURE, `ACP-MVP.md` | ARCHITECTURE summary → link `ACP-MVP.md` for tables |
| Mock-only MVP | ARCHITECTURE, KNOWN_LIMITATIONS, ADR-MVP-01 | KNOWN_LIMITATIONS is MVP truth; ARCHITECTURE cites it |
| Locked invariants (5 bullets) | Current short `ARCHITECTURE.md`, CONSTITUTION | Expand in CONSTITUTION; ARCHITECTURE references |
| Single-user local CLI | CONSTITUTION, PHILOSOPHY, ADR v1.0 | Once in CONSTITUTION scope section |
| WarBoss naming table | CONSTITUTION, ARCHITECTURE, README | CONSTITUTION owns table; README abbreviated |
| ADR process | CONSTITUTION only | Do not duplicate full process in PHILOSOPHY |
| Failure / retry / escalation | PHILOSOPHY, CONSTITUTION, KNOWN_LIMITATIONS | Split: philosophy (why) vs limitations (what works) |

**Duplication failure:** same rule stated two ways (e.g. "Foreman cannot write state" vs "only runtime commits") → MAJOR finding.

---

## 7. Maintenance risks

| Risk | Description | Mitigation recommendation |
|------|-------------|---------------------------|
| **ADR sprawl without index** | ADR-Actor-01/A/ADR-MVP-* live in plan history and `docs/ADR/` | Add `docs/ADR/README.md` index with status table |
| **ARCHITECTURE vs ACP-MVP drift** | Two specs for message types | Single owner doc; other links; add "last reviewed" date |
| **README as hidden architecture** | Naming table duplicates CONSTITUTION | README → link CONSTITUTION naming section |
| **Code-doc coupling** | `contracts.py` / `acp.py` evolve without doc updates | ARCHITECTURE references module paths; add drift note in TEST_REPORT |
| **Aspirational leakage** | V1 targets read as MVP facts | Mandatory *MVP status* / *Constitutional target* labels |
| **Orky string drift** | `skin.py` templates vs documented phrases | Document "skin is non-normative exemplar" |
| **Missing ADR-Actor files** | Actor decisions referenced but not in `docs/ADR/` | Recommend ADR-Actor-01 and ADR-Actor-01A files for traceability |
| **Constitution Rev 2 fork** | Planning Rev 1 vs new mob output | Explicit supersession banner at top of `CONSTITUTION.md` |
| **Open decisions documented as closed** | CLI-Anything, Peer Review, L1 Brain | Maintain "Open questions" section in ARCHITECTURE |
| **Test report orphan** | `TEST_REPORT.md` not linked from architecture package | Cross-link from ARCHITECTURE validation section |

---

## 8. Findings after merge

Completed by parent after Agents 1–2 landed. Documentation-only; no architecture/code changes.

### 8.1 Merge metadata

| Field | Value |
|-------|-------|
| Merge date | 2026-07-31 |
| Agent 1 `ARCHITECTURE.md` | [Technical Writer](b595f5e9-fdad-4e50-81ac-b95ed6789323) → `docs/ARCHITECTURE.md` |
| Agent 2 `CONSTITUTION.md` / `PHILOSOPHY.md` | [Constitution Architect](e8c2d584-07b5-4253-afad-896b46188de0) → `docs/CONSTITUTION.md`, `docs/PHILOSOPHY.md` |
| Reviewer | [Documentation Reviewer](70949b57-f025-4f66-8a05-977c77cacaed) + parent merge |

### 8.2 Contradiction checklist results (summary)

| Range | Result |
|-------|--------|
| C-01–C-08 (kernel / Foreman / propose-validate-execute) | **PASS** — aligned across all three docs + ADR-Actor-01/01A |
| C-09–C-14 (naming: WarBoss, Orkestrator≠provider, Foreman mapping) | **PASS** — ADR-MVP-02 mapping explicit in ARCHITECTURE + CONSTITUTION |
| C-15–C-20 (provider independence / mocks) | **PASS** — MVP vs target labeled |
| C-21–C-26 (ACP / Boss Check / budgets) | **PASS** with notes — budgets/L1/replanning marked Constitutional (target) |
| C-27–C-32 (scope / Orky skin / non-goals) | **PASS** |

Spot-check failures: none BLOCKER. Minor: Scrap Heap / Big Plan named Constitutional (target) only — intentional.

### 8.3 Missing concepts audit

| Area | Status |
|------|--------|
| Control plane flow | Present |
| Foreman vs Orkestrator | Present |
| Role contracts | Present |
| Adapter interface | Present |
| ACP overview + link to ACP-MVP | Present |
| Mob / session lifecycle | Present |
| Immutable rules | Present (CONSTITUTION) |
| Philosophy companion | Present |
| MVP vs target labels | Present |
| ADR index | Partial — listed in CONSTITUTION; no standalone ADR index file (REC-P01) |
| ADR-Actor-01 / 01A as files in `docs/ADR/` | **Missing** — decisions exist in plan/history only (F-001) |

### 8.4 Terminology matrix

| Term | ARCHITECTURE | CONSTITUTION | PHILOSOPHY | ADR | Consistent? |
|------|--------------|--------------|------------|-----|-------------|
| Orkestrator | kernel | kernel | kernel | Actor-01A | Yes |
| Foreman | AI proposer | AI proposer | AI proposer | MVP-02 | Yes |
| WarBoss | user | user | user | v1.0 | Yes |
| Boss Check | runtime gate | runtime gate | runtime gate | v1.0 | Yes |
| Crew | adapter | adapter | adapter | MVP-01 | Yes |

### 8.5 Findings log

| ID | Severity | Location | Finding | Recommendation |
|----|----------|----------|---------|----------------|
| F-001 | MAJOR | `docs/ADR/` | ADR-Actor-01 and ADR-Actor-01A not filed as markdown ADRs | REC: add `ADR-Actor-01-*.md` and `ADR-Actor-01A-*.md` copies from plan |
| F-002 | MINOR | ARCHITECTURE ↔ ACP-MVP | Two ACP docs; risk of drift | Keep ARCHITECTURE summary + ACP-MVP as source of types; cross-link only |
| F-003 | INFO | CONSTITUTION | Peer Review / L1 Brain / full budgets marked target | Keep labels; do not document as shipped |
| F-004 | INFO | README | Still points at shorter architecture story | Optional: link CONSTITUTION + PHILOSOPHY |

### 8.6 Merge verdict

- [ ] **APPROVE** — Docs consistent; minor fixes optional  
- [x] **APPROVE WITH RECOMMENDATIONS** — Merge allowed; track F-001–F-004  
- [ ] **BLOCK** — BLOCKER findings; Agents 1–2 must revise  

**Notes:** Documentation Mob deliverables accepted. Track F-001 (persist Actor ADRs on disk). Documentation Mob destroyed after this merge.

---

## 9. Recommendation format

All recommendations are **documentation-only**. Never change architecture or implementation in this review.

```markdown
### REC-[NNN]: [Short title]

- **Severity:** BLOCKER | MAJOR | MINOR | INFO
- **Document(s):** ARCHITECTURE | CONSTITUTION | PHILOSOPHY | ADR | README | OTHER
- **Location:** [section heading or line reference after merge]
- **Issue:** [what contradicts or confuses]
- **Approved truth:** [ADR or invariant id, e.g. ADR-MVP-02, C-09]
- **Recommendation:** [specific doc edit — wording, cross-link, label, move, or new ADR proposal]
- **Out of scope:** [explicitly what this does NOT propose]
```

**Example (illustrative only):**

```markdown
### REC-001: Foreman naming in architecture overview

- **Severity:** BLOCKER
- **Document(s):** ARCHITECTURE
- **Location:** § Runtime overview
- **Issue:** Text describes "launching an Orkestrator reasoning provider"
- **Approved truth:** ADR-MVP-02 — phrase maps to Foreman
- **Recommendation:** Replace with "launch Foreman (AI reasoning module on a Crew)"; add footnote mapping GO wording
- **Out of scope:** Renaming code symbols; changing Foreman behavior
```

---

## 10. Documentation quality gate — yes/no questions

Parent must answer **Yes** to all **Required** items before treating the documentation package as merge-complete.

### 10.1 Authority and accuracy

| # | Question | Required |
|---|----------|----------|
| Q-01 | Does every normative claim trace to an approved ADR or labeled aspirational target? | Yes |
| Q-02 | Is Orkestrator consistently described as deterministic kernel, never as AI provider? | Yes |
| Q-03 | Is Foreman consistently described as propose-only AI module? | Yes |
| Q-04 | Is ADR-Actor-01 rejection (no provider-as-OS) clearly preserved? | Yes |
| Q-05 | Is ADR-Actor-01A clarification (propose/validate/execute) clearly preserved? | Yes |
| Q-06 | Is GO "Orkestrator reasoning provider" explicitly mapped to Foreman? | Yes |
| Q-07 | Are mock adapters described honestly (validation, not production proof)? | Yes |
| Q-08 | Are non-MVP features (token metering, interactive Boss Check, Workshop memory, replanning) clearly marked not implemented? | Yes |

### 10.2 Consistency

| # | Question | Required |
|---|----------|----------|
| Q-09 | Are WarBoss, Boss Check, and Orkestrator roles non-overlapping in all docs? | Yes |
| Q-10 | Is the Orky naming table complete and marked skin-only where appropriate? | Yes |
| Q-11 | Do ARCHITECTURE and `ACP-MVP.md` agree on ACP types and admission rules? | Yes |
| Q-12 | Do lifecycle descriptions match implemented states in `state.py`? | Yes |
| Q-13 | Are duplicate rules identical or explicitly scoped (MVP vs V1)? | Yes |
| Q-14 | Does PHILOSOPHY avoid restating immutable rules that differ from CONSTITUTION? | Yes |

### 10.3 Usability and maintenance

| # | Question | Required |
|---|----------|----------|
| Q-15 | Can a new contributor find MVP scope in under 5 minutes (limitations + architecture)? | Yes |
| Q-16 | Are ADRs referenced by ID with pointers to `docs/ADR/`? | Yes |
| Q-17 | Is there a clear path from README → ARCHITECTURE → CONSTITUTION? | Yes |
| Q-18 | Are open decisions (CLI-Anything, Peer Review, L1 Brain) listed, not silently resolved? | Yes |
| Q-19 | Does CONSTITUTION define ADR process for future changes? | Yes |
| Q-20 | Are cross-links valid (no broken relative paths)? | Yes |

### 10.4 Philosophy alignment

| # | Question | Required |
|---|----------|----------|
| Q-21 | Is "OS for intelligent work" framed without contradicting dumb kernel? | Yes |
| Q-22 | Is unreliable-worker assumption reflected in validation/admission narrative? | Yes |
| Q-23 | Is local-first / WarBoss control stated without implying cloud/multi-user MVP? | Yes |
| Q-24 | Is Orky explicitly bounded (wording only, not protocol)? | Yes |

**Scoring:** Any **Required = No** → merge verdict **BLOCK** until resolved or downgraded with explicit WarBoss-visible waiver (not recommended).

---

## 11. Provisional independent risk analysis (pre-merge)

Based on **approved ADRs**, existing MVP docs, and implementation ground truth — **not** on Agents 1–2 draft text.

### 11.1 Summary

| Area | Risk level | Confidence |
|------|------------|------------|
| Orkestrator vs Foreman vs Actor history | **High** | High — multiple narrative passes |
| GO legacy wording resurfacing | **High** | High — ADR-MVP-02 exists because of this |
| Boss / WarBoss / Boss Check | **Medium** | High — early drafts conflict with lock |
| MVP vs V1 constitutional claims | **High** | High — `KNOWN_LIMITATIONS.md` is extensive |
| ACP dual-spec maintenance | **Medium** | Medium — `ACP-MVP.md` + expanding ARCHITECTURE |
| Brain/Bitz/Crew model | **Medium** | Medium — open Workshop 2 decisions |
| Missing formal ADR files for Actor decisions | **Medium** | High — cited but not in `docs/ADR/` |

### 11.2 ADR-by-ADR documentation obligations

**ADR-Actor-01 (REJECT — Orkestrator as provider-played OS Actor)**  
Docs must state the **rejected** pattern in one sentence so future readers do not resurrect it: a Crew with a locked prompt **cannot** own lifecycle, admission, budgets, or validation commits. Risk if Agent 2 over-indexes on "ephemeral AI per Job" without naming **Foreman** separately from **Orkestrator**.

**ADR-Actor-01A (MODIFY — propose / validate / execute)**  
This is the **salvage** architecture and must be the **headline** control model in all three docs. Risk: CONSTITUTION cites MODIFY while ARCHITECTURE still reads like Actor approval. Parent should verify the pair appears together.

**ADR v1.0 (locked V1 package)**  
Large surface area (naming, ACP everywhere, escalation, L0/L1/L2, Foreman, reference adapters). Risk: Agent 1 treats entire ADR v1.0 as MVP-implemented. **Mitigation:** enforce *MVP status* labels per `KNOWN_LIMITATIONS.md`.

**ADR-MVP-01 (mock providers)**  
Docs must not claim OpenCode/CLI-Anything parity. TEST_REPORT provisional "yes" is **architecture question under mocks** — ARCHITECTURE should echo TEST_REPORT caveat.

**ADR-MVP-02 (Foreman naming)**  
Highest-leverage footnote in the package. Omitting it virtually guarantees GO confusion returns.

### 11.3 Implementation-grounded checks (no doc invention)

These are **facts** Agents 1–2 should reflect; absence is a **MAJOR** finding:

- Foreman crew selectable via config (`foreman_crew`); role→crew map proves multi-provider Mob.
- Validation is `validate_job_outputs` (automated Boss Check), not WarBoss interactive approval.
- Budget fields exist; only **retry** is materially enforced in MVP paths.
- Session storage: `.orkestrator/sessions/<id>/` with `logbook/shouts.jsonl`, `artifacts/`, `job.json`.
- ACP admission rejects illegal Foreman proposals (`AdmissionError`).
- `mock-fail` demonstrates unhealthy crew failure visibility.

### 11.4 Highest-probability merge failures (predicted)

1. **Actor confusion** — One doc says "native kernel" and another says "provider coordinates" without Foreman/Orkestrator split.  
2. **Shipped-feature inflation** — Constitution lists V1 Boss Check tiers; reader assumes interactive prompt exists.  
3. **Terminology table incompleteness** — Brain, Bitz, Shout, Workshop missing from ARCHITECTURE while present in CONSTITUTION.  
4. **ACP fragmentation** — Expanded ARCHITECTURE rewrites ACP table differently from `ACP-MVP.md`.  
5. **Philosophy–constitution rule drift** — PHILOSOPHY states a "must" that CONSTITUTION does not immortalize (or vice versa).

### 11.5 Provisional recommendations (pre-merge)

| ID | Severity | Recommendation |
|----|----------|----------------|
| REC-P01 | MAJOR | Add `docs/ADR/README.md` indexing ADR-MVP-* and recommending formal ADR-Actor-01/01A files |
| REC-P02 | BLOCKER | Parent merge gate: fail if "Orkestrator reasoning provider" appears without Foreman mapping |
| REC-P03 | MAJOR | Require *MVP status* callout box in ARCHITECTURE executive summary |
| REC-P04 | MAJOR | ARCHITECTURE ACP section must link `ACP-MVP.md` as normative type catalog for MVP |
| REC-P05 | MINOR | README naming table should shrink to link CONSTITUTION § Naming Standards |
| REC-P06 | MAJOR | Open questions section required: CLI-Anything shape, Peer Review, L1 Brain boot fallback |

---

## 12. Document history

| Date | Author | Change |
|------|--------|--------|
| 2026-07-31 | Agent 3 | Initial review framework + provisional risk analysis (pre-merge) |

---

*End of DOCUMENTATION_REVIEW.md*

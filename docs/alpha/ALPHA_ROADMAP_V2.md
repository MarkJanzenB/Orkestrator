# ALPHA_ROADMAP_V2.md

**Origin mission:** ALPHA-000  
**Amendment:** ALPHA-001 mission order (2026-07-31) — ALPHA-001 executed as **Repository Foundation & DX**; former “Alpha Entry” and later IDs shifted +1.  
**Supersedes sequencing in:** root `ALPHA_ROADMAP.md` (item IDs still valid)  
**Complexity:** S · M · L · XL  
**Arch impact:** None · Config/CLI · Adapter · Workflow · Kernel-touch (ADR required)

Each milestone needs its **own APPROVED mission order** before code.

---

## ALPHA-000 — Planning & Product Architecture

| | |
|--|--|
| **Objective** | Freeze Alpha plan; no runtime change |
| **Deliverables** | `docs/alpha/*`; `PROJECT_STATE.md` update |
| **Complexity** | S |
| **Dependencies** | MVP freeze; EC-VALIDATION-01 |
| **Arch impact** | None |
| **Acceptance** | Workstreams, milestones, graph, priorities, risks, metrics, guidelines on disk |
| **Status** | **COMPLETE** |

---

## ALPHA-001 — Repository Foundation & Developer Experience

| | |
|--|--|
| **Objective** | Professional repo hygiene before Alpha product expansion |
| **Deliverables** | Git + `.gitignore`; branching docs; `v0.1.0-MVP` tag record; CONTRIBUTING/setup; `docs/repository/*`; living-doc consistency |
| **Maps to** | BL-G01, BL-G03, WS-18, WS-02 (docs), WS-12/13 prep |
| **Complexity** | S |
| **Dependencies** | ALPHA-000 plan on disk |
| **Arch impact** | None |
| **Acceptance** | Git history exists; ignore covers ephemeral; DX docs present; pytest unchanged; audit pack complete |
| **Workstreams** | WS-18, WS-11, WS-02, WS-12 |
| **Status** | **COMPLETE** (this mission order) |

---

## ALPHA-002 — Alpha Entry (policy + trust residual + operator path)

| | |
|--|--|
| **Objective** | Make Alpha safe to start on the certified path |
| **Deliverables** | Operator guide (supported crews, flags, failure playbook); supported-crew policy (OpenCode + OpenCode-alt); warn/disable `opencode-ollama` until canary; require structured reviewer `verdict` (gate or retire text fallback) |
| **Maps to** | DX-01, PE-01, PE-05, RE-01 |
| **Complexity** | S–M |
| **Dependencies** | ALPHA-001 foundation; cert evidence |
| **Arch impact** | Config/CLI + Boss Check policy (ADR amend VAL-01 if behavior changes) |
| **Acceptance** | Docs list supported set; unsupported crews fail loud or warn; structured verdict required for production/default Jobs; pytest green |
| **Workstreams** | WS-01, WS-03, WS-11, WS-17 |
| **Status** | Next (await CTO) |

---

## ALPHA-003 — Provider Certification Expansion

| | |
|--|--|
| **Objective** | Expand live matrix only with evidence |
| **Deliverables** | Live-cert OpenRouter/OpenAI and/or Claude/Cursor when auth works; Ollama canary + quarantine; provider timeout/latency knobs (config); Group B re-run artifacts |
| **Maps to** | PE-02, PE-03, PE-04, PE-06, BL-V01–V02 |
| **Complexity** | M |
| **Dependencies** | ALPHA-002 policy; credentials/health |
| **Arch impact** | Adapter + config (no PC rewrite) |
| **Acceptance** | Updated cert matrix; unhealthy/unsupported remain fail-closed; timeout knobs documented; no kernel provider branches |
| **Workstreams** | WS-03, WS-05, WS-14 |

---

## ALPHA-004 — DX & Configuration Surface

| | |
|--|--|
| **Objective** | Scriptable CLI + clear crew config without new product surfaces |
| **Deliverables** | Golden traffic fixtures / examples; structured exit codes + Job summary default; crew template docs or thin config; doc drift cleanup (BL-G02) |
| **Maps to** | DX-02, DX-03, crew templates |
| **Complexity** | S–M |
| **Dependencies** | ALPHA-002 |
| **Arch impact** | CLI / config only |
| **Acceptance** | CI can assert exit codes; examples run mock path; supported templates documented |
| **Workstreams** | WS-02, WS-04, WS-05, WS-11 |

---

## ALPHA-005 — REVISE → Foreman Replan

| | |
|--|--|
| **Objective** | Close false-terminal REVISE toward XC target |
| **Deliverables** | Replan loop (bounded); ADR if XC checkpoints change; tests for revise→replan→complete/fail |
| **Maps to** | WF-01, BL-C01 |
| **Complexity** | L |
| **Dependencies** | ALPHA-002 (verdict honesty); preferably ALPHA-004 DX |
| **Arch impact** | Workflow (ADR required) |
| **Acceptance** | REVISE no longer dead-ends without documented terminal reason; budgets/proposal caps still enforced; pytest + targeted soak |
| **Workstreams** | WS-07, WS-14, WS-17 |

---

## ALPHA-006 — Runtime Reliability (cancel / preempt)

| | |
|--|--|
| **Objective** | Stuck adapter no longer owns the wall clock forever |
| **Deliverables** | Hard cancel / wall-clock preempt design + impl behind ADR; cancel semantics vs fail Job clarified |
| **Maps to** | RE-02, BL-H07, BL-C03/C05 |
| **Complexity** | L |
| **Dependencies** | ALPHA-003 timeout knobs; process model ADR |
| **Arch impact** | Kernel-touch (ADR required) — still no PC rewrite |
| **Acceptance** | Hung adapter aborted within configured bound; cleanup/dissolve still run; security suite green |
| **Workstreams** | WS-17, WS-03, WS-14 |

---

## ALPHA-007 — Session Operations

| | |
|--|--|
| **Objective** | Debug and bound disk without raw JSON archaeology |
| **Deliverables** | `ork` session/job inspect; retention/GC policy |
| **Maps to** | DX-04, RE-06, BL-H02 |
| **Complexity** | M |
| **Dependencies** | Persist layout; ALPHA-004 helpful |
| **Arch impact** | CLI + ops policy |
| **Acceptance** | List jobs/artifacts/last reject; GC policy documented and runnable; no data-loss default without confirm/flag |
| **Workstreams** | WS-02, WS-07, WS-09 |

---

## ALPHA-008 — Packaging & Distribution

| | |
|--|--|
| **Objective** | Install success as a first-class Alpha gate |
| **Deliverables** | Version/policy; wheel/sdist smoke; install README; optional PyPI decision |
| **Maps to** | Packaging / Distribution |
| **Complexity** | S–M |
| **Dependencies** | Tag from ALPHA-001; pyproject |
| **Arch impact** | None |
| **Acceptance** | Fresh venv: `pip install` → `ork demo` succeeds; version string coherent |
| **Workstreams** | WS-12, WS-13, WS-11 |

---

## ALPHA-009 — Observability & Audit Export

| | |
|--|--|
| **Objective** | Operator/metrics and compliance-friendly logs |
| **Deliverables** | Job/metrics summary fields; optional SIEM-friendly export schema |
| **Maps to** | EN-02, metrics WS, BL-P10 |
| **Complexity** | M |
| **Dependencies** | Logbook stable; ALPHA-004 |
| **Arch impact** | Logging schema (ADR if event model changes) |
| **Acceptance** | Exportable audit slice; success metrics collectable without private forks |
| **Workstreams** | WS-08, WS-09, WS-10 |

---

## ALPHA-010 — Interactive WarBoss / TUI (stretch)

| | |
|--|--|
| **Objective** | Human-in-the-loop Jobs when automated Boss Check is insufficient |
| **Deliverables** | Optional approval gate; optional TUI dashboard |
| **Maps to** | WF-02, TUI |
| **Complexity** | M–L |
| **Dependencies** | ALPHA-007 inspect; stable Job events |
| **Arch impact** | CLI/UX; not ACP semantics |
| **Acceptance** | Flag-gated; non-interactive default remains; Orky stays presentation-only |
| **Workstreams** | WS-01, WS-06 |

---

## ALPHA-011+ — Deferred / Research gates

| Milestone theme | Items | When |
|-----------------|-------|------|
| Queue / parallel Meks | RE-04, RE-05 | After ADR-DEFER-01 reopen mission |
| Enterprise | EN-01, EN-03, EN-04, EN-05 | Product decision |
| Research | DR-01…DR-06 | Explicit research orders only |
| True token/cost | RE-03 | After provider telemetry exists |
| Richer Mob / atomic Foreman batch | WF-04, WF-05 | ADR + evidence |

---

## Suggested calendar posture (not a schedule)

Foundation (001) → policy/verdict (002) → providers (003) → DX (004) → workflow (005) → cancel (006) → …  

Do **not** parallelize ALPHA-005 and ALPHA-006 without CTO OK — both touch lifecycle.

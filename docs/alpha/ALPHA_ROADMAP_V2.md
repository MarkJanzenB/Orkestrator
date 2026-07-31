# ALPHA_ROADMAP_V2.md

**Origin mission:** ALPHA-000  
**Amendments:**  
- ALPHA-001 order — foundation first; IDs shifted  
- ALPHA-002 order — governance entry docs; product entry → ALPHA-003; later IDs shifted again  
**Record:** `docs/ADR/ADR-ALPHA-01-milestone-renumbering.md`  
**Item catalog:** root `ALPHA_ROADMAP.md`  
**Complexity:** S · M · L · XL  

Each milestone needs its **own APPROVED mission order** before code.

---

## ALPHA-000 — Planning & Product Architecture

| | |
|--|--|
| **Status** | **COMPLETE** |
| **Deliverables** | `docs/alpha/*` planning pack |

---

## ALPHA-001 — Repository Foundation & Developer Experience

| | |
|--|--|
| **Status** | **COMPLETE** |
| **Deliverables** | Git, tag `v0.1.0-MVP`, CONTRIBUTING/setup, `docs/repository/*` |
| **Arch impact** | None |

---

## ALPHA-002 — Alpha Entry Framework & Governance Documentation

| | |
|--|--|
| **Status** | **COMPLETE** (this mission) |
| **Objective** | Governance layer for Alpha; docs/process only |
| **Deliverables** | `ALPHA_ENTRY_GUIDE.md`, `docs/governance/CONTRIBUTION_WORKFLOW.md`, ADR-ALPHA-01, final report |
| **Maps to** | WS-11, WS-18 |
| **Complexity** | S |
| **Arch impact** | None |
| **Acceptance** | Hierarchy clear; workflow documented; renumber recorded; navigation updated; pytest green |

---

## ALPHA-003 — Alpha Entry Product Controls

| | |
|--|--|
| **Status** | **COMPLETE** (this mission) |
| **Objective** | Operator guide + documented supported-crew / entry policy (docs only) |
| **Deliverables** | `ALPHA_OPERATOR_GUIDE.md`, `ALPHA_PRODUCT_ENTRY_POLICY.md`, final report |
| **Maps to** | DX-01, PE-01, PE-05 (docs); RE-01 **deferred** (no ADR-VAL-01 / runtime change per order) |
| **Complexity** | S |
| **Dependencies** | ALPHA-002 governance |
| **Arch impact** | None |
| **Acceptance** | Operator guide + provider classification + entry policy on disk; nav updated; pytest green |
| **Workstreams** | WS-01, WS-03, WS-11 |

---

## ALPHA-004 — Provider Certification Expansion

| | |
|--|--|
| **Objective** | Expand live matrix only with evidence |
| **Deliverables** | Live-cert additional crews; Ollama canary; timeout knobs; Group B re-run |
| **Maps to** | PE-02–PE-06, BL-V01–V02 |
| **Dependencies** | ALPHA-003 policy |
| **Arch impact** | Adapter + config |

---

## ALPHA-005 — DX & Configuration Surface

| | |
|--|--|
| **Objective** | Scriptable CLI + crew templates |
| **Maps to** | DX-02, DX-03, BL-G02 |
| **Dependencies** | ALPHA-003 |
| **Arch impact** | CLI / config only |

---

## ALPHA-006 — REVISE → Foreman Replan

| | |
|--|--|
| **Maps to** | WF-01, BL-C01 |
| **Dependencies** | ALPHA-003 verdict honesty; prefer ALPHA-005 DX |
| **Arch impact** | Workflow (ADR) |
| **Complexity** | L |

---

## ALPHA-007 — Runtime Reliability (cancel / preempt)

| | |
|--|--|
| **Maps to** | RE-02, BL-H07 |
| **Dependencies** | ALPHA-004 timeouts |
| **Arch impact** | Kernel-touch (ADR) |
| **Complexity** | L |

---

## ALPHA-008 — Session Operations

| | |
|--|--|
| **Maps to** | DX-04, RE-06 |
| **Dependencies** | Persist layout |
| **Arch impact** | CLI + ops |

---

## ALPHA-009 — Packaging & Distribution

| | |
|--|--|
| **Dependencies** | Tag from ALPHA-001 |
| **Arch impact** | None |

---

## ALPHA-010 — Observability & Audit Export

| | |
|--|--|
| **Maps to** | EN-02, BL-P10 |

---

## ALPHA-011 — Interactive WarBoss / TUI (stretch)

| | |
|--|--|
| **Maps to** | WF-02, TUI |
| **Dependencies** | ALPHA-008 |

---

## ALPHA-012+ — Deferred / Research

Queue/parallel, enterprise, DR-* research — explicit CTO missions only.

---

## Order (summary)

`000 → 001 → 002 → 003` COMPLETE → **004 providers** → 005 DX → 006 REVISE → 007 cancel → …

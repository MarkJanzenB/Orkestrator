# ALPHA_ROADMAP_V2.md

**Origin mission:** ALPHA-000  
**Amendments:**  
- ALPHA-001 order — foundation first; IDs shifted  
- ALPHA-002 order — governance entry docs; product entry → ALPHA-003; later IDs shifted again  
- ALPHA-004 order — certification **framework** before expansion; expansion → ALPHA-005; later IDs shifted again  
**Record:** `docs/ADR/ADR-ALPHA-01-milestone-renumbering.md`  
**Cert framework:** `docs/provider/`  
**Item catalog:** root `ALPHA_ROADMAP.md`  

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
| **Status** | **COMPLETE** |
| **Objective** | Governance layer for Alpha; docs/process only |
| **Deliverables** | `ALPHA_ENTRY_GUIDE.md`, `docs/governance/CONTRIBUTION_WORKFLOW.md`, ADR-ALPHA-01, final report |
| **Arch impact** | None |

---

## ALPHA-003 — Alpha Entry Product Controls

| | |
|--|--|
| **Status** | **COMPLETE** |
| **Objective** | Operator guide + documented supported-crew / entry policy (docs only) |
| **Deliverables** | `ALPHA_OPERATOR_GUIDE.md`, `ALPHA_PRODUCT_ENTRY_POLICY.md`, final report |
| **Arch impact** | None |

---

## ALPHA-004 — Provider Certification Framework & Evidence Standard

| | |
|--|--|
| **Status** | **COMPLETE** (this mission) |
| **Objective** | Formal evidence standard before any Supported-set expansion |
| **Deliverables** | `docs/provider/PROVIDER_CERTIFICATION_{STANDARD,CHECKLIST,WORKFLOW}.md`, final report |
| **Maps to** | WS-03, WS-14, WS-11 |
| **Complexity** | S |
| **Dependencies** | ALPHA-003 policy classes |
| **Arch impact** | None |
| **Acceptance** | Standard + checklist + workflow on disk; classes unchanged; pytest green |
| **Note** | Does **not** certify providers |

---

## ALPHA-005 — Provider Certification Expansion

| | |
|--|--|
| **Status** | **COMPLETE** (evidence campaign; **no** promotions) |
| **Objective** | First checklist-backed evaluation of Experimental crews |
| **Deliverables** | `docs/provider/certifications/*-CERTIFICATION_PACKET.md`, `ALPHA005_CERTIFICATION_SUMMARY.md`, final report |
| **Maps to** | PE-02–PE-04 evidence; framework ALPHA-004 |
| **Dependencies** | ALPHA-004 framework |
| **Arch impact** | None |
| **Acceptance** | Packets + recommendations; classes unchanged; pytest green |
| **Outcome** | All five Experimental → advisory **Remain Experimental** (E5 unmet) |

---

## ALPHA-006 — DX & Configuration Surface

| | |
|--|--|
| **Status** | **COMPLETE** (docs only) |
| **Objective** | Document existing CLI/env configuration; examples; terminology |
| **Deliverables** | `docs/configuration/CONFIGURATION_REFERENCE.md`, `CONFIGURATION_EXAMPLES.md`, final report |
| **Maps to** | DX-02/DX-03 docs aspect; WS-02, WS-05, WS-11 |
| **Dependencies** | ALPHA-003 policy terms |
| **Arch impact** | None |
| **Acceptance** | Reference + examples; no new knobs; pytest green |

---

## ALPHA-007 — REVISE → Foreman Replan

| | |
|--|--|
| **Status** | **COMPLETE** (implemented; freeze assessment ALL NO) |
| **Maps to** | WF-01, BL-C01 |
| **Deliverables** | Bounded replan in `runtime.py`; tests; assessment + final report |
| **Arch impact** | None (XC target; see `ALPHA007_ARCHITECTURE_ASSESSMENT.md`) |
| **Acceptance** | REVISE→replan→complete and exhaust-fail tested; 51 pytest green |

---

## ALPHA-008 — Runtime Reliability (cancel / preempt)

| | |
|--|--|
| **Maps to** | RE-02, BL-H07 |
| **Dependencies** | ALPHA-007 (REVISE must remain functional) |
| **Arch impact** | Kernel-touch assessed **ALL NO** — cooperative phase-boundary only (no ADR) |
| **Complexity** | M |
| **Status** | **COMPLETE** — see `ALPHA008_FINAL_REPORT.md` |
| **Acceptance** | Cancel before/during/after/repeat + REVISE interaction tested; 56 pytest green |

**Note:** Mid-adapter hard preempt remains deferred (ADR if process model changes).

---

## ALPHA-009 — Runtime Observability & Job Timeline

| | |
|--|--|
| **Maps to** | EN-02 (MVP slice), DX operator visibility |
| **Dependencies** | ALPHA-007 / ALPHA-008 lifecycle events exist to observe |
| **Arch impact** | Assessed **ALL NO** — Job state + existing logbook mirror |
| **Complexity** | S |
| **Status** | **COMPLETE** — see `ALPHA009_FINAL_REPORT.md` |
| **Acceptance** | Success / REVISE / cancel timelines + deterministic order; 60 pytest green |

**Note:** Former V2 “Session Operations” theme deferred; richer audit export remains later.

---

## ALPHA-010 — Packaging & Distribution

| | |
|--|--|
| **Dependencies** | Tag from ALPHA-001 |
| **Arch impact** | **None** (assessment ALL NO) |
| **Complexity** | S |
| **Status** | **COMPLETE** — see `ALPHA010_FINAL_REPORT.md` |
| **Acceptance** | Packaging guide + version report + docs index; 62 pytest green; runtime unchanged |

---

## ALPHA-011 — Audit Export & Redaction

| | |
|--|--|
| **Maps to** | EN-02 remainder, BL-P10 |
| **Dependencies** | ALPHA-009 timeline + persisted job JSON |
| **Arch impact** | Assessed **ALL NO** — read-only export over existing Job state |
| **Complexity** | S |
| **Status** | **COMPLETE** — see `ALPHA011_FINAL_REPORT.md` |
| **Acceptance** | Export + redaction + CLI; cancelled/REVISE covered; 68 pytest green |

---

## ALPHA-012 — Session Retention & Garbage Collection

| | |
|--|--|
| **Maps to** | DX-04, RE-06 |
| **Dependencies** | Persist layout + ALPHA-011 export convention (`exports/`) |
| **Arch impact** | Assessed **ALL NO** — ops filesystem GC only |
| **Complexity** | S |
| **Status** | **COMPLETE** — see `ALPHA012_FINAL_REPORT.md` |
| **Acceptance** | last_n / age / active / exports / dry-run / order; 76 pytest green |

**Note:** Former V2 “Interactive WarBoss / TUI” stretch deferred to a later ID if CTO prioritizes UX.

---

## ALPHA-013 — Workspace inspect (jobs / doctor / export latest)

| | |
|--|--|
| **Maps to** | DX operator loop completion |
| **Dependencies** | ALPHA-011 export + ALPHA-012 sessions layout |
| **Arch impact** | **ALL NO** — read-only CLI ops |
| **Complexity** | S |
| **Status** | **COMPLETE** — see `ALPHA013_ARCH002_CONVERGENCE_REPORT.md` |
| **Acceptance** | jobs list, doctor, export latest; 79 pytest; converged with ARCH-002 |

---

## ALPHA-014+ — Deferred / Research

Queue/parallel, enterprise, process-supervision ADR, TUI, DR-* — explicit CTO missions only.

**Active program:** Beta Hardening (see `docs/beta/`). ALPHA-014 feature/cert work is deferred while trust batches run.

---

## Order (summary)

`000 → 013` COMPLETE (+ ARCH-001/002) → **BETA-HARDENING-01/02** COMPLETE → **BETA-HARDENING-03** (await CTO) · ALPHA-014 deferred · PyPI deferred · no daemon GC

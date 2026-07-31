# ALPHA_MASTER_PLAN.md

**Mission:** ALPHA-000 · Alpha Planning & Product Architecture  
**Product:** AgentOS / Orkestrator · **Intent version:** v0.1.0-MVP → Alpha  
**Status:** PLANNING COMPLETE · ALPHA-001/002 COMPLETE · next ALPHA-003 (CTO)  
**Architecture:** FROZEN (PC-1.0 · XC-1.0 · propose→validate→execute)  
**Entry decision:** READY FOR ALPHA WITH LIMITATIONS (`docs/validation/ALPHA_READINESS_REPORT.md`)  
**Entry guide:** `docs/alpha/ALPHA_ENTRY_GUIDE.md`

---

## 1. Purpose

Sprint-0 for Alpha: coherent workstreams, sequenced milestones, priorities, risks, and success metrics — **before** any Alpha runtime code.

This pack is the single planning source of truth under `docs/alpha/`. Root `ALPHA_ROADMAP.md` / `BACKLOG.md` remain the item catalogs; **V2 sequencing and governance live here**.

---

## 2. Non-negotiables

| Rule | Meaning |
|------|---------|
| No kernel redesign | Orkestrator stays sole state writer |
| No PC-1.0 / XC-1.0 rewrite | Extend only via ADR + mission order |
| No silent MVP scope creep | Every Alpha change has a mission ID |
| Trust boundaries stay | SEC-01 identity, SEC-02 sandbox, COMP-01 complete bind |
| Supported-crew honesty | Do not claim universal provider readiness |

---

## 3. Alpha goal (one sentence)

Ship a **productizable** WarBoss CLI on the certified OpenCode-shaped path, with documented crews, closed residual verdict spoof, expandable provider certs, and workflow depth — without thawing the MVP architecture.

---

## 4. Document map

| File | Role |
|------|------|
| `ALPHA_MASTER_PLAN.md` | This index + governance |
| `ALPHA_ENTRY_GUIDE.md` | Alpha Entry framework (ALPHA-002) |
| `ALPHA_ROADMAP_V2.md` | Milestones with acceptance |
| `ALPHA_WORKSTREAMS.md` | Workstream purposes / scope / exclusions |
| `ALPHA_DEPENDENCY_GRAPH.md` | Implementation order graph |
| `ALPHA_PRIORITY_MATRIX.md` | P0–P3 with rationale |
| `ALPHA_RISK_REGISTER.md` | Risks + mitigations |
| `ALPHA_SUCCESS_METRICS.md` | Measurable Alpha goals |
| `ALPHA_ENGINEERING_GUIDELINES.md` | How to build without thawing freeze |
| `ALPHA000_FINAL_REPORT.md` / `ALPHA002_FINAL_REPORT.md` | Mission closeouts |

**Item catalogs (do not duplicate):** `ALPHA_ROADMAP.md`, `BACKLOG.md`

---

## 5. Implementation order (summary)

```
ALPHA-000 COMPLETE — planning
ALPHA-001 COMPLETE — repo foundation & DX
ALPHA-002 COMPLETE — Alpha Entry governance docs
  → ALPHA-003 Alpha Entry product controls (policy + verdict + operator guide)
  → ALPHA-004 Provider cert expansion + timeout knobs
  → ALPHA-005 DX / config surface
  → ALPHA-006 REVISE → Foreman replan
  → ALPHA-007 Runtime reliability (hard cancel / preempt)
  → ALPHA-008+ session / packaging / observability / stretch
```

Detail: `ALPHA_ROADMAP_V2.md` · Graph: `ALPHA_DEPENDENCY_GRAPH.md` · Renumber ADR: `docs/adr/ADR-ALPHA-01-milestone-renumbering.md`

---

## 6. CTO gate

| Gate | Required |
|------|----------|
| Approve each mission order | Before that milestone’s implementation |
| ADR for frozen-surface change | Before merge touching PC/XC/admission/contracts |

**Next:** CTO review of ALPHA-002 → then ALPHA-003.

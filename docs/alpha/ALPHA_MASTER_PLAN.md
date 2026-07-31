# ALPHA_MASTER_PLAN.md

**Mission:** ALPHA-000 · Alpha Planning & Product Architecture  
**Product:** AgentOS / Orkestrator · **Intent version:** v0.1.0-MVP → Alpha  
**Status:** PLANNING COMPLETE — await CTO review before ALPHA-001  
**Architecture:** FROZEN (PC-1.0 · XC-1.0 · propose→validate→execute)  
**Entry decision:** READY FOR ALPHA WITH LIMITATIONS (`docs/validation/ALPHA_READINESS_REPORT.md`)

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
| `ALPHA_ROADMAP_V2.md` | Milestones ALPHA-001… with acceptance |
| `ALPHA_WORKSTREAMS.md` | Workstream purposes / scope / exclusions |
| `ALPHA_DEPENDENCY_GRAPH.md` | Implementation order graph |
| `ALPHA_PRIORITY_MATRIX.md` | P0–P3 with rationale |
| `ALPHA_RISK_REGISTER.md` | Risks + mitigations |
| `ALPHA_SUCCESS_METRICS.md` | Measurable Alpha goals |
| `ALPHA_ENGINEERING_GUIDELINES.md` | How to build without thawing freeze |
| `ALPHA000_FINAL_REPORT.md` | Mission closeout for CTO |

**Item catalogs (do not duplicate):** `ALPHA_ROADMAP.md`, `BACKLOG.md`

---

## 5. Implementation order (summary)

```
ALPHA-000 COMPLETE
  → ALPHA-001 COMPLETE — repo foundation & DX (git, tag, CONTRIBUTING)
  → ALPHA-002 Alpha entry (policy + verdict + operator guide)
  → ALPHA-003 Provider cert expansion + timeout knobs
  → ALPHA-004 DX / config surface
  → ALPHA-005 REVISE → Foreman replan
  → ALPHA-006 Runtime reliability (hard cancel / preempt)
  → ALPHA-007 Session ops
  → ALPHA-008 Packaging / distribution
  → ALPHA-009 Observability / audit export
  → ALPHA-010+ Stretch / research
```

Detail: `ALPHA_ROADMAP_V2.md` (amended ALPHA-001) · Graph: `ALPHA_DEPENDENCY_GRAPH.md`

---

## 6. CTO gate

| Gate | Required |
|------|----------|
| Approve each mission order | Before that milestone’s implementation |
| ADR for frozen-surface change | Before merge touching PC/XC/admission/contracts |

**Next:** CTO review of ALPHA-001 → then ALPHA-002.

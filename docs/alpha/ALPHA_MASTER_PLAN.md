# ALPHA_MASTER_PLAN.md

**Mission:** ALPHA-000 · Alpha Planning & Product Architecture  
**Product:** AgentOS / Orkestrator · **Intent version:** v0.1.0-MVP → Alpha  
**Status:** PLANNING COMPLETE · ALPHA-001…013 COMPLETE · ARCH-001/002 COMPLETE · BETA-HARDENING-01/02 COMPLETE · next BETA-HARDENING-03 (CTO)  
**Architecture:** FROZEN (PC-1.0 · XC-1.0 · propose→validate→execute)  
**Runtime Authority:** `docs/architecture/RUNTIME_AUTHORITY_PRINCIPLE.md`  
**Convergence:** `docs/alpha/ALPHA013_ARCH002_CONVERGENCE_REPORT.md`  
**Configuration:** `docs/configuration/CONFIGURATION_REFERENCE.md`  
**REVISE:** Bounded replan shipped (ALPHA-007) — see `ALPHA007_ARCHITECTURE_ASSESSMENT.md`  
**Cancel:** Cooperative phase-boundary cancel shipped (ALPHA-008) — see `ALPHA008_ARCHITECTURE_ASSESSMENT.md`  
**Timeline:** Job timeline observability shipped (ALPHA-009) — see `ALPHA009_ARCHITECTURE_ASSESSMENT.md`  
**Packaging:** Install/distribution guide shipped (ALPHA-010) — see `docs/releases/PACKAGING_GUIDE.md`  
**Audit export:** Redacted Job packs shipped (ALPHA-011) — see `ALPHA011_ARCHITECTURE_ASSESSMENT.md`  
**Retention/GC:** Session retention shipped (ALPHA-012) — see `ALPHA012_ARCHITECTURE_ASSESSMENT.md`  
**Workspace inspect:** `ork jobs` / `ork doctor` / `export latest` (ALPHA-013)  
**Entry decision:** READY FOR ALPHA WITH LIMITATIONS (`docs/validation/ALPHA_READINESS_REPORT.md`)  
**Entry guide:** `docs/alpha/ALPHA_ENTRY_GUIDE.md`  
**Operator guide:** `docs/alpha/ALPHA_OPERATOR_GUIDE.md`  
**Product entry policy:** `docs/alpha/ALPHA_PRODUCT_ENTRY_POLICY.md`  
**Provider cert framework:** `docs/provider/` · **Campaign:** `docs/provider/ALPHA005_CERTIFICATION_SUMMARY.md`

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
| `ALPHA_OPERATOR_GUIDE.md` | Operator how-to (ALPHA-003) |
| `ALPHA_PRODUCT_ENTRY_POLICY.md` | Supported/experimental/unsupported (ALPHA-003) |
| `ALPHA_ROADMAP_V2.md` | Milestones with acceptance |
| `ALPHA_WORKSTREAMS.md` | Workstream purposes / scope / exclusions |
| `ALPHA_DEPENDENCY_GRAPH.md` | Implementation order graph |
| `ALPHA_PRIORITY_MATRIX.md` | P0–P3 with rationale |
| `ALPHA_RISK_REGISTER.md` | Risks + mitigations |
| `ALPHA_SUCCESS_METRICS.md` | Measurable Alpha goals |
| `ALPHA_ENGINEERING_GUIDELINES.md` | How to build without thawing freeze |
| `ALPHA003_FINAL_REPORT.md` / `ALPHA004_FINAL_REPORT.md` | Mission closeouts |

**Item catalogs (do not duplicate):** `ALPHA_ROADMAP.md`, `BACKLOG.md`

---

## 5. Implementation order (summary)

```
ALPHA-000…013 COMPLETE · ARCH-001/002 · BETA-HARDENING-01/02
  → BETA-HARDENING-03 (CTO) — trust batch, not feature expansion
```

**Next:** CTO review of `docs/beta/BETA_HARDENING_02_CONVERGENCE_REPORT.md` → then BETA-HARDENING-03.

---

## 6. CTO gate

| Gate | Required |
|------|----------|
| Approve each mission order | Before implementation |
| ADR for frozen-surface change | Before PC/XC/admission/contracts edits |
| Provider classification change | Checklist + workflow + CTO (not done in ALPHA-005) |

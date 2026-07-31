# ADR-ALPHA-01 — Alpha milestone renumbering

**Status:** Accepted  
**Mission:** ALPHA-002 (record) · effect originated in ALPHA-001 mission order  
**Date:** 2026-07-31  
**Deciders:** Independent CTO (via ALPHA-001 / ALPHA-002 orders)

---

## Context

ALPHA-000 planned this sequence:

| ID | Planned meaning |
|----|-----------------|
| ALPHA-001 | Alpha Entry — operator guide, supported-crew policy, structured verdict, git/tag |
| ALPHA-002 | Provider certification expansion |

The approved **ALPHA-001** mission order instead executed:

| ID | Executed meaning |
|----|------------------|
| ALPHA-001 | Repository Foundation & Developer Experience (git, ignore, CONTRIBUTING, repo audit) |

Living plan (`ALPHA_ROADMAP_V2.md`) was amended so **Alpha Entry** product work moved later. Contributors reading only ALPHA-000 artifacts would see a conflict.

---

## Decision

1. **ALPHA-001** permanently means **Repository Foundation & DX** (complete).  
2. **Alpha Entry** is split for clarity after ALPHA-002’s governance order:
   - **ALPHA-002** — Alpha Entry **framework & governance documentation** (this era)
   - **ALPHA-003** — Alpha Entry **product** controls (operator guide, supported-crew policy, structured verdict gate)  
3. Later milestones shift accordingly in `ALPHA_ROADMAP_V2.md` (provider cert becomes ALPHA-004, etc.).  
4. Root `ALPHA_ROADMAP.md` remains the **item catalog** (DX-01, PE-01, …); V2 remains **sequencing SoT**.

---

## Rationale

- Mission orders outrank draft plans. ALPHA-001 as foundation was the correct dependency: history and DX before product policy.  
- Recording the renumber in an ADR prevents “tribal” reconstruction from FINAL_REPORTs.  
- Splitting governance (002) from product entry controls (003) keeps freeze-safe docs work separate from trust-policy changes that may need ADR-VAL-01 amendment.

---

## Architectural impact

**None on runtime.** No `src/` behavior change is required or implied by renumbering.  
PC-1.0, XC-1.0, semantic validation, hardening, and security model remain frozen.

Impact is **process/documentation only**: milestone IDs in plans, PROJECT_STATE, and future mission orders.

---

## Dependency impact

| Before (ALPHA-000 draft) | After (living V2) |
|--------------------------|-------------------|
| Entry → providers → DX → REVISE… | Foundation (001) → governance entry (002) → product entry (003) → providers (004) → … |

Hard dependency preserved: **do not expand supported providers before supported-crew / verdict honesty** (now ALPHA-003 before ALPHA-004).

---

## Why no runtime behavior changed

Renumbering assigns labels to missions. ALPHA-001 and ALPHA-002 (governance) delivered docs, git, and process only. Pytest baseline remains the MVP/cert suite; no adapter, admission, or validation code paths were altered for this ADR.

---

## Consequences

- Cite **V2 + this ADR** when discussing what “ALPHA-001” means.  
- Do not rewrite ALPHA-000 historical text in place; point here instead.  
- Future ID shifts require a new ADR or an amendment section on this file.

---

## References

- `docs/alpha/ALPHA_ROADMAP_V2.md`  
- `docs/repository/ALPHA001_FINAL_REPORT.md`  
- `docs/alpha/ALPHA_ENTRY_GUIDE.md`  

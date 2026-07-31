# PROVIDER_CERTIFICATION_WORKFLOW.md

**Mission:** ALPHA-004  
**Complements:** `docs/governance/CONTRIBUTION_WORKFLOW.md`  
**Standard / checklist:** `PROVIDER_CERTIFICATION_STANDARD.md` · `PROVIDER_CERTIFICATION_CHECKLIST.md`

---

## 1. Purpose

Define who may request classification changes, what they must submit, how the Independent CTO reviews, and which docs update **after** approval.

---

## 2. Roles

| Role | Responsibility |
|------|----------------|
| **Requester** | Engineer/operator assembling evidence + checklist |
| **Independent CTO** | Approves/rejects transition; may set mission-specific bars |
| **Docs owner** (often same as requester) | Applies policy/operator/limitations edits only after approval |

No silent self-promotion of Supported.

---

## 3. Request flow

```text
1. Mission order (ALPHA-00N) authorizing cert work or a dedicated cert packet under an approved mission
2. Requester runs experiments / gathers artifacts (no classification edit yet)
3. Fill PROVIDER_CERTIFICATION_CHECKLIST.md
4. Store evidence under docs/ (validation pack or docs/provider/evidence/…)
5. Submit packet + draft doc diffs to CTO (review gate)
6. CTO: Approved / Rejected / Changes required
7. On Approved only: merge doc updates (policy class tables, guides, CHANGELOG, PROJECT_STATE)
8. Final report cites checklist + approval
9. STOP until next mission
```

**Constraint:** ALPHA-004 itself does **not** promote any crew. Future expansion missions follow this flow.

---

## 4. Required evidence (summary)

Per standard categories **E1–E10**. Minimum for Supported promotion: productive completed Job evidence (E5) + green pytest (E2) + honest health (E4) + proposed policy text (E10).

Live Supported claims require live artifacts. Mock results certify mock Supported use only.

---

## 5. CTO review expectations

Reviewer checks:

1. Checklist complete; no empty critical categories without justification  
2. Claim statement matches evidence (roles/composition)  
3. Freeze respected (no PC/XC/admission shortcuts)  
4. Thresholds (if any) justified vs validation precedents  
5. Draft doc updates are minimal and consistent with ALPHA-003 policy structure  
6. Unsupported/Deprecated warnings are operator-clear  

CTO may approve **partial** claims (e.g. Supported for `developer` only) — must be reflected in policy tables.

---

## 6. Approval gates

| Gate | Blocks |
|------|--------|
| Approved mission order | Starting cert experimentation as a formal packet |
| Complete checklist + evidence | CTO review |
| CTO Approved | Editing classification tables |
| Updated living SoT committed | Claiming the new class in operator communications |

---

## 7. Documentation updates after approval

Always consider:

| Doc | Update |
|-----|--------|
| `ALPHA_PRODUCT_ENTRY_POLICY.md` | Move crew between tables; warnings |
| `ALPHA_OPERATOR_GUIDE.md` | Startup examples if Supported compositions change |
| `docs/KNOWN_LIMITATIONS.md` | If readiness claims change |
| `CHANGELOG.md` | Note classification change + mission ID |
| `PROJECT_STATE.md` | Supported set summary |
| Evidence index | Link from policy § references |

Do **not** rewrite historical validation reports; add new evidence packs.

---

## 8. Relationship to product entry policy

`ALPHA_PRODUCT_ENTRY_POLICY.md` remains the **classification SoT**.  
This workflow is the **only** approved path to change those tables.

§ “Expanding the Supported set” in the policy points here.

---

## 9. Anti-patterns

| Anti-pattern | Instead |
|--------------|---------|
| Edit policy first, gather evidence later | Evidence → CTO → policy |
| Health-only promotion | Require E5 productive success |
| “It worked on my machine” without artifacts | E9 operational packet |
| Mixing cert promotion with unrelated runtime features | Separate mission IDs |

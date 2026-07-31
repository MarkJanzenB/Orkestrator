# ALPHA003_FINAL_REPORT.md

**Mission ID:** ALPHA-003  
**Title:** Alpha Product Entry Policy & Operator Guide  
**Date:** 2026-07-31  
**Result:** **COMPLETE** — await Independent CTO before ALPHA-004  
**Runtime impact:** **NONE**

---

## 1. Executive Summary

Operators now have an Alpha operator guide and a written product entry policy that classifies crews as Supported / Experimental / Unsupported (docs-only quarantine for `opencode-ollama`). Navigation and living SoT updated. **No** `src/` changes, **no** ADR-VAL-01 amendment, **no** verdict behavior change. Pytest: **48 passed**.

---

## 2. Files Added

| Path |
|------|
| `docs/alpha/ALPHA_OPERATOR_GUIDE.md` |
| `docs/alpha/ALPHA_PRODUCT_ENTRY_POLICY.md` |
| `docs/alpha/ALPHA003_FINAL_REPORT.md` |

---

## 3. Files Modified

| Path | Change |
|------|--------|
| `docs/alpha/ALPHA_ROADMAP_V2.md` | ALPHA-003 COMPLETE; deliverables = docs policy |
| `docs/alpha/ALPHA_MASTER_PLAN.md` | Order / next = ALPHA-004 |
| `docs/alpha/ALPHA_ENTRY_GUIDE.md` | Links to operator guide + policy |
| `docs/alpha/ALPHA_DEPENDENCY_GRAPH.md` | 003 complete → 004 |
| `PROJECT_STATE.md` | Milestone ALPHA-003 complete |
| `README.md` | Nav links |
| `CHANGELOG.md` | Unreleased ALPHA-003 |
| `ALPHA_ROADMAP.md` | Next mission note |
| `CONTRIBUTING.md` | Docs of record pointers |

---

## 4. Documentation Review

| Check | Result |
|-------|--------|
| Consistent with Entry Guide / Contribution Workflow | Yes — linked, freeze restated |
| README / PROJECT_STATE next mission | ALPHA-004 |
| Provider classes match cert evidence | OpenCode pair Supported; ollama-via-OpenCode Unsupported |
| Historical reports rewritten? | No |
| RE-01 runtime gate | Explicitly deferred (constraint) |

---

## 5. Product Impact

- Clear operator path: mock → supported live pair  
- Defect triage can reject Unsupported-crew “Alpha broken” claims  
- Marketing/support honesty: no universal provider claim  

---

## 6. Architecture Impact

**None.** Freeze held. Adapters unchanged; policy is documentation.

---

## 7. Risks

| Risk | Mitigation |
|------|------------|
| Operators ignore policy; use quarantined crews | Guide + policy warnings; triage checklist |
| Text Boss Check residual remains | Documented; no false “fixed” claim |
| Registry still lists Unsupported crews | Intentional; docs say present ≠ supported |
| Second renumber confusion | V2 status lines + this report |

---

## 8. Verification

| Check | Result |
|-------|--------|
| `python -m pytest -q` | 48 passed |
| `src/` modified | No |
| CI / Actions introduced | No |

---

## 9. Deferred Work

- Runtime require-structured-verdict / ADR-VAL-01 amend (explicitly out of scope)  
- Code-level disable/warn for `opencode-ollama` (docs quarantine only here)  
- ALPHA-004 provider cert expansion + timeout knobs  
- Operator interactive approve / REVISE replan (later milestones)

---

## 10. Recommendation for ALPHA-004

Open **ALPHA-004 — Provider Certification Expansion**: live-cert Experimental crews when credentials/health allow; Ollama canary; timeout/latency **config** knobs; update this policy’s Supported set only with evidence. Still no kernel redesign.

---

## Sign-off

| Role | Status |
|------|--------|
| Mission engineer | COMPLETE — STOP |
| Independent CTO | PENDING |

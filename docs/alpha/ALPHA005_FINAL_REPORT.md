# ALPHA005_FINAL_REPORT.md

**Mission ID:** ALPHA-005  
**Title:** First Provider Certification Campaign (Evidence Collection Only)  
**Date:** 2026-07-31  
**Result:** **COMPLETE** — await Independent CTO  
**Classifications:** **UNCHANGED**  
**Runtime impact:** **NONE**

---

## 1. Executive Summary

First application of the ALPHA-004 certification framework evaluated all five Experimental crews. On this host every candidate reported `health() == False`, so productive Jobs (E5) were not run. Packets record verified contract/regression/health evidence and unmet live criteria. Advisory recommendation for all: **Remain Experimental**. No policy promotions/demotions.

---

## 2. Providers Evaluated

`opencode-openrouter`, `opencode-openai`, `claude-code`, `cursor`, `ollama`  
(Not evaluated: Supported mocks/OpenCode pair; Unsupported `opencode-ollama` / `mock-fail`)

---

## 3. Evidence Summary (E1–E10)

| ID | Result |
|----|--------|
| E1 Contract | Pass (all) |
| E2 pytest | Pass (48) |
| E3 Roles | Unmet (all) |
| E4 Health honesty | Pass recorded — all unhealthy |
| E5 Productive success | Unmet (all) — not estimated |
| E6 Stability | N/A |
| E7 Failure behavior | Partial |
| E8 Trust suite | Pass |
| E9 Ops readiness | Partial |
| E10 Docs packet | Pass |

Detail: `docs/provider/ALPHA005_CERTIFICATION_SUMMARY.md` + per-crew packets.

---

## 4. Certification Recommendations

| Crew | Recommendation |
|------|----------------|
| All five Experimental | **Remain Experimental** |

Promote: none · Unsupported: none

---

## 5. Documentation Consistency Review

| Check | Result |
|-------|--------|
| Packets cite standard/checklist/workflow/policy | Yes |
| Policy class tables edited | **No** |
| Navigation | Summary + final report; optional index in `docs/provider` via summary |

---

## 6. Architecture Impact

**None.**

---

## 7. Risks

| Risk | Mitigation |
|------|------------|
| Reading “campaign complete” as “providers certified” | Recommendations = Remain Experimental |
| Conflating `ollama` with `opencode-ollama` | Packets + summary call out distinction |
| Retry without creds wastes missions | CTO gate until health true |

---

## 8. Verification

| Check | Result |
|-------|--------|
| pytest | 48 passed |
| `src/` modified | No |
| Classifications changed | No |
| Timeout knobs / runtime config | No |

---

## 9. Deferred Work

- Live cert campaign when Experimental crews are healthy  
- Timeout knobs (explicitly out of this mission)  
- DX/config surface (roadmap)  
- Any CTO-approved policy edits after a successful packet  

---

## 10. Recommendation for ALPHA-006

Prefer **DX & Configuration Surface** (exit codes, examples, templates) while live provider health remains blocked — **or** a dedicated **ALPHA-005b / ALPHA-00N live re-canary** only after credentials/Ollama HTTP are available. Do not begin classification edits until a packet with E5 Pass is CTO-approved.

---

## Sign-off

| Role | Status |
|------|--------|
| Mission engineer | COMPLETE — STOP |
| Independent CTO | PENDING |

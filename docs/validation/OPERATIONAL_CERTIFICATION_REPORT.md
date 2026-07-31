# OPERATIONAL_CERTIFICATION_REPORT.md

**Mission:** EC-VALIDATION-01  
**Date:** 2026-07-31  
**Mode:** Certification only (no feature work)  
**Regression:** `pytest` → **48 passed**  
**Harness:** `docs/validation/_certify.py` → `certification_raw.json`  
**Live providers:** `docs/validation/group_b_live.json`

---

## Executive summary

The MVP orchestration runtime was certified as a product under realistic mock workloads, adversarial security/failure injection, 20-job stability, and one live multi-crew OpenCode Job.

| Gate | Result |
|------|--------|
| Group A Normal ops (mocks) | **6/6 pass** |
| Group B Multi-provider | **1/1 live runnable pass**; 2 skipped (credentials/health) |
| Group C Failure injection | **10/10 pass** (fail-closed) |
| Group D Security | **7/7 attacks rejected** |
| Group E Stability (20 jobs) | **20/20 pass**; session isolation OK |
| Regression suite | **48/48 pass** |

**No critical certification-blocking defect found.** No kernel bugfix required.

---

## Pipeline coverage (Group A)

Each workload exercised Planner → Developer → Reviewer → Boss Check → artifacts → semantic validation (mock crews).

| Case | Status | Artifacts | Verdict | Mob dissolve |
|------|--------|-----------|---------|--------------|
| A1 simple coding | COMPLETED | plan/deliverable/review | ACCEPT | yes |
| A2 multi-file | COMPLETED | same | ACCEPT | yes |
| A3 documentation | COMPLETED | same | ACCEPT | yes |
| A4 bug fix | COMPLETED | same | ACCEPT | yes |
| A5 code review | COMPLETED | same | ACCEPT | yes |
| A6 markdown | COMPLETED | same | ACCEPT | yes |

Avg mock Job latency ≈ **0.031 s** (mocks; not provider-bound).

---

## Certification verdict (operations)

**Operational certification: PASS** for the hardened MVP control plane on mocks + OpenCode-family live Crew A.

Provider breadth beyond OpenCode remains **incomplete** this host (see PROVIDER_COMPATIBILITY_RESULTS.md).

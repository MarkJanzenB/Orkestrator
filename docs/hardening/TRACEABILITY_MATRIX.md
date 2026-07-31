# TRACEABILITY_MATRIX.md — Hardening (EC-HARDENING-02)

| Finding ID | Severity | Disposition | ADR | Implementation | Tests | Status |
|------------|----------|-------------|-----|----------------|-------|--------|
| SEC-01 | Critical | Fix Now | ADR-SEC-01 | `admit_proposal` bind + missing identity gate | `test_sec01_*` | **Closed** |
| ST-01 | Critical | Fix Now | ADR-SEC-02 | `safe_artifact_path` | `test_st01_*` | **Closed** |
| MS-01 | Critical | Fix Now | ADR-BUDGET-01 | token/context + time phase check | `test_ms01_*`, `test_budget_*` | **Closed** |
| SEC-02 | High | Fix Now | ADR-SEC-02 | sandbox | `test_st01_*`, `test_sec02_*` | **Closed** |
| SEC-03 | High | Fix Now | ADR-SEC-02 | `MAX_ARTIFACT_BYTES` + duplicate names | `test_sec03_*`, `test_sec02_duplicate_*` | **Closed** |
| SEC-04 | High | Fix Now | ADR-SEC-01 | `_runtime_commit` | `test_sec01_forged_*`, `test_sec04_*` | **Closed** |
| SEC-05 | High | Fix Now | ADR-COMP-01 | MEK_COMPLETE bind | `test_sec05_*`, `test_comp01_*` | **Closed** |
| ST-02 | High | Fix Now | ADR-LIFE-01 | `jobs/<id>.json` | `test_st02_*` | **Closed** |
| ST-03 | High | Fix Now | ADR-LIFE-01 | incomplete → FAILED | `test_st03_*` | **Closed** |
| ST-04 | High | Fix Now | ADR-LIFE-01 | mob.destroy | `test_st04_st05_*` | **Closed** |
| ST-05 | High | Fix Now | ADR-LIFE-01 | foreman.destroy execute | `test_st04_st05_*` | **Closed** |
| MS-02 | High | Fix Now | ADR-BUDGET-01 | proposal cap | `test_ms02_*` | **Closed** |
| MS-03 | High | Fix Now | ADR-LIFE-01 | MVP Mob roles | `test_ms03_*` | **Closed** |
| MS-04 | High | Defer | ADR-DEFER-01 | — | — | **Deferred** |
| ST-08 | Medium | Fix Now | ADR-COMP-01 | no force_complete | `test_st08_*` | **Closed** |
| ST-09 | Medium | Fix Now | ADR-LIFE-01 | 2nd MOB_CREATE | `test_st09_*` | **Closed** |
| ADR-VAL-01 | Medium | Fix Now | ADR-VAL-01 | structured Boss Check | `test_ec001b_*`, `test_val01_*` | **Closed** |

**Critical unresolved:** 0  
**High unresolved (not deferred):** 0

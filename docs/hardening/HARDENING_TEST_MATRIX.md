# HARDENING_TEST_MATRIX.md — EC-HARDENING-02

**Date:** 2026-07-31  
**Suite result:** `python -m pytest -q` → **48 passed**

| Phase | ADR | Requirement | Test | Type |
|-------|-----|-------------|------|------|
| 1 | SEC-01 | Spoofed role rejected | `test_sec01_spoofed_foreman_role_ignored` | adversarial |
| 1 | SEC-01 | Correct role accepted | `test_sec01_correct_role_accepted` | unit |
| 1 | SEC-01 | Missing identity rejected | `test_sec01_missing_identity_rejected` | adversarial |
| 1 | SEC-01 | Forged runtime rejected | `test_sec01_forged_runtime_via_admit_and_execute_rejected` | adversarial |
| 1 | SEC-01 | Runtime commit role gate | `test_sec04_runtime_commit_requires_runtime_role` | unit |
| 2 | COMP-01 | Wrong Mek completion rejected | `test_sec05_cross_role_mek_complete_rejected` | adversarial |
| 2 | COMP-01 | Valid completion accepted | `test_comp01_valid_completion_accepted` | unit |
| 2 | COMP-01 | Duplicate completion safe | `test_comp01_duplicate_completion_idempotent` | unit |
| 2 | COMP-01 | No force_complete | `test_st08_no_force_complete` | integration |
| 3 | SEC-02 | Traversal rejected | `test_st01_path_traversal_rejected`, `test_st01_traversal_via_admit` | adversarial |
| 3 | SEC-02 | Absolute path rejected | `test_sec02_absolute_path_rejected` | unit |
| 3 | SEC-02 | Oversized rejected | `test_sec03_oversized_artifact_rejected` | adversarial |
| 3 | SEC-02 | Valid artifact | `test_sec02_valid_artifact` | unit |
| 3 | SEC-02 | Duplicate names rejected | `test_sec02_duplicate_artifact_name_rejected` | adversarial |
| 4 | BUDGET-01 | Context size | `test_ms01_context_budget_enforced` | unit |
| 4 | BUDGET-01 | Token / artifact limits | `test_budget_token_exhausted`, `test_sec03_*` | unit |
| 4 | BUDGET-01 | Timeout | `test_budget_time_exhausted` | unit |
| 4 | BUDGET-01 | Foreman proposal cap | `test_ms02_foreman_proposal_cap` | integration |
| 5 | LIFE-01 | Job persistence separation | `test_st02_multi_job_persistence` | integration |
| 5 | LIFE-01 | Session isolation | `test_life01_session_isolation` | integration |
| 5 | LIFE-01 | Mob teardown | `test_st04_st05_mob_dissolve_and_foreman_destroy` | integration |
| 5 | LIFE-01 | Partial fail cleanup | `test_st03_partial_failure_marks_meks_failed` | integration |
| 5 | LIFE-01 | Mob shape / 2nd create | `test_ms03_*`, `test_st09_*` | adversarial |
| 6 | VAL-01 | Structured beats text | `test_val01_structured_revise_beats_text`, `test_ec001b_*` | adversarial |
| — | Regression | Happy path | `test_happy_path_still_green`, `tests/test_mvp.py` | regression |
| — | Regression | Illegal Foreman ARTIFACT_REF | `test_reject_illegal_foreman_still_works` | regression |

**Files:** `tests/test_hardening.py`, `tests/test_ec_hardening_02.py`, `tests/test_ec001b_validation.py`, `tests/test_mvp.py`, `tests/test_ec001a_adapters.py`

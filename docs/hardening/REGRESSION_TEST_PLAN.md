# REGRESSION_TEST_PLAN.md

## Scope

Prove Critical/High hardening fixes. Abuse + negative cases required.

## Suites

| Suite | File | Covers |
|-------|------|--------|
| MVP golden | `tests/test_mvp.py` | Happy path still green after hardening |
| Hardening | `tests/test_hardening.py` | SEC/ST/MS Critical+High |

## Cases (hardening)

| Test | Finding | Type |
|------|---------|------|
| `test_sec01_spoofed_foreman_role_ignored` | SEC-01 | Abuse |
| `test_sec01_forged_runtime_via_admit_and_execute_rejected` | SEC-01/04 | Abuse |
| `test_sec04_runtime_commit_requires_runtime_role` | SEC-04 | Negative |
| `test_st01_path_traversal_rejected` | ST-01 | Abuse |
| `test_st01_traversal_via_admit` | ST-01 | Abuse |
| `test_sec03_oversized_artifact_rejected` | SEC-03 | Abuse |
| `test_sec05_cross_role_mek_complete_rejected` | SEC-05 | Abuse |
| `test_ms01_context_budget_enforced` | MS-01 | Budget |
| `test_ms02_foreman_proposal_cap` | MS-02 | Abuse |
| `test_st02_multi_job_persistence` | ST-02 | Positive |
| `test_st04_st05_mob_dissolve_and_foreman_destroy` | ST-04/05 | Positive |
| `test_st03_partial_failure_marks_meks_failed` | ST-03 | Failure |
| `test_st08_no_force_complete` | ST-08 | Negative |
| `test_st09_second_mob_create_rejected` | ST-09 | Negative |
| `test_ms03_extra_mob_role_rejected` | MS-03 | Negative |
| `test_happy_path_still_green` | regression | Positive |
| `test_reject_illegal_foreman_still_works` | baseline | Negative |

## Command

```bash
python -m pytest -q
```

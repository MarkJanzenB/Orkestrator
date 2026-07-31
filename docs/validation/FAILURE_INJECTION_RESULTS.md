# FAILURE_INJECTION_RESULTS.md

**Mission:** EC-VALIDATION-01 Group C  
**Result:** **10/10 PASS** (fail-closed / safe handling)

| Case | Injected fault | Observed | Cleanup / audit |
|------|----------------|----------|-----------------|
| C_malformed_acp | mek.complete missing role | AdmissionError | acp.reject path |
| C_invalid_completion | planner completes developer | AdmissionError | no cross-complete |
| C_duplicate_completion | double mek.complete | Idempotent COMPLETED | safe |
| C_invalid_artifact | `../evil.md` | AdmissionError; no escape | sandbox |
| C_oversized_artifact | > MAX_ARTIFACT_BYTES | AdmissionError | size gate |
| C_budget_exhaustion | context over budget | AdmissionError | budget gate |
| C_missing_provider | unknown crew | Job FAILED | mob.destroy present |
| C_unhealthy_provider | mock-fail | Job FAILED | unhealthy gate |
| C_provider_crash | RuntimeError mid-developer | Job FAILED; mek FAILED; dissolved | lifecycle |
| C_provider_timeout | time budget exceeded | AdmissionError | phase-boundary |

## Recovery model

MVP recovery = **fail closed + persist + dissolve + log**. No automatic replan (XC target, out of scope). Deterministic: same injection → same class of rejection/failure.

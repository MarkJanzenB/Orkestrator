# SEMANTIC_VALIDATION_IMPLEMENTATION.md

**Mission:** EC-001B Stages 3–5  
**Evidence:** PC-1.0, XC-1.0, ACP_TRAFFIC_REFERENCE, ADR-VAL-01

## Validators

| Name | Checks | Pipeline |
|------|--------|----------|
| `role_proposal` | ACP allow-list + Role Contract + mek.complete bind | Admission |
| `job_artifacts` | plan/deliverable/review present & non-empty | Boss Check |
| `mob_completion` | Mob roles exact; all Meks COMPLETED | Boss Check |
| `review_verdict` | Structured verdict preferred; text `Verdict: ACCEPT` fallback | Boss Check |

## Structured verdict (ADR-VAL-01)

1. On admitted `mek.complete` for reviewer with `verdict` → `job.reviewer_verdict`.  
2. Boss Check: if structured set, it **wins** (REVISE fails even if text says ACCEPT).  
3. If unset → legacy text scan (compatibility).

## Runtime integration

| Hook | Behavior |
|------|----------|
| `admit_proposal` | Schema + role semantic → else AdmissionError |
| `_validate_proposal` | Existing budget/sandbox/retry (unchanged authority) |
| `validate_job_outputs` | Boss Check pipeline |
| `validate.result` Shout | Includes `issues[]` |

## Non-goals kept

- No OpenCode/Ollama branches in validators  
- No ACP type redesign  
- No Role Contract redesign  
- REVISE does not auto-replan (XC target; not this mission)

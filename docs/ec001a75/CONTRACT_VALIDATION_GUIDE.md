# CONTRACT_VALIDATION_GUIDE.md

**Mission:** EC-001A.75  
**Audience:** Engineers certifying a new Crew before production routing  
**Mode:** Manual / harness — **no new enforcement code in this mission**

## When to run

- Adding a Crew
- Changing models/credentials
- Before enabling a Crew in default `role_crew_map`
- After major adapter parse changes

## Checklist (PC-1.0)

### A. Static

- [ ] `name` stable and unique
- [ ] `capabilities` ⊆ allowed set and match intended roles
- [ ] No runtime imports for vendor SDKs inside `OrkestratorRuntime`
- [ ] Secrets not hardcoded; not logged
- [ ] Finite timeout configured
- [ ] Fail-closed path uses Role-legal proposals only (`failure_result` pattern)

### B. Health

- [ ] `health()==False` when creds/model missing
- [ ] `health()==True` only when a **tiny canary** (or equivalent) would succeed
- [ ] Health latency acceptable (&lt;1s SHOULD)

### C. Behavioral (empirical)

For each declared capability, run ≥2 trials of the matching role (reuse A.5 harness pattern):

- [ ] Productive success rate documented
- [ ] Latency p50/max recorded
- [ ] Failures mapped to error taxonomy codes
- [ ] Nested-fence artifact body still parses (developer trial with code fence)
- [ ] Illegal escalate not emitted for planner/developer

### D. Runtime integration

- [ ] `ork --registry full run --foreman X --planner X --developer Y --reviewer X …` completes or fails with clear taxonomy
- [ ] Logbook shows admit/reject as expected
- [ ] Unhealthy crew fails assign (no hang)

### E. Compliance matrix update

- [ ] Update `PROVIDER_COMPLIANCE_MATRIX.md` row
- [ ] Note Skip vs Fail vs Pass honestly

## Pass criteria for “ready to route”

1. PC-HLTH-2 Pass  
2. PC-DONE-1 Pass on declared Mek capabilities (empirical ≥1 successful productive trial each, preferably ≥2)  
3. PC-TIME-1 Pass  
4. No ROLE_VIOLATION in trials  
5. Documented quirks filed (not hidden in kernel)

## What this guide is not

- Not EC-001B semantic validation
- Not a substitute for ADR when changing Role Contracts or ACP
- Not automatic CI (recommended future: gate on characterization harness)

## Suggested command sketch (ops)

```text
ork --registry full crews
python docs/ec001a5/_characterize.py   # or narrower crew filter when added
# inspect docs/ec001a5/characterization_raw.json + traffic
```

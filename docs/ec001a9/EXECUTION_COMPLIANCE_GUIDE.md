# EXECUTION_COMPLIANCE_GUIDE.md

**Contract:** XC-1.0  
**Purpose:** Verify an AgentOS deployment/runtime build obeys the Execution Contract

## When to use

- Before claiming Architecture Freeze permanent  
- After hardening changes  
- Before EC-001B implementation merges  
- External audit prep  

## Checklist

### Authority & isolation

- [ ] No provider code path writes Job state except via admit/execute  
- [ ] `admit_proposal` binds `expected_role`  
- [ ] Forged runtime commits rejected  

### Lifecycle

- [ ] Job statuses follow documented transitions  
- [ ] Mek order planner→developer→reviewer  
- [ ] Exact Mob roles enforced  
- [ ] Finalize dissolves Mob + destroys Foreman + persists job  

### Artifacts

- [ ] Path traversal rejected  
- [ ] Size/budget enforced  
- [ ] Required artifacts gated at Boss Check  

### Failure & audit

- [ ] Rejects logged with reason  
- [ ] Job fail marks incomplete Meks failed  
- [ ] Logbook contains create/admit/reject/persist/destroy kinds  

### Human & validation

- [ ] Boss Check runtime-owned  
- [ ] No role can `approve_job`  
- [ ] MVP text verdict documented as weak (ADR-VAL-01)  

### Provider boundary

- [ ] Default routing prefers PC-compliant crews  
- [ ] Unhealthy crews cannot be assigned  

## Evidence pack (recommended)

1. `pytest` green (hardening + MVP)  
2. Sample session `shouts.jsonl` for happy path + one reject  
3. Pointer to PC-1.0 compliance matrix  
4. Known limitations list current  

## Compliance levels

| Level | Meaning |
|-------|---------|
| XC-MVP | Matches implemented Orkestrator today |
| XC-1.0 Target | Includes cancel, time budget, replan, interactive approval |
| XC-1.0 + SemVer | EC-001B gates active |

Record which level you claim. Do not claim Target features as shipped.

# MVP Architecture Summary

**Version:** v0.1.0-MVP  
**Freeze:** Architecture Complete · PC-1.0 · XC-1.0 · Semantic Validation · Hardening · Operational Certification

---

## One-line invariant

**Providers propose. Runtime validates. Runtime executes.**

## Control plane

```
WarBoss (CLI)
  → OrkestratorRuntime
      → Foreman Crew (adapter) proposes ACP
      → admit_proposal(expected_role=…)  # identity stamp + schema/semantic
      → _validate_proposal (contracts, budgets, sandbox)
      → _execute (Mob / artifacts / completes)
      → Meks on role_crew_map Crews
      → Boss Check (validation pipeline)
      → jobs/<id>.json + Logbook + artifacts
      → mob.destroy + foreman.destroy
```

## Frozen surfaces (do not redesign without ADR)

| Surface | Location / pack |
|---------|-----------------|
| Constitution / Philosophy | `docs/CONSTITUTION.md`, `docs/PHILOSOPHY.md` |
| Architecture narrative | `docs/ARCHITECTURE.md` |
| Role contracts | `src/orkestrator/contracts.py` |
| ACP types | `src/orkestrator/acp.py` |
| Provider Contract PC-1.0 | `docs/ec001a75/` |
| Execution Contract XC-1.0 | `docs/ec001a9/` |
| Validation framework | `src/orkestrator/validation/` |
| Hardening ADRs | `docs/ARCHITECTURE_DECISION_RECORDS/` |

## Adapter boundary

All crews implement `ProviderAdapter` (`health`, `run_role` → proposals + optional artifact). Kernel has **no** provider-specific branches in admission/validation.

## Trust boundary (MVP)

- Runtime owns role identity (`expected_role`)
- Artifact names sandboxed; size capped; duplicates rejected
- MEK_COMPLETE bound to assigned Mek
- Structured reviewer verdict preferred
- Fail closed on gate violations; audit via Logbook ACP admit/reject

## What “MVP complete” means

The architecture experiment is closed: a deterministic, provider-agnostic orchestration kernel with certified happy path, adversarial hardening, and limited live OpenCode interoperability. Alpha expands product surface under new mission orders — it does not reopen MVP architecture without ADR.

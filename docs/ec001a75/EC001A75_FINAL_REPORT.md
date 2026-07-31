# EC001A75_FINAL_REPORT.md

**Mission:** EC-001A.75 — Provider Contract Specification  
**Outcome:** COMPLETE (design only)  
**STOP:** Await CTO review before EC-001B

## Executive summary

Converted EC-001A / A.5 empirical evidence into **Provider Contract PC-1.0**: a provider-independent behavioral contract. Evaluated all shipped Crews against it. Separated adapter quirks from runtime expectations and assigned future protections to adapter / runtime / EC-001B / ops.

**No code changes** to runtime, ACP, Role Contracts, or adapters.

## Deliverables

| File | Role |
|------|------|
| `PROVIDER_CONTRACT_SPEC.md` | Normative PC-1.0 |
| `PROVIDER_CAPABILITY_SCHEMA.md` | Capability JSON schema (design) |
| `PROVIDER_COMPLIANCE_MATRIX.md` | Per-crew evaluation |
| `PROVIDER_ERROR_TAXONOMY.md` | Neutral error codes |
| `PROVIDER_STATE_MACHINE.md` | Invocation states |
| `PROVIDER_LIFECYCLE.md` | Job-spanning lifecycle |
| `CONTRACT_VALIDATION_GUIDE.md` | Certification checklist |
| `EC001A75_FINAL_REPORT.md` | This report |

Location: `docs/ec001a75/`.

## Contract highlights

- MUST: honest health, finite timeouts, fail-closed errors, Role-legal ACP, productive Mek completion, no state mutation, no secret logging.
- SHOULD: traffic, taxonomy-coded notes, brace-aware parse, documented context limits.
- MAY: token telemetry, internal streaming, canary probes.

## Compliance snapshot

| Compliant now (empirical) | Non-compliant / not ready |
|---------------------------|---------------------------|
| `opencode`, `opencode-alt`, mocks | `opencode-ollama`, `ollama` (current), Claude/Cursor/OpenRouter/OpenAI (unevaluated live) |

## Layering (task 5)

| Protection | Adapter | Runtime | EC-001B | Monitoring |
|------------|---------|---------|---------|------------|
| Vendor quirks / parse | ✓ | | | |
| Honest health / timeout | ✓ | enforce bool | | alert |
| Role/ACP admit | | ✓ | schema deepen | |
| Semantic fitness | | Boss Check (weak) | ✓ | |
| Credentials / canaries | ✓ | | | ✓ |

## Sufficiency for EC-001B

**Yes.** PC-1.0 + error taxonomy + ACP behavior analysis define what “valid provider output” means at the boundary so semantic validation can sit **after** translation without encoding OpenCode/Ollama branches in the kernel.

## Explicit non-actions

- Did not modify runtime/ACP/Role Contracts/adapters
- Did not implement semantic validation
- Did not change enforcement in code (spec only)

## Recommendation to CTO

1. Accept PC-1.0 as the Provider Contract baseline.  
2. Prioritize adapter health honesty (R3) before routing `opencode-ollama` / `ollama` by default.  
3. Authorize EC-001B design using `ACP_TRAFFIC_REFERENCE` + this contract pack.  
4. Re-characterize Claude/Cursor/OpenRouter when credentials exist; update compliance matrix.

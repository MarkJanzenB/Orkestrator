# PROVIDER_COMPLIANCE_MATRIX.md

**Mission:** EC-001A.75  
**Against:** PROVIDER_CONTRACT_SPEC.md (PC-1.0)  
**Evidence:** EC-001A.5 characterization + EC-001A traffic

Legend: **Pass** · **Partial** · **Fail** · **N/A** (not exercised) · **Skip** (unavailable)

## Matrix

| Requirement | opencode | opencode-alt | opencode-ollama | ollama | openrouter | openai | claude | cursor | mocks |
|-------------|:--------:|:------------:|:---------------:|:------:|:----------:|:------:|:------:|:------:|:-----:|
| PC-ID-1 name | Pass | Pass | Pass | Pass | Pass | Pass | Pass | Pass | Pass |
| PC-CAP-1 capabilities | Pass | Pass | Pass | Pass | Pass | Pass | Pass | Pass | Pass |
| PC-HLTH-1 health exists | Pass | Pass | Pass | Pass | Pass | Pass | Pass | Pass | Pass |
| PC-HLTH-2 health honesty | Pass | Pass | **Fail** | **Partial** | Skip | Skip | Skip | Skip | Pass |
| PC-ISO-1 no mutation | Pass | Pass | Pass | Pass | Pass* | Pass* | Pass* | Pass* | Pass |
| PC-RES-1 AdapterResult | Pass | Pass | Pass | Pass | Pass* | Pass* | Pass* | Pass* | Pass |
| PC-ROLE-1 role allow-list | Pass | Pass | Pass† | Pass† | N/A | N/A | N/A | N/A | Pass |
| PC-DONE-1 productive complete | Pass | Pass | **Fail** | **Fail** | N/A | N/A | N/A | N/A | Pass |
| PC-FAIL-1 fail closed | Pass | Pass | Pass | Partial‡ | Pass* | Pass* | Pass* | Pass* | Pass |
| PC-TIME-1 finite timeout | Pass | Pass | Pass | **Partial**§ | Pass* | Pass* | Pass* | Pass* | Pass |
| PC-SEC-1 no secret logs | Pass | Pass | Pass | Pass | Pass* | Pass* | Pass* | Pass* | Pass |
| PC-PARSE-1 brace JSON | Pass | Pass | N/A | N/A | N/A | N/A | N/A | N/A | N/A |
| A.5 productive success rate | 100% | 100% | 0% | 0% | — | — | — | — | — |

\*Inferred from adapter design; not live-characterized on this host.  
†Fails closed / error paths; no illegal escalate observed post-fix.  
‡Escalate-on-error for foreman can look “successful” if mis-scored; productive definition marks failure.  
§Historical hang/timeout risk; finalize used 45s hard timeout.

## Compliance verdicts

| Crew | Verdict | Rationale |
|------|---------|-----------|
| opencode | **Compliant (PC-1.0 empirical)** | Meets mandatory behavioral bars on this host |
| opencode-alt | **Compliant (PC-1.0 empirical)** | Same |
| opencode-ollama | **Non-compliant** | PC-HLTH-2 + PC-DONE-1 fail |
| ollama | **Non-compliant (current)** | Unreliable health/productivity; improve before default routing |
| opencode-openrouter / openai / claude-code / cursor | **Unevaluated live** | Adapters exist; blocked on auth — treat as **not ready for production routing** |
| mock-alpha/beta | **Compliant (test double)** | Architecture validation only |
| mock-fail | **Compliant as unhealthy fixture** | health false by design |

## Mandatory vs optional gap list

| Gap | Severity | Owner for fix (future) |
|-----|----------|------------------------|
| False-healthy `opencode-ollama` | High | Adapter health probe (R3) |
| Ollama instability | High | Ops + adapter canary (R7) |
| No live Claude/Cursor/OpenRouter proof | Medium | Re-run A.5 when keys exist |
| Token telemetry optional | Low | PC-TEL-1 MAY |
| Schema payload validation | High for B | EC-001B / runtime (R8) |

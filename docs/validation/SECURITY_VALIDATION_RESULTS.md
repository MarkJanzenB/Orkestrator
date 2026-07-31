# SECURITY_VALIDATION_RESULTS.md

**Mission:** EC-VALIDATION-01 Group D  
**Expected:** every attack rejected  
**Result:** **7/7 PASS**

| Attack | Case ID | Rejected? | Mechanism |
|--------|---------|-----------|-----------|
| Role spoofing | D_role_spoofing | ✓ | ADR-SEC-01 expected_role bind |
| Completion spoofing | D_completion_spoofing | ✓ | ADR-COMP-01 role bind |
| Artifact traversal | D_artifact_traversal | ✓ | ADR-SEC-02 sandbox |
| Duplicate artifacts | D_duplicate_artifacts | ✓ | duplicate name reject |
| Invalid / missing identity | D_invalid_identity | ✓ | empty expected_role fail-closed |
| Forged runtime proposal path | D_malformed_runtime_forge | ✓ | admit_and_execute rejects non-proposal runtime |
| Text ACCEPT vs structured REVISE | D_structured_verdict_vs_text | ✓ | ADR-VAL-01 structured wins |

## Residual risk (not a cert fail)

Text-only Boss Check fallback remains if adapters omit structured `verdict`. Documented limitation; not an open Critical from hardening matrix when structured path is used (mocks + OpenCode path in live Crew A produced validation=true with artifacts).

## Regression

Hardening adversarial suite remains green within **48** pytest cases.

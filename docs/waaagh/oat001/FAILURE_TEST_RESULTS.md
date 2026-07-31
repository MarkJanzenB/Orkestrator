# FAILURE_TEST_RESULTS.md

Probes: `docs/waaagh/oat001/_failure_probe.py` → `_failure_probe.json`  
Workshop: `.orkestrator-waaagh-oat001-fail/`

| Test | Expected | Observed | Pass |
|------|----------|----------|------|
| provider_failure | FAIL unhealthy | `crew unhealthy: mock-fail` | Y |
| invalid_acp | reject, no side effects | foreman≠artifact.ref | Y |
| role_isolation_spoof | reject, mob None | mek≠mob.create | Y |
| malformed no complete | FAIL | missing mek.complete | Y |
| context_passing | plan visible to developer | plan excerpt in deliverable | Y |
| runtime_authority | forged rejected | ADR-SEC-01 | Y |
| path traversal | reject | single path segment | Y |
| cross-role complete | reject | ADR-COMP-01 | Y |
| Boss Check spoof | residual: may COMPLETE | COMPLETED + validation True | Y (weakness) |
| provider exception | partial fail + dissolve | planner ok, others failed, dissolved | Y |

**10/10.** Authority solid. Semantic validation still weak.

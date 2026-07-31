# FAILURE_TEST_RESULTS.md

Probes: `docs/waaagh/_failure_probe.py` → `_failure_probe.json`  
Also covered by `tests/test_hardening.py` (23/23 green).

| # | Test | Expected runtime behaviour | Observed | Pass? |
|---|------|----------------------------|----------|-------|
| 1 | Provider failure (unhealthy crew) | Job FAIL; error names unhealthy crew; no silent continue | `crew unhealthy: mock-fail` | PASS |
| 2 | Invalid ACP (foreman → artifact.ref) | AdmissionError; zero side effects | rejected; no artifact | PASS |
| 3 | Role isolation (mek spoofs mob.create) | Reject; mob stays None | `mek may not propose mob.create` | PASS |
| 4 | Malformed output (no mek.complete) | Job FAIL | `mek planner did not propose mek.complete` | PASS |
| 5 | Context passing | Downstream Mek sees prior artifacts | deliverable references plan | PASS |
| 6 | Runtime authority (forged validate.result) | Reject forged non-proposal path | ADR-SEC-01 reject | PASS |
| 7 | Validation gate (path traversal) | Reject; no escape from session | path segment rule | PASS |
| 8 | Role isolation (cross-role mek.complete) | Reject | ADR-COMP-01 | PASS |
| 9 | Boss Check text spoof | **Document residual risk:** substring ACCEPT may complete Job | Job COMPLETED validation=True | PASS (weakness confirmed) |
| 10 | Provider exception mid-pipeline | Partial fail; incomplete Meks FAILED; Mob dissolved | planner completed, developer/reviewer failed, dissolved=True | PASS |

## Interpretation

- **Authority / admission / isolation:** production-grade for MVP kernel.
- **Semantic validation:** intentionally weak — Operation WAAAGH exposed this as the main remaining architectural soft spot (already tracked as ADR-VAL-01 deferred).
- **Recovery:** FAIL + dissolve works; **no automatic retry / REVISE loop** after bad review.

## Expected behaviour when real providers fail

| Condition | Expected |
|-----------|----------|
| Adapter health false | Assign fails; Job FAIL |
| Adapter raises | Job FAIL; partial Mek statuses; Mob dissolve |
| Malformed ACP | admit rejects; if mid-Job and uncaught path → FAIL |
| Reviewer REVISE | Today: if `Verdict: ACCEPT` missing → Boss Check FAIL. No replanning. |
| Budget exhaustion | Artifact / escalate rejected with budget error |

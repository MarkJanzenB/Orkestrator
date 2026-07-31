# ACP_TRACE.md

Source: `.orkestrator-waaagh/sessions/d692447b-7a69-40d7-8b63-bd5c91583d11/logbook/shouts.jsonl`  
Extract: `docs/waaagh/_acp_timeline.txt` (31 Shouts total)

## Admitted control messages (happy path)

| Order | ACP type | from_role | proposal | Notes |
|-------|----------|-----------|----------|-------|
| 1 | foreman.launch | runtime | false | Kernel launch |
| 2 | mob.create | foreman | true | Admitted → Mob exists |
| 3 | mek.spawn | foreman | true | planner |
| 4 | mek.spawn | foreman | true | developer |
| 5 | mek.spawn | foreman | true | reviewer |
| 6 | validate.request | foreman | true | stage=mob_ready (logged; not a hard gate) |
| 7 | mek.assign | runtime | false | planner → mock-alpha |
| 8 | artifact.ref | mek:planner | true | body committed as plan.md |
| 9 | mek.complete | mek:planner | true | |
| 10 | mek.assign | runtime | false | developer → mock-beta |
| 11 | artifact.ref | mek:developer | true | deliverable.md |
| 12 | mek.complete | mek:developer | true | |
| 13 | mek.assign | runtime | false | reviewer → mock-alpha |
| 14 | artifact.ref | mek:reviewer | true | review.md |
| 15 | mek.complete | mek:reviewer | true | |
| 16 | validate.result | runtime | false | ok=True |
| 17 | foreman.destroy | runtime | false | |

**Zero `acp.reject` on happy path.** Rejects appear only under failure probes.

## Identity binding (ADR-SEC-01)

On admission, runtime overwrites `from_role` with `expected_role` from the executing context. Provider-claimed `from_role` is not authoritative.

## Reject samples (failure probes)

| Probe | Proposed | Bound as | Result |
|-------|----------|----------|--------|
| invalid_acp | artifact.ref | foreman | reject: foreman may not propose artifact.ref |
| role_isolation_spoof | mob.create (claims foreman) | mek:planner | reject: mek may not propose mob.create |
| runtime_authority | validate.result proposal=false | via admit_and_execute | reject: must use runtime commit path |
| validation_gate_path | artifact.ref name=`../evil.md` | mek:planner | reject: single path segment |
| role_isolation_complete | mek.complete role=developer | mek:planner | reject: role must match from_role |

## Invariants verified

1. All Job mutations logged as admit or reject.
2. Runtime messages use `proposal=false` and `from_role=runtime`.
3. Provider messages enter only through `admit_proposal`.
4. Artifact bodies never mutate state without admission + sandbox write.

# ACP_TRACE.md

Session `e41e6e98-…` · 31 Shouts · zero rejects on happy path.

## Admitted sequence

`foreman.launch`(runtime) → `mob.create` → 3×`mek.spawn` → `validate.request` →  
`mek.assign`+`artifact.ref`+`mek.complete` ×3 (planner/developer/reviewer) →  
`validate.result`(runtime) → `foreman.destroy`(runtime)

Identity: runtime binds `from_role` to `expected_role` (ADR-SEC-01).

## Reject samples (failure workshop)

| Probe | Result |
|-------|--------|
| foreman→artifact.ref | reject |
| mek spoof mob.create | reject |
| forged runtime validate.result | reject |
| `../evil.md` | reject |
| cross-role mek.complete | reject |

Full list: `_failure_probe.json`.

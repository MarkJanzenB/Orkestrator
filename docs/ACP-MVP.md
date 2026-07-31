# ACP MVP Specification

Agent Communication Protocol — control messages only.

## Envelope

```json
{
  "id": "uuid",
  "type": "mob.create",
  "job_id": "uuid",
  "from_role": "foreman",
  "proposal": true,
  "payload": {}
}
```

- `proposal: true` — untrusted; must pass admission.
- `proposal: false` + `from_role: runtime` — runtime-authored.

## Types (MVP)

| Type | Who proposes | Effect when admitted |
|------|----------------|----------------------|
| `foreman.launch` | runtime | Session notes Foreman crew |
| `foreman.destroy` | runtime | Foreman lifecycle end |
| `mob.create` | foreman | Runtime creates Mob |
| `mek.spawn` | foreman | Runtime adds Mek |
| `mek.assign` | runtime | Bind Mek → Crew |
| `mek.complete` | mek | Mark Mek completed |
| `artifact.ref` | mek | Commit artifact body to Logbook |
| `validate.request` | foreman | Log validation request |
| `validate.result` | runtime | Record validation outcome |
| `escalate` | foreman/mek | Consume retry budget |
| `status` | any | Log status |
| `job.complete` | foreman | Noted; runtime still requires validation |

## Admission

1. Proposer role allow-list.
2. Role contract allow/forbid.
3. Budget checks.
4. Schema/required fields (MVP: minimal).

Rejected proposals are logged (`acp.reject`) and do not mutate state.

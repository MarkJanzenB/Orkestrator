# EXECUTION_EVENT_MODEL.md

**Contract:** XC-1.0  
**Stores today:** Logbook `shouts.jsonl`; adapter traffic JSONL (optional)

## Event envelope (logical)

```text
ts, kind, message?, job_id?, data?
```

## Runtime Logbook kinds (normative catalog)

| kind | When | Required data (min) |
|------|------|---------------------|
| `session.start` | Runtime boot | session_id |
| `session.shutdown` | Shutdown | session_id |
| `job.create` | Job accepted | job snapshot |
| `job.fail` | Uncaught/terminal fail path | error |
| `job.persist` | Snapshot written | path |
| `job.complete_proposed` | Foreman proposed complete | — |
| `foreman.launch` | Foreman up | crew |
| `foreman.result` | Foreman returned | proposal_count |
| `foreman.destroy` | Foreman torn down | crew |
| `mob.create` | Mob created | mob dict |
| `mob.destroy` | Mob dissolved | mob_id, meks |
| `acp.admit` | Proposal/runtime msg accepted | message |
| `acp.reject` | Proposal rejected | message, reason |
| `artifact.commit` | Artifact written | name, bytes |
| `validate.request` | Validation requested | payload |
| `validate.result` | Boss Check done | ok, reasons |
| `escalate` | Escalation executed | payload |
| `status` | Status shout | text |

## Adapter traffic kinds (SHOULD)

| kind | Meaning |
|------|---------|
| `provider.request` | Vendor call starting |
| `provider.response` | Vendor returned |
| `provider.failure` / `timeout` / `malformed` | Call-level failure |
| `acp.proposals` | Post-parse proposal summary |

## Correlation

**XC-EVT-1:** Events SHOULD carry `job_id` when Job-scoped.  
**XC-EVT-2:** ACP message ids SHOULD be preserved in `acp.*` data for replay.  
**XC-EVT-3:** Traffic and Logbook are complementary; Logbook is authoritative for admits.

## Consumers

| Consumer | Uses |
|----------|------|
| Operators | Debug failed Jobs |
| EC-001B | Evidence for gate design |
| Compliance | Prove XC-I-50/51 |
| Future metrics | Latency, reject rates |

## PII / secrets

**XC-EVT-4:** Events MUST NOT contain raw credentials. Artifact bodies in Logbook data SHOULD be avoided or truncated in traffic previews (practice today: traffic previews truncated).

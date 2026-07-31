# ACP_BEHAVIOR_ANALYSIS.md

**Inputs:** A.5 trials, EC-001A `acp_traffic.jsonl`, runtime Logbook admit/reject semantics.

## Envelope pattern (successful OpenCode)

Providers (via adapter prompt) return a single JSON object:

- `proposals[]` with `type`, `from_role`, `payload`
- optional `artifact_name` / `artifact_body` / `notes`

Runtime never sees raw provider bytes — only `AdapterResult` after boundary translation.

## Role-typical proposal sets

| Role | Typical admitted types |
|------|------------------------|
| Foreman | `mob.create`, `mek.spawn`×3, `validate.request` |
| Planner | `artifact.ref`, `mek.complete` |
| Developer | `artifact.ref`, `mek.complete` |
| Reviewer | `artifact.ref`, `mek.complete` (+ verdict text in body) |

## Compliance observations

1. **Type allow-lists work** — illegal escalate from developer rejected (EC-001A).
2. **Identity binding works** — provider `from_role` not authoritative (hardening; not re-broken in A.5).
3. **Completion gate is strict** — missing `mek.complete` fails Job/Mek.
4. **Artifact body is free-form markdown** — may contain fences, code, headings; Boss Check only searches `Verdict: ACCEPT` in review.
5. **Foreman validate.request** is logged, not a hard gate by itself.
6. **Escalate** is a first-class failure signal for Foreman/Reviewer; misuse by other roles is a contract violation.

## Parser / translation behavior

| Stage | Behavior |
|-------|----------|
| OpenCode NDJSON → text | Concatenate text parts |
| Text → dict | Brace-aware JSON extract |
| Dict → AdapterResult | Map types; synthesize complete/ref if artifact fields present |
| AdapterResult → Runtime | `admit_proposal` per message + artifact commit path |

## Non-compliance modes seen

- Empty / error notes with no proposals (Ollama 500, opencode-ollama)
- Escalate-only foreman responses on provider errors (must score as failure for characterization)
- Nested fence malformed (pre-fix)
- Partial proposal lists without complete (pre-normalize / error paths)

## Implications (design-only for EC-001B)

ACP “validity” is currently **syntactic + role allow-list + completion presence**, not semantic fitness of artifact content. Any semantic layer must sit **after** envelope parse and **before** or **inside** Boss Check — without letting providers commit state.

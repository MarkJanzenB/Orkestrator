# Known Limitations (post EC-VALIDATION-01)

Cert-era detail: `docs/validation/KNOWN_LIMITATIONS_UPDATED.md`

## Closed / certified

- Provider `from_role` spoofing → execution-bound identity (ADR-SEC-01)
- Artifact path traversal + size + duplicate names → ADR-SEC-02
- Token/context budgets metered; Foreman proposal cap (ADR-BUDGET-01)
- Time budget: phase-boundary wall-clock enforced (not mid-adapter preempt)
- Job persist / Mob dissolve / foreman.destroy (ADR-LIFE-01)
- MEK_COMPLETE binding; no force_complete (ADR-COMP-01)
- Structured Boss Check preferred (ADR-VAL-01)
- EC-VALIDATION-01: mock pipeline 6/6; security 7/7; failures 10/10; stability 20/20; live OpenCode multi-crew Job COMPLETED

## Still limited / deferred (Alpha limitations)

- OpenRouter / OpenAI / Claude / Cursor / Ollama not live-certified this host (health/credentials)
- `opencode-ollama` not Alpha-supported without re-canary (A.5 history)
- Permissions = contract allow-lists, not OS sandbox
- Time budget: no hard cancel mid-adapter call
- Residual: text Boss Check spoof if structured verdict omitted
- No Job queue / parallel Meks (ADR-DEFER-01)
- Session directories unbounded until operator configures retention (ALPHA-012: `ork retention` / `ork gc`; default retain-all)
- No Workshop long-term memory across sessions
- No interactive WarBoss approval prompt
- Orky skin = English templates only
- ACP = JSON dicts, no schema versioning field
- Cost budget deferred; token meters = UTF-8 byte proxy (estimate)

## Alpha updates

- **Bounded REVISE → Foreman replan** (ALPHA-007): on reviewer REVISE, runtime retries under `Budget.retry` (default 2) — Foreman replan pass (no second `mob.create`) then Mob re-run. Non-REVISE Boss Check failures still fail closed. Exhausted retries → Job FAILED.
- **Cooperative cancel** (ALPHA-008): `request_cancel` / Ctrl+C marks Job cancelling; stops at phase boundaries; terminal `cancelled` with reason/stage/retries in logbook + job JSON. **Still no** mid-adapter hard kill.
- **Job timeline** (ALPHA-009): ordered `timeline` on each Job (`ts`/`stage`/`event`/`outcome`); exposed via job JSON / `--json`; mirrored as `job.timeline` logbook shouts.
- **Audit export** (ALPHA-011): `ork export <job-id>` → redacted local JSON pack (`orkestrator.audit.v1`); heuristic secret redaction; no new persistence.
- **Session retention / GC** (ALPHA-012): `{workspace}/retention.json`; `ork gc` dry-run by default; deletes only eligible `sessions/<id>/`; preserves active Jobs and `exports/`.
- **Workspace inspect** (ALPHA-013): `ork jobs`, `ork doctor`, `ork export latest` — find Jobs without browsing the filesystem.
- **Beta Hardening-01**: `ork doctor` severity/exit codes + corrupt-job integrity; audit export fail-closed validation (`require_exportable_snapshot` / `validate_audit_pack`).
- **Beta Hardening-02**: Failure-injection + combo regressions (REVISE/cancel/export/retention/malformed ACP); timeline shape fail-closed; doctor corrupt **reasons** + `summary`. Still **no** mid-adapter hard kill.

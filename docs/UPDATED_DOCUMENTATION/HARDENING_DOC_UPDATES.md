# HARDENING_DOC_UPDATES.md

Documentation touched during Hardening Sprint (no feature docs).

## Added

- `docs/hardening/*` — plan, matrix, tests, summary
- `docs/ARCHITECTURE_DECISION_RECORDS/ADR-SEC-01` … `ADR-VAL-01`, `ADR-DEFER-01`

## Updated (expected companion edits)

- `docs/KNOWN_LIMITATIONS.md` — reflect closed Critical/High; note remaining deferrals
- `docs/ARCHITECTURE.md` — admit_proposal identity bind; artifact sandbox; jobs/ persistence
- `docs/ACP-MVP.md` — note identity binding on proposals
- `docs/CONSTITUTION.md` — no principle change; budgets partially enforced callout optional

## Residual known limitations

- Time budget not enforced
- Job queue deferred (MS-04)
- Structured validation deferred (ADR-VAL-01)
- Session disk retention still unbounded (ST-06)
- Real provider adapters still not present

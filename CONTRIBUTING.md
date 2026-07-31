# CONTRIBUTING.md

**Product:** AgentOS / Orkestrator  
**Scope:** How to work in this repository. Runtime architecture is frozen — see `docs/CONSTITUTION.md` and `docs/alpha/ALPHA_ENGINEERING_GUIDELINES.md`.

## Development setup

```bash
python -m pip install -e ".[dev]"
ork --help
ork demo
python -m pytest -q
```

Requires **Python ≥ 3.11**. Full notes: [`docs/DEVELOPMENT_SETUP.md`](docs/DEVELOPMENT_SETUP.md).  
Packaging / distribution: [`docs/releases/PACKAGING_GUIDE.md`](docs/releases/PACKAGING_GUIDE.md).

## Branching

Documented in [`docs/repository/REPOSITORY_STRUCTURE_GUIDE.md`](docs/repository/REPOSITORY_STRUCTURE_GUIDE.md#branching-strategy).

- Default branch: `main`
- Short-lived `feature/<ticket-or-topic>` or `fix/<topic>`
- No long-lived `develop` unless the team outgrows trunk-based flow

## Commits

Conventional Commits preferred:

```text
feat: …          # product/behavior (requires mission order in Alpha)
fix: …
docs: …
chore: …
test: …
refactor: …
```

- Subject ≤ ~72 chars; imperative mood (`add`, not `added`).
- Body explains **why** when non-obvious.
- One logical change per commit when practical.
- Never commit secrets, `.env`, or `.orkestrator*` session trees.

## Pull requests / mission orders

Alpha work requires an **APPROVED mission order** (`ALPHA-00N`). Do not mix unrelated missions in one PR.

**Full process** (DoD, STOP gates, ADR rules): [`docs/governance/CONTRIBUTION_WORKFLOW.md`](docs/governance/CONTRIBUTION_WORKFLOW.md).  
**Alpha Entry overview:** [`docs/alpha/ALPHA_ENTRY_GUIDE.md`](docs/alpha/ALPHA_ENTRY_GUIDE.md).

Checklist:

1. `python -m pytest -q` green  
2. No PC-1.0 / XC-1.0 / trust-boundary changes without ADR  
3. Limitations updated if user-visible behavior changes  
4. `PROJECT_STATE.md` / `CHANGELOG.md` updated when the mission says so  

## Code standards

- Prefer stdlib; do not add dependencies without mission justification (`pyproject` runtime deps are empty by design).
- Providers propose → runtime validates → runtime executes. Do not invert.
- Adapters implement `ProviderAdapter` only — no provider-specific kernel branches.
- Non-trivial logic needs a test (existing pytest suite).

## Docs of record

| Need | Where |
|------|--------|
| Architecture | `docs/ARCHITECTURE.md` |
| Alpha plan / entry | `docs/alpha/` · `ALPHA_ENTRY_GUIDE.md` |
| Operator guide / crew policy | `ALPHA_OPERATOR_GUIDE.md` · `ALPHA_PRODUCT_ENTRY_POLICY.md` |
| Configuration (CLI/env) | `docs/configuration/` |
| Provider certification | `docs/provider/` |
| Contribution workflow | `docs/governance/CONTRIBUTION_WORKFLOW.md` |
| Milestone renumber ADR | `docs/ADR/ADR-ALPHA-01-milestone-renumbering.md` |
| Backlog IDs | `BACKLOG.md` |
| Repo health / structure | `docs/repository/` |

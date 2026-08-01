# REPOSITORY_STRUCTURE_GUIDE.md

**Mission:** ALPHA-001  
**Product:** AgentOS / Orkestrator

---

## Top-level layout

```text
Orkestrator/
  src/orkestrator/     # Runtime package (frozen architecture)
  tests/               # pytest
  docs/                # Canon, ADRs, missions, validation
  pyproject.toml       # Packaging + ork entry point
  README.md            # Quick start
  CONTRIBUTING.md      # Contribution norms
  CHANGELOG.md         # Release history
  BACKLOG.md           # Deferred item IDs
  ALPHA_ROADMAP.md     # Alpha item catalog
  PROJECT_STATE.md     # Living engineering save file
  .gitignore
```

## Documentation map

| Path | Role | Living? |
|------|------|---------|
| `docs/ARCHITECTURE.md`, `CONSTITUTION.md`, `PHILOSOPHY.md` | Core canon | Amend via ADR/mission |
| `docs/architecture/` | Runtime Authority + lessons (ARCH-001) | Living reference |
| `docs/product/` | Product principles (PRODUCT-POLISH-01) | Living product canon |
| `docs/orkiness/` | Orkiness Design System + TUI wireframes | Living presentation |
| `docs/ux/` | Cold-start / UX reviews | Living findings |
| `docs/alpha/` | Alpha plan SoT + entry guide | Living for Alpha |
| `docs/beta/` | Beta hardening / polish convergence reports | Historical + latest |
| `docs/configuration/` | CLI/env configuration reference (ALPHA-006) | Living |
| `docs/provider/` | Provider certification framework (ALPHA-004) | Living |
| `docs/governance/` | Contribution workflow | Living |
| `docs/ADR/` | Alpha/governance ADRs | Append-only |
| `docs/ADR/`, `docs/ARCHITECTURE_DECISION_RECORDS/` | MVP/hardening ADRs (dual folders — historical) | Append-only preferred |
| `docs/repository/` | Repo foundation (ALPHA-001 pack) | Living |
| `docs/hardening/`, `docs/qa/`, `docs/waaagh/` | Mission evidence | Historical |
| Root `SESSION_*`, `SPRINT_CLOSURE.md` | Handoff snapshots | **Historical** — do not rewrite |

**Maturity note (PRODUCT-POLISH-01 / ARCH-005):** Add `docs/product/` and `docs/ux/` in place. Do **not** mass-move `architecture/` or invent empty `docs/engineering/` until dual-ADR cleanup is a dedicated mission.

## Branching strategy

**Model:** Trunk-based / GitHub-flow lite.

| Branch | Purpose |
|--------|---------|
| `main` | Default; always releasable for the current milestone intent |
| `feature/<short-name>` | Mission-scoped work; short-lived; merge to `main` |
| `fix/<short-name>` | Bugfixes |
| `docs/<short-name>` | Docs-only when convenient |

**Not used (unless team size demands later):** long-lived `develop`, git-flow release branches.

**Why:** Solo/small-team Alpha; reduces merge debt; matches frozen-MVP + mission-order cadence.

### Protection (recommended when remote exists)

- PR required for `main` (even if self-merge after review)
- CI: `pytest` on PR
- No force-push to `main`

## Versioning & MVP tag

| Item | Value |
|------|--------|
| Package version (`pyproject.toml`) | `0.1.0` |
| Intended annotated tag | **`v0.1.0-MVP`** |
| Meaning | MVP freeze + certified READY FOR ALPHA WITH LIMITATIONS; runtime unchanged by ALPHA-001 docs/repo work |
| Procedure | See `docs/releases/MVP_TAG.md` |

Tag is applied on the foundation baseline commit for this repository’s git history (new history — not a rewrite of prior nonexistent history).

## Naming conventions

| Kind | Convention |
|------|------------|
| Python modules | `snake_case.py` |
| Mission docs | `ALPHA###_FINAL_REPORT.md`, `EC-…` packs under `docs/` |
| ADRs | existing folders; new ADRs prefer one tree eventually (`ARCHITECTURE_DECISION_RECORDS` or `ADR` — unify later) |

## Generated / local (never commit)

- `.orkestrator*` workspaces  
- `docs/validation/_cert_workspace/`  
- `__pycache__/`, `*.egg-info/`, `.venv/`, `.pytest_cache/`  
- `.env` / credentials  

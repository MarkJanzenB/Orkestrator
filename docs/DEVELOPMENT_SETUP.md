# DEVELOPMENT_SETUP.md

**Audience:** Engineers cloning AgentOS / Orkestrator for the first time.

## Prerequisites

| Tool | Version |
|------|---------|
| Python | ≥ 3.11 |
| pip | current with that Python |
| Git | 2.x |

Optional for live crews: OpenCode (or other adapters) installed and authenticated — not required for mock `ork demo`.

## Install

From repository root:

```bash
python -m pip install -e ".[dev]"
```

This installs the `ork` console script and pytest.

## Smoke checks

```bash
ork --help
ork crews --registry mock
ork demo
python -m pytest -q
```

Expect **48 passed** at the MVP / EC-VALIDATION-01 baseline (count may grow; do not regress trust tests).

## Workspace

Default Job workspace: `./.orkestrator` (gitignored). Safe to delete when not debugging sessions.

## Useful paths

| Path | Role |
|------|------|
| `src/orkestrator/` | Package |
| `tests/` | pytest |
| `docs/` | Canon + mission packs |
| `pyproject.toml` | Package metadata + `ork` entry point |

## Next reading

- [`CONTRIBUTING.md`](../CONTRIBUTING.md) — branches, commits, mission discipline  
- [`docs/repository/REPOSITORY_STRUCTURE_GUIDE.md`](repository/REPOSITORY_STRUCTURE_GUIDE.md) — layout + branching  
- [`docs/alpha/ALPHA_ENGINEERING_GUIDELINES.md`](alpha/ALPHA_ENGINEERING_GUIDELINES.md) — freeze rules  

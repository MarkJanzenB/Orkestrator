# DEVELOPMENT_SETUP.md

**Audience:** Engineers cloning AgentOS / Orkestrator for the first time.

## Prerequisites

| Tool | Version |
|------|---------|
| Python | ≥ 3.11 |
| pip | current with that Python |
| Git | 2.x |

Optional for Connected Helper: OpenCode (or other adapters) installed and authenticated — not required for Practice Workshop (`ork practice`).

## Install

From repository root:

```bash
python -m pip install -e ".[dev]"
```

This installs the `ork` console script and pytest.

Full packaging / version / pitfall notes: [`docs/releases/PACKAGING_GUIDE.md`](releases/PACKAGING_GUIDE.md).

## Smoke checks

```bash
ork --version
ork --help
ork doctor
ork crews --registry mock
ork practice
python -m pytest -q
```

Expect **`Orkestrator 0.1.0`**, Practice Workshop Job completed, and pytest green (count may grow; do not regress trust tests).

## Workspace

Default **workspace**: `./.orkestrator` (gitignored). Override with `ork --workspace PATH`. Safe to delete when not debugging sessions.

## Configuration

Authoritative flag/env list: [`CONFIGURATION_REFERENCE.md`](configuration/CONFIGURATION_REFERENCE.md)  
Copy-paste scenarios: [`CONFIGURATION_EXAMPLES.md`](configuration/CONFIGURATION_EXAMPLES.md)

## Useful paths

| Path | Role |
|------|------|
| `src/orkestrator/` | Package |
| `tests/` | pytest |
| `docs/` | Public canon ([docs/README.md](README.md)) |
| `docs/configuration/` | CLI/env reference |
| `pyproject.toml` | Package metadata + `ork` entry point |

## Next reading

- [`CONTRIBUTING.md`](../CONTRIBUTING.md) — setup, norms, PRs  
- [`docs/README.md`](README.md) — documentation map  
- [`docs/repository/GITHUB.md`](repository/GITHUB.md) — GitHub About / publish checklist  
- [`docs/architecture/RUNTIME_AUTHORITY_PRINCIPLE.md`](architecture/RUNTIME_AUTHORITY_PRINCIPLE.md) — Runtime Authority  

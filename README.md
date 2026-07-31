# Orkestrator (AgentOS MVP)

Deterministic runtime that orchestrates interchangeable AI providers through **role contracts** and **ACP** (propose → validate → execute).

> **Status:** MVP complete (`v0.1.0-MVP`) · Alpha planning complete · Repository foundation (ALPHA-001) complete · Next: ALPHA-002 (await CTO)

> MVP question: Can a deterministic runtime successfully orchestrate multiple interchangeable AI providers through role contracts while remaining provider-agnostic?

## Quick start

```bash
python -m pip install -e ".[dev]"
ork run "Build a hello-world CLI that greets the WarBoss"
ork demo
python -m pytest -q
```

Details: [`docs/DEVELOPMENT_SETUP.md`](docs/DEVELOPMENT_SETUP.md) · [`CONTRIBUTING.md`](CONTRIBUTING.md)

## Architecture (locked for MVP)

| Name | Role |
|------|------|
| **WarBoss** | Human user |
| **Orkestrator** | Deterministic runtime / control plane |
| **Foreman** | Replaceable AI reasoning module (proposes ACP only) |
| **Mob** | Temporary team for one Job |
| **Mek** | Worker role instance (Planner / Developer / Reviewer) |
| **Crew** | Provider behind an adapter |

Providers **propose**. Runtime **validates**. Runtime **executes**.

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

## Orky skin

CLI status lines use Orky wording. Protocol and logs stay professional/ACP.

## Docs map

| Doc | Role |
|-----|------|
| [`docs/alpha/`](docs/alpha/) | Alpha roadmap SoT |
| [`docs/repository/`](docs/repository/) | Repo audit & structure |
| [`docs/releases/`](docs/releases/) | MVP freeze pack |
| [`CHANGELOG.md`](CHANGELOG.md) | History |

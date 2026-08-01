# Orkestrator (AgentOS MVP)

Deterministic runtime that orchestrates interchangeable AI providers through **role contracts** and **ACP** (propose → validate → execute).

> **Status:** MVP complete (`v0.1.0-MVP`) · ALPHA-000…013 · ARCH-001/002 · BETA-HARDENING-01/02 · Next: BETA-HARDENING-03 (await CTO)  
> **Install:** [`docs/releases/PACKAGING_GUIDE.md`](docs/releases/PACKAGING_GUIDE.md) · **Authority:** [`docs/architecture/RUNTIME_AUTHORITY_PRINCIPLE.md`](docs/architecture/RUNTIME_AUTHORITY_PRINCIPLE.md)

> MVP question: Can a deterministic runtime successfully orchestrate multiple interchangeable AI providers through role contracts while remaining provider-agnostic?

## Quick start

```bash
python -m pip install -e ".[dev]"
ork --version
ork --registry mock run "Build a hello-world CLI that greets the WarBoss"
ork demo
python -m pytest -q
```

Details: [`docs/releases/PACKAGING_GUIDE.md`](docs/releases/PACKAGING_GUIDE.md) · [`docs/DEVELOPMENT_SETUP.md`](docs/DEVELOPMENT_SETUP.md) · [`CONTRIBUTING.md`](CONTRIBUTING.md) · **Config:** [`docs/configuration/CONFIGURATION_REFERENCE.md`](docs/configuration/CONFIGURATION_REFERENCE.md) · **Operators:** [`docs/alpha/ALPHA_OPERATOR_GUIDE.md`](docs/alpha/ALPHA_OPERATOR_GUIDE.md)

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
| [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) | MVP architecture |
| [`docs/architecture/RUNTIME_AUTHORITY_PRINCIPLE.md`](docs/architecture/RUNTIME_AUTHORITY_PRINCIPLE.md) | Runtime owns reality |
| [`docs/architecture/ARCHITECTURAL_LESSONS.md`](docs/architecture/ARCHITECTURAL_LESSONS.md) | Cross-project lessons (ARCH-001) |
| [`docs/releases/PACKAGING_GUIDE.md`](docs/releases/PACKAGING_GUIDE.md) | Install / package / version map |
| [`docs/provider/ALPHA005_CERTIFICATION_SUMMARY.md`](docs/provider/ALPHA005_CERTIFICATION_SUMMARY.md) | First cert campaign results (advisory) |
| [`docs/provider/PROVIDER_CERTIFICATION_STANDARD.md`](docs/provider/PROVIDER_CERTIFICATION_STANDARD.md) | How crews get promoted/demoted |
| [`docs/configuration/CONFIGURATION_REFERENCE.md`](docs/configuration/CONFIGURATION_REFERENCE.md) | CLI flags & env (existing only) |
| [`docs/configuration/CONFIGURATION_EXAMPLES.md`](docs/configuration/CONFIGURATION_EXAMPLES.md) | Mock / Supported / Experimental examples |
| [`docs/alpha/ALPHA_OPERATOR_GUIDE.md`](docs/alpha/ALPHA_OPERATOR_GUIDE.md) | How to run Alpha (`ork export` for audit packs) |
| [`docs/alpha/ALPHA_PRODUCT_ENTRY_POLICY.md`](docs/alpha/ALPHA_PRODUCT_ENTRY_POLICY.md) | Supported / experimental / unsupported crews |
| [`docs/alpha/ALPHA_ENTRY_GUIDE.md`](docs/alpha/ALPHA_ENTRY_GUIDE.md) | Alpha phase governance |
| [`docs/governance/CONTRIBUTION_WORKFLOW.md`](docs/governance/CONTRIBUTION_WORKFLOW.md) | Mission workflow / DoD / STOP |
| [`docs/alpha/`](docs/alpha/) | Alpha roadmap SoT |
| [`docs/repository/`](docs/repository/) | Repo audit & structure |
| [`docs/ADR/ADR-ALPHA-01-milestone-renumbering.md`](docs/ADR/ADR-ALPHA-01-milestone-renumbering.md) | Milestone ID history |
| [`docs/releases/`](docs/releases/) | MVP freeze pack + packaging |
| [`CHANGELOG.md`](CHANGELOG.md) | History |
| [`PROJECT_STATE.md`](PROJECT_STATE.md) | Living engineering status |

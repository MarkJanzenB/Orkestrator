# PACKAGING_GUIDE.md

**Mission:** ALPHA-010  
**Product:** AgentOS / Orkestrator  
**Audience:** Early MVP users and contributors  
**Package name:** `orkestrator` · **Console script:** `ork`

---

## 1. Version map (do not confuse these)

| Label | Value | Where |
|-------|--------|--------|
| Package version | `0.1.0` | `pyproject.toml` → `[project].version` |
| Importable version | same (when installed) | `orkestrator.__version__` via `importlib.metadata` |
| CLI | `ork 0.1.0` | `ork --version` / `ork -V` |
| MVP freeze tag | `v0.1.0-MVP` | Git annotated tag (cert baseline; not a PyPI release name) |

Changing the package version requires updating `pyproject.toml` (SoT) and noting it in `CHANGELOG.md`. The tag `v0.1.0-MVP` is historical freeze evidence — do not retag casually.

---

## 2. Prerequisites

| Tool | Requirement |
|------|-------------|
| Python | **≥ 3.11** |
| pip | Bundled / current with that Python |
| Git | Required to clone; optional for local tarball install |

Optional (live Supported crews only): OpenCode CLI on `PATH` + auth — **not** required for mock install smoke.

---

## 3. Standard install commands

From the **repository root** (directory that contains `pyproject.toml`):

### Contributor / developer (recommended)

```bash
python -m pip install -e ".[dev]"
```

- Editable (`-e`): source edits apply without reinstall  
- `[dev]`: installs `pytest` (see `pyproject.toml` optional-dependencies)

### Runtime-only (no pytest)

```bash
python -m pip install -e .
```

### Non-editable (smoke / “installed like a user”)

```bash
python -m pip install .
```

Rebuild after code changes if you use non-editable install.

### Virtual environment (recommended on shared hosts)

```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# Unix:
# source .venv/bin/activate
python -m pip install -U pip
python -m pip install -e ".[dev]"
```

---

## 4. Entry points

| Entry | Definition | Purpose |
|-------|------------|---------|
| Console script `ork` | `[project.scripts]` → `orkestrator.cli:main` | WarBoss CLI |
| Module | `python -m orkestrator.cli` | Same CLI if script not on PATH (fallback) |

Package layout: `src/orkestrator/` (`[tool.setuptools.packages.find] where = ["src"]`).

**Dependencies:** runtime deps are empty by design (stdlib + local adapters). Dev: `pytest>=8`.

---

## 5. Verify install

```bash
ork --version
ork --help
ork crews --registry mock
ork practice
python -m pytest -q
```

Expect:

- `ork --version` → `Orkestrator 0.1.0` (package version)  
- `ork practice` → Job `completed` (alias: `ork demo`)  
- pytest → `python -m pytest -q` green (count grows with Beta; do not regress trust tests)

Import check:

```bash
python -c "from orkestrator import __version__; print(__version__)"
```

---

## 6. Optional wheel / sdist (distribution hygiene)

Not required for day-to-day Alpha use. To confirm packaging metadata builds:

```bash
python -m pip install build
python -m build
```

Artifacts land in `dist/` (gitignored). Do **not** publish to PyPI unless a later CTO mission opens distribution.

---

## 7. Common pitfalls

| Symptom | Likely cause | Fix |
|---------|--------------|-----|
| `ork` not found | Venv not activated / Scripts not on PATH | Activate venv; re-run editable install |
| Wrong Python | Multiple interpreters | `py -3.11 -m pip install -e ".[dev]"` (Windows) or `python3.11 …` |
| Editable install but old code | Installed non-editable earlier | `pip uninstall orkestrator` then `pip install -e ".[dev]"` |
| Tests fail on import | Ran pytest without install/`pythonpath` | Use `pip install -e ".[dev]"`; pyproject sets `pythonpath = ["src"]` |
| Live Job fails after mock OK | OpenCode / credentials | See operator + configuration guides — not a packaging failure |
| Confused by `v0.1.0-MVP` vs `0.1.0` | Tag ≠ package version string | See §1 |

---

## 8. Doc index (install / release)

| Doc | Role |
|-----|------|
| **This guide** | Packaging & distribution readiness |
| [`../DEVELOPMENT_SETUP.md`](../DEVELOPMENT_SETUP.md) | First-clone setup |
| [`../../CONTRIBUTING.md`](../../CONTRIBUTING.md) | Branches / commits / mission discipline |
| [`../configuration/CONFIGURATION_REFERENCE.md`](../configuration/CONFIGURATION_REFERENCE.md) | CLI flags / env |
| [`../alpha/ALPHA_OPERATOR_GUIDE.md`](../alpha/ALPHA_OPERATOR_GUIDE.md) | Operator path |
| [`MVP_TAG.md`](MVP_TAG.md) | What `v0.1.0-MVP` means |
| [`MVP_RELEASE_NOTES.md`](MVP_RELEASE_NOTES.md) | MVP freeze notes |
| [`../../CHANGELOG.md`](../../CHANGELOG.md) | History |
| [`../../README.md`](../../README.md) | Quick start |

---

## 9. Out of scope (ALPHA-010)

- PyPI publish / signed releases  
- Platform installers (msi/dmg/appimage)  
- Auto-update  
- Runtime or CLI redesign (beyond `--version` reporting)  

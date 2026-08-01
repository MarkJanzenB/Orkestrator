# Orkestrator

**Provider-agnostic agent orchestration**

Orkestrator is a WarBoss CLI / TUI that coordinates interchangeable AI helpers (OpenCode, Claude Code, Cursor, Ollama, …). Helpers propose. Orkestrator validates and saves. You stay in control.

> **Status:** MVP · Production Readiness  
> **Default helper:** OpenCode (Supported pair) — other providers via `ork connect <name>` or role flags  
> **Workspace:** `./.orkestrator` under the directory where you run `ork` (per-project Jobs & helpers)

---

## Quick start

```bash
python -m pip install -e ".[dev]"
ork --version

# Install OpenCode if missing + bind Supported pair for this workspace
ork bootstrap

ork tui
# or:
ork run "Your request"
ork jobs
ork export latest -o .orkestrator/exports/first.json
```

Full-screen chat UI:

```bash
python -m pip install -e ".[tui]"
ork tui
```

### What `ork bootstrap` does

1. Checks for `opencode` on PATH  
2. If missing, installs via Scoop / npm / Chocolatey (Windows) or brew / npm / official script (macOS/Linux)  
3. Runs **Connect Helper** for the OpenCode Supported pair into `.orkestrator/helpers.json`

That bind is **explicit** (you ran bootstrap). PATH detection alone still does not select a helper.

---

## Production path (manual)

```bash
ork doctor
ork crews --registry real
ork connect              # or: ork connect claude-code | cursor | ollama
ork run "Your request"
```

| Command | Meaning |
|---------|---------|
| `ork bootstrap` | Install OpenCode if needed + connect (default path) |
| `ork connect` | Bind a registered helper without installing |
| `ork connect --install` | Same as bootstrap for OpenCode |
| `ork tui` | Conversation console (cwd → workspace) |
| `ork practice` | Offline Practice Workshop (CI / Advanced only) |

---

## Workspace model

Like OpenCode’s per-project feel: wherever you start Orkestrator becomes the project root.

```text
YourProject/
  .orkestrator/
    helpers.json      # Connected Helper for this project
    sessions/         # Jobs, artifacts, logbook
    exports/          # optional audit packs
```

Another directory → another `.orkestrator` → separate Jobs and helper selection.

Override: `ork --workspace path\to\.orkestrator …`

---

## Honest defaults

| You might notice | What it means |
|------------------|---------------|
| OpenCode on PATH | Detected ≠ selected until `ork bootstrap` / `ork connect` |
| Bare `ork run` with no helper | **No Helper Configured** — bootstrap/connect or pass role flags |
| Provider-agnostic Runtime | OpenCode is the default **bootstrap** target; other CLIs connect the same way |

---

## Docs

| Doc | Role |
|-----|------|
| [CONTRIBUTING.md](CONTRIBUTING.md) | Dev setup & PR norms |
| [docs/releases/PACKAGING_GUIDE.md](docs/releases/PACKAGING_GUIDE.md) | Install detail |
| [docs/product/PRODUCT_PRINCIPLES.md](docs/product/PRODUCT_PRINCIPLES.md) | Product canon |
| [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) | Architecture |
| [PROJECT_STATE.md](PROJECT_STATE.md) | Living engineering status |
| [CHANGELOG.md](CHANGELOG.md) | History |

---

## License / MVP

See repo tags (`v0.1.0-MVP`) and [CHANGELOG.md](CHANGELOG.md).

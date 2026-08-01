# GitHub — Orkestrator

## Repository

| Field | Value |
|-------|--------|
| **Name** | Orkestrator |
| **Subtitle / description** | Provider-agnostic agent orchestration |
| **Default branch** | `main` |
| **CLI** | `ork` |
| **License** | MIT |

> Spelling: **Orkestrator** (not “Okestrator”). Tagline avoids the misspelling “Orkestration.”

Suggested GitHub **About** blurb:

```text
Provider-agnostic agent orchestration — Boss CLI/TUI over OpenCode and other helpers.
```

## Topics (suggested)

`ai` `agents` `orchestration` `cli` `tui` `opencode` `python`

## First push

```bash
cd /path/to/Orkestrator
git remote add origin https://github.com/<you>/Orkestrator.git
git push -u origin main
```

Or create with GitHub CLI:

```bash
gh repo create Orkestrator --public --source=. --remote=origin --description "Provider-agnostic agent orchestration" --push
```

## Install from Git (developers)

```bash
git clone https://github.com/<you>/Orkestrator.git
cd Orkestrator
python -m pip install -e ".[dev]"
ork bootstrap
ork tui
```

## Do not publish

- Local `.orkestrator/` session trees  
- API keys / `.env` / credentials  
- Mission evidence, convergence reports, CTO/handover notes (`docs/alpha`, `docs/beta`, `docs/waaagh`, …)  
- Live Job dumps (`.log`, `.jsonl`, probe JSON)  
- Machine-specific workspace paths

## Branch protection

`main` is locked by ruleset **Protect main — PR required**:

- No direct pushes — open a pull request  
- No force-push / no deleting `main`  
- Admins cannot bypass  
- Required approvals: **0** (raise when you have reviewers)

Manage: https://github.com/MarkJanzenB/Orkestrator/rules

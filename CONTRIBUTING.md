# Contributing to Orkestrator

Thanks for helping. Keep changes small; prefer stdlib; do not bypass Runtime Authority.

## Setup

```bash
python -m pip install -e ".[dev]"
ork --version
ork bootstrap          # optional: install+bind OpenCode for local Jobs
python -m pytest -q -m "not slow"
```

Live OpenCode HTML scenario (slow):

```bash
python -m pytest tests/test_dev_hello_html.py -q
```

Dev Job workspace for that scenario: `D:\Others\Personal\Orkestrator Tests` (Windows) or set your own `--workspace`.

## Norms

- **One execution path:** Operator → TUI → `cli.main()` → Runtime → adapters  
- TUI must not import Runtime or adapters  
- Detected ≠ Selected: never silent auto-connect outside `ork bootstrap` / `ork connect`  
- Practice Workshop is CI/Advanced — not production chrome  
- Prefer shortest diffs (ponytail)

## Commits

Use clear conventional messages (`feat:`, `fix:`, `docs:`). Do not commit secrets, local `.orkestrator/` workspaces, or API keys.

## Pull requests

Target `main`. Include: what changed, how tested (`pytest`), Runtime impact (usually **none** for presentation).

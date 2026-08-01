# CONFIGURATION_EXAMPLES.md

**Mission:** ALPHA-006 + PRODUCTION-READINESS-02  
**Type:** Documentation examples only — copy/paste as starting points  
**Reference:** `CONFIGURATION_REFERENCE.md`  
**Classification:** Prefer Supported crews for Alpha product claims (`ALPHA_PRODUCT_ENTRY_POLICY.md`)

---

## 1. Local development (control plane)

Editable install + workshop smoke:

```bash
python -m pip install -e ".[dev]"
ork --help
ork doctor
ork crews --registry mock
ork practice
python -m pytest -q
```

Optional isolated workspace:

```bash
ork --workspace ./.orkestrator-dev practice
```

---

## 2. Practice Workshop (offline / no Connected Helper)

Custom WarBoss request on workshop mocks (does not use live backends):

```bash
ork --registry mock run "Build a hello-world CLI that greets the WarBoss" \
  --json
```

Traffic capture for debugging ACP:

```bash
ork --registry mock run "Tiny plan-only style request" \
  --traffic ./traffic-mock.jsonl
```

List workshop helpers only:

```bash
ork crews --registry mock
```

---

## 3. Certified (Supported) Connected Helper usage

Requires: `opencode` on `PATH`, healthy `opencode` + `opencode-alt`, Supported classification.

```bash
# Optional model overrides (defaults exist — only set if you intend to change them)
# export ORKESTRATOR_OPENCODE_MODEL=opencode/deepseek-v4-flash-free
# export ORKESTRATOR_OPENCODE_ALT_MODEL=opencode/big-pickle

ork doctor
ork crews --registry real
ork connect opencode

ork --registry real run "Tiny greeting for the WarBoss" --json
```

`ork connect` writes `./.orkestrator/helpers.json`. Subsequent runs omit role flags:

```bash
ork --registry real run "Another request" --json
```

Cert-shaped composition matches EC-VALIDATION-01 Crew A class (foreman/planner/reviewer=`opencode`, developer=`opencode-alt`).

Alternate (one-shot, no `helpers.json`):

```bash
ork --registry real run "Tiny greeting for the WarBoss" \
  --foreman opencode \
  --planner opencode \
  --developer opencode-alt \
  --reviewer opencode \
  --json
```

Alternate: `--registry full` if you also want workshop mocks loaded (connected assign still needs healthy real crews for those names).

TUI: `ork tui` → `/connect` (alias `/live`) → describe the Job.

---

## 4. Experimental provider testing

**Policy:** label work Experimental; do not file as Alpha Supported regressions.  
**ALPHA-005:** these crews were unhealthy on the campaign host — expect fail-closed assign until `health()` is true.

### OpenRouter (Experimental)

```bash
# export OPENROUTER_API_KEY=…   # required for health
# export ORKESTRATOR_OPENCODE_OPENROUTER_MODEL=openrouter/openai/gpt-4o-mini

ork crews --registry real
# Confirm opencode-openrouter health true before Job

ork --registry real run "Experimental OpenRouter probe" \
  --foreman opencode \
  --planner opencode-openrouter \
  --developer opencode-alt \
  --reviewer opencode \
  --traffic ./traffic-openrouter.jsonl
```

### OpenAI via OpenCode (Experimental)

```bash
# export OPENAI_API_KEY=…
# export ORKESTRATOR_OPENCODE_OPENAI_MODEL=openai/gpt-4o-mini

ork --registry real run "Experimental OpenAI probe" \
  --foreman opencode-openai \
  --planner opencode-openai \
  --developer opencode-openai \
  --reviewer opencode-openai
```

### Claude Code (Experimental)

```bash
# export ANTHROPIC_API_KEY=…   # plus `claude` on PATH

ork --registry real run "Experimental Claude probe" \
  --foreman claude-code \
  --planner claude-code \
  --developer claude-code \
  --reviewer claude-code
```

### Cursor (Experimental)

```bash
# export CURSOR_API_KEY=…      # plus cursor SDK importable
# export ORKESTRATOR_CURSOR_MODEL=composer-2.5

ork --registry real run "Experimental Cursor probe" \
  --developer cursor \
  --foreman opencode --planner opencode --reviewer opencode
```

### Direct Ollama (Experimental — not `opencode-ollama`)

```bash
# export OLLAMA_HOST=http://127.0.0.1:11434
# export ORKESTRATOR_OLLAMA_MODEL=gemma4:e4b-it-qat
# export ORKESTRATOR_OLLAMA_TIMEOUT=300

ork crews --registry real
# Confirm ollama health true

ork --registry real run "Experimental Ollama probe" \
  --developer ollama \
  --foreman opencode --planner opencode --reviewer opencode
```

### Unsupported reminder

Do **not** use `opencode-ollama` for Alpha Supported claims (policy quarantine). It may still appear in `ork crews`.

---

## 5. Quick matrix

| Scenario | Registry | Typical path |
|----------|----------|--------------|
| Local / CI control plane | `mock` or `practice` | Practice Workshop |
| Supported production | `real` | `ork connect` → `ork run` |
| Experimental | `real` | Role flags — only when healthy |
| Unsupported | — | Avoid for product claims |

---

## 6. Related docs

- Operator narrative: `docs/alpha/ALPHA_OPERATOR_GUIDE.md`  
- Classes: `docs/alpha/ALPHA_PRODUCT_ENTRY_POLICY.md`  
- Setup: `docs/DEVELOPMENT_SETUP.md`  

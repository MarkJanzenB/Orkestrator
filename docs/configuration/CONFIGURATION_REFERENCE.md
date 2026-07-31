# CONFIGURATION_REFERENCE.md

**Mission:** ALPHA-006  
**Scope:** User-facing configuration that exists **today**  
**Does not:** invent options, change defaults, or modify runtime  
**Companions:** `CONFIGURATION_EXAMPLES.md` · `docs/alpha/ALPHA_OPERATOR_GUIDE.md` · `docs/alpha/ALPHA_PRODUCT_ENTRY_POLICY.md`

---

## Terminology (canonical)

| Term | Meaning |
|------|---------|
| **Crew** | Named adapter instance in the registry (e.g. `opencode`, `mock-alpha`) |
| **Provider / backend** | Underlying CLI, API, or service a crew talks to |
| **Registry mode** | Which crews are loaded: `full`, `mock`, or `real` |
| **Role→crew map** | Assignment of Foreman / planner / developer / reviewer to crew names |
| **Workspace** | Root directory for sessions (default `./.orkestrator`) |
| **Session** | Per-Job subdirectory under the workspace |
| **WarBoss request** | Free-text Job request passed to `ork run` |
| **Classification** | Supported / Experimental / Unsupported — **policy**, not a CLI flag |

Identical concepts in living docs should use these words.

---

## 1. CLI — global flags

Affect every `ork` subcommand unless noted.

### `-V` / `--version`

| | |
|--|--|
| **Purpose** | Print package version and exit |
| **Default** | (flag) |
| **Output** | `ork 0.1.0` (matches `pyproject.toml` / `orkestrator.__version__`) |
| **Affects** | **Tooling** only — no Job run |

### `--workspace PATH`

| | |
|--|--|
| **Purpose** | Local workshop root for sessions, jobs, artifacts, logbook |
| **Default** | `./.orkestrator` (relative to current working directory) |
| **Valid values** | Any filesystem path |
| **When to change** | Isolate runs; CI temp dirs; parallel experiments |
| **Dependencies** | Write permission; gitignored by default pattern |
| **Affects** | **Runtime** — where Orkestrator persists Job state |

### `--registry {full,mock,real}`

| | |
|--|--|
| **Purpose** | Select which crew set is loaded into the process |
| **Default** | `full` |
| **Valid values** | `full` = mocks + real crews · `mock` = mocks only · `real` = real crews only |
| **When to change** | Local/mock work → `mock`; live Supported pair → `real` or `full` with healthy crews |
| **Dependencies** | Real crews still need their backends/env for `health()` |
| **Affects** | **Runtime** — which adapters exist for assign |

**Note:** `ork demo` **forces** the mock registry after parse (ignores `--registry` for the Job). Use `ork --registry mock run …` for mock Jobs with a custom request.

---

## 2. CLI — commands

### `ork demo`

| | |
|--|--|
| **Purpose** | Fixed MVP validation scenario on mocks |
| **Default crews** | foreman/planner/reviewer=`mock-alpha`, developer=`mock-beta` |
| **Affects** | **Runtime** (mock Job) |

### `ork crews`

| | |
|--|--|
| **Purpose** | List loaded crews (JSON) including health |
| **Affects** | **Tooling** — read-only probe (still constructs runtime briefly) |
| **Tip** | `ork crews --registry mock` vs `--registry real` |

### `ork export JOB`

| | |
|--|--|
| **Purpose** | Export redacted audit pack for a persisted Job |
| **Args** | `JOB` = job id, path to `jobs/<id>.json`, or `latest`/`last` |
| **`-o` / `--output PATH`** | Write JSON file (default: stdout); creates parent dirs |
| **`--workspace`** | Search `sessions/*/jobs/` under workspace |
| **Affects** | **Tooling** — read-only; does not run a Job |

### `ork jobs`

| | |
|--|--|
| **Purpose** | List Jobs in workspace (newest first) |
| **`--limit N`** | Max rows (default 50) |
| **`--json`** | JSON array |
| **Affects** | **Tooling** — read-only |

### `ork doctor`

| | |
|--|--|
| **Purpose** | Workspace / tooling readiness (counts, retention, OpenCode PATH) |
| **`--json`** | JSON report |
| **Affects** | **Tooling** — read-only; exit 1 if workspace missing |

### `ork retention show|set`

| | |
|--|--|
| **Purpose** | View/set local `{workspace}/retention.json` |
| **set modes** | `--all` · `--last-n N` · `--days D` |
| **`--gc-on-shutdown` / `--no-gc-on-shutdown`** | Optional GC on runtime shutdown (default off) |
| **Affects** | **Tooling** — policy file only |

### `ork gc`

| | |
|--|--|
| **Purpose** | Plan/apply session directory cleanup per retention policy |
| **Default** | `--dry-run` (report only) |
| **`--no-dry-run`** | Delete planned `sessions/<id>/` trees |
| **`--json`** | Machine-readable report |
| **Affects** | **Tooling** — filesystem under workspace; never running Jobs / `exports/` |

### `ork run REQUEST…`

| Flag / arg | Purpose | Default | Valid values | When to change | Affects |
|------------|---------|---------|--------------|----------------|---------|
| `REQUEST` (positional, 1+) | WarBoss request text | (required) | Non-empty words joined with spaces | Always for custom Jobs | **Runtime** |
| `--foreman CREW` | Crew for Foreman | `mock-alpha` | Name present in loaded registry | Live / experimental maps | **Runtime** |
| `--planner CREW` | Crew for planner Mek | `mock-alpha` | Same | Same | **Runtime** |
| `--developer CREW` | Crew for developer Mek | `mock-beta` | Same | Same | **Runtime** |
| `--reviewer CREW` | Crew for reviewer Mek | `mock-alpha` | Same | Same | **Runtime** |
| `--traffic PATH` | Write ACP/provider traffic JSONL | unset (off) | Writable path | Debug / cert evidence | **Tooling** (+ records during run) |
| `--json` | Print Job snapshot JSON after result (includes `timeline`) | off | flag | Scripting / CI | **Tooling** (stdout) |

**Exit code:** `0` if Job `status == completed`, else `1` (including validation failure / errors / `cancelled`).

**SIGINT (ALPHA-008):** First Ctrl+C during `ork run` / `ork demo` requests cooperative cancel (phase boundary). Second Ctrl+C raises KeyboardInterrupt. See `docs/alpha/ALPHA_OPERATOR_GUIDE.md`.

**Timeline (ALPHA-009):** Result line includes `timeline_events: N`. Full ordered timeline is in job JSON (`timeline` field) and session `jobs/<id>.json`.

---

## 3. Environment — credentials & health gates

These affect whether a **real** crew reports healthy and can be assigned. They do not change kernel admission rules.

| Variable | Used by crew(s) | Purpose | Default if unset | When to set | Affects |
|----------|-----------------|---------|------------------|-------------|---------|
| `OPENROUTER_API_KEY` | `opencode-openrouter` | Required for `health()` | unset → unhealthy | Experimental OpenRouter path | **Runtime** (health/assign) |
| `OPENAI_API_KEY` | `opencode-openai` | Required for `health()` | unset → unhealthy | Experimental OpenAI path | **Runtime** (health/assign) |
| `ANTHROPIC_API_KEY` | `claude-code` | Required (with `claude` on PATH) for `health()` | unset → unhealthy | Experimental Claude path | **Runtime** (health/assign) |
| `CURSOR_API_KEY` | `cursor` | Required (with SDK import) for `health()` / calls | unset → unhealthy | Experimental Cursor path | **Runtime** (health/assign) |
| `OLLAMA_HOST` | `ollama` | HTTP base URL | `http://127.0.0.1:11434` | Non-default Ollama listen address | **Runtime** (health/calls) |

Dummy/placeholder values (`dummy`, `changeme`, `x`, `test`) are treated as missing for OpenCode `require_env` checks.

---

## 4. Environment — model / host selection

| Variable | Crew | Purpose | Default | When to change | Affects |
|----------|------|---------|---------|----------------|---------|
| `ORKESTRATOR_OPENCODE_MODEL` | `opencode` | OpenCode `-m` model id | `opencode/deepseek-v4-flash-free` | Alternate Supported model | **Runtime** (provider call) |
| `ORKESTRATOR_OPENCODE_ALT_MODEL` | `opencode-alt` | OpenCode `-m` model id | `opencode/big-pickle` | Alternate Supported model | **Runtime** |
| `ORKESTRATOR_OPENCODE_OPENROUTER_MODEL` | `opencode-openrouter` | OpenCode `-m` model id | `openrouter/openai/gpt-4o-mini` | Experimental model choice | **Runtime** |
| `ORKESTRATOR_OPENCODE_OPENAI_MODEL` | `opencode-openai` | OpenCode `-m` model id | `openai/gpt-4o-mini` | Experimental model choice | **Runtime** |
| `ORKESTRATOR_OPENCODE_OLLAMA_MODEL` | `opencode-ollama` | OpenCode `-m` model id | `ollama/gemma4:e4b-it-qat` | Unsupported crew — policy quarantine | **Runtime** |
| `ORKESTRATOR_OLLAMA_MODEL` | `ollama` | Direct Ollama model name | `gemma4:e4b-it-qat` | Experimental local model | **Runtime** |
| `ORKESTRATOR_OLLAMA_TIMEOUT` | `ollama` | HTTP call timeout (seconds) | `300` | Slow local models | **Runtime** |
| `ORKESTRATOR_CURSOR_MODEL` | `cursor` | SDK model id | `composer-2.5` | Experimental Cursor model | **Runtime** |

---

## 5. Adapter timeouts (existing behavior — not CLI flags)

| Crew family | Timeout source | Default |
|-------------|----------------|---------|
| OpenCode adapters | Constructor default in code | **180** seconds |
| `claude-code` | Constructor default | **180** seconds |
| `cursor` | Constructor default | **180** seconds |
| `ollama` | `ORKESTRATOR_OLLAMA_TIMEOUT` or constructor | **300** seconds |

There is **no** global CLI `--timeout` today. Do not invent one in docs as if it existed.

---

## 6. Compile-time / package limits (not operator flags)

Documented for awareness; not env/CLI-tunable without code change:

| Constant | Module | Value | Effect |
|----------|--------|------:|--------|
| `MAX_ARTIFACT_BYTES` | `limits.py` | 262144 | Artifact size admission |
| `MAX_FOREMAN_PROPOSALS` | `limits.py` | 32 | Foreman proposal cap |
| `REQUIRED_MOB_ROLES` | `limits.py` | planner, developer, reviewer | Mob shape |

**Affects:** **Runtime** (admission). Changing them requires a mission + code — out of ALPHA-006.

---

## 7. Packaging / install (tooling)

| Item | Purpose | Default / note | Affects |
|------|---------|----------------|---------|
| Python | Runtime | ≥ 3.11 | Tooling + runtime |
| `pip install -e ".[dev]"` | Editable install + pytest | recommended | Tooling |
| `pip install .` | Non-editable install | rebuild after edits | Tooling |
| Console script `ork` | Entry point | `orkestrator.cli:main` | Tooling |
| `ork --version` | Version report | package `0.1.0` | Tooling |
| `pytest` | Test runner | `tests/` via pyproject | Tooling |
| Guide | Install / pitfalls / version map | `docs/releases/PACKAGING_GUIDE.md` | Docs |

Tag `v0.1.0-MVP` is the **git freeze label**, not the pip version string — see packaging guide §1.

---

## 8. What is **not** configuration (policy)

| Item | Where it lives |
|------|----------------|
| Supported / Experimental / Unsupported | `ALPHA_PRODUCT_ENTRY_POLICY.md` |
| Cert promotion process | `docs/provider/` |
| Architecture freeze | Constitution / Entry Guide |

---

## 9. References

- CLI implementation: `src/orkestrator/cli.py`  
- Crew factories: `src/orkestrator/adapters/*.py`  
- Examples: `CONFIGURATION_EXAMPLES.md`  

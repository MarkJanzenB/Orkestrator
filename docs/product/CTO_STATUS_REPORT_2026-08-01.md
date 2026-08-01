# Orkestrator — CTO Status Report

**Date:** 2026-08-01 (revised — field-test crash evidence)  
**Audience:** CTO (Independent Review)  
**Scope:** All uncommitted / in-progress work since clean handoff at `64416dd` (post BETA-HARDENING-02)  
**Branch:** `main` · working tree **dirty** (not committed)  
**Tag:** `v0.1.0-MVP` (unchanged)  
**pytest (verified):** **123 passed**  
**Runtime Freeze:** **HELD** · **Runtime Authority:** **INTACT**  
**Field-test blocker:** **CLOSED** — HOTFIX-TUI-001 (`docs/product/HOTFIX_TUI_001_CONVERGENCE_REPORT.md`)

---

## 1. Executive verdict

Orkestrator moved from “hardened Runtime + plain CLI” to an **operator-first product surface** without thawing Runtime, Provider Contract, or Execution Contract.

| Question | Answer |
|----------|--------|
| Is Runtime still the sole commit authority? | **Yes** |
| Did we add silent OpenCode auto-default? | **No** — Practice Workshop remains default; live is explicit |
| Can a first-time operator reach a practice Job in ~5 minutes? | **Yes** — `ork onboard` + README path |
| Is there a chat-style WarBoss skin? | **Yes** — Textual chat; worker-thread SIGINT fixed (HOTFIX-TUI-001) |
| Ready to tag / ship as product beta? | **Not yet** — tree uncommitted; retest live Job in Textual after hotfix |

**Recommendation:** Approve product/UX direction. HOTFIX-TUI-001 closed the Textual live Job crash. Retest `ork tui` → `/live` → request before commit. Next gated item remains CTO choice (PRODUCT-ONBOARDING-02 vs commit hygiene vs hard-cancel ALPHA-008).

---

## 2. What shipped (timeline)

Formal missions each have a convergence report. Field-test deltas after ONBOARDING-01 do **not** yet have a separate mission ID — they are included here.

| # | Mission / delta | Theme | Report | pytest at close |
|---|-----------------|-------|--------|-----------------|
| 1 | **BETA-HARDENING-03** | CLI flag order, help honesty, Detected≠selected | `docs/beta/BETA_HARDENING_03_CONVERGENCE_REPORT.md` | 103 |
| 2 | **BETA-HARDENING-04** | Live evidence vs docs honesty | `docs/beta/BETA_HARDENING_04_CONVERGENCE_REPORT.md` | — |
| 3 | **BH-04 + ARCH-003** | First TUI skin (stdlib REPL) | `docs/beta/BETA04_ARCH003_CONVERGENCE_REPORT.md` | — |
| 4 | **BH-05 + ARCH-004** | Retention fail-closed; Orkiness DS; `/palette` | `docs/beta/BETA05_ARCH004_CONVERGENCE_REPORT.md` | — |
| 5 | **PRODUCT-POLISH-01 + ARCH-005** | Product principles; Level 2 Normal; `/onboard` seed | `docs/product/PRODUCT_POLISH01_ARCH005_CONVERGENCE_REPORT.md` | — |
| 6 | **PRODUCT-ONBOARDING-01 + UX-001** | Five-minute path; journey map; operator README | `docs/ux/PRODUCT_ONBOARDING01_UX001_CONVERGENCE_REPORT.md` | 119 |
| 7 | **Field-test (post-ONBOARDING)** | Live session mode; package branding; Textual chat TUI | *this report* | **122** |
| 8 | **Field-test crash (same day)** | Textual `@work(thread=True)` + CLI `signal.signal` | §11 below | suite miss |

---

## 3. Product outcomes (what operators get)

### A. Honest practice → explicit live

- Default Jobs still use **Practice Workshop** when **No Helper Configured**.
- Detected providers on PATH ≠ selected helpers (documented in help, doctor, onboard).
- TUI: `/live` or `/live on` → session **LIVE** (Supported pair: `opencode` + `opencode-alt`); plain messages become Jobs with those flags.
- `/live <request>` remains one-shot live without changing mode.
- `/practice` returns to Practice Workshop.
- **Rejected:** silent auto-OpenCode default; free-form provider chat that bypasses Job/CLI.
- **Field-test caveat:** LIVE path through Textual chat currently **fails before Job starts** (§11).

### B. First-time path

- Shared copy: `ork onboard` and TUI `/onboard`.
- README leads with five-minute operator path; architecture below the fold.
- Journey map: `docs/ux/FIRST_TIME_OPERATOR_JOURNEY.md`.

### C. WarBoss TUI

| Mode | How | Notes |
|------|-----|-------|
| **Chat (default)** | `ork tui` | Textual full-screen — **live Job broken** (§11) |
| **Classic REPL** | `ork tui --classic` or no Textual installed | Stdlib line loop — expected workaround (main thread) |
| Layering | User → TUI → CLI (`run_cli`) → Runtime | **No** Runtime/adapter imports in TUI modules |

Optional install: `pip install -e ".[tui]"` (Textual). Console script remains **`ork`**.

### D. Branding

- PyPI / package name: **Orkestrator** (`pyproject.toml`).
- `ork --version` → `Orkestrator 0.1.0` (not `ork 0.1.0`).
- Skin boot strings use Orkestrator product name.

---

## 4. Architecture assessment (freeze checklist)

| Surface | Changed? | Evidence |
|---------|----------|----------|
| Runtime Architecture | **NO** | Jobs still propose → validate → execute; Runtime owns commits |
| Provider Contract (PC-1.0) | **NO** | No adapter class edits |
| Execution Contract (XC-1.0) | **NO** | Untouched |
| Semantic Validation | **NO** | Untouched |
| Runtime Hardening / Security | **NO** | Untouched (retention CLI fail-closed is ops honesty only) |
| Runtime Authority | **INTACT** | TUI/CLI are presentation; each chat line → one CLI Job |
| Silent live auto-default | **REJECTED** | Practice default held |

**Verdict:** ALL NO on frozen surfaces. New optional dependency **Textual** is presentation-only (`[tui]` / `dev`). Crash is presentation/CLI SIGINT install, not Runtime thaw.

---

## 5. Engineering inventory (code / docs)

### New modules

| Path | Role |
|------|------|
| `src/orkestrator/tui.py` | Classic REPL + shared `parse_line` / `run_cli` |
| `src/orkestrator/tui_chat.py` | Textual chat app (`@work(thread=True)` → `run_cli`) |
| `src/orkestrator/onboard.py` | Shared five-minute onboard text |

### Notable doc trees

| Tree | Purpose |
|------|---------|
| `docs/orkiness/` | Design system + TUI wireframes |
| `docs/product/` | Principles + polish/status reports |
| `docs/ux/` | Journey, cold-start, onboarding convergence |
| `docs/beta/` | BH-03…05 + ARCH-003/004 reports |

### Tests

- Packaging expects `Orkestrator {version}`.
- Plain CLI / TUI / retention fail-closed coverage expanded.
- **122 passed** — does not exercise Textual worker + live `run` SIGINT install.

---

## 6. Explicit non-goals (still deferred)

| Item | Status |
|------|--------|
| Hard cancel (ALPHA-008) | **NOT STARTED** — CTO gate |
| PRODUCT-ONBOARDING-02 | **Not opened** |
| Multi-pane TUI / workspace picker UI | Deferred |
| Persistent live preference across process restarts | Not built (session-only `/live`) |
| True OpenCode-style multi-turn agent session | Out of scope — each message is still one **Job** |
| Commit of this working tree | **Pending** — block until §11 fixed or classic default |

---

## 7. Risks & known ceilings

| Risk | Ceiling / note |
|------|----------------|
| **Textual live Job crash** | **BLOCKER** — `ValueError: signal only works in main thread` (§11) |
| Textual optional | Without `[tui]`, falls back to classic REPL |
| Windows `ork.exe` lock | Quit TUI before `pip install -e` |
| Live needs healthy PATH helpers | `ork crews --registry real`; Supported pair only |
| Chat ≠ OpenCode IDE | Operators may expect continuous agent context; product is Job-orchestrator |
| Uncommitted tree | Large dirty surface — review before merge/tag |
| Suite vs field gap | Unit tests green while Textual live path dead |

`# ponytail:` Textual is an optional presentation dep; classic REPL remains the zero-dep / main-thread path. Fix = skip or gate SIGINT install when not main thread (CLI), or run Jobs without a worker thread / subprocess — shortest fix is CLI-side.

---

## 8. How to try (5 minutes)

```text
pip install -e ".[tui]"
ork --version          # Orkestrator 0.1.0
ork onboard
ork doctor
ork practice
ork tui --classic      # WORKAROUND until §11 fixed
# or: ork run "…" after ork connect
ork tui                # UI opens; LIVE Job currently crashes (§11)
```

CLI live (no TUI): explicit `--foreman opencode --planner opencode-alt …` flags — **unaffected** by this bug (main thread).

---

## 9. Suggested CTO decisions

1. **Accept** product direction (operator-first + honest live) — freeze held.
2. **Block ship** of default Textual chat until §11 hotfix lands (or temporarily default `ork tui` → classic).
3. **Next mission (priority):** hotfix SIGINT-on-worker-thread, plus one regression that fails if broken.
4. Then: commit/split PRs; optionally PRODUCT-ONBOARDING-02 or live evidence pack; ALPHA-008 remains separate gate.
5. **Do not** open Runtime/PC/XC thaw based on this report.

---

## 10. Pointers (deep dive)

| Need | Open |
|------|------|
| Living SoT | `PROJECT_STATE.md` |
| Product principles | `docs/product/PRODUCT_PRINCIPLES.md` |
| Onboarding convergence | `docs/ux/PRODUCT_ONBOARDING01_UX001_CONVERGENCE_REPORT.md` |
| Orkiness / wireframes | `docs/orkiness/` |
| Operator guide | `docs/alpha/ALPHA_OPERATOR_GUIDE.md` |
| Changelog (unreleased block) | `CHANGELOG.md` |

---

## 11. FIELD-TEST BLOCKER — Textual live Job crash

**Status:** **CLOSED** by HOTFIX-TUI-001 — see `docs/product/HOTFIX_TUI_001_CONVERGENCE_REPORT.md`.

### Summary (historical)

| Field | Value |
|-------|-------|
| Severity | **High** — default `ork tui` could not complete a LIVE Job |
| Platform | Windows 10 · Python 3.12 |
| Repro | `ork tui` → `/live` → type a request (e.g. create vite react project) |
| Symptom | Textual Worker `run_job` ERROR; process returns to shell with traceback |
| Root cause | `cli.main` calls `signal.signal(SIGINT, …)` while Textual runs `run_cli` on a **worker thread** (`@work(thread=True)`). Python: signals only install on the main thread. |
| Fix | Install SIGINT only when `threading.current_thread() is main_thread()`; single `run_job` path retained |
| Job started? | Pre-fix: **No**. Post-fix: Job proceeds (SIGINT skip off-main) |

### Call chain

```text
tui_chat.run_job (@work thread=True)
  → tui.run_cli(argv)
    → cli.main(argv)  # run path
      → signal.signal(SIGINT, _on_sigint)   # ValueError off main thread
```

Relevant argv from crash (Supported live path correct; crash is earlier):

```text
--workspace D:\Others\Personal\Orkestrator\.orkestrator
--registry real
run "create a hello Orks in vite react project"
--foreman opencode --planner opencode --developer opencode-alt --reviewer opencode
```

### Suggested fix (not applied in this report)

Skip SIGINT install when `threading.current_thread() is not threading.main_thread()` (cooperative cancel via TUI later). Alternative: run Textual jobs without `thread=True` / use subprocess so CLI stays main in child. Prefer one-line CLI guard — root cause shared by any non-main caller of `cli.main`.

### Terminal evidence (operator paste)

```text
PS D:\Others\Personal\Orkestrator> ork tui
╭──────────────────────── Traceback (most recent call last) ─────────────────────────╮
│ ...\textual\worker.py:370 in _run                                                  │
│ ❱ 370 │   │   │   │   self._result = await self.run()                              │
│ ...                                                                                │
│ │         error = ValueError('signal only works in main thread of the main       │ │
│ │                 interpreter')                                                  │ │
│ │          self = <Worker ERROR name='run_job' ...>                              │ │
│ │ worker_failed = WorkerFailed("Worker raised exception: ValueError('signal only │ │
│ │                 works in main thread of the main interpreter')")               │ │
│ ...\textual\worker.py:354 in run                                                   │
│ ...\textual\worker.py:326 in _run_threaded                                         │
│ ❱ 326 │   │   return await loop.run_in_executor(None, runner, self._work)          │
│ ...\concurrent\futures\thread.py:58 in run                                         │
│ ...\textual\worker.py:309 in run_callable                                          │
│ ❱ 309 │   │   │   return work()                                                    │
│ │ work = functools.partial(... OrkestratorChatApp.run_job ...,                     │ │
│ │        ['--workspace', '...\\.orkestrator', '--registry', 'real', 'run',         │ │
│ │         'create a hello Orks in vite react project',                             │ │
│ │         '--foreman', 'opencode', '--planner', 'opencode',                        │ │
│ │         '--developer', 'opencode-alt', '--reviewer', 'opencode'])                │ │
│                                                                                    │
│ D:\Others\Personal\Orkestrator\src\orkestrator\tui_chat.py:210 in run_job          │
│ ❱ 210 │   │   code, captured, err = run_cli(argv)                                  │
│                                                                                    │
│ D:\Others\Personal\Orkestrator\src\orkestrator\tui.py:114 in run_cli               │
│ ❱ 114 │   │   │   code = int(cli_main(argv))                                       │
│                                                                                    │
│ D:\Others\Personal\Orkestrator\src\orkestrator\cli.py:362 in main                  │
│ ❱ 362 │   prev = signal.signal(signal.SIGINT, _on_sigint)                          │
│                                                                                    │
│ C:\Program Files\Python312\Lib\signal.py:56 in signal                              │
│ ❱ 56 │   handler = _signal.signal(...)                                             │
╰────────────────────────────────────────────────────────────────────────────────────╯
ValueError: signal only works in main thread of the main interpreter
PS D:\Others\Personal\Orkestrator>
```

Full Rich traceback retained in operator session / chat; condensed above for CTO readability. Exception type and frame at `cli.py:362` are authoritative.

---

**STOP** — HOTFIX-TUI-001 closed §11. Retest Textual live Job; then Independent CTO review. No further mission opened by this report.

# HOTFIX-TUI-001 — Convergence Report

**Date:** 2026-08-01  
**Status:** COMPLETE — await Independent CTO review  
**Mission:** Textual Worker Thread Compatibility  
**Classification:** Engineering Hotfix · Runtime Impact **NONE**  
**Runtime Freeze:** HELD · **Runtime Authority:** INTACT  
**pytest:** **123 passed**

---

## 1. Root-cause analysis

| Item | Detail |
|------|--------|
| Symptom | `ork tui` LIVE Job → `ValueError: signal only works in main thread of the main interpreter` |
| Trigger | Textual `@work(thread=True)` runs `run_job` → `run_cli` → `cli.main` on a **worker thread** |
| Fault site | `cli.py`: `signal.signal(SIGINT, _on_sigint)` before `rt.run_job` |
| Why | Python allows `signal.signal` **only** on the main thread of the main interpreter |
| Job started? | **No** — crash before Runtime execution |
| Layering | User → TUI → CLI → Runtime preserved; bug was CLI SIGINT install, not Runtime |

Field evidence: CTO Status Report §11 (`docs/product/CTO_STATUS_REPORT_2026-08-01.md`).

---

## 2. Chosen implementation

**Gate SIGINT handler install on main thread** inside `cli.main` (single Job path unchanged).

```text
if threading.current_thread() is threading.main_thread():
    prev = signal.signal(SIGINT, _on_sigint)
try:
    job = rt.run_job(request)   # one path for all callers
finally:
    if prev is not None:
        signal.signal(SIGINT, prev)
```

| Requirement | Met? |
|-------------|------|
| Preserve Runtime Authority | **Yes** — Runtime untouched |
| Preserve CLI behavior | **Yes** — main-thread `ork run` / `ork demo` still install SIGINT |
| Preserve cooperative cancel | **Yes** — on main thread; off-main skip install only |
| Preserve TUI → CLI → Runtime | **Yes** — still `run_cli` → `cli.main` |
| No Runtime redesign | **Yes** |
| Must not bypass `cli.main` | **Yes** |
| No duplicate execution paths | **Yes** — one `run_job` call |

`# ponytail:` Off-main Jobs have no Ctrl+C cooperative cancel until a TUI cancel binding exists. Ceiling: worker-thread Jobs ignore SIGINT; upgrade = TUI key → `request_cancel` via CLI flag/subcommand later.

---

## 3. Alternatives considered

| Option | Why not |
|--------|---------|
| Remove `@work(thread=True)` / run Jobs on Textual main | Blocks UI during long live Jobs; UX change beyond hotfix |
| Subprocess `ork` per Job | Duplicate process path; heavier; still need cancel story |
| Bypass `cli.main` / call Runtime from TUI | **Forbidden** — breaks layering & Authority |
| Catch `ValueError` in `run_cli` and retry without signal | Masks root cause; still wrong to attempt install |
| Duplicate “TUI run” code path | **Forbidden** — duplicate execution |

---

## 4. Regression tests

| Test | Asserts |
|------|---------|
| `tests/test_tui.py::test_run_cli_from_worker_thread_completes_demo` | `run_cli(["demo"])` from `ThreadPoolExecutor` completes exit 0; no “signal only works in main thread” |

Suite: **123 passed** (was 122).

---

## 5. Architecture assessment

| Surface | Change? |
|---------|---------|
| Runtime Architecture | **NO** |
| Provider Contract (PC-1.0) | **NO** |
| Execution Contract (XC-1.0) | **NO** |
| Semantic Validation | **NO** |
| Runtime Hardening / Security | **NO** |
| Runtime Authority | **INTACT** |
| Files touched | `cli.py` (gate), `tests/test_tui.py` (+1 test), docs/SoT |

**Verdict:** ALL NO on frozen surfaces.

---

## 6. Operator note

- Workaround no longer required for this crash: `ork tui` LIVE Jobs may proceed past SIGINT install.
- Main-thread cancel: unchanged (`ork run` / classic REPL / CLI).
- Textual worker Jobs: no SIGINT cooperative cancel yet (documented ceiling).

---

## 7. STOP

Mission complete. No feature expansion. No further mission opened.

**Await Independent CTO Review.**

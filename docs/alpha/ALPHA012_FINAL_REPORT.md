# ALPHA012_FINAL_REPORT.md

**Mission:** ALPHA-012 — Session Retention & Garbage Collection (Operational Lifecycle)  
**Date:** 2026-07-31  
**Status:** COMPLETE — await Independent CTO review  
**Architecture:** FROZEN (assessment ALL NO)

---

## 1. Executive Summary

Local session retention and deterministic garbage collection are available as explicit ops commands (`ork retention`, `ork gc`). Default policy retains everything. Cleanup never touches non-terminal Jobs, the current runtime session (when GC runs on shutdown), or `workspace/exports/` audit packs. No background services. Job execution semantics unchanged.

---

## 2. Architecture Validation

See [`ALPHA012_ARCHITECTURE_ASSESSMENT.md`](ALPHA012_ARCHITECTURE_ASSESSMENT.md).

| Surface | Verdict |
|---------|---------|
| Runtime Architecture | NO change |
| PC-1.0 | NO change |
| XC-1.0 | NO change |
| Semantic Validation | NO change |
| Runtime Hardening | NO change |
| Security Model | NO change |

**Decision:** Proceeded (no Proposed ADR).

---

## 3. Runtime Changes

| Area | Change |
|------|--------|
| `src/orkestrator/retention.py` | **New** — policy, plan, apply/GC |
| `OrkestratorRuntime.shutdown` | Optional GC if `gc_on_shutdown` (default **false**); protects own session |
| CLI | `ork retention show\|set`, `ork gc [--dry-run\|--no-dry-run]` |

---

## 4. Retention Policy

File: `{workspace}/retention.json` (created by `ork retention set`).

| Mode | Behavior |
|------|----------|
| `all` (default) | Delete nothing |
| `last_n` | Keep newest N sessions (+ always keep active/protected) |
| `max_age_days` | Delete eligible sessions older than D days |

Also: `gc_on_shutdown` bool (default false).

---

## 5. Cleanup Strategy

- Scope: only `workspace/sessions/<session_id>/`
- Never: running/non-terminal Jobs; protected session ids; paths outside `sessions/`; `workspace/exports/`
- Order: oldest mtime first (then name)
- Invocation: `ork gc` (default **dry-run**); `--no-dry-run` to apply; optional shutdown hook
- Interaction with audit export: write packs under `workspace/exports/` or outside workspace — GC will not remove them

**Recovery limitation:** Applied GC is irreversible for deleted session trees. Dry-run first. Export before cleanup if you need a pack.

---

## 6. Test Results

| Suite | Result |
|-------|--------|
| `tests/test_alpha012_retention.py` | 8 passed |
| Full `pytest -q` | **76 passed** |

Coverage: last N, age, active preserve, exports preserve, deterministic order, dry-run, CLI, protect session id.

---

## 7. Risks

| Risk | Residual |
|------|----------|
| Operator runs `--no-dry-run` with aggressive policy | Default dry-run; docs warn |
| Clock skew on age mode | Uses filesystem mtime + injectable `now` in API |
| Empty/corrupt job JSON treated active | Fail closed (session kept) |

---

## 8. Verification

- [x] Retention implemented  
- [x] Deterministic cleanup + dry-run  
- [x] Existing tests pass  
- [x] Frozen architecture unchanged  

---

## 9. Recommendation for ALPHA-013

Defer TUI unless CTO prioritizes UX. Prefer **soak/cert re-canary** when Experimental health is available, or a small **docs/ops polish** mission. Do not add scheduled/daemon GC without ADR.

**STOP** — await Independent CTO review before ALPHA-013.

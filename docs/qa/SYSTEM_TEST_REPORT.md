# SYSTEM_TEST_REPORT — Orkestrator AgentOS MVP

**Agent:** Systems Tester (Agent 1)  
**Date:** 2026-07-31  
**Scope:** Adversarial validation only — no code changes  
**Package:** `src/orkestrator`  
**Tests reviewed:** `tests/test_mvp.py` (6 cases)  
**MVP baseline:** `OrkestratorRuntime` in `runtime.py`; `ExecutionLogger`; Job/Mob/Mek state; mock adapters; CLI in `cli.py`; sessions under `workspace/sessions/<id>`; foreman destroyed only as log event (no OS process); mocks are in-process, not real subprocesses.

---

## 1. Method

### 1.1 Static analysis

Read all runtime modules:

| Module | Focus |
|--------|--------|
| `runtime.py` | Lifecycle, ACP admission, Mek execution, persistence |
| `state.py` | Job/Mob/Mek/Budget enums and dataclasses |
| `logging_exec.py` | Append-only Shout logbook |
| `cli.py` | Session boot/shutdown per invocation |
| `adapters/mocks.py` | In-process mock crews |
| `validation.py` | Boss Check rules |
| `acp.py`, `contracts.py` | Protocol and allow-lists |

Cross-checked against `docs/ARCHITECTURE.md`, `docs/KNOWN_LIMITATIONS.md`, and `docs/TEST_REPORT.md`.

### 1.2 Automated test baseline

```text
pytest tests/ -v  →  6 passed in 0.09s
```

Existing tests cover happy path, foreman crew swap, illegal foreman proposal rejection, unhealthy crew failure, adapter interface parity, and contract privilege checks. They do **not** cover lifecycle teardown, multi-job sessions, partial Mek failure, workspace growth, path safety, or shutdown semantics.

### 1.3 Adversarial runtime probes

Executed targeted Python probes (no source edits) against a temp workspace:

| Probe | Result |
|-------|--------|
| `run_job()` twice on same `OrkestratorRuntime` | Two jobs in `_jobs`; `job.json` overwritten with **second** job only |
| Artifact name `../../../evil.md` via admitted `ARTIFACT_REF` | File written **outside** `artifacts/` dir (path traversal) |
| Mek adapter raises mid-pipeline (`developer`) | Job `FAILED`; `plan.md` committed; developer `EXECUTING`, reviewer `PROPOSED`; `foreman.destroy` acp.admit logged via persist |
| Second `MOB_CREATE` on same job | Replaces Mob (new UUID); Mek count drops to payload size |
| Illegal foreman proposal after successful `MOB_CREATE` | Mob remains with 3 Meks; job left inconsistent if used outside `run_job` wrapper |
| Planner omits `MEK_COMPLETE` | `mek.force_complete` logged; retry consumed; job `COMPLETED` |
| Foreman adapter raises before proposals | `job.fail` logged; `job.json` written; `acp.admit` for `foreman.destroy` on persist |
| `ork crews` | Creates full session (`session.start`, `session.shutdown`) with **no** `job.json` |
| Dedicated `foreman.destroy` Shout kind on happy path | **Never emitted** — only nested inside `acp.admit` payload |

---

## 2. Scenarios evaluated

### 2.1 Runtime stability

| # | Scenario | Expected (MVP) | Observed |
|---|----------|----------------|----------|
| R1 | Single happy-path job | Completes, artifacts + logbook | Pass (test + probe) |
| R2 | Unhealthy foreman crew | Fail fast with observable error | Pass (`mock-fail`) |
| R3 | Adapter raises during Mek run | Job fails, error surfaced | Pass; partial artifacts remain |
| R4 | Adapter raises during foreman run | Job fails, persisted | Pass |
| R5 | Concurrent / parallel `run_job` | Undefined (MVP single-threaded) | No locking; not tested |
| R6 | Process crash / SIGKILL mid-job | Best-effort cleanup | No signal handlers; partial disk state left |
| R7 | `run_job` called N times per runtime | One session, N jobs | Works in memory; **only last job on disk** |

### 2.2 Session lifecycle

| # | Scenario | Expected (MVP) | Observed |
|---|----------|----------------|----------|
| S1 | CLI `run` / `demo` | Boot → job → shutdown | Pass |
| S2 | CLI `crews` | List crews | Creates orphan session dir + logbook, no job |
| S3 | Each invocation = new session | New `session_id` UUID dir | Pass |
| S4 | `shutdown()` cleanup | Log + skin | Logs only; **no** file/process cleanup, **no** `JobStatus.SHUTDOWN`, **no** `AcpType.SHUTDOWN` |
| S5 | Session resume / reload | N/A in MVP | Not implemented; `job.json` is write-only snapshot |
| S6 | Workspace retention | Sessions persist | **Unbounded growth** under `.orkestrator/sessions/` |

### 2.3 Mob creation / destruction

| # | Scenario | Expected (MVP) | Observed |
|---|----------|----------------|----------|
| M1 | Foreman proposes `mob.create` + `mek.spawn` | Mob with 3 Meks | Pass |
| M2 | Duplicate `mek.spawn` same role | Idempotent | Silent no-op; no Shout |
| M3 | Second `mob.create` | Undefined | **Replaces** entire Mob; prior Mek IDs lost |
| M4 | Mob teardown after job | Documented as job-bound | Mob object **never destroyed**; serialized in `job.json` only |
| M5 | `MOB_DESTROY` ACP | N/A | **Does not exist** in `AcpType` |
| M6 | Partial foreman proposal chain failure | Atomic job or rollback | Mob may exist; job aborts without rollback |

### 2.4 Process cleanup

| # | Scenario | Expected (MVP) | Observed |
|---|----------|----------------|----------|
| P1 | Foreman launch | In-process adapter call | No subprocess |
| P2 | Foreman destroy | Log event | `acp.admit` logged on `_persist_job`; dedicated `foreman.destroy` Shout **never** calls `_execute` |
| P3 | Mek workers | In-process | No subprocess; nothing to kill |
| P4 | Zombie / orphan processes | N/A for mocks | Not applicable today; no hooks for future real adapters |

### 2.5 Logging

| # | Scenario | Expected (MVP) | Observed |
|---|----------|----------------|----------|
| L1 | Append-only `shouts.jsonl` | Durable audit trail | Pass; open-append-close per `shout()` |
| L2 | Logger file handle leaks | No dangling handles | Context manager closes each write; **no leak** |
| L3 | In-memory `_buffer` | Replay aid | **Grows unbounded** for session lifetime |
| L4 | Multi-job session logbook | All jobs logged | Shouts append across jobs; `job.json` is single-file |
| L5 | `foreman.destroy` observability | Architecture table lists it | Only as nested `acp.admit` message; `_execute` branch dead on persist path |

### 2.6 Resource leaks

| # | Scenario | Expected (MVP) | Observed |
|---|----------|----------------|----------|
| RL1 | Session directories | Retained by design | **No pruning**; disk grows per CLI call |
| RL2 | Artifact files on failed jobs | Retained | `plan.md` etc. remain under `artifacts/` |
| RL3 | `_jobs` dict | In-memory index | **Never cleared** across `run_job` calls |
| RL4 | `MockBetaAdapter` | Lightweight | Instantiates new `MockAlphaAdapter()` per `run_role` call |
| RL5 | Token/time/context budget fields | Reserved | **Never incremented or checked** |

### 2.7 Failure recovery

| # | Scenario | Expected (MVP) | Observed |
|---|----------|----------------|----------|
| F1 | Missing `MEK_COMPLETE` with artifact | Force-complete within retry budget | Pass; **masks** incomplete Mek; consumes retry |
| F2 | Missing `MEK_COMPLETE`, budget exhausted | Mek `FAILED`, job aborts | Implemented in `_assign_and_run_meks` |
| F3 | `ESCALATE` proposal | Budget gate | Consumes retry; **no replan / retry loop** |
| F4 | Partial Mek pipeline failure | Fail job | Pass; **no artifact rollback**; Mek states inconsistent |
| F5 | Foreman proposal rejected mid-chain | Fail job | `AdmissionError` propagates; Mob may already exist |
| F6 | Validation failure | Job `FAILED` with reasons | Pass |
| F7 | Re-run job after failure (same runtime) | New job | Works; overwrites `job.json`; prior job only in memory + logbook |

---

## 3. Findings

| ID | Severity | Area | Finding | Evidence |
|----|----------|------|---------|----------|
| ST-01 | **Critical** | Security / stability | Artifact path traversal: `artifact.ref` writes `session_dir / "artifacts" / name` without sanitizing `name`. Values like `../../../evil.md` escape the artifacts directory. | Probe wrote file outside `artifacts/` |
| ST-02 | **High** | Session lifecycle | Multi-job per runtime overwrites `job.json`; only the last job is persisted. Earlier jobs exist only in `_jobs` (memory) and interleaved logbook. | Double `run_job` probe |
| ST-03 | **High** | Failure recovery | Partial Mek failure leaves committed artifacts on disk and Mek states stuck (`EXECUTING` / `PROPOSED`). No rollback or compensating transaction. | Boom adapter probe |
| ST-04 | **High** | Mob lifecycle | No Mob destruction path. `JobStatus.SHUTDOWN`, `AcpType.SHUTDOWN`, and `MOB_DESTROY` are unused or absent. Mob/Mek objects live until process exit. | `state.py`, `acp.py`, `runtime.py` |
| ST-05 | **High** | Process cleanup | Foreman "destroy" is log-only; `_persist_job` calls `_log_acp` but **not** `_execute`, so the `foreman.destroy` Shout kind is never emitted. Architecture implies observability that is incomplete. | Happy-path log kind audit |
| ST-06 | **Medium** | Resource leaks | Workshop disk usage grows without bound: every CLI invocation (including `ork crews`) creates `sessions/<uuid>/` with logbook, never deleted. | `cli.py`, workspace listing |
| ST-07 | **Medium** | Resource leaks | `ExecutionLogger._buffer` and `OrkestratorRuntime._jobs` accumulate without bound in a long-lived runtime process. | `logging_exec.py:37`, `runtime.py:60` |
| ST-08 | **Medium** | Failure recovery | `mek.force_complete` allows job completion when Mek never proposed `MEK_COMPLETE`, consuming retry budget and hiding adapter contract violations. | NoComplete adapter probe |
| ST-09 | **Medium** | Mob lifecycle | Duplicate `mob.create` replaces the Mob silently, orphaning prior Mek IDs and any in-flight state. | Double MOB_CREATE probe |
| ST-10 | **Medium** | Failure recovery | Foreman proposal loop is not atomic: if proposal N fails admission, proposals 1..N-1 remain applied (e.g. Mob already created). | Admission chain probe |
| ST-11 | **Medium** | Runtime stability | No crash/interrupt handlers (`atexit`, signals). Kill mid-job leaves partial `shouts.jsonl`, artifacts, and no terminal job snapshot unless `_persist_job` already ran. | Code review |
| ST-12 | **Medium** | Budgets | `Budget.token`, `time_seconds`, and `context` are never enforced; only `retry` is consumed. Unbounded adapter work possible. | `state.py`, `runtime.py` |
| ST-13 | **Low** | Session lifecycle | `ork crews` boots a full session (logbook + `session.start`/`session.shutdown`) with no job — orphan session noise. | CLI probe |
| ST-14 | **Low** | Logging | `shout()` opens/closes the log file on every call — safe but O(n) syscalls; hot paths will degrade on large jobs. | `logging_exec.py:53-54` |
| ST-15 | **Low** | Mob lifecycle | Idempotent `mek.spawn` duplicate returns silently with no Shout — hard to audit duplicate proposals. | `runtime.py:304-305` |
| ST-16 | **Low** | Process cleanup | `shutdown()` performs no resource release beyond a Shout; documented "clean shutdown" overstates behavior. | `runtime.py:136-138` |
| ST-17 | **Low** | Test coverage | Six architecture-validation tests; no coverage for multi-job persistence, partial failure, path safety, workspace growth, or shutdown semantics. | `tests/test_mvp.py` |
| ST-18 | **Low** | Failure recovery | `ESCALATE` consumes retry budget but triggers no escalation workflow (replan, foreman re-run, Mek retry). | `runtime.py:344-346` |
| ST-19 | **Info** | Process cleanup | Mock adapters are in-process; absence of subprocess kill is **expected** for MVP but means process-cleanup logic is completely untested for real Crew adapters. | `adapters/mocks.py` |
| ST-20 | **Info** | Runtime stability | Single-threaded assumption has no guardrails; concurrent `run_job` would race on `_jobs`, `job.artifacts`, and log file. | Code review |

---

## 4. Severity summary

| Severity | Count |
|----------|-------|
| Critical | 1 |
| High | 4 |
| Medium | 7 |
| Low | 6 |
| Info | 2 |

---

## 5. Residual risks (post-MVP)

1. **Real adapter integration** — Without subprocess lifecycle, cancel, and health watchdogs, migrating from mocks to OpenCode/CLI-Anything will surface all P1/P4 gaps at once.
2. **Disk exhaustion** — Unbounded session + artifact retention in default `./.orkestrator` will affect long-running local use.
3. **Audit replay integrity** — Multi-job sessions produce interleaved logbooks but single `job.json`; replay tooling cannot reconstruct per-job state from disk alone.
4. **Security boundary** — Artifact path traversal (ST-01) becomes critical when untrusted model output can choose artifact names.
5. **False-green completions** — `force_complete` (ST-08) can mark jobs `COMPLETED` when Meks did not contractually complete.
6. **No crash recovery** — Process kill mid-Mek leaves inconsistent Mob state and orphan artifacts with no resume story.

---

## 6. What passed (MVP-acceptable)

- Happy-path orchestration: Foreman → Mob → planner/developer/reviewer → validation → completion.
- ACP admission rejects illegal foreman proposals (no artifact write).
- Unhealthy crew fails before work with logged `job.fail`.
- Provider interchangeability via config (`foreman_crew`, `role_crew_map`).
- Append-only logbook with per-shout file close (no handle leak).
- Job failure paths call `_persist_job` and surface errors to CLI exit code.
- Foreman/Mek execution is deterministic and single-threaded for the MVP CLI use case (one job per invocation).

---

## 7. Recommended follow-up tests (not implemented here)

| Priority | Test |
|----------|------|
| P0 | Artifact name sanitization / rejection (`..`, absolute paths) |
| P0 | Multi-job session persistence (job index or per-job snapshots) |
| P1 | Partial Mek failure state assertions (Mek status, artifact rollback policy) |
| P1 | `foreman.destroy` observability contract (Shout kind vs acp.admit) |
| P2 | Workspace session pruning / retention policy |
| P2 | Budget enforcement hooks for token/time when real adapters land |
| P3 | `ork crews` without session side-effects |

---

## 8. Conclusion

The MVP runtime is **stable and correct on the golden path** (6/6 tests pass; happy-path probe succeeds). It is **not production-hardened** for adversarial or long-running use. The most severe gap is **artifact path traversal (ST-01)**. The most architecturally significant gaps are **missing Mob/process teardown (ST-04, ST-05)**, **non-atomic partial failure (ST-03, ST-10)**, and **single-file job persistence under multi-job sessions (ST-02)**. These are consistent with documented MVP deferrals but must be addressed before real subprocess-based Crew adapters or untrusted artifact names.

---

*Report generated by adversarial code review and runtime probing. No implementation files were modified.*

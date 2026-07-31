# Multi-Agent Stress Report — Orkestrator AgentOS MVP

**Agent:** Agent 2 (Multi-Agent Stress Tester)  
**Scope:** Static code analysis of `src/orkestrator/` — no code changes, no live load runs  
**Date:** 2026-07-31  
**MVP baseline:** Sequential planner → developer → reviewer; foreman proposes Mob; budgets partially enforced; mock crews only; no real parallelism or nested foremen.

---

## Executive Summary

The MVP control plane is **architecturally sound for a single happy-path job** with contract-gated ACP admission and runtime-owned state. Under multi-agent stress it **does not survive** most scenarios beyond the demo path — not because admission logic is weak, but because **execution assumptions are hard-coded** (fixed 3-role Mob, fixed role order, synchronous single job) and **budget/context limits are mostly inert**.

**What breaks first under load (ordered):**

| Rank | Failure mode | Trigger |
|------|----------------|---------|
| 1 | **Memory / context bloat** | Large artifacts copied into every `AdapterContext`; `Budget.context` and `Budget.token` never enforced |
| 2 | **Logbook I/O saturation** | Every ACP admit/reject and shout appends synchronously to `shouts.jsonl` |
| 3 | **Mob shape mismatch** | Foreman proposes ≠3 roles or extra roles → `AdmissionError` or silent ignore of extras |
| 4 | **Retry budget exhaustion** | Missing `MEK_COMPLETE` or reviewer `ESCALATE` loops consume `retry` (default 2) then hard-fail |
| 5 | **No queue / concurrency model** | Second job or overlapping proposals have no isolation story (only one `run_job` path) |

---

## Architecture Under Test (reference)

```
WarBoss → run_job()
           → _launch_foreman()          [single foreman, single crew]
           → _run_foreman()             [adapter returns proposal list]
           → admit_and_execute() × N     [eager, in-order]
           → _assign_and_run_meks()      [planner → developer → reviewer ONLY]
           → validate_job_outputs()
           → _persist_job()
```

Key enforcement sites: `runtime._validate_proposal`, `runtime._execute`, `contracts.RoleContract.allows`, `validation.validate_job_outputs`.

---

## Scenario Catalog

### 1. Role Contracts

#### S1.1 — Foreman proposes forbidden action (direct artifact write)

| Field | Detail |
|-------|--------|
| **Scenario** | Foreman returns `ARTIFACT_REF` with body to bypass Mek workers and inject `deliverable.md`. |
| **Expected (ideal)** | Rejected; job fails or foreman replans. |
| **Actual (code)** | `_validate_proposal`: `ARTIFACT_REF ∉ FOREMAN_ALLOWED_PROPOSALS` → `AdmissionError`. Test `test_reject_illegal_foreman_proposal` confirms no artifact committed. |
| **Severity** | **Low** (MVP survives) |
| **Breaks first** | N/A — admission holds. |
| **Runnable?** | Yes (unit test exists). |

#### S1.2 — Mek proposes action outside contract (e.g. planner proposes `MOB_CREATE`)

| Field | Detail |
|-------|--------|
| **Scenario** | Compromised or confused planner adapter emits `MOB_CREATE`. |
| **Expected** | Rejected at admission. |
| **Actual** | `MEK_ALLOWED_PROPOSALS` excludes `MOB_CREATE`; `PLANNER.allows("propose_mob_create")` is False → `AdmissionError`. |
| **Severity** | **Low** (MVP survives) |
| **Breaks first** | N/A |
| **Runnable?** | Yes (inject via custom adapter). |

#### S1.3 — Reviewer escalates repeatedly to force replan

| Field | Detail |
|-------|--------|
| **Scenario** | Reviewer adapter loops `ESCALATE` proposals hoping for developer rework. |
| **Expected** | Bounded retries, then fail or hand off to WarBoss. |
| **Actual** | `ESCALATE` gated by `job.budget.retry_ok()` (default `retry=2`). After 2 admitted escalations, third raises `AdmissionError("retry budget exhausted")`. **No replan loop exists** — escalation only increments counter and logs; Mek pipeline does not restart. |
| **Severity** | **Medium** (budget stops spam; no recovery path) |
| **Breaks first** | Third `ESCALATE` → job `FAILED` via uncaught `AdmissionError` in `run_job`. |
| **Runnable?** | Yes with custom reviewer adapter. |

#### S1.4 — Contract inputs/outputs documented but not enforced

| Field | Detail |
|-------|--------|
| **Scenario** | Developer runs without `plan.md` in artifacts; planner contract says input is `plan_artifact`. |
| **Expected** | Runtime blocks developer until plan exists. |
| **Actual** | `RoleContract.inputs` / `outputs` are **documentation only**. Developer adapter receives `ctx.artifacts` but runtime does not validate prerequisites. Mock developer uses `"(no plan)"` fallback. Job may still complete if reviewer ACCEPTs. |
| **Severity** | **High** (semantic contract drift) |
| **Breaks first** | Validation stage (`missing artifact: plan.md`) if planner skipped; otherwise silent garbage-in-garbage-out. |
| **Runnable?** | Yes. |

#### S1.5 — Foreman proposes `JOB_COMPLETE` before Meks run

| Field | Detail |
|-------|--------|
| **Scenario** | Foreman short-circuits with `JOB_COMPLETE` after `MOB_CREATE`. |
| **Expected** | Ignored or rejected until validation passes. |
| **Actual** | Proposal **admitted**; `_execute` only logs `job.complete_proposed`. Runtime **still runs** `_assign_and_run_meks` and `validate_job_outputs`. Completion requires validation, not foreman proposal. |
| **Severity** | **Low** (MVP survives) |
| **Breaks first** | N/A — cosmetic log noise only. |
| **Runnable?** | Yes. |

---

### 2. Context Passing

#### S2.1 — Large WarBoss request + large plan artifact

| Field | Detail |
|-------|--------|
| **Scenario** | `warboss_request` is 500 KB; `plan.md` is 2 MB after planner. |
| **Expected** | Context budget enforced; truncation or spill to Logbook refs. |
| **Actual** | Full strings held in `job.artifacts` and copied via `dict(job.artifacts)` into each Mek's `AdapterContext`. `Budget.context` (32_000) and `Budget.token` (50_000) exist in `state.Budget` but **are never read or incremented** anywhere in runtime/adapters. |
| **Severity** | **Critical** under load |
| **Breaks first** | Process memory; mock adapters slice plan to 240 chars in deliverable only — real providers would get full blob thrice (planner/dev/reviewer). |
| **Runnable?** | Yes (no guard prevents it). |

#### S2.2 — Artifact name collision / overwrite

| Field | Detail |
|-------|--------|
| **Scenario** | Developer proposes `artifact.ref` for `plan.md` after planner. |
| **Expected** | Reject overwrite or version artifacts. |
| **Actual** | `job.artifacts[name] = body` — **silent overwrite**. Prior artifact lost; disk file overwritten. |
| **Severity** | **High** |
| **Breaks first** | Reviewer may still ACCEPT if deliverable/review exist; plan integrity destroyed. |
| **Runnable?** | Yes. |

#### S2.3 — `role_contract` not passed to adapters

| Field | Detail |
|-------|--------|
| **Scenario** | Provider needs contract text to steer behavior. |
| **Expected** | `AdapterContext` includes contract per `contracts.*.inputs`. |
| **Actual** | `AdapterContext` has `role: RoleContract` (the object), but mock adapters ignore it. `extras` dict unused. Contract mission/responsibilities never serialized to providers automatically. |
| **Severity** | **Medium** (integration gap, not crash) |
| **Breaks first** | Provider misbehavior under swap — no runtime failure. |
| **Runnable?** | N/A (design gap). |

#### S2.4 — Stale context if parallel Meks existed

| Field | Detail |
|-------|--------|
| **Scenario** | Two Meks run concurrently; both read/write artifacts. |
| **Expected** | Isolation or merge semantics. |
| **Actual** | **Not applicable** — execution is strictly sequential; each Mek sees artifacts committed by prior roles. No race by design. |
| **Severity** | **Low** (safe by absence of parallelism) |
| **Breaks first** | N/A |
| **Runnable?** | Feature missing — cannot run parallel stress. |

---

### 3. Large Mob Creation

#### S3.1 — Foreman proposes 50-role Mob

| Field | Detail |
|-------|--------|
| **Scenario** | `MOB_CREATE` payload `roles: ["planner","developer","reviewer", ... × 47 specialists]`. |
| **Expected** | Cap Mob size or reject. |
| **Actual** | `Mob(meks=[Mek(role=r) for r in roles])` — **unbounded list**. `_assign_and_run_meks` only runs `planner`, `developer`, `reviewer`. Extra Meks sit in `PROPOSED` forever. `validate_job_outputs` only checks `len(meks) < 3`, not upper bound. |
| **Severity** | **Medium** (memory bloat; no functional benefit) |
| **Breaks first** | `job.json` / memory if roles list huge; execution unaffected. |
| **Runnable?** | Yes. |

#### S3.2 — Foreman proposes 2-role Mob (missing reviewer)

| Field | Detail |
|-------|--------|
| **Scenario** | `roles: ["planner", "developer"]`. |
| **Expected** | Reject or auto-spawn reviewer. |
| **Actual** | Mob created. `_assign_and_run_meks` raises `AdmissionError("missing mek role reviewer")` → job `FAILED`. |
| **Severity** | **High** (hard fail, no recovery) |
| **Breaks first** | Mek assignment loop on missing role. |
| **Runnable?** | Yes. |

#### S3.3 — Duplicate `MEK_SPAWN` for same role (10× planner)

| Field | Detail |
|-------|--------|
| **Scenario** | Foreman spams `MEK_SPAWN` planner. |
| **Expected** | Dedupe or reject duplicates. |
| **Actual** | Idempotent: `if any(m.role == role for m in job.mob.meks): return`. Safe. |
| **Severity** | **Low** (MVP survives) |
| **Breaks first** | N/A |
| **Runnable?** | Yes. |

#### S3.4 — Foreman `MOB_CREATE` then redundant `MEK_SPAWN` for all roles

| Field | Detail |
|-------|--------|
| **Scenario** | Mock foreman pattern: `MOB_CREATE` + 3× `MEK_SPAWN`. |
| **Expected** | Consistent Mob. |
| **Actual** | `MOB_CREATE` creates 3 Meks; spawns are no-ops. **Works** — this is the demo path. |
| **Severity** | **Low** |
| **Breaks first** | N/A |
| **Runnable?** | Yes (`test_mvp_happy_path`). |

#### S3.5 — Second `MOB_CREATE` overwrites first Mob

| Field | Detail |
|-------|--------|
| **Scenario** | Foreman proposes two `MOB_CREATE` messages. |
| **Expected** | Reject second or merge. |
| **Actual** | `job.mob = Mob(...)` — **full replace**. Prior Mek IDs lost. |
| **Severity** | **Medium** |
| **Breaks first** | Unpredictable Mob if foreman mis-orders proposals. |
| **Runnable?** | Yes. |

---

### 4. Nested Delegation

#### S4.1 — Foreman spawns sub-foreman

| Field | Detail |
|-------|--------|
| **Scenario** | Foreman proposes launching another foreman for a sub-job. |
| **Expected** | Reject or queue child job. |
| **Actual** | No ACP type for nested foreman. `FOREMAN` forbidden_actions include `spawn_process`. Only one `_launch_foreman` per `run_job`. |
| **Severity** | **Low** (correctly unsupported) |
| **Breaks first** | Proposal rejected if wrong type; otherwise feature absent. |
| **Runnable?** | **Feature missing** — cannot delegate nested foremen. |

#### S4.2 — Mek requests spawn of helper Mek mid-flight

| Field | Detail |
|-------|--------|
| **Scenario** | Developer proposes `MEK_SPAWN` for `tester`. |
| **Actual** | Mek cannot propose `MEK_SPAWN` — not in `MEK_ALLOWED_PROPOSALS`. |
| **Severity** | **Low** (MVP survives) |
| **Runnable?** | Yes (rejection path). |

#### S4.3 — Foreman `MEK_ASSIGN` vs runtime assignment conflict

| Field | Detail |
|-------|--------|
| **Scenario** | Foreman assigns developer to `mock-alpha`; runtime map says `mock-beta`. |
| **Expected** | Runtime wins (source of truth). |
| **Actual** | Foreman `MEK_ASSIGN` admitted but `_execute` is `pass`. `_assign_and_run_meks` uses `role_crew_map` only. Foreman assignment proposals are **no-ops**. |
| **Severity** | **Medium** (misleading foreman contract) |
| **Breaks first** | Confusion for real foreman adapters, not runtime crash. |
| **Runnable?** | Yes. |

---

### 5. Queue Handling

#### S5.1 — 100 WarBoss jobs submitted rapidly

| Field | Detail |
|-------|--------|
| **Scenario** | CLI or API fires 100 `run_job` calls. |
| **Expected** | Job queue, backpressure, session isolation. |
| **Actual** | `OrkestratorRuntime._jobs` dict stores jobs but **no queue worker**. Each `run_job` is synchronous end-to-end. Caller must serialize. Each job creates new `session_id` and `session_dir`. |
| **Severity** | **High** at orchestration layer |
| **Breaks first** | Caller process blocking; disk under `.orkestrator/sessions/*`; no runtime crash unless OOM. |
| **Runnable?** | Partial — sequential CLI calls work; no internal queue to stress. |

#### S5.2 — Foreman returns 10_000 proposals in one batch

| Field | Detail |
|-------|--------|
| **Scenario** | Malicious or buggy foreman floods proposals. |
| **Expected** | Batch limit, streaming admission. |
| **Actual** | `for msg in proposals: self.admit_and_execute(job, msg)` — **unbounded loop**. Each proposal → validate → log → possible disk write. |
| **Severity** | **Critical** under load |
| **Breaks first** | Logbook append latency; `AdmissionError` on first bad proposal aborts entire job. |
| **Runnable?** | Yes with custom foreman adapter. |

#### S5.3 — Rejected proposal storm

| Field | Detail |
|-------|--------|
| **Scenario** | 1000 illegal proposals before one valid `MOB_CREATE`. |
| **Actual** | First `AdmissionError` in `admit_and_execute` **raises** out of `run_job` try body → job `FAILED`. No skip-and-continue. |
| **Severity** | **High** |
| **Breaks first** | First rejection ends job; no partial recovery. |
| **Runnable?** | Yes. |

#### S5.4 — No retry queue for failed Mek

| Field | Detail |
|-------|--------|
| **Scenario** | Developer adapter raises exception mid-role. |
| **Actual** | `adapter.run_role(ctx)` exception propagates to `run_job` except block → job `FAILED`. No Mek-level retry queue (only `retry` budget for `ESCALATE` / force-complete). |
| **Severity** | **High** |
| **Breaks first** | Single adapter exception kills job. |
| **Runnable?** | Yes (`FailingAdapter` if assigned to foreman; unhealthy check only). |

---

### 6. Sequential / Parallel Workflows

#### S6.1 — Request parallel planner + developer

| Field | Detail |
|-------|--------|
| **Scenario** | WarBoss asks for concurrent research and implementation. |
| **Expected** | Parallel Mek execution or explicit DAG. |
| **Actual** | Hard-coded `order = ["planner", "developer", "reviewer"]` — **strictly sequential**. |
| **Severity** | **Medium** (capability gap) |
| **Breaks first** | Latency stacks linearly; not a crash. |
| **Runnable?** | **Feature missing** — cannot parallelize. |

#### S6.2 — Developer starts before planner finishes (hypothetical parallel runtime)

| Field | Detail |
|-------|--------|
| **Scenario** | Race on `job.artifacts`. |
| **Actual** | Cannot occur — single-threaded loop. |
| **Severity** | **Low** |
| **Runnable?** | N/A |

#### S6.3 — Reviewer runs before deliverable exists

| Field | Detail |
|-------|--------|
| **Scenario** | Reorder roles to reviewer-first. |
| **Expected** | Blocked. |
| **Actual** | Order not configurable; reviewer always third. Mock reviewer checks artifact keys; may emit `REVISE` → validation fails (`reviewer did not ACCEPT`). |
| **Severity** | **Low** (order enforced by code) |
| **Breaks first** | `validate_job_outputs` failure. |
| **Runnable?** | Only by modifying runtime (out of scope). |

#### S6.4 — Long sequential chain stress (10 serial LLM calls simulated)

| Field | Detail |
|-------|--------|
| **Scenario** | Extend pipeline with 10 roles. |
| **Actual** | Only 3 roles executed; others ignored. `Budget.time_seconds` **not enforced**. |
| **Severity** | **Medium** |
| **Breaks first** | Wall-clock unbounded; no timeout. |
| **Runnable?** | **Feature missing** for extended chains. |

---

### 7. Provider Switching

#### S7.1 — Foreman on `mock-beta`, Meks on `mock-alpha` / `mock-beta` mix

| Field | Detail |
|-------|--------|
| **Scenario** | Multi-provider happy path. |
| **Expected** | Job completes with crew attribution per Mek. |
| **Actual** | `role_crew_map` + `foreman_crew` — **works**. `test_mvp_happy_path` asserts mixed crews. `test_foreman_swap_by_config` swaps foreman. |
| **Severity** | **Low** (MVP survives) |
| **Breaks first** | N/A |
| **Runnable?** | Yes. |

#### S7.2 — Mid-job crew failover (developer crew goes unhealthy)

| Field | Detail |
|-------|--------|
| **Scenario** | `mock-beta` health flips false after planner completes. |
| **Expected** | Reassign to healthy crew. |
| **Actual** | `_require_crew` checks `health()` once at Mek start. No mid-flight health re-check. No alternate crew fallback. |
| **Severity** | **High** |
| **Breaks first** | `AdmissionError("crew unhealthy: mock-beta")` → job failed. |
| **Runnable?** | Yes with dynamic health adapter. |

#### S7.3 — Crew lacks capability for assigned role

| Field | Detail |
|-------|--------|
| **Scenario** | Map developer to crew with only `plan` capability. |
| **Actual** | `_require_crew(..., need_cap="code")` → `AdmissionError("crew X lacks capability code")`. |
| **Severity** | **Medium** (fail-fast, correct) |
| **Breaks first** | Mek assignment phase. |
| **Runnable?** | Yes via bad `role_crew_map`. |

#### S7.4 — Adapter raises at runtime (not health)

| Field | Detail |
|-------|--------|
| **Scenario** | `FailingAdapter.run_role` raises `RuntimeError`. |
| **Actual** | Exception caught by `run_job` → job `FAILED`. Foreman path uses health check first (`mock-fail` → `test_unhealthy_crew_fails_observably`). |
| **Severity** | **High** |
| **Breaks first** | Uncaught adapter exception. |
| **Runnable?** | Partially tested. |

#### S7.5 — Provider swap changes artifact semantics

| Field | Detail |
|-------|--------|
| **Scenario** | `mock-beta` stamps different deliverable format; reviewer on `mock-alpha` expects template. |
| **Actual** | No schema validation on artifacts — only presence + `Verdict: ACCEPT` string check. |
| **Severity** | **Medium** |
| **Breaks first** | Validation if reviewer rejects; otherwise silent quality loss. |
| **Runnable?** | Yes. |

---

### 8. Budget Exhaustion

#### S8.1 — Exhaust retry via `ESCALATE` (3+ escalations)

| Field | Detail |
|-------|--------|
| **Scenario** | Reviewer proposes `ESCALATE` three times. |
| **Expected** | Third blocked. |
| **Actual** | `_validate_proposal`: `if msg.type == ESCALATE and not job.budget.retry_ok()` → reject. Default `retry=2` allows 2 escalations; 3rd fails admission. `retries_used` incremented in `_execute` for admitted escalates. |
| **Severity** | **Medium** (partial enforcement works) |
| **Breaks first** | 3rd `ESCALATE` → `AdmissionError` → job failed. |
| **Runnable?** | Yes. |

#### S8.2 — Force-complete path consumes retry budget

| Field | Detail |
|-------|--------|
| **Scenario** | Mek produces artifact but omits `MEK_COMPLETE`. |
| **Actual** | If `retry_ok()`, runtime `consume_retry()` and force-completes Mek. If not, `AdmissionError("mek X did not complete")`. Three Meks × force-complete could exhaust budget. |
| **Severity** | **Medium** |
| **Breaks first** | Third incomplete Mek without retries. |
| **Runnable?** | Yes with custom adapter omitting complete. |

#### S8.3 — Token budget exhaustion

| Field | Detail |
|-------|--------|
| **Scenario** | Simulated 1M tokens across roles. |
| **Expected** | Stop or throttle. |
| **Actual** | `Budget.token` and `tokens_used` **never referenced** in runtime. |
| **Severity** | **Critical** (budget theater) |
| **Breaks first** | Nothing — unbounded provider calls in real adapters. |
| **Runnable?** | **Feature missing** — no metering. |

#### S8.4 — Time budget exhaustion

| Field | Detail |
|-------|--------|
| **Scenario** | Job runs > 120 seconds. |
| **Actual** | `time_seconds` field unused. No watchdog timer. |
| **Severity** | **Critical** |
| **Breaks first** | Nothing in runtime. |
| **Runnable?** | **Feature missing**. |

#### S8.5 — Context budget exhaustion

| Field | Detail |
|-------|--------|
| **Scenario** | Artifacts exceed 32 KB context window. |
| **Actual** | `context` field unused. Full dict passed every Mek. |
| **Severity** | **Critical** |
| **Breaks first** | OOM / provider errors outside runtime. |
| **Runnable?** | Yes (no guard). |

#### S8.6 — ESCALATE when budget already exhausted (foreman)

| Field | Detail |
|-------|--------|
| **Scenario** | Foreman proposes `ESCALATE` after retries_used == retry. |
| **Actual** | Same gate as Mek — rejected at validation. |
| **Severity** | **Low** (MVP survives) |
| **Runnable?** | Yes. |

---

## Cross-Cutting Stress Matrix

| Stress axis | MVP survives? | Primary weakness |
|-------------|---------------|------------------|
| Role contract **allow-lists** | ✅ Yes | Inputs/outputs not runtime-enforced |
| Context passing **correctness** | ⚠️ Partial | Overwrites allowed; no size limits |
| Large Mob | ⚠️ Partial | Extra roles bloat state; <3 roles hard-fail |
| Nested delegation | ✅ N/A (blocked) | Foreman assign is no-op |
| Queue / burst jobs | ❌ No | Sync only; proposal flood unbounded |
| Parallel workflow | ❌ No | Fixed sequential 3-step |
| Provider switching | ⚠️ Partial | Config swap OK; no failover |
| Budget exhaustion | ⚠️ Partial | **Retry only**; token/time/context inert |

---

## Load Profile: What Breaks First

Simulated ramp (conceptual — derived from code paths):

```
Jobs/sec ─────────────────────────────────────────────►
                    │
Memory (artifacts)  │████████████████████  ← no cap
Logbook I/O         │████████████████      ← sync append per shout
Retry budget        │██████████            ← exhausts on error loops
Admission logic     │██                    ← holds until exception
Contract allow-list │█                     ← robust
```

1. **Single job, growing artifacts:** `job.artifacts` + per-Mek `dict()` copy → memory linear in artifact size × 3.
2. **Single job, noisy foreman:** `shouts.jsonl` growth → disk latency on every `admit_and_execute`.
3. **Error/retry loop:** `Budget.retry` (2) exhausted → hard `AdmissionError`.
4. **Multi-job:** No isolation beyond separate session dirs; caller must throttle.

---

## Gaps vs MVP Realities (acknowledged)

| Declared MVP limit | Code evidence |
|--------------------|---------------|
| Sequential planner → developer → reviewer | `runtime._assign_and_run_meks` lines 177–178 |
| Mob roles fixed-ish via foreman | Execution requires exactly those 3; extras ignored |
| Budgets partially enforced | Only `retry` / `retries_used` in `runtime._validate_proposal` and force-complete |
| No real parallel | No threads/async; single loop |
| No nested foremen | Single `_launch_foreman` per job |
| Mocks only | `adapters/mocks.py`; no process spawn |

---

## Recommendations (analysis only — no implementation)

Priority for post-MVP hardening based on stress findings:

1. **Enforce or remove** `token`, `time_seconds`, `context` budget fields — silent fields invite false confidence.
2. **Cap** foreman proposal batch size and Mob `roles` length at admission.
3. **Reject** artifact overwrites or version by hash.
4. **Align** foreman `MEK_ASSIGN` with runtime assignment or stop admitting no-op proposals.
5. **Job queue** + session-level resource limits before real provider integration.
6. **Mek prerequisite checks** derived from `RoleContract.inputs` (e.g. developer requires `plan.md`).
7. **Fail-soft** proposal handling: collect rejections vs abort entire job on first bad proposal (foreman replan loop).

---

## Appendix: Key Code Anchors

| Concern | Location |
|---------|----------|
| Sequential Mek order | `runtime.py` → `_assign_and_run_meks` |
| Admission / contracts | `runtime.py` → `_validate_proposal`; `contracts.py` → `allows` |
| Budget (retry only) | `state.py` → `Budget`; `runtime.py` → `_validate_proposal`, force-complete |
| Mob create / spawn | `runtime.py` → `_execute` (`MOB_CREATE`, `MEK_SPAWN`) |
| Context to providers | `adapters/base.py` → `AdapterContext`; built in `_assign_and_run_meks` |
| Validation gate | `validation.py` → `validate_job_outputs` |
| Mock foreman proposal pattern | `adapters/mocks.py` → `_foreman` |
| Known limitations doc | `docs/KNOWN_LIMITATIONS.md` |

---

*End of report. No source files were modified.*

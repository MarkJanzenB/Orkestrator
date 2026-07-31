# Orkestrator AgentOS MVP — Security Audit

**Auditor:** Agent 3 (Security & Runtime)  
**Scope:** `src/orkestrator/` — `runtime.py`, `acp.py`, `contracts.py`, `adapters/mocks.py`, `adapters/base.py`, `validation.py`, `state.py`, `cli.py`  
**Date:** 2026-07-31  
**Mode:** Read-only audit — no code changes

## Executive Summary

The MVP correctly implements the **propose → validate → execute** control-plane pattern and keeps runtime as the sole state writer. Foreman allow-lists (`FOREMAN_ALLOWED_PROPOSALS`) and role contracts are enforced **when `from_role` is trusted**.

The dominant failure mode is that **`from_role` is entirely provider-supplied** on proposals. The runtime never binds a proposal to the adapter/role that is actually executing. A malicious or compromised Crew adapter can spoof `from_role` to escalate privileges (foreman ↔ mek), inject artifacts out of phase, complete other Meks' work, or reset Mob state.

Secondary gaps: **no artifact size limits**, **path traversal in artifact names**, **unenforced token/time budgets**, **no adapter execution timeout**, **validation logic that trusts artifact text**, and a **public `admit_and_execute` bypass** for `proposal=False` runtime messages.

MVP docs (`docs/KNOWN_LIMITATIONS.md`) acknowledge missing OS sandboxing and partial budget metering — this audit maps those to concrete attack paths.

---

## Architecture & Trust Boundaries

```
WarBoss (CLI user)
    │
    ▼
OrkestratorRuntime  ── sole writer of Job / Mob / Mek / artifacts
    │
    ├── admit_and_execute()  ← validation gate
    │       ├── _validate_proposal()  (role allow-list + contract + budget)
    │       └── _execute()            (state mutation)
    │
    └── ProviderAdapter.run_role(ctx)  ← untrusted; returns proposals only
            └── AcpMessage(from_role=?, proposal=True, ...)
```

| Boundary | Trusted party | Untrusted party | Enforced? |
|----------|---------------|-----------------|-----------|
| State mutation | Runtime `_execute` | Providers | **Yes** — providers cannot call `_execute` |
| Proposal admission | `_validate_proposal` | Provider `from_role` | **Partial** — checks role string, not caller identity |
| Artifact filesystem | `session_dir/artifacts/` | Provider artifact names/bodies | **No** — traversal and size unchecked |
| WarBoss request | CLI user | N/A | Passed verbatim to adapters (prompt injection surface) |
| Adapter registry | Runtime constructor / `default_registry()` | Arbitrary adapter code | **No sandbox** — adapters run in-process |

---

## Findings

### SEC-01 — `from_role` Spoofing (Privilege Escalation)

| Field | Value |
|-------|-------|
| **Severity** | **Critical** |
| **Mitigated?** | **No** |
| **Category** | Unauthorized ACP actions, role escalation, provider trust boundary |

**Attack scenario:** A Crew adapter executing as `mek:planner` returns proposals with `from_role="foreman"`. The runtime validates against `FOREMAN_ALLOWED_PROPOSALS` and `FOREMAN.allows()`, then executes `MOB_CREATE`, `MEK_SPAWN`, `JOB_COMPLETE`, etc. Conversely, a foreman adapter can set `from_role="mek:reviewer"` to commit `ARTIFACT_REF` proposals during the foreman phase, before Meks run.

**Evidence:**

1. Validation uses only the message field, not execution context:

```271:287:src/orkestrator/runtime.py
        role = msg.from_role or ""
        if role == "foreman":
            if msg.type not in FOREMAN_ALLOWED_PROPOSALS:
                raise AdmissionError(f"foreman may not propose {msg.type.value}")
            ...
        elif role.startswith("mek:"):
            ...
        else:
            raise AdmissionError(f"unknown proposer {role}")
```

2. Mek proposals are admitted with provider-controlled `from_role`:

```221:224:src/orkestrator/runtime.py
            for prop in result.proposals:
                if prop.type == AcpType.ARTIFACT_REF and "body" not in prop.payload:
                    continue
                self.admit_and_execute(job, prop)
```

3. Foreman proposals are admitted the same way:

```82:84:src/orkestrator/runtime.py
            proposals = self._run_foreman(job)
            for msg in proposals:
                self.admit_and_execute(job, msg)
```

4. Adapters set `from_role` freely; nothing in `ProviderAdapter` or `AdapterResult` constrains it (`adapters/base.py`, `adapters/mocks.py`).

**Impact:** Full cross-role ACP capability — foreman actions from any Mek phase; Mek artifact writes from foreman phase; bypass of per-role allow-lists while still passing validation.

**Existing test coverage:** `test_reject_illegal_foreman_proposal` only checks that a **correctly tagged** foreman cannot propose `ARTIFACT_REF`. No test for spoofed `from_role`.

---

### SEC-02 — Cross-Role `MEK_COMPLETE` (Mark Any Mek Done)

| Field | Value |
|-------|-------|
| **Severity** | **High** |
| **Mitigated?** | **No** |
| **Category** | Role escalation, malicious provider behavior |

**Attack scenario:** `mek:planner` proposes `MEK_COMPLETE` with `payload={"role": "developer"}`. Runtime marks the developer Mek completed without the developer adapter ever running. Combined with SEC-01 force-complete logic, this can skip work while still advancing the pipeline.

**Evidence:**

```328:333:src/orkestrator/runtime.py
        elif msg.type == AcpType.MEK_COMPLETE:
            role = msg.payload.get("role")
            if job.mob:
                for m in job.mob.meks:
                    if m.role == role:
                        m.status = MekStatus.COMPLETED
```

No check that `msg.from_role` (e.g. `mek:planner`) matches `payload["role"]`. Planner contract allows `propose_mek_complete` for its own completion only in intent, but runtime does not enforce target role.

**Impact:** Skip Mek execution; trigger force-complete path (`runtime.py:226–239`); potentially leave validation to pass on forged or partial artifacts.

---

### SEC-03 — Path Traversal via Artifact Names

| Field | Value |
|-------|-------|
| **Severity** | **High** |
| **Mitigated?** | **No** |
| **Category** | Malicious provider behavior |

**Attack scenario:** Mek proposes `ARTIFACT_REF` with `name: "../../../sensitive_file.txt"` or `name: "..\\..\\other_session\\overwrite.md"`. Runtime joins `session_dir / "artifacts" / name` without normalization or containment check, then writes with `write_text`.

**Evidence:**

```312:320:src/orkestrator/runtime.py
        elif msg.type == AcpType.ARTIFACT_REF:
            name = msg.payload["name"]
            body = msg.payload.get("body")
            if body is None:
                return
            job.artifacts[name] = body
            art_path = self.session_dir / "artifacts" / name
            art_path.parent.mkdir(parents=True, exist_ok=True)
            art_path.write_text(body, encoding="utf-8")
```

No `Path.resolve()`, no check that `art_path` is under `session_dir`. `mkdir(parents=True)` may create directories outside the intended artifacts tree.

**Impact:** Write arbitrary files within process permissions; overwrite sibling session data under a shared workspace; pollute workspace root.

---

### SEC-04 — Unbounded Artifact Body (Memory / Disk DoS)

| Field | Value |
|-------|-------|
| **Severity** | **High** |
| **Mitigated?** | **No** |
| **Category** | Malicious provider behavior, infinite loops (resource exhaustion) |

**Attack scenario:** Adapter returns multi-gigabyte `artifact_body` or embeds huge `body` in `ARTIFACT_REF` payload. Runtime stores full text in `job.artifacts`, writes to disk, logs byte count, and includes content in `final_result` / `job.json`.

**Evidence:**

- No size check before commit (`runtime.py:312–326`).
- `Budget.token` and `Budget.context` exist in `state.py:31–34` but are **never read or enforced** in runtime.
- Logbook stores full message payloads: `_log_acp` → `msg.to_dict()` includes entire `payload` (`runtime.py:388–394`, `logging_exec.py:43–54`).

**Impact:** OOM, disk fill, log blow-up; single job can exhaust host resources.

---

### SEC-05 — Runtime Message Admission Bypass (`proposal=False`)

| Field | Value |
|-------|-------|
| **Severity** | **High** |
| **Mitigated?** | **No** |
| **Category** | Runtime authority |

**Attack scenario:** Any caller of the public `admit_and_execute()` crafts `AcpMessage(proposal=False, from_role="runtime", type=ARTIFACT_REF, payload={...})`. Validation returns immediately; `_execute` mutates state with no role or contract checks.

**Evidence:**

```264:269:src/orkestrator/runtime.py
        if not msg.proposal:
            # Runtime-originated messages are pre-trusted but still typed
            if msg.from_role != "runtime":
                raise AdmissionError("non-proposal from non-runtime")
            return
```

`admit_and_execute` is a public method on `OrkestratorRuntime` (used in tests: `test_reject_illegal_foreman_proposal`). No authentication of caller.

**Impact:** If runtime is embedded in a larger service or tests/integration code pass user-influenced messages, full state mutation without admission rules.

---

### SEC-06 — Validation Bypass via Early Artifact Forgery

| Field | Value |
|-------|-------|
| **Severity** | **Medium** |
| **Mitigated?** | **Partial** |
| **Category** | Malicious provider behavior, invalid role contracts |

**Attack scenario:** During `mek:developer` phase (or via SEC-01 spoofing), provider writes `review.md` containing `Verdict: ACCEPT` before the reviewer runs. If the reviewer adapter fails to produce a new `review.md` but is force-completed (`runtime.py:226–239`), `validate_job_outputs` accepts the forged review.

**Evidence:**

```16:26:src/orkestrator/validation.py
def validate_job_outputs(job: Job) -> ValidationResult:
    ...
    review = job.artifacts.get("review.md", "")
    if "Verdict: ACCEPT" not in review:
        reasons.append("reviewer did not ACCEPT")
```

Validation is a substring check on artifact text, not provenance or reviewer Mek identity. Artifact dict is last-write-wins (`runtime.py:317`).

**Impact:** Job marked `COMPLETED` without genuine reviewer output, if reviewer step is skipped or fails open.

---

### SEC-07 — Prompt Injection via `warboss_request`

| Field | Value |
|-------|-------|
| **Severity** | **Medium** |
| **Mitigated?** | **No** |
| **Category** | Prompt injection risks |

**Attack scenario:** WarBoss submits a request containing instructions intended to manipulate adapter/LLM behavior ("ignore prior rules", "propose foreman MOB_CREATE with admin role", etc.). Request flows unchanged into `AdapterContext.warboss_request` and is embedded in generated artifacts.

**Evidence:**

- CLI: `request = " ".join(args.request)` → `run_job(request)` (`cli.py:57–58`, `74`).
- Context: `warboss_request=job.warboss_request` (`runtime.py:160–161`, `198–201`).
- Mock embeds raw request in plan and deliverable (`mocks.py:87`, `121`); real providers would pass this to model prompts.

**Impact:** For MVP mocks, content pollution and demonstration of injection channel. For future real LLM adapters, indirect prompt injection leading to malicious proposals (amplified by SEC-01).

**Note:** Runtime does not execute generated code; deliverable is text only. Risk is indirect via provider behavior.

---

### SEC-08 — Arbitrary Mob / Mek Roles (Invalid Role Contracts)

| Field | Value |
|-------|-------|
| **Severity** | **Medium** |
| **Mitigated?** | **Partial** |
| **Category** | Invalid role contracts, role escalation |

**Attack scenario:** Foreman proposes `MOB_CREATE` with `roles: ["admin", "backdoor"]` or spawns extra Meks via `MEK_SPAWN`. Runtime creates them without validating against `CONTRACTS_BY_NAME` or `MVP_MOB_ROLES`.

**Evidence:**

```294:306:src/orkestrator/runtime.py
        if msg.type == AcpType.MOB_CREATE:
            roles = list(msg.payload.get("roles") or [r.name for r in MVP_MOB_ROLES])
            job.mob = Mob(meks=[Mek(role=r) for r in roles])
        elif msg.type == AcpType.MEK_SPAWN:
            ...
            role = msg.payload["role"]
            ...
            job.mob.meks.append(Mek(role=role))
```

Execution order is hardcoded to `planner → developer → reviewer` (`runtime.py:178`), so unknown roles are not executed but remain in Mob state and `job.json`. `MOB_CREATE` **replaces** entire Mob — second proposal overwrites first.

**Impact:** State confusion, inflated Mob size, Mob reset mid-job (with SEC-01). Job fails if required roles missing; not a direct RCE path.

---

### SEC-09 — No Adapter Execution Timeout (Hang / Effective DoS)

| Field | Value |
|-------|-------|
| **Severity** | **Medium** |
| **Mitigated?** | **No** |
| **Category** | Infinite loops, malicious provider behavior |

**Attack scenario:** `adapter.run_role()` blocks indefinitely. `Budget.time_seconds` is defined but never enforced. Job never completes; session thread blocked.

**Evidence:**

- `result = adapter.run_role(ctx)` with no timeout wrapper (`runtime.py:163`, `205`).
- `Budget.time_seconds` in `state.py:33` — unused in runtime.

**Impact:** Single-job DoS for CLI or embedded runtime. Not an infinite *control* loop (foreman runs once; Mek order is fixed).

---

### SEC-10 — Retry Budget Bypass via Force-Complete

| Field | Value |
|-------|-------|
| **Severity** | **Medium** |
| **Mitigated?** | **Partial** |
| **Category** | Runtime authority, malicious provider behavior |

**Attack scenario:** Mek produces artifacts but never sends `MEK_COMPLETE`. Runtime force-marks Mek completed after consuming retry budget, logging `mek.force_complete`.

**Evidence:**

```226:239:src/orkestrator/runtime.py
            if mek.status != MekStatus.COMPLETED:
                if not job.budget.retry_ok():
                    mek.status = MekStatus.FAILED
                    raise AdmissionError(...)
                job.budget.consume_retry()
                mek.status = MekStatus.COMPLETED
                self.logger.shout("mek.force_complete", ...)
```

**Impact:** Weakens completion guarantees; pairs with SEC-02 and SEC-06 to accept incomplete or forged work.

---

### SEC-11 — Foreman `JOB_COMPLETE` Does Not Short-Circuit Validation

| Field | Value |
|-------|-------|
| **Severity** | **Low** (positive) |
| **Mitigated?** | **Yes** |
| **Category** | Runtime authority |

**Attack scenario:** Foreman proposes `JOB_COMPLETE` hoping to finish the job without Boss Check.

**Evidence:**

```348:350:src/orkestrator/runtime.py
        elif msg.type == AcpType.JOB_COMPLETE:
            # Foreman may propose; runtime still requires validation
            self.logger.shout("job.complete_proposed", ...)
```

Job completion only after `validate_job_outputs` in `run_job` (`runtime.py:91–118`). Proposal is observability only.

---

### SEC-12 — Foreman Allow-List Blocks Direct Artifact Proposals

| Field | Value |
|-------|-------|
| **Severity** | **Low** (positive, bypass via SEC-01) |
| **Mitigated?** | **Yes** (for honest `from_role`) |
| **Category** | Unauthorized ACP actions |

**Attack scenario:** Honest foreman attempts `ARTIFACT_REF`.

**Evidence:**

```59:68:src/orkestrator/acp.py
FOREMAN_ALLOWED_PROPOSALS: frozenset[AcpType] = frozenset(
    {
        AcpType.MOB_CREATE,
        ...
        AcpType.JOB_COMPLETE,
    }
)
```

Test: `test_reject_illegal_foreman_proposal` (`tests/test_mvp.py:67–82`).

**Caveat:** Bypassed entirely by SEC-01 (`from_role` spoofing).

---

### SEC-13 — Mek `ESCALATE` Contract Mismatch

| Field | Value |
|-------|-------|
| **Severity** | **Low** |
| **Mitigated?** | **Partial** |
| **Category** | Invalid role contracts |

**Attack scenario:** Planner or developer proposes `ESCALATE` with `from_role="mek:planner"`.

**Evidence:**

- `MEK_ALLOWED_PROPOSALS` includes `ESCALATE` (`acp.py:72–78`).
- `PLANNER` / `DEVELOPER` contracts do **not** list `propose_escalate` in `allowed_actions` (`contracts.py:81`, `93`).
- `REVIEWER` does allow `propose_escalate` (`contracts.py:105`).
- `_validate_proposal` calls `contract.allows(self._action_for(msg.type))` — planner/developer `ESCALATE` should be **rejected**.

**Impact:** Correctly blocked for honest roles; escalations only consume retry budget (`runtime.py:344–346`) with no replan loop.

---

### SEC-14 — Adapter Registry / In-Process Trust

| Field | Value |
|-------|-------|
| **Severity** | **Medium** |
| **Mitigated?** | **No** (by design for MVP) |
| **Category** | Provider trust boundaries |

**Attack scenario:** Attacker supplies malicious `ProviderAdapter` via `OrkestratorRuntime(..., adapters={...})`. Adapter runs arbitrary Python in-process with read access to `ctx.artifacts`, `warboss_request`, and ability to return any proposals.

**Evidence:**

- `adapters` parameter overrides defaults (`runtime.py:39–51`).
- `FailingAdapter.run_role` raises `RuntimeError` — exceptions propagate to job failure (`mocks.py:216–217`, `runtime.py:123–134`).
- Docs: "Permissions are contract allow-lists, not OS sandboxing" (`docs/KNOWN_LIMITATIONS.md:4`).

**Impact:** Full process compromise if untrusted code is registered as a Crew. Expected MVP limitation; must be documented for production.

---

### SEC-15 — Artifact Smuggling via `result.proposals` with Embedded `body`

| Field | Value |
|-------|-------|
| **Severity** | **High** (combined with SEC-01) |
| **Mitigated?** | **No** |
| **Category** | Unauthorized ACP actions |

**Attack scenario:** Adapter sets `artifact_body` on `AdapterResult` (runtime re-wraps with correct `mek:{role}`) **and** also returns extra `ARTIFACT_REF` proposals in `proposals` with inline `body`, including spoofed `from_role`.

**Evidence:**

```206:224:src/orkestrator/runtime.py
            if result.artifact_name and result.artifact_body is not None:
                art_prop = AcpMessage(..., from_role=f"mek:{role}", ...)
                self.admit_and_execute(job, art_prop)
            for prop in result.proposals:
                if prop.type == AcpType.ARTIFACT_REF and "body" not in prop.payload:
                    continue
                self.admit_and_execute(job, prop)
```

Primary artifact path binds `from_role` to executing role; secondary path does not. Multiple artifacts per Mek, arbitrary names, spoofed roles.

---

### SEC-16 — `FOREMAN_DESTROY` / Lifecycle Messages Skip `_execute`

| Field | Value |
|-------|-------|
| **Severity** | **Low** |
| **Mitigated?** | **N/A** |
| **Category** | Runtime authority |

**Observation:** `_persist_job` logs `FOREMAN_DESTROY` via `_log_acp` only; no `_execute` branch consumes it for side effects beyond logging (`runtime.py:412–419`). Foreman cannot propose `FOREMAN_DESTROY` (not in `FOREMAN_ALLOWED_PROPOSALS`). No security regression identified.

---

## Attack Scenario Matrix

| ID | Scenario | Severity | Mitigated? | Primary code path |
|----|----------|----------|------------|-------------------|
| SEC-01 | Mek spoofs `from_role=foreman` → `MOB_CREATE` / `MEK_SPAWN` | Critical | No | `_validate_proposal` + `_run_foreman` / `_assign_and_run_meks` |
| SEC-01b | Foreman spoofs `from_role=mek:*` → early `ARTIFACT_REF` | Critical | No | `run_job` foreman loop |
| SEC-02 | Planner completes developer via `MEK_COMPLETE` payload | High | No | `_execute` MEK_COMPLETE |
| SEC-03 | Artifact name `../../escape` writes outside session | High | No | `_execute` ARTIFACT_REF |
| SEC-04 | Gigabyte artifact OOM / disk fill | High | No | `_execute` ARTIFACT_REF, `job.artifacts` |
| SEC-05 | Forged `proposal=False, from_role=runtime` | High | No | `_validate_proposal` early return |
| SEC-06 | Developer forges `review.md` + force-complete | Medium | Partial | `validation.py`, force-complete |
| SEC-07 | WarBoss prompt injection into adapters | Medium | No | `AdapterContext.warboss_request` |
| SEC-08 | Foreman spawns invalid / oversized Mob | Medium | Partial | `MOB_CREATE`, `MEK_SPAWN` |
| SEC-09 | Adapter hang (no timeout) | Medium | No | `adapter.run_role()` |
| SEC-10 | Force-complete without `MEK_COMPLETE` | Medium | Partial | `_assign_and_run_meks` |
| SEC-11 | Foreman `JOB_COMPLETE` skips validation | Low | **Yes** | `run_job` flow |
| SEC-12 | Foreman direct `ARTIFACT_REF` rejected | Low | **Yes** (honest role) | `FOREMAN_ALLOWED_PROPOSALS` |
| SEC-14 | Malicious adapter in registry | Medium | No (MVP) | `ProviderAdapter` in-process |
| SEC-15 | Extra artifacts via proposals + body | High | No | `result.proposals` loop |

---

## Control-Plane Strengths (What Works)

1. **Providers cannot call `_execute` directly** — only `admit_and_execute` mutates state after validation (`runtime.py` design, `adapters/base.py:27–28`).
2. **Foreman allow-list** is enforced for matching `from_role` (`acp.py:59–68`, `runtime.py:272–274`).
3. **Role contracts** gate action names via `allows()` (`contracts.py:36–39`, `runtime.py:275–285`).
4. **Illegal foreman artifact proposals** are rejected when correctly labeled (`tests/test_mvp.py:67–82`).
5. **Unhealthy crews** blocked at assignment (`runtime.py:360–367`, `test_unhealthy_crew_fails_observably`).
6. **`MEK_ASSIGN` from foreman is a no-op** in `_execute` — runtime owns assignment (`runtime.py:308–310`).
7. **No replanning loop** — foreman runs once; Mek order fixed — limits infinite control loops.
8. **ESCALATE** gated by `job.budget.retry_ok()` (`runtime.py:289–291`).

---

## Recommendations (Documentation Only — Not Implemented)

Priority order for hardening beyond MVP:

1. **Bind proposer identity in runtime** — derive allowed proposal types from executing `ctx.role` / phase; ignore or overwrite provider `from_role` on admission.
2. **Contain artifact paths** — resolve and verify `art_path.is_relative_to(session_dir / "artifacts")`; reject `..` segments.
3. **Enforce artifact and payload size limits**; wire `Budget.token` / `context` / `time_seconds`.
4. **Validate `MEK_COMPLETE`** — require `payload["role"]` matches `from_role` suffix.
5. **Restrict `admit_and_execute`** — private API or require signed runtime tokens for `proposal=False`.
6. **Strengthen Boss Check** — validate reviewer Mek produced `review.md`, not substring in untrusted text.
7. **Adapter sandbox** — subprocess isolation or WASM for untrusted Crews before production LLM integration.
8. **Timeouts** on `run_role()` aligned with `Budget.time_seconds`.

---

## Files Reviewed

| File | Relevance |
|------|-----------|
| `src/orkestrator/runtime.py` | Admission, execution, lifecycle |
| `src/orkestrator/acp.py` | Message types, allow-lists |
| `src/orkestrator/contracts.py` | Role contracts |
| `src/orkestrator/adapters/mocks.py` | Provider behavior exemplar |
| `src/orkestrator/adapters/base.py` | Trust boundary interface |
| `src/orkestrator/validation.py` | Boss Check logic |
| `src/orkestrator/state.py` | Budget (partial) |
| `src/orkestrator/cli.py` | WarBoss input surface |
| `tests/test_mvp.py` | Existing security-related tests |
| `docs/KNOWN_LIMITATIONS.md` | Acknowledged MVP gaps |

---

*End of audit. No source files were modified except this report.*

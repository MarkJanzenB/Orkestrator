"""Orkestrator runtime — deterministic control plane (EC-HARDENING-02).

Owns: lifecycle, state, logging, ACP admission, budgets, sessions, errors.
Providers propose only. Runtime validates and executes.
Findings: SEC-01/02/03/04/05, ST-01/02/03/04/05/08/09, MS-01/02/03; ADR-VAL-01.
"""

from __future__ import annotations

import json
import time
from pathlib import Path
from typing import Any, Callable
from uuid import uuid4

from orkestrator.acp import (
    FOREMAN_ALLOWED_PROPOSALS,
    MEK_ALLOWED_PROPOSALS,
    AcpMessage,
    AcpType,
)
from orkestrator.adapters.base import AdapterContext, ProviderAdapter
from orkestrator.adapters.registry import default_registry
from orkestrator.artifacts import ArtifactPathError, safe_artifact_path
from orkestrator.contracts import CONTRACTS_BY_NAME, FOREMAN, MVP_MOB_ROLES
from orkestrator.limits import MAX_ARTIFACT_BYTES, MAX_FOREMAN_PROPOSALS, REQUIRED_MOB_ROLES
from orkestrator.logging_exec import ExecutionLogger, utcnow
from orkestrator.skin import skin
from orkestrator.state import Job, JobStatus, Mek, MekStatus, Mob
from orkestrator.audit import (
    build_audit_export,
    export_job_audit,
    find_job_snapshot,
    load_job_snapshot,
)
from orkestrator.validation import validate_job_outputs
from orkestrator.validation.admit import validate_admission
from orkestrator.validation.framework import ValidationResult
from orkestrator.validation.schema import schema_issues_as_admission_error


class AdmissionError(Exception):
    """ACP proposal rejected by runtime."""


class CancellationError(Exception):
    """Cooperative cancel reached a safe phase boundary (ALPHA-008)."""

    def __init__(self, stage: str, reason: str) -> None:
        self.stage = stage
        self.reason = reason
        super().__init__(f"cancelled at {stage}: {reason}")


_TERMINAL = frozenset(
    {
        JobStatus.COMPLETED,
        JobStatus.FAILED,
        JobStatus.CANCELLED,
        JobStatus.SHUTDOWN,
    }
)


class OrkestratorRuntime:
    def __init__(
        self,
        workspace: Path,
        adapters: dict[str, ProviderAdapter] | None = None,
        *,
        foreman_crew: str = "mock-alpha",
        role_crew_map: dict[str, str] | None = None,
        on_skin: Callable[[str], None] | None = None,
    ) -> None:
        self.workspace = Path(workspace)
        self.workspace.mkdir(parents=True, exist_ok=True)
        self.session_id = str(uuid4())
        self.session_dir = self.workspace / "sessions" / self.session_id
        self.session_dir.mkdir(parents=True, exist_ok=True)
        (self.session_dir / "jobs").mkdir(parents=True, exist_ok=True)
        (self.session_dir / "artifacts").mkdir(parents=True, exist_ok=True)
        self.logger = ExecutionLogger(self.session_dir / "logbook")
        self.adapters = adapters or default_registry()
        self.foreman_crew = foreman_crew
        self.role_crew_map = role_crew_map or {
            "planner": "mock-alpha",
            "developer": "mock-beta",
            "reviewer": "mock-alpha",
        }
        self.on_skin = on_skin or (lambda _s: None)
        self._jobs: dict[str, Job] = {}
        self._active_job_id: str | None = None
        self._pending_cancel_reason: str | None = None
        self.logger.shout("session.start", "runtime boot", data={"session_id": self.session_id})
        self.on_skin(skin("boot"))

    def list_crews(self) -> list[dict[str, Any]]:
        return [
            {
                "name": a.name,
                "capabilities": list(a.capabilities),
                "healthy": a.health(),
            }
            for a in self.adapters.values()
        ]

    def export_audit(self, job: Job | str) -> dict[str, Any]:
        """Build a redacted audit pack from an in-memory Job or persisted job id/path."""
        if isinstance(job, Job):
            return export_job_audit(job)
        sid = str(job)
        local = self.session_dir / "jobs" / f"{sid}.json"
        if not sid.endswith(".json") and local.is_file():
            return build_audit_export(load_job_snapshot(local))
        path = find_job_snapshot(self.workspace, sid)
        return build_audit_export(load_job_snapshot(path))

    def _timeline(
        self,
        job: Job,
        *,
        stage: str,
        event: str,
        outcome: str | None = None,
    ) -> None:
        """Append a Job timeline entry and mirror it into the existing logbook."""
        entry: dict[str, Any] = {
            "ts": utcnow(),
            "stage": stage,
            "event": event,
        }
        if outcome is not None:
            entry["outcome"] = outcome
        job.timeline.append(entry)
        self.logger.shout("job.timeline", event, job_id=job.id, data=entry)

    def request_cancel(self, job_id: str | None = None, reason: str = "user") -> bool:
        """Ask the Job to stop at the next phase boundary. Cooperative only (no kill)."""
        jid = job_id or self._active_job_id
        if jid is None:
            self._pending_cancel_reason = reason
            return True
        job = self._jobs.get(jid)
        if job is None or job.status in _TERMINAL:
            return False
        if job.cancel_requested:
            return True
        job.cancel_requested = True
        job.cancel_reason = reason
        job.status = JobStatus.CANCELLING
        self.logger.shout(
            "job.cancel",
            "cancellation requested",
            job_id=job.id,
            data={
                "reason": reason,
                "status": job.status.value,
                "retries_used": job.budget.retries_used,
            },
        )
        self._timeline(job, stage="cancel", event="cancel.requested", outcome=reason)
        return True

    def _adapter_extras(self, job: Job) -> dict[str, Any]:
        return {
            "replan_cycle": job.budget.retries_used,
            "cancel_requested": job.cancel_requested,
        }

    def _raise_if_cancelled(self, job: Job, stage: str) -> None:
        if job.cancel_requested:
            job.cancel_stage = stage
            raise CancellationError(stage, job.cancel_reason or "user")

    def run_job(self, warboss_request: str) -> Job:
        job = Job(warboss_request=warboss_request)
        job.started_monotonic = time.monotonic()
        self._jobs[job.id] = job
        self._active_job_id = job.id
        pending = self._pending_cancel_reason
        self._pending_cancel_reason = None
        self._timeline(job, stage="job", event="job.created")
        if pending is not None:
            self.request_cancel(job.id, pending)
        self.logger.shout("job.create", "WarBoss request accepted", job_id=job.id, data=job.to_dict())
        self.on_skin(skin("job_start"))

        try:
            self._raise_if_cancelled(job, "pre_foreman")
            self._launch_foreman(job)
            self._raise_if_cancelled(job, "pre_foreman_run")
            proposals = self._run_foreman(job)
            self._check_time_budget(job)
            self._raise_if_cancelled(job, "post_foreman")
            if len(proposals) > MAX_FOREMAN_PROPOSALS:
                raise AdmissionError(
                    f"foreman proposal cap exceeded ({len(proposals)} > {MAX_FOREMAN_PROPOSALS})"
                )
            for msg in proposals:
                self.admit_proposal(job, msg, expected_role="foreman")

            if job.mob is None:
                raise AdmissionError("Foreman never proposed a Mob that was admitted")
            self._assert_mvp_mob(job)

            # XC-1.0 target: bounded REVISE → Foreman replan under Budget.retry (ALPHA-007)
            while True:
                self._raise_if_cancelled(job, "pre_mek_cycle")
                self._assign_and_run_meks(job)
                self._raise_if_cancelled(job, "pre_validate")

                job.status = JobStatus.WAITING_REVIEW
                self.on_skin(skin("validate"))
                result = validate_job_outputs(job)
                job.validation_passed = result.ok
                if result.ok:
                    boss_outcome = "pass"
                elif self._should_replan(job, result):
                    boss_outcome = "revise"
                else:
                    boss_outcome = "fail"
                self._timeline(
                    job,
                    stage="boss_check",
                    event="boss_check",
                    outcome=boss_outcome,
                )
                self.logger.shout(
                    "validate.result",
                    "validation finished",
                    job_id=job.id,
                    data={
                        "ok": result.ok,
                        "reasons": result.reasons,
                        "issues": result.to_dict()["issues"],
                        "stage": result.stage,
                        "retries_used": job.budget.retries_used,
                    },
                )
                self._runtime_commit(
                    job,
                    AcpMessage(
                        type=AcpType.VALIDATE_RESULT,
                        job_id=job.id,
                        from_role="runtime",
                        proposal=False,
                        payload={
                            "ok": result.ok,
                            "reasons": result.reasons,
                            "issues": result.to_dict()["issues"],
                        },
                    ),
                )

                if result.ok:
                    job.status = JobStatus.COMPLETED
                    job.final_result = self._compose_result(job)
                    self._timeline(job, stage="job", event="job.completed", outcome="ok")
                    self.on_skin(skin("ok"))
                    break

                if self._should_replan(job, result) and job.budget.retry_ok():
                    self._raise_if_cancelled(job, "pre_replan")
                    job.budget.consume_retry()
                    self._prepare_replan(job, result)
                    continue

                job.status = JobStatus.FAILED
                job.error = "; ".join(result.reasons)
                self._timeline(job, stage="job", event="job.failed", outcome="boss_check")
                self.on_skin(skin("bad", reason=job.error))
                break

            self._finalize_job(job)
            return job
        except CancellationError as exc:
            job.status = JobStatus.CANCELLED
            job.cancel_stage = exc.stage
            job.cancel_reason = exc.reason
            job.error = str(exc)
            job.validation_passed = False
            job.final_result = None
            self._mark_incomplete_meks_failed(job)
            self._timeline(
                job,
                stage=exc.stage,
                event="job.cancelled",
                outcome=exc.reason,
            )
            self.logger.shout(
                "job.cancelled",
                "job cancelled",
                job_id=job.id,
                data={
                    "reason": exc.reason,
                    "stage": exc.stage,
                    "retries_used": job.budget.retries_used,
                    "status": job.status.value,
                },
            )
            self.on_skin(skin("bad", reason=str(exc)))
            self._finalize_job(job)
            return job
        except Exception as exc:  # noqa: BLE001
            job.status = JobStatus.FAILED
            job.error = str(exc)
            self._mark_incomplete_meks_failed(job)
            self._timeline(job, stage="job", event="job.failed", outcome="error")
            self.logger.shout(
                "job.fail",
                "job failed",
                job_id=job.id,
                data={"error": str(exc)},
            )
            self.on_skin(skin("bad", reason=str(exc)))
            self._finalize_job(job)
            return job
        finally:
            if self._active_job_id == job.id:
                self._active_job_id = None

    def shutdown(self) -> None:
        self.logger.shout("session.shutdown", "clean shutdown", data={"session_id": self.session_id})
        self.on_skin(skin("shutdown"))
        # Optional deterministic GC at lifecycle end (off by default; never touches this session)
        try:
            from orkestrator.retention import load_policy, run_gc

            pol = load_policy(self.workspace)
            if pol.gc_on_shutdown:
                run_gc(
                    self.workspace,
                    dry_run=False,
                    protect_session_ids={self.session_id},
                )
        except (OSError, ValueError, json.JSONDecodeError):
            pass

    # --- Foreman ---

    def _launch_foreman(self, job: Job) -> None:
        adapter = self._require_crew(self.foreman_crew, need_cap="foreman")
        job.foreman_crew = adapter.name
        job.status = JobStatus.PLANNED
        msg = AcpMessage(
            type=AcpType.FOREMAN_LAUNCH,
            job_id=job.id,
            from_role="runtime",
            proposal=False,
            payload={"crew": adapter.name},
        )
        self._log_acp(msg, admitted=True)
        self.logger.shout(
            "foreman.launch",
            "foreman launched",
            job_id=job.id,
            data={"crew": adapter.name},
        )
        self.on_skin(skin("foreman_up", crew=adapter.name))

    def _run_foreman(self, job: Job) -> list[AcpMessage]:
        adapter = self.adapters[job.foreman_crew or self.foreman_crew]
        self._timeline(job, stage="foreman", event="foreman.start")
        ctx = AdapterContext(
            job_id=job.id,
            role=FOREMAN,
            warboss_request=job.warboss_request,
            available_crews=tuple(self.adapters.keys()),
            extras=self._adapter_extras(job),
        )
        result = adapter.run_role(ctx)
        self._timeline(
            job,
            stage="foreman",
            event="foreman.end",
            outcome="ok",
        )
        self.logger.shout(
            "foreman.result",
            result.notes or "foreman returned",
            job_id=job.id,
            data={"proposal_count": len(result.proposals)},
        )
        return result.proposals

    def _should_replan(self, job: Job, result: ValidationResult) -> bool:
        """True only for REVISE verdicts — other Boss Check failures stay fail-closed."""
        if job.reviewer_verdict == "REVISE":
            return True
        if any(i.code == "SEM_VERDICT_REVISE" for i in result.issues):
            return True
        if job.reviewer_verdict is None:
            review = job.artifacts.get("review.md", "")
            if "Verdict: REVISE" in review:
                return True
        return False

    def _prepare_replan(self, job: Job, result: ValidationResult) -> None:
        """Clear Mob work product and ask Foreman again (no second mob.create)."""
        self._timeline(
            job,
            stage="replan",
            event="revise",
            outcome="replan",
        )
        self.logger.shout(
            "job.replan",
            "REVISE → bounded Foreman replan",
            job_id=job.id,
            data={
                "retries_used": job.budget.retries_used,
                "retry_budget": job.budget.retry,
                "reasons": list(result.reasons),
            },
        )
        job.artifacts.clear()
        job.reviewer_verdict = None
        job.validation_passed = None
        job.error = None
        job.final_result = None
        if job.mob is not None:
            for m in job.mob.meks:
                m.status = MekStatus.PROPOSED
                m.artifact_names.clear()
                m.crew = None

        self._check_time_budget(job)
        self._raise_if_cancelled(job, "pre_replan_foreman")
        proposals = self._run_foreman(job)
        # Mob already exists — skip mob.create; MEK_SPAWN is idempotent for existing roles
        proposals = [p for p in proposals if p.type != AcpType.MOB_CREATE]
        if len(proposals) > MAX_FOREMAN_PROPOSALS:
            raise AdmissionError(
                f"foreman proposal cap exceeded ({len(proposals)} > {MAX_FOREMAN_PROPOSALS})"
            )
        for msg in proposals:
            self.admit_proposal(job, msg, expected_role="foreman")
        self._assert_mvp_mob(job)
        self._raise_if_cancelled(job, "post_replan_foreman")

    # --- Mek execution ---

    def _assign_and_run_meks(self, job: Job) -> None:
        assert job.mob is not None
        if not job.cancel_requested:
            job.status = JobStatus.EXECUTING
        order = ["planner", "developer", "reviewer"]
        by_role = {m.role: m for m in job.mob.meks}
        for role in order:
            self._raise_if_cancelled(job, f"pre_mek_{role}")
            mek = by_role.get(role)
            if mek is None:
                raise AdmissionError(f"missing mek role {role}")
            crew_name = self.role_crew_map.get(role) or self.foreman_crew
            adapter = self._require_crew(crew_name, need_cap=self._cap_for_role(role))
            mek.crew = adapter.name
            mek.status = MekStatus.ASSIGNED
            assign = AcpMessage(
                type=AcpType.MEK_ASSIGN,
                job_id=job.id,
                from_role="runtime",
                proposal=False,
                payload={"mek_id": mek.id, "role": role, "crew": adapter.name},
            )
            self._runtime_commit(job, assign)
            self.on_skin(skin("mek_work", role=role, crew=adapter.name))

            mek.status = MekStatus.EXECUTING
            self._timeline(job, stage=role, event=f"{role}.start")
            ctx = AdapterContext(
                job_id=job.id,
                role=CONTRACTS_BY_NAME[role],
                warboss_request=job.warboss_request,
                artifacts=dict(job.artifacts),
                available_crews=tuple(self.adapters.keys()),
                extras=self._adapter_extras(job),
            )
            result = adapter.run_role(ctx)
            self._timeline(job, stage=role, event=f"{role}.end", outcome="ok")
            self._check_time_budget(job)
            # Fail closed: discard in-flight proposals if cancel arrived during the call
            self._raise_if_cancelled(job, f"post_mek_{role}")
            expected = f"mek:{role}"
            if result.artifact_name and result.artifact_body is not None:
                art_prop = AcpMessage(
                    type=AcpType.ARTIFACT_REF,
                    job_id=job.id,
                    from_role=expected,
                    proposal=True,
                    payload={
                        "name": result.artifact_name,
                        "body": result.artifact_body,
                    },
                )
                self.admit_proposal(job, art_prop, expected_role=expected)
                mek.artifact_names.append(result.artifact_name)

            for prop in result.proposals:
                if prop.type == AcpType.ARTIFACT_REF and "body" not in prop.payload:
                    continue
                self.admit_proposal(job, prop, expected_role=expected)

            if mek.status != MekStatus.COMPLETED:
                mek.status = MekStatus.FAILED
                raise AdmissionError(f"mek {role} did not propose mek.complete")

    # --- ACP admission (ADR-SEC-01) ---

    def admit_proposal(self, job: Job, msg: AcpMessage, *, expected_role: str) -> None:
        """Admit an untrusted provider proposal. Binds identity to expected_role."""
        if not expected_role or not str(expected_role).strip():
            raise AdmissionError("expected_role required (ADR-SEC-01)")
        if not msg.proposal:
            raise AdmissionError("admit_proposal requires proposal=True")
        bound = AcpMessage(
            type=msg.type,
            payload=dict(msg.payload),
            id=msg.id,
            job_id=job.id if msg.job_id is None else msg.job_id,
            from_role=expected_role,
            proposal=True,
        )
        # EC-001B: structured schema + role semantic gates (fail closed)
        framework = validate_admission(job, bound, expected_role=expected_role)
        if not framework.ok:
            reason = schema_issues_as_admission_error(framework)
            self._log_acp(bound, admitted=False, reason=reason)
            self.on_skin(skin("propose_reject", reason=reason))
            raise AdmissionError(reason)
        try:
            self._validate_proposal(job, bound)
        except AdmissionError as exc:
            self._log_acp(bound, admitted=False, reason=str(exc))
            self.on_skin(skin("propose_reject", reason=str(exc)))
            raise
        self._log_acp(bound, admitted=True)
        self._execute(job, bound)

    def _runtime_commit(self, job: Job, msg: AcpMessage) -> None:
        """Kernel-only commit path. Providers must never call this."""
        if msg.proposal:
            raise AdmissionError("runtime commit cannot be a proposal")
        if msg.from_role != "runtime":
            raise AdmissionError("runtime commit requires from_role=runtime")
        if msg.job_id is None:
            msg = AcpMessage(
                type=msg.type,
                payload=msg.payload,
                id=msg.id,
                job_id=job.id,
                from_role="runtime",
                proposal=False,
            )
        self._log_acp(msg, admitted=True)
        self._execute(job, msg)

    def admit_and_execute(self, job: Job, msg: AcpMessage, *, expected_role: str | None = None) -> None:
        """Backward-compatible entry: proposals need expected_role; runtime msgs rejected."""
        if msg.proposal:
            if not expected_role:
                raise AdmissionError("expected_role required for proposals (ADR-SEC-01)")
            self.admit_proposal(job, msg, expected_role=expected_role)
            return
        raise AdmissionError(
            "non-proposal messages must use runtime commit path (ADR-SEC-01); "
            "forged runtime authority rejected"
        )

    def _validate_proposal(self, job: Job, msg: AcpMessage) -> None:
        if not msg.proposal:
            raise AdmissionError("internal: _validate_proposal expects proposal")

        role = msg.from_role or ""
        if role == "foreman":
            if msg.type not in FOREMAN_ALLOWED_PROPOSALS:
                raise AdmissionError(f"foreman may not propose {msg.type.value}")
            if not FOREMAN.allows(self._action_for(msg.type)):
                raise AdmissionError(f"foreman contract forbids {msg.type.value}")
        elif role.startswith("mek:"):
            if msg.type not in MEK_ALLOWED_PROPOSALS:
                raise AdmissionError(f"mek may not propose {msg.type.value}")
            mek_role = role.split(":", 1)[1]
            contract = CONTRACTS_BY_NAME.get(mek_role)
            if contract is None:
                raise AdmissionError(f"unknown mek role {mek_role}")
            if not contract.allows(self._action_for(msg.type)):
                raise AdmissionError(f"contract {mek_role} forbids {msg.type.value}")
            if msg.type == AcpType.MEK_COMPLETE:
                payload_role = msg.payload.get("role")
                if payload_role != mek_role:
                    raise AdmissionError("mek.complete role must match from_role (ADR-COMP-01)")
        else:
            raise AdmissionError(f"unknown proposer {role}")

        if msg.type == AcpType.ESCALATE and not job.budget.retry_ok():
            raise AdmissionError("retry budget exhausted")

        if msg.type == AcpType.ARTIFACT_REF and msg.payload.get("body") is not None:
            body = msg.payload["body"]
            if not isinstance(body, str):
                raise AdmissionError("artifact body must be str")
            nbytes = len(body.encode("utf-8"))
            if nbytes > MAX_ARTIFACT_BYTES:
                raise AdmissionError(f"artifact exceeds MAX_ARTIFACT_BYTES ({MAX_ARTIFACT_BYTES})")
            try:
                # Pre-check budgets without mutating until execute
                if job.budget.tokens_used + nbytes > job.budget.token:
                    raise AdmissionError("token budget exhausted")
                if job.budget.context_used + nbytes > job.budget.context:
                    raise AdmissionError("context budget exhausted")
            except AdmissionError:
                raise
            name = msg.payload.get("name")
            try:
                safe_artifact_path(self.session_dir / "artifacts", name)
            except ArtifactPathError as exc:
                raise AdmissionError(str(exc)) from exc
            if isinstance(name, str) and name in job.artifacts:
                raise AdmissionError(f"duplicate artifact name rejected: {name}")

    def _execute(self, job: Job, msg: AcpMessage) -> None:
        if msg.type == AcpType.MOB_CREATE:
            if job.mob is not None:
                raise AdmissionError("mob already exists (ADR-LIFE-01)")
            roles = list(msg.payload.get("roles") or [r.name for r in MVP_MOB_ROLES])
            job.mob = Mob(meks=[Mek(role=r) for r in roles])
            self.on_skin(skin("mob_built"))
            self.logger.shout("mob.create", "mob created", job_id=job.id, data=job.mob.to_dict())

        elif msg.type == AcpType.MEK_SPAWN:
            if job.mob is None:
                raise AdmissionError("cannot spawn mek without mob")
            if job.mob.dissolved:
                raise AdmissionError("cannot spawn mek on dissolved mob")
            role = msg.payload["role"]
            if any(m.role == role for m in job.mob.meks):
                return
            job.mob.meks.append(Mek(role=role))

        elif msg.type == AcpType.MEK_ASSIGN:
            pass

        elif msg.type == AcpType.ARTIFACT_REF:
            name = msg.payload["name"]
            body = msg.payload.get("body")
            if body is None:
                return
            nbytes = len(body.encode("utf-8"))
            try:
                job.budget.accept_bytes(nbytes)
            except ValueError as exc:
                raise AdmissionError(str(exc)) from exc
            art_path = safe_artifact_path(self.session_dir / "artifacts", name)
            art_path.parent.mkdir(parents=True, exist_ok=True)
            art_path.write_text(body, encoding="utf-8")
            job.artifacts[name] = body
            self.logger.shout(
                "artifact.commit",
                f"artifact {name}",
                job_id=job.id,
                data={"name": name, "bytes": nbytes},
            )

        elif msg.type == AcpType.MEK_COMPLETE:
            role = msg.payload.get("role")
            if job.mob:
                for m in job.mob.meks:
                    if m.role == role:
                        # Idempotent: duplicate complete is safe (ADR-COMP-01)
                        m.status = MekStatus.COMPLETED
                        break
                else:
                    raise AdmissionError(f"mek.complete for unknown role {role}")
            if role == "reviewer":
                verdict = msg.payload.get("verdict")
                if isinstance(verdict, str) and verdict in ("ACCEPT", "REVISE"):
                    job.reviewer_verdict = verdict

        elif msg.type == AcpType.VALIDATE_REQUEST:
            self.logger.shout("validate.request", "validation requested", job_id=job.id, data=msg.payload)

        elif msg.type == AcpType.VALIDATE_RESULT:
            pass

        elif msg.type == AcpType.STATUS:
            self.logger.shout("status", msg.payload.get("text", ""), job_id=job.id, data=msg.payload)

        elif msg.type == AcpType.ESCALATE:
            job.budget.consume_retry()
            self.logger.shout("escalate", "escalation", job_id=job.id, data=msg.payload)

        elif msg.type == AcpType.JOB_COMPLETE:
            self.logger.shout("job.complete_proposed", "foreman proposed complete", job_id=job.id)

        elif msg.type == AcpType.FOREMAN_DESTROY:
            self.logger.shout("foreman.destroy", "foreman destroyed", job_id=job.id)

        else:
            raise AdmissionError(f"unhandled acp type {msg.type.value}")

    # --- budgets (ADR-BUDGET-01) ---

    def _check_time_budget(self, job: Job) -> None:
        """Fail closed if wall-clock exceeds budget.time_seconds (checked at phase boundaries)."""
        started = getattr(job, "started_monotonic", None)
        if started is None:
            return
        elapsed = time.monotonic() - started
        if elapsed > job.budget.time_seconds:
            raise AdmissionError(
                f"time budget exhausted ({elapsed:.1f}s > {job.budget.time_seconds}s)"
            )

    # --- lifecycle helpers (ADR-LIFE-01) ---

    def _assert_mvp_mob(self, job: Job) -> None:
        assert job.mob is not None
        roles = {m.role for m in job.mob.meks}
        if roles != REQUIRED_MOB_ROLES:
            raise AdmissionError(
                f"mob roles must be exactly {sorted(REQUIRED_MOB_ROLES)}; got {sorted(roles)}"
            )

    def _mark_incomplete_meks_failed(self, job: Job) -> None:
        if job.mob is None:
            return
        for m in job.mob.meks:
            if m.status not in (MekStatus.COMPLETED, MekStatus.FAILED):
                m.status = MekStatus.FAILED

    def _dissolve_mob(self, job: Job) -> None:
        if job.mob is None or job.mob.dissolved:
            return
        job.mob.dissolved = True
        self.logger.shout(
            "mob.destroy",
            "mob dissolved",
            job_id=job.id,
            data={"mob_id": job.mob.id, "meks": [m.to_dict() for m in job.mob.meks]},
        )

    def _finalize_job(self, job: Job) -> None:
        self._dissolve_mob(job)
        self._persist_job(job)

    def _persist_job(self, job: Job) -> None:
        jobs_dir = self.session_dir / "jobs"
        jobs_dir.mkdir(parents=True, exist_ok=True)
        path = jobs_dir / f"{job.id}.json"
        path.write_text(json.dumps(job.to_dict(), indent=2), encoding="utf-8")

        index_path = jobs_dir / "index.json"
        index: list[dict[str, Any]] = []
        if index_path.exists():
            try:
                index = json.loads(index_path.read_text(encoding="utf-8"))
            except json.JSONDecodeError:
                index = []
        index = [e for e in index if e.get("id") != job.id]
        index.append({"id": job.id, "status": job.status.value, "path": str(path.name)})
        index_path.write_text(json.dumps(index, indent=2), encoding="utf-8")

        # Compatibility pointer for tooling that expected session/job.json
        (self.session_dir / "job.json").write_text(
            json.dumps({"latest": job.id, "path": f"jobs/{job.id}.json"}, indent=2),
            encoding="utf-8",
        )

        destroy = AcpMessage(
            type=AcpType.FOREMAN_DESTROY,
            job_id=job.id,
            from_role="runtime",
            proposal=False,
            payload={"crew": job.foreman_crew},
        )
        self._runtime_commit(job, destroy)
        self.logger.shout("job.persist", "job snapshot written", job_id=job.id, data={"path": str(path)})

    # --- helpers ---

    def _require_crew(self, name: str, *, need_cap: str) -> ProviderAdapter:
        if name not in self.adapters:
            raise AdmissionError(f"unknown crew {name}")
        adapter = self.adapters[name]
        if not adapter.health():
            raise AdmissionError(f"crew unhealthy: {name}")
        if need_cap not in adapter.capabilities:
            raise AdmissionError(f"crew {name} lacks capability {need_cap}")
        return adapter

    @staticmethod
    def _cap_for_role(role: str) -> str:
        return {"planner": "plan", "developer": "code", "reviewer": "review"}.get(role, role)

    @staticmethod
    def _action_for(t: AcpType) -> str:
        return {
            AcpType.MOB_CREATE: "propose_mob_create",
            AcpType.MEK_SPAWN: "propose_mek_spawn",
            AcpType.MEK_ASSIGN: "propose_mek_assign",
            AcpType.VALIDATE_REQUEST: "propose_validate",
            AcpType.STATUS: "propose_status",
            AcpType.ESCALATE: "propose_escalate",
            AcpType.JOB_COMPLETE: "propose_job_complete",
            AcpType.ARTIFACT_REF: "propose_artifact",
            AcpType.MEK_COMPLETE: "propose_mek_complete",
        }.get(t, "propose_acp")

    def _log_acp(self, msg: AcpMessage, *, admitted: bool, reason: str | None = None) -> None:
        self.logger.shout(
            "acp.admit" if admitted else "acp.reject",
            f"{msg.type.value} admitted={admitted}",
            job_id=msg.job_id,
            data={"message": msg.to_dict(), "reason": reason},
        )

    def _compose_result(self, job: Job) -> str:
        parts = [
            f"Job {job.id} COMPLETED",
            f"Request: {job.warboss_request}",
            f"Foreman crew: {job.foreman_crew}",
            "Artifacts:",
        ]
        for name in sorted(job.artifacts):
            parts.append(f"- {name}")
        parts.append("")
        parts.append(job.artifacts.get("deliverable.md", ""))
        return "\n".join(parts)

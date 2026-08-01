"""Workspace inspection — jobs index & doctor (ALPHA-013 + Beta hardening).

Read-only ops over existing session/job JSON. Does not change Job execution.
"""

from __future__ import annotations

import json
import shutil
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from orkestrator import __version__
from orkestrator.retention import EXPORTS_DIR, list_sessions, load_policy

# Exit codes for `ork doctor` (tooling trust signals — not certification).
DOCTOR_OK = 0
DOCTOR_WARN = 1
DOCTOR_FAIL = 2


@dataclass(frozen=True)
class JobRecord:
    job_id: str
    status: str
    session_id: str
    path: Path
    mtime: float
    boss_request: str
    validation_passed: bool | None

    def to_dict(self) -> dict[str, Any]:
        return {
            "job_id": self.job_id,
            "status": self.status,
            "session_id": self.session_id,
            "path": str(self.path),
            "mtime": self.mtime,
            "boss_request": self.boss_request,
            "validation_passed": self.validation_passed,
        }


def _job_json_paths(workspace: Path) -> list[Path]:
    out: list[Path] = []
    for sess in list_sessions(workspace):
        jobs_dir = sess.path / "jobs"
        if not jobs_dir.is_dir():
            continue
        for jp in sorted(jobs_dir.glob("*.json")):
            if jp.name == "index.json":
                continue
            out.append(jp)
    return out


def list_corrupt_job_details(workspace: Path) -> list[dict[str, str]]:
    """Integrity findings: path + reason (no silent repair of Job JSON)."""
    bad: list[dict[str, str]] = []
    ws = Path(workspace)
    if not ws.is_dir():
        return bad
    for jp in _job_json_paths(ws):
        try:
            data = json.loads(jp.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError, UnicodeDecodeError):
            bad.append({"path": str(jp), "reason": "json_invalid"})
            continue
        if not isinstance(data, dict):
            bad.append({"path": str(jp), "reason": "not_object"})
            continue
        jid = data.get("id")
        status = data.get("status")
        if not isinstance(jid, str) or not jid.strip():
            bad.append({"path": str(jp), "reason": "missing_id"})
            continue
        if not isinstance(status, str) or not status.strip():
            bad.append({"path": str(jp), "reason": "missing_status"})
    return bad


def list_corrupt_jobs(workspace: Path) -> list[str]:
    """Paths of corrupt job JSON (integrity signal)."""
    return [d["path"] for d in list_corrupt_job_details(workspace)]


def list_jobs(workspace: Path) -> list[JobRecord]:
    """All valid Job snapshots under workspace/sessions (newest first)."""
    out: list[JobRecord] = []
    for sess in list_sessions(workspace):
        jobs_dir = sess.path / "jobs"
        if not jobs_dir.is_dir():
            continue
        for jp in sorted(jobs_dir.glob("*.json")):
            if jp.name == "index.json":
                continue
            try:
                data = json.loads(jp.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError, UnicodeDecodeError):
                continue
            if not isinstance(data, dict):
                continue
            jid = data.get("id")
            status = data.get("status")
            if not isinstance(jid, str) or not jid.strip():
                continue
            if not isinstance(status, str) or not status.strip():
                continue
            try:
                mtime = jp.stat().st_mtime
            except OSError:
                mtime = sess.mtime
            req = data.get("boss_request") or data.get("warboss_request") or ""
            if not isinstance(req, str):
                req = str(req)
            out.append(
                JobRecord(
                    job_id=jid,
                    status=status,
                    session_id=sess.session_id,
                    path=jp,
                    mtime=mtime,
                    boss_request=req,
                    validation_passed=data.get("validation_passed")
                    if isinstance(data.get("validation_passed"), bool)
                    else None,
                )
            )
    out.sort(key=lambda r: (r.mtime, r.job_id), reverse=True)
    return out


def resolve_job_ref(workspace: Path, ref: str) -> Path:
    """Resolve job id, path, or alias `latest` / `last` to a snapshot path."""
    key = ref.strip().lower()
    if key in ("latest", "last"):
        jobs = list_jobs(workspace)
        if not jobs:
            raise FileNotFoundError(f"no jobs under {workspace}")
        return jobs[0].path
    from orkestrator.audit import find_job_snapshot

    return find_job_snapshot(workspace, ref)


def doctor_report(workspace: Path) -> dict[str, Any]:
    """Operator readiness + integrity snapshot (tooling only — no Job execution)."""
    ws = Path(workspace)
    checks: list[dict[str, str]] = []
    severity = "ok"

    def note(level: str, code: str, detail: str) -> None:
        nonlocal severity
        checks.append({"level": level, "code": code, "detail": detail})
        if level == "fail":
            severity = "fail"
        elif level == "warn" and severity == "ok":
            severity = "warn"

    if not ws.exists():
        note("fail", "workspace_missing", f"path does not exist: {ws}")
    elif not ws.is_dir():
        note("fail", "workspace_not_dir", f"path is not a directory: {ws}")

    jobs: list[JobRecord] = []
    sessions_n = 0
    corrupt_details: list[dict[str, str]] = []
    retention: Any = None

    if ws.is_dir():
        try:
            sessions_n = len(list_sessions(ws))
        except OSError as exc:
            note("fail", "sessions_unreadable", str(exc))
        try:
            retention = load_policy(ws).to_dict()
        except (OSError, ValueError, json.JSONDecodeError) as exc:
            retention = {"error": str(exc)}
            note("fail", "retention_invalid", str(exc))
        jobs = list_jobs(ws)
        corrupt_details = list_corrupt_job_details(ws)
        if corrupt_details:
            reasons = sorted({d["reason"] for d in corrupt_details})
            note(
                "warn",
                "corrupt_jobs",
                f"{len(corrupt_details)} corrupt job JSON "
                f"(reasons={','.join(reasons)}); not repaired",
            )

    status_counts = dict(Counter(r.status for r in jobs))
    exports = ws / EXPORTS_DIR
    opencode = shutil.which("opencode") is not None
    if ws.is_dir() and not opencode:
        checks.append(
            {
                "level": "info",
                "code": "opencode_missing",
                "detail": "opencode not on PATH (connect another helper or pass role flags)",
            }
        )

    exit_code = {"ok": DOCTOR_OK, "warn": DOCTOR_WARN, "fail": DOCTOR_FAIL}[severity]
    summary = {
        "ok": "workspace ready (Runtime Authority intact; doctor is not certification)",
        "warn": "workspace usable with integrity warnings — inspect corrupt_job_details",
        "fail": "workspace not ready — fix fail checks before trusting ops",
    }[severity]
    return {
        "orkestrator_version": __version__,
        "workspace": str(ws.resolve()) if ws.exists() else str(ws),
        "workspace_exists": ws.is_dir(),
        "sessions": sessions_n,
        "jobs": len(jobs),
        "job_status_counts": status_counts,
        "corrupt_jobs": len(corrupt_details),
        "corrupt_job_paths": [d["path"] for d in corrupt_details[:20]],
        "corrupt_job_details": corrupt_details[:20],  # ponytail: cap; count is full
        "latest_job_id": jobs[0].job_id if jobs else None,
        "latest_job_status": jobs[0].status if jobs else None,
        "retention": retention,
        "exports_dir": str(exports),
        "exports_dir_exists": exports.is_dir(),
        "opencode_on_path": opencode,
        "runtime_authority": "Runtime owns reality; workers only propose",
        "severity": severity,
        "summary": summary,
        "checks": checks,
        "exit_code": exit_code,
        "certification": False,  # doctor ≠ provider certification
    }

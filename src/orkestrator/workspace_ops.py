"""Workspace inspection — jobs index & doctor (ALPHA-013).

Read-only ops over existing session/job JSON. Does not change Job execution.
"""

from __future__ import annotations

import json
import shutil
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from orkestrator import __version__
from orkestrator.retention import EXPORTS_DIR, list_sessions, load_policy


@dataclass(frozen=True)
class JobRecord:
    job_id: str
    status: str
    session_id: str
    path: Path
    mtime: float
    warboss_request: str
    validation_passed: bool | None

    def to_dict(self) -> dict[str, Any]:
        return {
            "job_id": self.job_id,
            "status": self.status,
            "session_id": self.session_id,
            "path": str(self.path),
            "mtime": self.mtime,
            "warboss_request": self.warboss_request,
            "validation_passed": self.validation_passed,
        }


def list_jobs(workspace: Path) -> list[JobRecord]:
    """All Job snapshots under workspace/sessions (newest first)."""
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
            except (OSError, json.JSONDecodeError):
                continue
            if not isinstance(data, dict):
                continue
            try:
                mtime = jp.stat().st_mtime
            except OSError:
                mtime = sess.mtime
            req = data.get("warboss_request") or ""
            if not isinstance(req, str):
                req = str(req)
            out.append(
                JobRecord(
                    job_id=str(data.get("id") or jp.stem),
                    status=str(data.get("status") or "unknown"),
                    session_id=sess.session_id,
                    path=jp,
                    mtime=mtime,
                    warboss_request=req,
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
    """Operator readiness snapshot (tooling only — no Job execution)."""
    ws = Path(workspace)
    jobs = list_jobs(ws) if ws.exists() else []
    sessions = list_sessions(ws) if ws.exists() else []
    exports = ws / EXPORTS_DIR
    try:
        policy = load_policy(ws).to_dict() if ws.exists() else None
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        policy = {"error": str(exc)}
    return {
        "orkestrator_version": __version__,
        "workspace": str(ws.resolve()) if ws.exists() else str(ws),
        "workspace_exists": ws.is_dir(),
        "sessions": len(sessions),
        "jobs": len(jobs),
        "latest_job_id": jobs[0].job_id if jobs else None,
        "latest_job_status": jobs[0].status if jobs else None,
        "retention": policy,
        "exports_dir": str(exports),
        "exports_dir_exists": exports.is_dir(),
        "opencode_on_path": shutil.which("opencode") is not None,
        "runtime_authority": "Runtime owns reality; workers only propose",
    }

"""Audit export + deterministic redaction (ALPHA-011).

Read-only view of existing Job snapshots — no new persistence model.
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from orkestrator.state import Job

REDACTED = "***REDACTED***"
AUDIT_SCHEMA = "orkestrator.audit.v1"

_SECRET_KEY = re.compile(
    r"(api[_-]?key|authorization|auth_?token|secret|password|passwd|"
    r"credential|access[_-]?token|refresh[_-]?token|private[_-]?key|bearer)",
    re.IGNORECASE,
)


def redact(value: Any) -> Any:
    """Recursively redact secret-looking keys and inline credential substrings."""
    if isinstance(value, dict):
        out: dict[str, Any] = {}
        for k, v in value.items():
            if _SECRET_KEY.search(str(k)):
                out[k] = REDACTED
            else:
                out[k] = redact(v)
        return out
    if isinstance(value, list):
        return [redact(v) for v in value]
    if isinstance(value, str):
        return _redact_string(value)
    return value


def _redact_string(text: str) -> str:
    text = re.sub(r"(?i)(Bearer\s+)\S+", rf"\1{REDACTED}", text)
    text = re.sub(r"\bsk-[A-Za-z0-9]{8,}", REDACTED, text)
    text = re.sub(
        r"(?i)([A-Za-z0-9_]*(?:API_KEY|SECRET|TOKEN|PASSWORD)\s*[=:]\s*)\S+",
        rf"\1{REDACTED}",
        text,
    )
    return text


def require_exportable_snapshot(snapshot: dict[str, Any]) -> None:
    """Fail closed if a Job snapshot cannot form a trustworthy audit pack."""
    if not isinstance(snapshot, dict):
        raise ValueError("job snapshot must be a JSON object")
    jid = snapshot.get("id")
    status = snapshot.get("status")
    if not isinstance(jid, str) or not jid.strip():
        raise ValueError("job snapshot missing id")
    if not isinstance(status, str) or not status.strip():
        raise ValueError("job snapshot missing status")


def validate_audit_pack(pack: dict[str, Any]) -> None:
    """Fail closed if an audit pack is incomplete or wrong schema."""
    if not isinstance(pack, dict):
        raise ValueError("audit pack must be a JSON object")
    if pack.get("schema") != AUDIT_SCHEMA:
        raise ValueError(f"audit pack schema must be {AUDIT_SCHEMA}")
    job = pack.get("job")
    if not isinstance(job, dict):
        raise ValueError("audit pack missing job object")
    if not isinstance(job.get("id"), str) or not str(job["id"]).strip():
        raise ValueError("audit pack missing job.id")
    if not isinstance(job.get("status"), str) or not str(job["status"]).strip():
        raise ValueError("audit pack missing job.status")
    for key in ("outcome", "validation", "retries"):
        if not isinstance(pack.get(key), dict):
            raise ValueError(f"audit pack missing {key} object")
    if not isinstance(pack.get("timeline"), list):
        raise ValueError("audit pack timeline must be a list")
    if "cancellation" not in pack:
        raise ValueError("audit pack missing cancellation field")


def build_audit_export(snapshot: dict[str, Any]) -> dict[str, Any]:
    """Build a deterministic audit pack from a Job.to_dict()-shaped snapshot."""
    require_exportable_snapshot(snapshot)
    budget = snapshot.get("budget") or {}
    cancel: dict[str, Any] | None = None
    if snapshot.get("cancel_requested") or snapshot.get("status") == "cancelled":
        cancel = {
            "cancel_requested": bool(snapshot.get("cancel_requested")),
            "cancel_reason": snapshot.get("cancel_reason"),
            "cancel_stage": snapshot.get("cancel_stage"),
        }

    pack = {
        "schema": AUDIT_SCHEMA,
        "job": {
            "id": snapshot.get("id"),
            "status": snapshot.get("status"),
            "warboss_request": snapshot.get("warboss_request"),
            "foreman_crew": snapshot.get("foreman_crew"),
        },
        "outcome": {
            "status": snapshot.get("status"),
            "validation_passed": snapshot.get("validation_passed"),
            "reviewer_verdict": snapshot.get("reviewer_verdict"),
            "error": snapshot.get("error"),
            "final_result": snapshot.get("final_result"),
        },
        "validation": {
            "passed": snapshot.get("validation_passed"),
            "verdict": snapshot.get("reviewer_verdict"),
        },
        "retries": {
            "retries_used": snapshot.get("retries_used", budget.get("retries_used", 0)),
            "retry_budget": budget.get("retry"),
        },
        "cancellation": cancel,
        "timeline": list(snapshot.get("timeline") or []),
    }
    out = redact(pack)
    validate_audit_pack(out)
    return out


def export_job_audit(job: Job) -> dict[str, Any]:
    """Export from an in-memory Job (existing state only)."""
    return build_audit_export(job.to_dict())


def load_job_snapshot(path: Path) -> dict[str, Any]:
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError("job snapshot must be a JSON object")
    return data


def find_job_snapshot(workspace: Path, job_id: str) -> Path:
    """Locate sessions/*/jobs/<job_id>.json under a workspace (or accept a file path)."""
    direct = Path(job_id)
    if direct.is_file():
        return direct
    ws = Path(workspace)
    needle = job_id if job_id.endswith(".json") else f"{job_id}.json"
    matches = sorted(ws.glob(f"sessions/*/jobs/{needle}"))
    if not matches:
        stem = Path(job_id).stem
        matches = sorted(p for p in ws.glob("sessions/*/jobs/*.json") if p.stem == stem)
    if not matches:
        raise FileNotFoundError(f"job snapshot not found for {job_id!r} under {ws}")
    return matches[-1]


def audit_json(pack: dict[str, Any]) -> str:
    """Canonical JSON for deterministic dumps."""
    return json.dumps(pack, indent=2, sort_keys=True, ensure_ascii=False) + "\n"

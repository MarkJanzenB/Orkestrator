"""Session retention policy + deterministic GC (ALPHA-012).

Ops tooling over workspace/sessions — does not change Job execution semantics.
"""

from __future__ import annotations

import json
import shutil
import time
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

POLICY_FILE = "retention.json"
EXPORTS_DIR = "exports"

_TERMINAL = frozenset({"completed", "failed", "cancelled", "shutdown"})


@dataclass(frozen=True)
class RetentionPolicy:
    """Local-first retention. Default retains everything."""

    mode: str = "all"  # all | last_n | max_age_days
    last_n: int = 20
    max_age_days: int = 30
    gc_on_shutdown: bool = False

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any] | None) -> RetentionPolicy:
        if not data:
            return cls()
        mode = str(data.get("mode") or "all")
        if mode not in ("all", "last_n", "max_age_days"):
            raise ValueError(f"invalid retention mode: {mode}")
        last_n = int(data.get("last_n", 20))
        max_age_days = int(data.get("max_age_days", 30))
        if last_n < 0 or max_age_days < 0:
            raise ValueError("last_n and max_age_days must be >= 0")
        return cls(
            mode=mode,
            last_n=last_n,
            max_age_days=max_age_days,
            gc_on_shutdown=bool(data.get("gc_on_shutdown", False)),
        )


@dataclass(frozen=True)
class SessionRecord:
    session_id: str
    path: Path
    mtime: float
    active: bool
    job_ids: tuple[str, ...]


@dataclass(frozen=True)
class CleanupPlan:
    policy: RetentionPolicy
    delete: tuple[Path, ...]
    keep: tuple[Path, ...]
    skipped_active: tuple[Path, ...]
    skipped_protected: tuple[Path, ...]

    def to_dict(self) -> dict[str, Any]:
        return {
            "policy": self.policy.to_dict(),
            "delete": [str(p) for p in self.delete],
            "keep": [str(p) for p in self.keep],
            "skipped_active": [str(p) for p in self.skipped_active],
            "skipped_protected": [str(p) for p in self.skipped_protected],
        }


def policy_path(workspace: Path) -> Path:
    return Path(workspace) / POLICY_FILE


def load_policy(workspace: Path) -> RetentionPolicy:
    path = policy_path(workspace)
    if not path.is_file():
        return RetentionPolicy()
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError("retention.json must be a JSON object")
    return RetentionPolicy.from_dict(data)


def save_policy(workspace: Path, policy: RetentionPolicy) -> Path:
    ws = Path(workspace)
    ws.mkdir(parents=True, exist_ok=True)
    path = policy_path(ws)
    path.write_text(json.dumps(policy.to_dict(), indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return path


def _job_status(path: Path) -> str | None:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None
    if isinstance(data, dict):
        st = data.get("status")
        return str(st) if st is not None else None
    return None


def list_sessions(workspace: Path) -> list[SessionRecord]:
    """List session dirs under workspace/sessions (deterministic: mtime, then id)."""
    root = Path(workspace) / "sessions"
    if not root.is_dir():
        return []
    out: list[SessionRecord] = []
    for d in sorted(root.iterdir(), key=lambda p: p.name):
        if not d.is_dir():
            continue
        jobs_dir = d / "jobs"
        job_ids: list[str] = []
        active = False
        if jobs_dir.is_dir():
            for jp in sorted(jobs_dir.glob("*.json")):
                if jp.name == "index.json":
                    continue
                job_ids.append(jp.stem)
                st = _job_status(jp)
                # Fail closed: missing/unknown/non-terminal status → session is active
                if st not in _TERMINAL:
                    active = True
        try:
            mtime = d.stat().st_mtime
        except OSError:
            mtime = 0.0
        out.append(
            SessionRecord(
                session_id=d.name,
                path=d,
                mtime=mtime,
                active=active,
                job_ids=tuple(job_ids),
            )
        )
    out.sort(key=lambda r: (r.mtime, r.session_id))
    return out


def plan_cleanup(
    workspace: Path,
    policy: RetentionPolicy | None = None,
    *,
    protect_session_ids: frozenset[str] | set[str] | None = None,
    now: float | None = None,
) -> CleanupPlan:
    """Decide which session directories to delete. Never schedules background work."""
    pol = policy or load_policy(workspace)
    protect = frozenset(protect_session_ids or ())
    records = list_sessions(workspace)
    # Never delete workspace/exports (audit packs live there by convention)
    _ = Path(workspace) / EXPORTS_DIR

    if pol.mode == "all":
        return CleanupPlan(
            policy=pol,
            delete=(),
            keep=tuple(r.path for r in records),
            skipped_active=tuple(r.path for r in records if r.active),
            skipped_protected=tuple(r.path for r in records if r.session_id in protect),
        )

    candidates = [r for r in records if not r.active and r.session_id not in protect]
    skipped_active = tuple(r.path for r in records if r.active)
    skipped_protected = tuple(
        r.path for r in records if r.session_id in protect and not r.active
    )

    to_delete: list[Path] = []
    if pol.mode == "last_n":
        # Keep the newest last_n among eligible+protected+active (whole workspace view)
        # Active/protected always kept; among deletable, keep newest so total kept ~= last_n
        # Spec: retain last N Jobs/sessions — keep N newest sessions overall that are retainable.
        ranked = sorted(records, key=lambda r: (r.mtime, r.session_id), reverse=True)
        keep_ids = {r.session_id for r in ranked[: pol.last_n]}
        # Always keep active + protected even if beyond N
        keep_ids |= {r.session_id for r in records if r.active or r.session_id in protect}
        to_delete = [r.path for r in records if r.session_id not in keep_ids]
    elif pol.mode == "max_age_days":
        clock = time.time() if now is None else now
        cutoff = clock - (pol.max_age_days * 86400)
        to_delete = [r.path for r in candidates if r.mtime < cutoff]
    else:
        raise ValueError(f"invalid retention mode: {pol.mode}")

    # Deterministic delete order: oldest first
    to_delete_sorted = tuple(sorted(to_delete, key=lambda p: (p.stat().st_mtime if p.exists() else 0.0, p.name)))
    keep = tuple(r.path for r in records if r.path not in set(to_delete_sorted))
    return CleanupPlan(
        policy=pol,
        delete=to_delete_sorted,
        keep=keep,
        skipped_active=skipped_active,
        skipped_protected=skipped_protected,
    )


def apply_cleanup(plan: CleanupPlan, *, dry_run: bool = True) -> dict[str, Any]:
    """Delete planned session dirs (or report only). Never touches exports/ or non-session paths."""
    deleted: list[str] = []
    if not dry_run:
        for path in plan.delete:
            # Safety: only under .../sessions/<id>
            if path.parent.name != "sessions":
                continue
            if path.is_dir():
                shutil.rmtree(path)
                deleted.append(str(path))
    report = plan.to_dict()
    report["dry_run"] = dry_run
    report["deleted"] = deleted if not dry_run else []
    return report


def run_gc(
    workspace: Path,
    *,
    dry_run: bool = True,
    protect_session_ids: frozenset[str] | set[str] | None = None,
    now: float | None = None,
    policy: RetentionPolicy | None = None,
) -> dict[str, Any]:
    plan = plan_cleanup(
        workspace,
        policy,
        protect_session_ids=protect_session_ids,
        now=now,
    )
    return apply_cleanup(plan, dry_run=dry_run)

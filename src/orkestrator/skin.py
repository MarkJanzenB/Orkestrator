"""CLI presentation — wording only. Never changes ACP or outcomes."""

from __future__ import annotations

from pathlib import Path
from typing import Any


def skin(kind: str, **kwargs: str) -> str:
    """Progress lines shown while a Job runs."""
    templates = {
        "boot": "Orkestrator is ready.",
        "job_start": "Got your request.\nStarting the team...",
        "foreman_up": "Team lead is ready (helper: {crew}).",
        "mob_built": "Team is set: planner, developer, and reviewer.",
        "mek_work": "{role} is working (helper: {crew})...",
        "validate": "Checking the results...",
        "ok": "All good - job finished successfully.",
        "bad": "This job did not succeed.\n{reason}",
        "shutdown": "Session closed.",
        "propose_reject": "A helper's proposal was rejected.\n{reason}",
    }
    return templates.get(kind, kind).format(**kwargs)


_STATUS_PLAIN = {
    "completed": "Finished successfully",
    "failed": "Did not succeed",
    "cancelled": "Cancelled",
    "cancelling": "Cancelling...",
    "executing": "In progress",
    "draft": "Draft",
    "planned": "Planned",
    "waiting_review": "Waiting for review",
    "shutdown": "Shut down",
}


def status_plain(status: str) -> str:
    return _STATUS_PLAIN.get(status, status)


def format_doctor(report: dict[str, Any]) -> str:
    """Plain-language readiness report (use --json for technical detail)."""
    sev = report.get("severity", "ok")
    headline = {
        "ok": "Everything looks ready.",
        "warn": "Mostly ready, with a few warnings.",
        "fail": "Not ready - please fix the issues below.",
    }.get(sev, report.get("summary", ""))

    lines = [
        f"Orkestrator version {report.get('orkestrator_version', '?')}",
        "",
        headline,
        "",
        f"Your workspace: {report.get('workspace')}",
        f"Saved jobs: {report.get('jobs', 0)}  |  Sessions: {report.get('sessions', 0)}",
    ]

    counts = report.get("job_status_counts") or {}
    if counts:
        bits = [f"{status_plain(k).lower()}: {v}" for k, v in sorted(counts.items())]
        lines.append("Job results so far: " + "; ".join(bits))

    latest = report.get("latest_job_id")
    if latest:
        short = str(latest)[:8]
        lines.append(
            f"Most recent job: {short}... ({status_plain(str(report.get('latest_job_status') or ''))})"
        )
    else:
        lines.append("Most recent job: none yet")

    if report.get("opencode_on_path"):
        lines.append("OpenCode helper: found on this computer")
    else:
        lines.append("OpenCode helper: not found (practice mode / mocks still work)")

    if report.get("exports_dir_exists"):
        lines.append("Saved reports folder: ready")
    else:
        lines.append("Saved reports folder: not created yet (export a job to create it)")

    corrupt_n = int(report.get("corrupt_jobs") or 0)
    if corrupt_n:
        lines.append("")
        lines.append(
            f"Warning: {corrupt_n} saved job file(s) look damaged "
            "(they were not changed or 'fixed' automatically)."
        )
        for d in report.get("corrupt_job_details") or []:
            lines.append(f"  - {d.get('reason')}: {d.get('path')}")

    for c in report.get("checks") or []:
        if c.get("level") == "info":
            continue
        if c.get("code") == "corrupt_jobs":
            continue  # already explained above
        label = {"fail": "Problem", "warn": "Warning"}.get(c.get("level", ""), "Note")
        lines.append(f"{label}: {c.get('detail')}")

    lines.extend(
        [
            "",
            "Note: this is a readiness check, not a formal certification.",
            "Tip: add --json if you need the detailed technical report.",
        ]
    )
    return "\n".join(lines)


def format_crews(crews: list[dict[str, Any]]) -> str:
    ready = [c for c in crews if c.get("healthy")]
    not_ready = [c for c in crews if not c.get("healthy")]
    lines = ["Available helpers (crews)", ""]
    if ready:
        lines.append("Ready to use:")
        for c in ready:
            caps = ", ".join(c.get("capabilities") or []) or "general"
            lines.append(f"  - {c.get('name')} - can help with: {caps}")
    else:
        lines.append("Ready to use: none right now")
    lines.append("")
    if not_ready:
        lines.append("Not ready on this computer (missing setup or tools):")
        for c in not_ready:
            lines.append(f"  - {c.get('name')}")
    lines.append("")
    lines.append("Tip: add --json for the full technical list.")
    return "\n".join(lines)


def format_jobs(rows: list[Any]) -> str:
    if not rows:
        return "No jobs yet. Try: ork run \"your request here\""
    lines = ["Recent jobs (newest first)", ""]
    for r in rows:
        short = r.job_id[:8] if getattr(r, "job_id", None) else "?"
        preview = (r.warboss_request or "").replace("\n", " ").strip()
        if len(preview) > 50:
            preview = preview[:50] + "..."
        lines.append(f"  - {short}...  {status_plain(r.status)}")
        if preview:
            lines.append(f'      "{preview}"')
    lines.append("")
    lines.append("Tip: ork export latest   |   ork jobs --json for full IDs")
    return "\n".join(lines)


def format_job_result(job: Any, *, session_dir: Path, logbook: Path) -> str:
    status = getattr(job.status, "value", str(job.status))
    lines = [
        "-- Result --",
        status_plain(status),
    ]
    if job.validation_passed is True:
        lines.append("Quality check: passed")
    elif job.validation_passed is False:
        lines.append("Quality check: did not pass")
    else:
        lines.append("Quality check: not available")

    lines.append(f"Job reference: {job.id}")
    if job.cancel_reason:
        lines.append(f"Cancelled because: {job.cancel_reason}")
    arts = list(getattr(job, "artifacts", {}) or {})
    if arts:
        lines.append("Files produced:")
        for name in arts:
            lines.append(f"  - {name}")
    if job.final_result:
        lines.append("")
        lines.append(str(job.final_result).strip())
    if job.error:
        lines.append("")
        lines.append(f"Details: {job.error}")
    lines.append("")
    lines.append(f"Saved under: {session_dir}")
    return "\n".join(lines)

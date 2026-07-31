"""Shared subprocess / HTTP helpers for real Crew adapters."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
from dataclasses import dataclass
from typing import Sequence

from orkestrator.adapters.traffic import TRAFFIC


@dataclass
class ProcResult:
    ok: bool
    stdout: str
    stderr: str
    returncode: int
    timed_out: bool = False


def which(cmd: str) -> str | None:
    return shutil.which(cmd)


def run_cmd(
    argv: Sequence[str],
    *,
    timeout: float,
    cwd: str | None = None,
    env: dict[str, str] | None = None,
    crew: str = "",
) -> ProcResult:
    TRAFFIC.record("provider.request", crew=crew, argv=list(argv), timeout=timeout)
    merged = os.environ.copy()
    if env:
        merged.update(env)
    try:
        p = subprocess.run(
            list(argv),
            capture_output=True,
            text=True,
            timeout=timeout,
            cwd=cwd,
            env=merged,
            encoding="utf-8",
            errors="replace",
        )
        out = ProcResult(
            ok=p.returncode == 0,
            stdout=p.stdout or "",
            stderr=p.stderr or "",
            returncode=p.returncode,
        )
    except subprocess.TimeoutExpired as exc:
        out = ProcResult(
            ok=False,
            stdout=(exc.stdout or "") if isinstance(exc.stdout, str) else "",
            stderr=(exc.stderr or "") if isinstance(exc.stderr, str) else "timeout",
            returncode=-1,
            timed_out=True,
        )
    except OSError as exc:
        out = ProcResult(ok=False, stdout="", stderr=str(exc), returncode=-1)

    TRAFFIC.record(
        "provider.response",
        crew=crew,
        ok=out.ok,
        returncode=out.returncode,
        timed_out=out.timed_out,
        stdout_chars=len(out.stdout),
        stderr_chars=len(out.stderr),
        stdout_preview=out.stdout[:2000],
        stderr_preview=out.stderr[:1000],
    )
    return out


def opencode_text_from_jsonl(stdout: str) -> str:
    """Collapse `opencode run --format json` NDJSON text parts."""
    chunks: list[str] = []
    for line in stdout.splitlines():
        line = line.strip()
        if not line.startswith("{"):
            continue
        try:
            ev = json.loads(line)
        except json.JSONDecodeError:
            continue
        if ev.get("type") == "text":
            part = ev.get("part") or {}
            t = part.get("text")
            if isinstance(t, str):
                chunks.append(t)
        if ev.get("type") == "error":
            chunks.append(json.dumps(ev.get("error") or ev))
    return "\n".join(chunks) if chunks else stdout

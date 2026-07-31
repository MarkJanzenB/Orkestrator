"""Execution logger — append-only Shouts for replay."""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from uuid import uuid4


def utcnow() -> str:
    return datetime.now(timezone.utc).isoformat()


def _utcnow() -> str:
    return utcnow()


@dataclass
class Shout:
    kind: str
    message: str
    data: dict[str, Any] = field(default_factory=dict)
    id: str = field(default_factory=lambda: str(uuid4()))
    ts: str = field(default_factory=_utcnow)
    job_id: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


class ExecutionLogger:
    """Persists ACP admissions, state transitions, and failures."""

    def __init__(self, log_dir: Path) -> None:
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(parents=True, exist_ok=True)
        self._path = self.log_dir / "shouts.jsonl"
        self._buffer: list[Shout] = []

    @property
    def path(self) -> Path:
        return self._path

    def shout(
        self,
        kind: str,
        message: str,
        *,
        job_id: str | None = None,
        data: dict[str, Any] | None = None,
    ) -> Shout:
        s = Shout(kind=kind, message=message, job_id=job_id, data=data or {})
        self._buffer.append(s)
        with self._path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(s.to_dict(), ensure_ascii=False) + "\n")
        return s

    def read_all(self) -> list[dict[str, Any]]:
        if not self._path.exists():
            return []
        out: list[dict[str, Any]] = []
        with self._path.open(encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line:
                    out.append(json.loads(line))
        return out

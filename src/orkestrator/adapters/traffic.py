"""ACP traffic recorder — adapter-boundary observations for EC-001A."""

from __future__ import annotations

import json
import threading
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


class TrafficLog:
    """Append-only JSONL of provider ACP traffic. Not runtime state."""

    def __init__(self, path: Path | None = None) -> None:
        self.path = path
        self._lock = threading.Lock()
        self.events: list[dict[str, Any]] = []
        if path:
            path.parent.mkdir(parents=True, exist_ok=True)

    def record(self, kind: str, **data: Any) -> None:
        row = {
            "ts": datetime.now(timezone.utc).isoformat(),
            "kind": kind,
            **data,
        }
        with self._lock:
            self.events.append(row)
            if self.path:
                with self.path.open("a", encoding="utf-8") as f:
                    f.write(json.dumps(row, ensure_ascii=False) + "\n")


_current = TrafficLog()


class _TrafficProxy:
    """Stable import target; always forwards to current log (CLI may swap path)."""

    def record(self, kind: str, **data: Any) -> None:
        _current.record(kind, **data)

    @property
    def path(self) -> Path | None:
        return _current.path

    @property
    def events(self) -> list[dict[str, Any]]:
        return _current.events


TRAFFIC = _TrafficProxy()


def set_traffic_path(path: Path | None) -> TrafficLog:
    global _current
    _current = TrafficLog(path)
    return _current

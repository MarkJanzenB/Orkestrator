"""Parse LLM text into AdapterResult-shaped ACP proposals (boundary translation)."""

from __future__ import annotations

import json
from typing import Any

from orkestrator.acp import AcpMessage, AcpType
from orkestrator.adapters.base import AdapterResult

_TYPE_MAP = {t.value: t for t in AcpType}


def extract_json_object(text: str) -> dict[str, Any] | None:
    """Extract first top-level JSON object; brace-aware (nested fences OK)."""
    if not text:
        return None
    text = text.strip()
    try:
        obj = json.loads(text)
        return obj if isinstance(obj, dict) else None
    except json.JSONDecodeError:
        pass

    start = text.find("{")
    if start < 0:
        return None
    depth = 0
    in_str = False
    esc = False
    for i in range(start, len(text)):
        ch = text[i]
        if in_str:
            if esc:
                esc = False
            elif ch == "\\":
                esc = True
            elif ch == '"':
                in_str = False
            continue
        if ch == '"':
            in_str = True
        elif ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0:
                try:
                    obj = json.loads(text[start : i + 1])
                    return obj if isinstance(obj, dict) else None
                except json.JSONDecodeError:
                    return None
    return None


def messages_from_dicts(
    items: list[dict[str, Any]],
    *,
    job_id: str,
    default_role: str,
) -> list[AcpMessage]:
    out: list[AcpMessage] = []
    for raw in items:
        t = raw.get("type")
        if t not in _TYPE_MAP:
            continue
        out.append(
            AcpMessage(
                type=_TYPE_MAP[t],
                payload=dict(raw.get("payload") or {}),
                job_id=job_id,
                from_role=raw.get("from_role") or default_role,
                proposal=True,
            )
        )
    return out


def result_from_provider_json(
    data: dict[str, Any],
    *,
    job_id: str,
    default_role: str,
    notes: str = "",
) -> AdapterResult:
    props = messages_from_dicts(
        list(data.get("proposals") or []),
        job_id=job_id,
        default_role=default_role,
    )
    art_name = data.get("artifact_name")
    art_body = data.get("artifact_body")
    # Boundary normalization: real models often omit mek.complete when they
    # already returned artifact fields — synthesize complete for Mek roles.
    if default_role.startswith("mek:") and art_name and art_body is not None:
        role = default_role.split(":", 1)[1]
        if not any(p.type == AcpType.MEK_COMPLETE for p in props):
            props.append(
                AcpMessage(
                    type=AcpType.MEK_COMPLETE,
                    job_id=job_id,
                    from_role=default_role,
                    proposal=True,
                    payload={"role": role},
                )
            )
        if not any(p.type == AcpType.ARTIFACT_REF for p in props):
            props.insert(
                0,
                AcpMessage(
                    type=AcpType.ARTIFACT_REF,
                    job_id=job_id,
                    from_role=default_role,
                    proposal=True,
                    payload={"name": art_name},
                ),
            )
    return AdapterResult(
        proposals=props,
        artifact_name=art_name,
        artifact_body=art_body,
        notes=notes or str(data.get("notes") or ""),
    )

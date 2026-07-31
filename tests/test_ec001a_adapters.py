"""Unit tests for EC-001A parse/boundary — no live providers required."""

from __future__ import annotations

from orkestrator.adapters.parse import extract_json_object, result_from_provider_json
from orkestrator.adapters.registry import full_registry, real_crews
from orkestrator.adapters.subprocess_util import opencode_text_from_jsonl
from orkestrator.acp import AcpType


def test_extract_nested_fence_in_artifact_body():
    text = (
        '```json\n{"proposals":[],"artifact_name":"deliverable.md",'
        '"artifact_body":"# X\\n\\n```python\\ndef f():\\n    return 1\\n```\\n"}\n```'
    )
    obj = extract_json_object(text)
    assert obj is not None
    assert "```python" in obj["artifact_body"]


def test_result_from_provider_json():
    data = {
        "proposals": [
            {
                "type": "mek.complete",
                "from_role": "mek:planner",
                "payload": {"role": "planner"},
            }
        ],
        "artifact_name": "plan.md",
        "artifact_body": "# Plan",
    }
    r = result_from_provider_json(data, job_id="j1", default_role="mek:planner")
    assert r.artifact_name == "plan.md"
    assert any(p.type == AcpType.MEK_COMPLETE for p in r.proposals)


def test_opencode_jsonl_text_extract():
    raw = (
        '{"type":"step_start"}\n'
        '{"type":"text","part":{"text":"{\\"a\\":1}"}}\n'
        '{"type":"step_finish"}\n'
    )
    assert opencode_text_from_jsonl(raw) == '{"a":1}'


def test_failure_result_respects_contracts():
    from orkestrator.adapters.fail import failure_result
    from orkestrator.adapters.base import AdapterContext
    from orkestrator.contracts import DEVELOPER, FOREMAN
    from orkestrator.acp import AcpType

    ctx_dev = AdapterContext(job_id="j", role=DEVELOPER, warboss_request="x")
    r = failure_result(ctx_dev, "boom", crew="ollama")
    assert r.proposals == []
    assert "boom" in r.notes

    ctx_f = AdapterContext(job_id="j", role=FOREMAN, warboss_request="x")
    r2 = failure_result(ctx_f, "boom", crew="opencode")
    assert r2.proposals and r2.proposals[0].type == AcpType.ESCALATE

    names = set(real_crews())
    assert {
        "opencode",
        "opencode-alt",
        "opencode-openrouter",
        "opencode-ollama",
        "opencode-openai",
        "ollama",
        "claude-code",
        "cursor",
    } <= names
    full = full_registry()
    assert "mock-alpha" in full and "opencode" in full

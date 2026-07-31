"""Claude Code CLI Crew."""

from __future__ import annotations

import os

from orkestrator.adapters.base import AdapterContext, AdapterResult, ProviderAdapter
from orkestrator.adapters.fail import failure_result
from orkestrator.adapters.parse import extract_json_object, result_from_provider_json
from orkestrator.adapters.prompting import build_prompt
from orkestrator.adapters.subprocess_util import run_cmd, which
from orkestrator.adapters.traffic import TRAFFIC


class ClaudeCodeAdapter(ProviderAdapter):
    name = "claude-code"
    capabilities = ("plan", "code", "review", "foreman")

    def __init__(self, *, timeout: float = 180.0) -> None:
        self.timeout = timeout

    def health(self) -> bool:
        if which("claude") is None:
            return False
        if os.environ.get("ANTHROPIC_API_KEY"):
            return True
        return False

    def run_role(self, ctx: AdapterContext) -> AdapterResult:
        prompt = build_prompt(ctx)
        argv = [
            "claude",
            "-p",
            prompt,
            "--output-format",
            "text",
            "--permission-mode",
            "plan",
        ]
        proc = run_cmd(argv, timeout=self.timeout, crew=self.name)
        if proc.timed_out:
            TRAFFIC.record("provider.timeout", crew=self.name)
            return failure_result(ctx, "timeout", crew=self.name)
        if not proc.ok and not proc.stdout:
            TRAFFIC.record("provider.failure", crew=self.name, stderr=proc.stderr[:500])
            return failure_result(ctx, f"claude failed: {proc.stderr[:200]}", crew=self.name)
        text = proc.stdout
        data = extract_json_object(text)
        if data is None:
            TRAFFIC.record("provider.malformed", crew=self.name, preview=text[:1500])
            return failure_result(ctx, "malformed JSON ACP envelope", crew=self.name)
        role_label = "foreman" if ctx.role.name == "foreman" else f"mek:{ctx.role.name}"
        result = result_from_provider_json(
            data, job_id=ctx.job_id, default_role=role_label, notes="claude-code"
        )
        TRAFFIC.record(
            "acp.proposals",
            crew=self.name,
            role=ctx.role.name,
            count=len(result.proposals),
            types=[p.type.value for p in result.proposals],
        )
        return result

"""OpenCode Crew adapters — default / OpenRouter / Ollama-via-OpenCode backends."""

from __future__ import annotations

import os

from orkestrator.adapters.base import AdapterContext, AdapterResult, ProviderAdapter
from orkestrator.adapters.fail import failure_result
from orkestrator.adapters.parse import extract_json_object, result_from_provider_json
from orkestrator.adapters.prompting import build_prompt
from orkestrator.adapters.subprocess_util import opencode_text_from_jsonl, run_cmd, which
from orkestrator.adapters.traffic import TRAFFIC


class OpenCodeAdapter(ProviderAdapter):
    """Real OpenCode CLI crew. Model selects backend (provider/model)."""

    capabilities = ("plan", "code", "review", "foreman")

    def __init__(
        self,
        name: str,
        *,
        model: str | None = None,
        require_env: str | None = None,
        timeout: float = 180.0,
    ) -> None:
        self.name = name
        self.model = model
        self.require_env = require_env
        self.timeout = timeout

    def health(self) -> bool:
        if which("opencode") is None:
            return False
        if self.require_env:
            val = os.environ.get(self.require_env, "").strip()
            if not val or val.lower() in {"dummy", "changeme", "x", "test"}:
                return False
        return True

    def run_role(self, ctx: AdapterContext) -> AdapterResult:
        prompt = build_prompt(ctx)
        argv: list[str] = ["opencode", "run", "--format", "json"]
        if self.model:
            argv.extend(["-m", self.model])
        argv.append(prompt)
        proc = run_cmd(argv, timeout=self.timeout, crew=self.name)
        if proc.timed_out:
            TRAFFIC.record("provider.timeout", crew=self.name, role=ctx.role.name)
            return failure_result(ctx, "timeout", crew=self.name)
        if not proc.ok and not proc.stdout:
            TRAFFIC.record(
                "provider.failure",
                crew=self.name,
                role=ctx.role.name,
                stderr=proc.stderr[:500],
            )
            return failure_result(ctx, f"opencode failed rc={proc.returncode}", crew=self.name)

        text = opencode_text_from_jsonl(proc.stdout)
        data = extract_json_object(text)
        if data is None:
            TRAFFIC.record(
                "provider.malformed",
                crew=self.name,
                role=ctx.role.name,
                preview=text[:1500],
            )
            return failure_result(ctx, "malformed JSON ACP envelope", crew=self.name)

        role_label = "foreman" if ctx.role.name == "foreman" else f"mek:{ctx.role.name}"
        result = result_from_provider_json(
            data,
            job_id=ctx.job_id,
            default_role=role_label,
            notes=f"opencode:{self.name}",
        )
        TRAFFIC.record(
            "acp.proposals",
            crew=self.name,
            role=ctx.role.name,
            count=len(result.proposals),
            types=[p.type.value for p in result.proposals],
            artifact=result.artifact_name,
        )
        return result


def opencode_default() -> OpenCodeAdapter:
    model = os.environ.get("ORKESTRATOR_OPENCODE_MODEL", "opencode/deepseek-v4-flash-free")
    return OpenCodeAdapter("opencode", model=model)


def opencode_alt() -> OpenCodeAdapter:
    """Second OpenCode model crew — proves multi-crew swap on same CLI."""
    model = os.environ.get("ORKESTRATOR_OPENCODE_ALT_MODEL", "opencode/big-pickle")
    return OpenCodeAdapter("opencode-alt", model=model)


def opencode_openrouter() -> OpenCodeAdapter:
    model = os.environ.get(
        "ORKESTRATOR_OPENCODE_OPENROUTER_MODEL",
        "openrouter/openai/gpt-4o-mini",
    )
    return OpenCodeAdapter(
        "opencode-openrouter",
        model=model,
        require_env="OPENROUTER_API_KEY",
    )


def opencode_ollama() -> OpenCodeAdapter:
    model = os.environ.get("ORKESTRATOR_OPENCODE_OLLAMA_MODEL", "ollama/gemma4:e4b-it-qat")
    return OpenCodeAdapter("opencode-ollama", model=model)


def opencode_openai() -> OpenCodeAdapter:
    model = os.environ.get("ORKESTRATOR_OPENCODE_OPENAI_MODEL", "openai/gpt-4o-mini")
    return OpenCodeAdapter(
        "opencode-openai",
        model=model,
        require_env="OPENAI_API_KEY",
    )

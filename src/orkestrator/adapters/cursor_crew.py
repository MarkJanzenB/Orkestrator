"""Cursor Crew — optional cursor-sdk when CURSOR_API_KEY is set."""

from __future__ import annotations

import os

from orkestrator.adapters.base import AdapterContext, AdapterResult, ProviderAdapter
from orkestrator.adapters.fail import failure_result
from orkestrator.adapters.parse import extract_json_object, result_from_provider_json
from orkestrator.adapters.prompting import build_prompt
from orkestrator.adapters.traffic import TRAFFIC


class CursorAdapter(ProviderAdapter):
    name = "cursor"
    capabilities = ("plan", "code", "review", "foreman")

    def __init__(self, *, timeout: float = 180.0) -> None:
        self.timeout = timeout

    def health(self) -> bool:
        if not os.environ.get("CURSOR_API_KEY"):
            return False
        try:
            import cursor_sdk  # noqa: F401
        except ImportError:
            try:
                import cursor  # noqa: F401
            except ImportError:
                return False
        return True

    def run_role(self, ctx: AdapterContext) -> AdapterResult:
        prompt = build_prompt(ctx)
        TRAFFIC.record("provider.request", crew=self.name, role=ctx.role.name, via="cursor_sdk")
        try:
            text = self._prompt_sdk(prompt)
        except Exception as exc:  # noqa: BLE001
            TRAFFIC.record("provider.failure", crew=self.name, error=str(exc))
            return failure_result(ctx, f"cursor sdk error: {exc}", crew=self.name)

        TRAFFIC.record(
            "provider.response",
            crew=self.name,
            ok=True,
            stdout_chars=len(text),
            stdout_preview=text[:2000],
        )
        data = extract_json_object(text)
        if data is None:
            TRAFFIC.record("provider.malformed", crew=self.name, preview=text[:1500])
            return failure_result(ctx, "malformed JSON ACP envelope", crew=self.name)
        role_label = "foreman" if ctx.role.name == "foreman" else f"mek:{ctx.role.name}"
        result = result_from_provider_json(
            data, job_id=ctx.job_id, default_role=role_label, notes="cursor"
        )
        TRAFFIC.record(
            "acp.proposals",
            crew=self.name,
            role=ctx.role.name,
            count=len(result.proposals),
            types=[p.type.value for p in result.proposals],
        )
        return result

    def _prompt_sdk(self, prompt: str) -> str:
        try:
            from cursor_sdk import Agent  # type: ignore
        except ImportError:
            from cursor import Agent  # type: ignore

        api_key = os.environ["CURSOR_API_KEY"]
        if hasattr(Agent, "prompt"):
            result = Agent.prompt(
                prompt,
                api_key=api_key,
                model={"id": os.environ.get("ORKESTRATOR_CURSOR_MODEL", "composer-2.5")},
                local={"cwd": os.getcwd()},
            )
            if hasattr(result, "result"):
                return str(result.result or "")
            return str(result)
        raise RuntimeError("cursor Agent.prompt not available")

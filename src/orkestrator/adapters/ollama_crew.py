"""Direct Ollama HTTP Crew — local models without OpenCode."""

from __future__ import annotations

import json
import os
import urllib.error
import urllib.request

from orkestrator.adapters.base import AdapterContext, AdapterResult, ProviderAdapter
from orkestrator.adapters.fail import failure_result
from orkestrator.adapters.parse import extract_json_object, result_from_provider_json
from orkestrator.adapters.prompting import build_prompt
from orkestrator.adapters.traffic import TRAFFIC


class OllamaAdapter(ProviderAdapter):
    name = "ollama"
    capabilities = ("plan", "code", "review", "foreman")

    def __init__(
        self,
        *,
        host: str | None = None,
        model: str | None = None,
        timeout: float | None = None,
    ) -> None:
        self.host = (host or os.environ.get("OLLAMA_HOST") or "http://127.0.0.1:11434").rstrip(
            "/"
        )
        self.model = model or os.environ.get("ORKESTRATOR_OLLAMA_MODEL", "gemma4:e4b-it-qat")
        self.timeout = (
            float(timeout)
            if timeout is not None
            else float(os.environ.get("ORKESTRATOR_OLLAMA_TIMEOUT", "300"))
        )

    def health(self) -> bool:
        try:
            with urllib.request.urlopen(f"{self.host}/api/tags", timeout=3) as resp:
                return resp.status == 200
        except (urllib.error.URLError, TimeoutError, OSError):
            return False

    def run_role(self, ctx: AdapterContext) -> AdapterResult:
        prompt = build_prompt(ctx)
        body = json.dumps(
            {
                "model": self.model,
                "prompt": prompt,
                "stream": False,
                "format": "json",
            }
        ).encode("utf-8")
        TRAFFIC.record(
            "provider.request",
            crew=self.name,
            host=self.host,
            model=self.model,
            role=ctx.role.name,
        )
        req = urllib.request.Request(
            f"{self.host}/api/generate",
            data=body,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                raw = json.loads(resp.read().decode("utf-8"))
        except Exception as exc:  # noqa: BLE001
            TRAFFIC.record("provider.failure", crew=self.name, error=str(exc))
            return failure_result(ctx, f"ollama error: {exc}", crew=self.name)

        text = str(raw.get("response") or "")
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
            data, job_id=ctx.job_id, default_role=role_label, notes="ollama"
        )
        TRAFFIC.record(
            "acp.proposals",
            crew=self.name,
            role=ctx.role.name,
            count=len(result.proposals),
            types=[p.type.value for p in result.proposals],
        )
        return result

"""Role prompts that ask providers to emit AgentOS ACP JSON (not OpenCode's acp server)."""

from __future__ import annotations

from orkestrator.adapters.base import AdapterContext


def build_prompt(ctx: AdapterContext) -> str:
    role = ctx.role.name
    arts = "\n".join(f"### {k}\n{v[:2000]}" for k, v in sorted(ctx.artifacts.items())) or "(none)"
    base = f"""You are a Crew worker for AgentOS. Role contract name: {role}.
WarBoss request: {ctx.warboss_request}
Job id: {ctx.job_id}
Available crews: {", ".join(ctx.available_crews)}
Existing artifacts:
{arts}

Return ONLY one JSON object (no markdown prose outside JSON) with this shape:
{{
  "proposals": [ {{ "type": "<acp.type>", "from_role": "<role>", "payload": {{...}} }} ],
  "artifact_name": "<optional string>",
  "artifact_body": "<optional string>",
  "notes": "<optional string>"
}}

ACP types you may use depend on role. proposal is always implied true.
"""
    if role == "foreman":
        return (
            base
            + """
Foreman rules:
- Propose mob.create with roles exactly ["planner","developer","reviewer"].
- Propose mek.spawn for each of those three roles.
- Propose validate.request with payload {{"stage":"mob_ready"}}.
- from_role must be "foreman".
- Do NOT propose artifact.ref.
"""
        )
    if role == "planner":
        return (
            base
            + """
Planner rules:
- Set artifact_name to "plan.md" and artifact_body to a short markdown plan for the request.
- proposals: one artifact.ref {{"name":"plan.md"}} and one mek.complete {{"role":"planner"}}.
- from_role "mek:planner".
"""
        )
    if role == "developer":
        return (
            base
            + """
Developer rules:
- Set artifact_name to "deliverable.md" and artifact_body to the primary deliverable markdown (code in fenced blocks OK).
- Follow the plan artifact if present.
- proposals MUST include BOTH:
  1) {{"type":"artifact.ref","from_role":"mek:developer","payload":{{"name":"deliverable.md"}}}}
  2) {{"type":"mek.complete","from_role":"mek:developer","payload":{{"role":"developer"}}}}
- Do not call tools. Do not write files. JSON only.
"""
        )
    if role == "reviewer":
        return (
            base
            + """
Reviewer rules:
- Set artifact_name to "review.md".
- artifact_body MUST include a line exactly: Verdict: ACCEPT   OR   Verdict: REVISE
- proposals: artifact.ref {{"name":"review.md"}} and mek.complete {{"role":"reviewer","verdict":"ACCEPT"|"REVISE"}}.
- from_role "mek:reviewer".
"""
        )
    return base + "\nUnknown role — propose escalate with reason.\n"

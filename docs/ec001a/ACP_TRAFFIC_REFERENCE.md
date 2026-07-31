# ACP_TRAFFIC_REFERENCE.md

**Phase:** EC-001A  
**Authority:** Observed adapter-boundary traffic + runtime Logbook  
**Primary capture:** `docs/ec001a/acp_traffic.jsonl`  
**Successful Job:** `b14e6a94-171b-46e1-8786-e057cf541d1f`  
**Session:** `44cb438f-a239-41f5-9b72-2fa2a55ba249`  

> This file is the design source for EC-001B. Do not invent rules beyond observed behaviour.

---

## 1. Traffic event kinds (adapter log)

| kind | Meaning |
|------|---------|
| `provider.request` | Adapter about to invoke CLI/HTTP/SDK |
| `provider.response` | Provider returned (stdout/HTTP body); may be truncated preview |
| `provider.failure` | Non-zero / exception / empty failure |
| `provider.timeout` | Subprocess or HTTP timeout |
| `provider.malformed` | Response text not parseable as ACP JSON envelope |
| `acp.proposals` | Parsed proposal types after boundary translation |

Runtime still emits `acp.admit` / `acp.reject` in Logbook (`shouts.jsonl`) — authoritative for admission.

---

## 2. Happy-path sequence (observed)

Crew map: Foreman=`opencode`, Planner=`opencode-alt`, Developer=`opencode`, Reviewer=`opencode-alt`.

| Step | Crew | Role | ACP proposals (after parse) |
|------|------|------|-----------------------------|
| 1 | opencode | foreman | `mob.create`, 3×`mek.spawn`, `validate.request` |
| 2 | opencode-alt | planner | `artifact.ref`, `mek.complete` → `plan.md` |
| 3 | opencode | developer | `artifact.ref`, `mek.complete` → `deliverable.md` |
| 4 | opencode-alt | reviewer | `artifact.ref`, `mek.complete` → `review.md` |
| 5 | runtime | — | Boss Check → Job `completed` |

Traffic file: 12 events — 4 request / 4 response / 4 `acp.proposals`. **Zero** malformed on success path.

Envelope shape returned by providers (after translation):

```json
{
  "proposals": [
    {"type": "artifact.ref", "from_role": "mek:…", "payload": {"name": "…"}},
    {"type": "mek.complete", "from_role": "mek:…", "payload": {"role": "…"}}
  ],
  "artifact_name": "…",
  "artifact_body": "…",
  "notes": "…"
}
```

---

## 3. Failures / quirks observed

### 3.1 Developer contract forbids `escalate`

When Ollama returned unusable output, adapter proposed `escalate`. Runtime rejected:

`contract developer forbids escalate`

**Observation:** Only Foreman/Reviewer contracts allow `propose_escalate`. Planner/Developer failures must surface as empty proposals → `mek … did not propose mek.complete`.

**Adapter fix (no kernel change):** `failure_result()` respects contracts.

### 3.2 Nested markdown fences break naive JSON extraction

OpenCode developer returned ```` ```json ```` wrapping an `artifact_body` that itself contained ```` ```python ````. Regex fence parsers truncated early → `provider.malformed` despite valid JSON object.

**Fix:** brace-aware `extract_json_object`.

### 3.3 Ollama long-prompt timeout

`gemma4:e4b-it-qat` answered short PONG quickly; full ACP developer prompt hit urllib timeout (~180s). Direct Ollama remains **healthy** and useful for short traffic; long Mob steps need higher `ORKESTRATOR_OLLAMA_TIMEOUT` or smaller models.

### 3.4 OpenCode→Ollama model id

`opencode run -m ollama/gemma4:e4b-it-qat` → `ProviderModelNotFoundError`. Crew `opencode-ollama` integrated but not operational until OpenCode model registry includes the local model.

### 3.5 Claude Code

`claude -p` → `API Error: Unable to connect to API (ConnectionRefused)` without usable Anthropic auth. Health gated on `ANTHROPIC_API_KEY`.

### 3.6 OpenAI via OpenCode

Env key present but value `dummy` → HTTP 401. Health rejects dummy-like keys.

### 3.7 Cursor

No `CURSOR_API_KEY` / SDK → unhealthy. Adapter present.

### 3.8 OpenCode `acp` subcommand

Unrelated protocol (Agent Client Protocol). Not used for AgentOS ACP.

### 3.9 Missing `mek.complete` in model JSON

Models sometimes return `artifact_name`/`artifact_body` but omit `mek.complete` in `proposals`. Adapter normalizes by synthesizing `mek.complete` (+ `artifact.ref` if needed) for Mek roles when artifact fields present.

---

## 4. Retries

MVP runtime does **not** auto-retry provider calls on malformed JSON. Retries observed only as human/operator re-runs. Escalate consumes Job retry budget when admitted.

---

## 5. Invalid outputs (admission)

| Case | Runtime behaviour |
|------|-------------------|
| Illegal ACP type for role | `acp.reject` |
| Spoofed `from_role` | Bound to `expected_role` (ADR-SEC-01) |
| Path traversal artifact name | reject |
| Missing `mek.complete` | Job FAIL |
| Review without `Verdict: ACCEPT` | Boss Check FAIL (text gate; ADR-VAL-01) |

---

## 6. Provider-specific quirks (summary)

| Provider | Quirk |
|----------|-------|
| OpenCode | `--format json` NDJSON; concatenate `type=text` parts |
| OpenCode models | Free `opencode/*` models work without vendor keys |
| Ollama HTTP | `format:json` helps; still slow on large prompts |
| Claude Code | Needs network + Anthropic auth; plan permission mode used |
| Cursor | SDK one-shot; not the IDE `cursor.exe` binary |

---

## 7. Implications for EC-001B (design only — do not implement yet)

From **observed** traffic, semantic validation should account for:

1. Envelope JSON may embed fenced code in string fields.  
2. Proposal lists may be incomplete relative to artifact fields (adapter may normalize).  
3. Escalate is role-gated — validation of “provider error” ≠ escalate ACP.  
4. Timeouts and malformed are first-class failure modes distinct from admit rejects.  
5. Boss Check text `Verdict: ACCEPT` remains a weak semantic signal (known).

**STOP.** EC-001B must not start until this reference is reviewed.

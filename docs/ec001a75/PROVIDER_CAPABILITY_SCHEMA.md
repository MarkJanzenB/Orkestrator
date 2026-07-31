# PROVIDER_CAPABILITY_SCHEMA.md

**Mission:** EC-001A.75  
**Purpose:** Machine-oriented description of capability declaration (design schema; not implemented as runtime JSON Schema yet).

## Capability identifiers (MVP)

| Capability | Meaning | Used by roles |
|------------|---------|---------------|
| `foreman` | May run Foreman Role Contract | Foreman |
| `plan` | May run planner Mek | planner |
| `code` | May run developer Mek | developer |
| `review` | May run reviewer Mek | reviewer |

Runtime maps role → required capability today:

```text
planner → plan
developer → code
reviewer → review
foreman → foreman
```

## Logical schema (PC-1.0)

```json
{
  "$id": "agentos/provider-capability/v1",
  "type": "object",
  "required": ["name", "capabilities", "contract_version"],
  "properties": {
    "name": { "type": "string", "minLength": 1, "pattern": "^[a-z0-9][a-z0-9_-]*$" },
    "capabilities": {
      "type": "array",
      "items": { "enum": ["foreman", "plan", "code", "review"] },
      "uniqueItems": true,
      "minItems": 1
    },
    "contract_version": { "type": "string", "const": "PC-1.0" },
    "health": {
      "type": "object",
      "properties": {
        "probe": { "enum": ["binary", "auth", "model", "canary"] },
        "timeout_ms_max": { "type": "integer", "minimum": 1 }
      }
    },
    "limits": {
      "type": "object",
      "properties": {
        "call_timeout_s": { "type": "number", "minimum": 1 },
        "max_prompt_chars_recommended": { "type": "integer", "minimum": 1 },
        "max_artifact_bytes": { "type": "integer", "minimum": 1 }
      }
    },
    "error_taxonomy_supported": {
      "type": "array",
      "items": { "type": "string" }
    },
    "optional": {
      "type": "object",
      "properties": {
        "token_telemetry": { "type": "boolean" },
        "streaming_internal": { "type": "boolean" },
        "canary_endpoint": { "type": "boolean" }
      }
    }
  },
  "additionalProperties": false
}
```

## Mandatory vs optional fields

| Field | Mandatory for compliance docs? | Enforced in MVP runtime? |
|-------|-------------------------------|---------------------------|
| `name` | Yes | Yes (`ProviderAdapter.name`) |
| `capabilities` | Yes | Yes (assign check) |
| `contract_version` | Yes (docs) | No |
| `health.probe` | SHOULD | Partial (`health()` bool only) |
| `limits.call_timeout_s` | SHOULD | Adapter-local only |
| `optional.*` | MAY | No |

## Declared capabilities today (as-shipped)

All real coding crews declare `{foreman, plan, code, review}` except mocks’ fail crew (`plan` only).  
**Compliance note:** Declaring a capability without meeting PC-HLTH-2 for that backend is a contract violation (false advertising).

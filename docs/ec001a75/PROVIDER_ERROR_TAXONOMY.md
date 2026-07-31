# PROVIDER_ERROR_TAXONOMY.md

**Mission:** EC-001A.75  
**Maps:** EC-001A.5 failure catalog F1–F12 → stable codes for adapters, runtime, monitoring

## Design rules

1. Taxonomy is **provider-neutral**.
2. Adapters MUST map vendor errors → taxonomy codes in `notes` and/or traffic (`PC-ERR-1`).
3. Runtime SHOULD key recovery on taxonomy, not vendor strings (future).
4. Codes are stable; new codes require ADR.

## Codes

| Code | Meaning | Typical layer detect | Retryable? | User-visible |
|------|---------|----------------------|------------|--------------|
| `AUTH` | Missing/invalid credentials | Adapter health / call | No (until fixed) | Yes |
| `NETWORK` | Connection refused / DNS / TLS | Adapter | Maybe | Yes |
| `MODEL_UNAVAILABLE` | Model/backend not configured | Adapter health/call | No | Yes |
| `TIMEOUT` | Deadline exceeded | Adapter | Maybe (1×) | Yes |
| `MALFORMED` | Unparseable envelope | Adapter parse | Maybe (1×) | Yes |
| `ACP_INVALID` | Unknown/illegal ACP after parse | Adapter / future schema | No | Yes |
| `ROLE_VIOLATION` | Proposal forbidden by Role Contract | Runtime admit | No | Yes |
| `INCOMPLETE` | Missing `mek.complete` / required artifact | Runtime / adapter | Maybe | Yes |
| `VENDOR_5XX` | Upstream 5xx / crash | Adapter | Maybe | Yes |
| `VENDOR_4XX` | Upstream 4xx (non-auth) | Adapter | No | Yes |
| `SANDBOX` | Artifact path/size reject | Runtime | No | Yes |
| `BUDGET` | Token/context/retry exhausted | Runtime | No | Yes |
| `INTERNAL` | Unexpected adapter/runtime bug | Either | No | Yes |

## Mapping from EC-001A.5 catalog

| Legacy ID | Taxonomy code |
|-----------|---------------|
| F1 | `AUTH` / `NETWORK` |
| F2 | `MODEL_UNAVAILABLE` |
| F3 | `VENDOR_5XX` |
| F4 | `TIMEOUT` |
| F5 / F8 | `MALFORMED` (parse) |
| F6 | `INCOMPLETE` |
| F7 | `ROLE_VIOLATION` |
| F9 | `ACP_INVALID` |
| F10 | `ROLE_VIOLATION` (spoof ignored / reject) |
| F11 | `TIMEOUT` / `INTERNAL` |
| F12 | `MODEL_UNAVAILABLE` (health lie) |

## Ownership

| Code family | Adapter | Runtime | EC-001B | Monitoring |
|-------------|---------|---------|---------|------------|
| AUTH/NETWORK/MODEL/TIMEOUT/MALFORMED/VENDOR_* | Primary | Consume | — | Alert |
| ROLE_VIOLATION/SANDBOX/BUDGET | Emit if possible | Primary | — | Alert |
| ACP_INVALID (schema) | Pre-filter | Admit | Schema rules | Metric |
| Semantic “wrong answer” | — | Boss Check | Primary | Metric |

## Non-goals

- Taxonomy does **not** encode OpenCode vs Ollama string matching in the kernel.
- Taxonomy does **not** replace Role Contracts or ACP types.

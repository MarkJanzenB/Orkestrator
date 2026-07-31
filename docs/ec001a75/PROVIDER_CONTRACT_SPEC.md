# PROVIDER_CONTRACT_SPEC.md

**Mission:** EC-001A.75  
**Status:** Spec (design only — not yet enforced beyond existing runtime gates)  
**Evidence base:** EC-001A, EC-001A.5 (`docs/ec001a5/`)  
**Normative keywords:** MUST / SHOULD / MAY (RFC 2119)

---

## 1. Purpose

A **Provider Contract** is the minimum behavioral guarantee any Crew must meet to participate in AgentOS.

- The **runtime** encodes **no** vendor-specific branches.
- **Adapters** translate vendor I/O → contract-shaped `AdapterResult`.
- **Providers** (underlying CLIs/APIs) are untrusted; adapters absorb quirks.

This document is the provider-independent contract. Implementation quirks belong in adapter docs / `PROVIDER_QUIRKS.md`, not in the kernel.

---

## 2. Actors and boundary

```
Vendor process/API  →  ProviderAdapter (Crew)  →  OrkestratorRuntime
     untrusted              contract party           authority
```

| Layer | Owns |
|-------|------|
| Vendor | Reasoning, tokens, native protocols |
| Adapter | Health truthfulness, timeouts, parse, error taxonomy mapping, Role-Contract-safe proposals |
| Runtime | Admission, budgets, lifecycle, Boss Check, persistence |
| EC-001B (future) | Semantic/schema validation of admitted content |
| Ops monitoring | SLOs, canaries, credential rotation |

---

## 3. Mandatory interface (MUST)

Aligned with `ProviderAdapter` (`adapters/base.py`):

| Requirement | ID | Statement |
|-------------|-----|-----------|
| Stable identity | PC-ID-1 | Crew MUST expose immutable `name: str` unique in a registry. |
| Capabilities | PC-CAP-1 | Crew MUST declare `capabilities` ⊆ `{foreman, plan, code, review}`. |
| Health | PC-HLTH-1 | `health()` MUST return whether the Crew can **accept work now**. |
| Health honesty | PC-HLTH-2 | `health()==True` MUST imply a usable backend (binary **and** configured model/credentials), not merely “CLI installed”. *(Evidence: F12 opencode-ollama.)* |
| No mutation | PC-ISO-1 | `run_role` MUST NOT mutate runtime state, filesystem Job store, or Logbook. |
| Result shape | PC-RES-1 | `run_role` MUST return `AdapterResult` with `proposals: list[AcpMessage]` (possibly empty) and optional artifact fields. |
| Proposal flag | PC-ACP-1 | Every returned ACP message intended for admission MUST be representable as `proposal=True` content (runtime binds identity). |
| Role obedience | PC-ROLE-1 | Proposal types MUST be allowed by the executing Role Contract. |
| Completion | PC-DONE-1 | For Mek roles (`planner`/`developer`/`reviewer`), a **productive** success MUST include artifact content and an admissible `mek.complete` (directly or via documented adapter normalization from artifact fields). |
| Failure visibility | PC-FAIL-1 | On timeout/auth/crash/malformed parse, adapter MUST fail closed: empty proposals and/or Role-allowed `escalate`, never silent success. |
| Timeout | PC-TIME-1 | Every vendor invocation MUST have a finite timeout; unbounded waits are non-compliant. *(Evidence: F11.)* |
| Secrets | PC-SEC-1 | Adapters MUST NOT log raw credentials or full secret-bearing env values. |

---

## 4. SHOULD requirements

| ID | Statement |
|----|-----------|
| PC-HLTH-3 | `health()` SHOULD be fast (target &lt; 1s) and side-effect free. |
| PC-TRAFFIC-1 | Adapters SHOULD emit structured traffic events (`provider.request/response/malformed/timeout/failure`, `acp.proposals`). |
| PC-ERR-1 | Failure `notes` SHOULD map to the Provider Error Taxonomy code. |
| PC-CTX-1 | Adapters SHOULD document max recommended prompt/context size for the Crew. |
| PC-RETRY-1 | Adapters SHOULD NOT infinite-retry; at most one local retry MAY be used if documented; Job-level retry remains runtime-owned. |
| PC-PARSE-1 | Adapters SHOULD use brace-aware JSON extraction when vendors wrap JSON in markdown. |

---

## 5. MAY (optional capabilities)

| ID | Statement |
|----|-----------|
| PC-TEL-1 | MAY report token usage in `extras` / traffic (not required for MVP). |
| PC-STREAM-1 | MAY use streaming vendor APIs internally; MUST still present a final `AdapterResult`. |
| PC-CANARY-1 | MAY expose a lightweight canary probe distinct from full `run_role`. |

---

## 6. Response format contract

### 6.1 Productive success (Mek)

MUST yield:

1. `artifact_name` + `artifact_body` (UTF-8 text), and  
2. Admissible proposals including `mek.complete` with `payload.role` matching the Mek role  
   (or equivalent normalization from artifact fields — adapter responsibility).

### 6.2 Productive success (Foreman)

MUST yield one or more Role-allowed proposals that enable Mob assembly under current MVP rules (typically `mob.create` + `mek.spawn` + optional `validate.request`).

### 6.3 Non-productive outcomes

MUST NOT be reported as healthy success:

- Escalate-only responses that merely wrap vendor errors (characterization: count as failure)
- Empty proposals with error notes
- HTTP/CLI failures

### 6.4 Envelope (adapter-internal)

Vendors need not speak AgentOS ACP. After translation, the logical envelope is:

```text
proposals: [{ type, from_role?, payload }]
artifact_name?: string
artifact_body?: string
notes?: string
```

Runtime consumes only `AdapterResult` / `AcpMessage` — never vendor NDJSON/HTTP directly.

---

## 7. ACP compliance (provider-facing via adapter)

| ID | Rule |
|----|------|
| PC-ACP-2 | `type` MUST be a known `AcpType` value before admit. |
| PC-ACP-3 | Adapter MUST NOT rely on vendor-supplied `from_role` for authority (runtime binds `expected_role`). |
| PC-ACP-4 | Forbidden Role actions MUST NOT be proposed (e.g. developer `escalate`). |
| PC-ACP-5 | Hallucinated/unknown types MUST be dropped or mapped to fail-closed outcome before admit. |

Schema-level payload validation is **EC-001B** (R8), not this mission’s implementation.

---

## 8. Timeout, retry, and budgets

| Concern | Contract | Owner today |
|---------|----------|-------------|
| Per-call timeout | MUST (PC-TIME-1) | Adapter |
| Job retry budget | Runtime `Budget.retry` | Runtime |
| Adapter local retry | MAY, documented, ≤1 | Adapter |
| Token/context meters | Runtime on artifact bytes | Runtime |
| Wall-clock Job time | Field reserved; not enforced | Deferred |

---

## 9. Artifact expectations

| ID | Rule |
|----|------|
| PC-ART-1 | Artifact names MUST be single path segments (runtime sandbox). |
| PC-ART-2 | Bodies MUST be text; size subject to `MAX_ARTIFACT_BYTES`. |
| PC-ART-3 | Nested markdown fences inside bodies are allowed; adapters MUST parse envelopes safely. |
| PC-ART-4 | Semantic fitness of bodies is **out of scope** for Provider Contract; belongs to Boss Check / EC-001B. |

---

## 10. Context limitations

| ID | Rule |
|----|------|
| PC-CTX-2 | Crew MUST accept `AdapterContext` fields without requiring privileged handles. |
| PC-CTX-3 | Crew SHOULD tolerate missing optional artifacts for early roles; developer/reviewer SHOULD use provided plan/deliverable when present. |
| PC-CTX-4 | If vendor context window is exceeded, adapter MUST fail closed with taxonomy `timeout` or `provider_failure`, not truncate silently into fake ACCEPT. |

---

## 11. Separation: quirk vs expectation

| Item | Type | Where it lives |
|------|------|----------------|
| OpenCode NDJSON concatenation | Quirk | Adapter |
| Ollama `format:json` | Quirk | Adapter |
| Nested ``` in artifact_body | Quirk | Adapter parse |
| `health()` false when unusable | **Expectation** | Contract PC-HLTH-2 |
| Finite timeout | **Expectation** | Contract PC-TIME-1 |
| Role allow-list | **Expectation** | Role Contracts + PC-ROLE-1 |
| `Verdict: ACCEPT` text | Runtime Boss Check (weak) | Validation / EC-001B |
| Vendor model id strings | Quirk/config | Ops / env |

---

## 12. Versioning

- Contract version: **PC-1.0** (this document).  
- Future breaking changes require ADR.  
- Adapters MAY declare `contract_version` in docs; runtime enforcement of version field is future work.

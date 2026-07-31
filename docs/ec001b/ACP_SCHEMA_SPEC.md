# ACP_SCHEMA_SPEC.md

**Mission:** EC-001B Stage 2  
**Validator:** `AcpSchemaValidator` (`validation/schema.py`)

## Scope

Structural correctness only — types, required fields, envelope integrity.  
No interpretation of artifact meaning.

## Rules

| Check | Code |
|-------|------|
| Message present | `SCHEMA_NO_MESSAGE` |
| `type` is `AcpType` | `SCHEMA_TYPE` / `SCHEMA_UNKNOWN_TYPE` |
| `payload` is dict | `SCHEMA_PAYLOAD_TYPE` |
| Required keys per type | `SCHEMA_MISSING_FIELD` |
| Field JSON types | `SCHEMA_FIELD_TYPE` |
| Artifact name single segment | `SCHEMA_ARTIFACT_NAME` |
| `verdict` ∈ {ACCEPT, REVISE} when set | `SCHEMA_VERDICT` |

## Required payload keys (MVP)

| ACP type | Required keys |
|----------|---------------|
| mek.spawn | role |
| mek.assign | mek_id, role, crew |
| mek.complete | role |
| artifact.ref | name |
| validate.result | ok |

Others: no required keys (empty tuple).

## Enforcement

Runs on every `admit_proposal` **before** legacy `_validate_proposal` budget/sandbox checks.

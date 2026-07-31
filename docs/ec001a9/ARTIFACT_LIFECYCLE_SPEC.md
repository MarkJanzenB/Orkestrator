# ARTIFACT_LIFECYCLE_SPEC.md

**Contract:** XC-1.0  
**Code today:** `ARTIFACT_REF` admit, `safe_artifact_path`, `MAX_ARTIFACT_BYTES`, Job.artifacts

## Artifact states

```text
PROPOSED → ADMITTED → COMMITTED → (referenced by later roles) → ARCHIVED (session persist)
                ↘ REJECTED (no write)
```

| State | Meaning |
|-------|---------|
| PROPOSED | Adapter/Mek offered name[+body] via ACP or AdapterResult |
| ADMITTED | Passed V1 (role, size, path, budget pre-check) |
| COMMITTED | Bytes written under session `artifacts/` + Job.artifacts map |
| REJECTED | Admission failed; no file, no map entry |
| ARCHIVED | Survives in session dir / job snapshot after Job end |

## Normative rules

| ID | Rule |
|----|------|
| XC-ART-1 | Only runtime MAY commit artifacts. |
| XC-ART-2 | Names MUST be single path segments (no traversal, no subdirs). |
| XC-ART-3 | Size MUST NOT exceed `MAX_ARTIFACT_BYTES`. |
| XC-ART-4 | Commit MUST charge token/context budgets (byte proxy) or reject. |
| XC-ART-5 | MVP required names for Boss Check: `plan.md`, `deliverable.md`, `review.md`. |
| XC-ART-6 | Later Meks MUST observe committed artifacts via AdapterContext. |
| XC-ART-7 | Rejected proposals MUST NOT leave partial files outside sandbox policy. |
| XC-ART-8 | Overwrite of same name in one Job: last admitted commit wins (document; avoid unless intended). |

## Proposal forms

1. **AdapterResult.artifact_name/body** — runtime synthesizes admit path  
2. **ACP `artifact.ref` with body** — admit executes write  
3. **ACP `artifact.ref` without body** — reference only; ignored for write if no body  

## Review artifact

- `review.md` is an artifact under this lifecycle  
- Verdict semantics are validation (V3 / EC-001B), not commit rules  

## Retention

| Topic | XC-1.0 | MVP |
|-------|--------|-----|
| Session retention policy | SHOULD exist | Unbounded sessions (known limitation) |
| Cross-session Workshop memory | Constitutional target | Not implemented |

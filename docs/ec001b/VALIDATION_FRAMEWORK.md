# VALIDATION_FRAMEWORK.md

**Mission:** EC-001B Stage 1  
**Package:** `orkestrator.validation`

## Components

| Type | Role |
|------|------|
| `ValidationIssue` | code, message, path, severity, stage |
| `ValidationResult` | ok, issues, stage; `.reasons` for MVP compat |
| `ValidationContext` | job, message, expected_role, extras |
| `Validator` protocol | `name` + `validate(ctx) -> ValidationResult` |
| `ValidatorRegistry` | name → validator |
| `ValidationPipeline` | ordered run; **fail-closed** on any `severity=error` |

## Error propagation

1. Validators return issues; they do not mutate Job state.  
2. Pipeline aggregates; `ok=False` if any error.  
3. Admission: `AdmissionError` with joined reasons; `acp.reject` logged.  
4. Boss Check: Job `failed` with `error` from reasons; `validate.result` includes `issues[]`.

## Registration

Pipelines construct validators explicitly:

- Admission: `admit.admission_pipeline()`  
- Boss Check: `boss.boss_check_pipeline()`  

No provider-specific validators.

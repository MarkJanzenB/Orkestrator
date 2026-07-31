# MVP Test Report

## How to run

```bash
python -m pip install -e ".[dev]"
pytest -q
ork demo
```

## Cases

| Test | Intent | Expected |
|------|--------|----------|
| `test_mvp_happy_path` | Full workflow + multi-crew Mob | Job completed, artifacts, logbook |
| `test_foreman_swap_by_config` | Provider independence | Foreman crew = mock-beta via config |
| `test_reject_illegal_foreman_proposal` | ACP admission | AdmissionError, no state write |
| `test_unhealthy_crew_fails_observably` | Failure visibility | Job failed with unhealthy reason |
| `test_adapters_share_interface` | Replaceability | Same capabilities surface |
| `test_providers_never_in_registry_privilege` | No privileged provider | Contracts forbid privileged actions |

## Architecture answer (provisional)

With mock adapters, **yes**: deterministic runtime can orchestrate multiple interchangeable providers through role contracts and ACP admission without provider-specific privileged paths.

**Caveat:** Real provider adapters may force ADR revisions (session control, cancel, streaming). See Recommended Next Steps.

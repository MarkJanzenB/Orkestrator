# ALPHA_SUCCESS_METRICS.md

**Mission:** ALPHA-000  
**Use:** Acceptance language for ALPHA-001+ reviews. Measure what Alpha claims.

Legend: **Gate** = must for milestone · **Trend** = track over Alpha · **Aspirational** = later

---

## 1. Installation & packaging

| Metric | Target | Type | Notes |
|--------|--------|------|-------|
| Fresh venv install success | ≥95% on supported Python (≥3.11) | Gate (ALPHA-007) | `pip install` → import `orkestrator` |
| `ork` entry point present | 100% after install | Gate | `ork --help` exits 0 |
| Version coherence | pyproject ↔ tag ↔ docs | Gate (ALPHA-001/007) | Intent `v0.1.0-MVP` then Alpha bumps |

## 2. Onboarding & WarBoss path

| Metric | Target | Type | Notes |
|--------|--------|------|-------|
| `ork demo` success (mocks) | 100% on clean install | Gate (ALPHA-001) | Baseline |
| Time to first mock Job complete | ≤5 min from README | Trend | Stopwatch study / self-test |
| Onboarding completion (demo→docs→supported live attempt) | ≥80% of trial operators | Trend | Survey or observed |
| First supported live Job success (OpenCode pair, healthy host) | ≥70% when health true | Trend | Conditional on PE-01 env |

## 3. Provider detection & policy

| Metric | Target | Type | Notes |
|--------|--------|------|-------|
| Supported-crew list accuracy vs cert | 100% match docs | Gate (ALPHA-001) | No silent extras |
| Unsupported crew warning/block rate | 100% when policy on | Gate | PE-05 |
| Provider health true ⇒ productive canary (supported only) | ≥90% canary Jobs | Gate (expand) | Before adding to supported set |
| Live cert matrix coverage | Documented per crew | Trend | Present / health / certified columns |

## 4. CLI usability

| Metric | Target | Type | Notes |
|--------|--------|------|-------|
| Structured exit codes documented + stable | Yes | Gate (ALPHA-003) | CI-usable |
| Machine-readable Job summary default or flag | Yes | Gate (ALPHA-003) | JSON path already partial |
| Operator can find last reject without raw dig | Yes | Gate (ALPHA-006) | Inspect command |
| Support tickets / “how do I…” doc gaps | Declining | Trend | Qualitative |

## 5. Runtime reliability

| Metric | Target | Type | Notes |
|--------|--------|------|-------|
| pytest regression | 100% pass before merge | Gate always | Count may grow; never silent skip of trust tests |
| Security re-validation subset | 7/7 class attacks still rejected | Gate on trust PRs | From EC-VALIDATION-01 |
| Structured verdict required (default) | 100% production Jobs | Gate (ALPHA-001) | No text-only accept |
| Hung-adapter abort within configured bound | ≥99% of injected hangs | Gate (ALPHA-005) | Failure injection |
| Stability soak | ≥20 consecutive Jobs green on mock | Trend | Reuse cert pattern |

## 6. Configuration reliability

| Metric | Target | Type | Notes |
|--------|--------|------|-------|
| Invalid crew map fail-closed | 100% | Gate | Assign-time |
| Timeout knobs honored | Documented + tested | Gate (ALPHA-002) | |
| Config precedence (flag > env > file > default) | Documented | Gate (ALPHA-003) | Keep simple |

## 7. First-job / workflow success

| Metric | Target | Type | Notes |
|--------|--------|------|-------|
| Mock happy-path Job success | 100% | Gate | |
| Supported live multi-crew Job success | ≥1 composition certified; re-soak ≥90% | Trend | Crew A baseline |
| REVISE→replan reaches terminal success or explicit fail | ≥95% of revise scenarios in suite | Gate (ALPHA-004) | |
| False-terminal REVISE rate | →0 in suite | Gate (ALPHA-004) | |

## 8. Performance (baselines, not vanity)

| Metric | Target | Type | Notes |
|--------|--------|------|-------|
| Mock Job wall time | Within ±20% of EC-VALIDATION baseline | Trend | See `PERFORMANCE_BASELINE.md` |
| CLI startup to help | ≤2s cold typical laptop | Aspirational | |
| Live OpenCode multi-crew Job | Record p50/p95; no regress >2× without note | Trend | Cert ~32.5s Crew A reference |

## 9. Observability

| Metric | Target | Type | Notes |
|--------|--------|------|-------|
| Traffic JSONL optional path works | 100% when flag set | Gate | Already exists; keep |
| Audit export round-trip | Sample job exportable | Gate (ALPHA-008) | |
| Success metrics collectable without fork | Checklist runnable | Trend | |

## 10. How to use in reviews

1. Mission order cites metrics IDs from this file.  
2. Final report: pass/fail per Gate metric; Trend optional.  
3. Do not invent new Gate metrics mid-sprint without amending this file.

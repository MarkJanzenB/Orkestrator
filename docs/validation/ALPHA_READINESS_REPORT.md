# ALPHA_READINESS_REPORT.md

**Mission:** EC-VALIDATION-01  
**Decision required:** one of four enum values only

---

## Decision

# READY FOR ALPHA WITH LIMITATIONS

---

## Evidence for readiness

1. Architecture / PC-1.0 / XC-1.0 / semantic validation / hardening declared complete prior to this mission.
2. Regression suite green (**48 passed**).
3. Normal ops certification **6/6** (mock full pipeline).
4. Security re-validation **7/7** attacks rejected (identity, completion, traversal, duplicates, forged runtime, structured verdict).
5. Failure injection **10/10** fail-closed with cleanup where applicable.
6. Stability **20/20** consecutive Jobs; unique sessions; Mob teardown + persist OK.
7. Live multi-crew Job **Crew A** (`opencode` / `opencode-alt` / `opencode`) **COMPLETED** in ~32.5s with validation=true.

## Limitations (must travel with Alpha)

| Limitation | Evidence |
|------------|----------|
| OpenRouter / OpenAI / Claude / Cursor not certified live | Health false / no credentials this host |
| Ollama not certified live | Health false; EC-001A.5 historically unreliable |
| `opencode-ollama` health true but not used in cert Job | A.5 productive success 0% historically |
| Only one live multi-crew composition executed this mission | Crew B/C skipped |
| Boss Check text fallback residual | Spoof if structured verdict omitted |
| Time budget phase-boundary only | No mid-adapter hard cancel |
| No Job queue / parallelism | ADR-DEFER-01 |

## Why not unrestricted READY FOR ALPHA

Insufficient live provider matrix (auth-gated crews + ollama down). Alpha may proceed for **OpenCode-shaped** adapters under documented limits — not for claiming universal provider readiness.

## Why not NOT READY / BLOCKED

Critical trust-boundary findings from QA are closed; certification scenarios for the control plane passed; one real multi-crew path works. No blocking defect prevented certification completion.

## Alpha entry conditions (recommended)

1. Treat OpenCode + OpenCode-alt as the supported live pair.
2. Require structured `verdict` on reviewer complete for production Jobs.
3. Gate unhealthy crews at assign (already fail-closed).
4. Re-run Group B when credentials/health available before expanding Alpha provider set.

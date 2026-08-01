# BETA-HARDENING-04 — Convergence Report

**Date:** 2026-08-01  
**Status:** COMPLETE — await Independent CTO review  
**Phase:** Beta Hardening  
**Theme:** Live Runtime Validation & End-to-End Confidence  
**Runtime Freeze:** HELD · **Runtime Authority:** INTACT  
**pytest:** **104 passed**  
**Runtime Impact:** NONE (presentation/docs honesty only)

============================================================

## 1. Architecture Assessment

| Surface | Change? | Notes |
|---------|---------|-------|
| Runtime Architecture | **NO** | Untouched |
| Provider Contract (PC-1.0) | **NO** | Untouched |
| Execution Contract (XC-1.0) | **NO** | Untouched |
| Semantic Validation | **NO** | Untouched |
| Runtime Hardening / Security | **NO** | Untouched |
| Runtime Authority | **NO** | Intact |
| Auto provider selection | **REJECTED** | Out of scope / intentional |

**Verdict:** ALL NO. No ADR.

============================================================

## 2. Field Test Review

### Evidence sources reviewed

| Source | Availability | Result |
|--------|--------------|--------|
| FIELD-TEST-01 | Chat/handover (MD intentionally not kept in repo) | Live Supported pair PASS with known friction; friction closed or documented in BH-03 |
| FIELD-TEST-02 | **Not available** / not started | No formal packet |
| EC-VALIDATION-01 Crew A | docs/validation/* | Live opencode + opencode-alt COMPLETED ~32.5s, validation=true |
| Workspace live Job 410c49e1 | .orkestrator/sessions/.../jobs/410c49e1-….json | foreman_crew=opencode; opencode-alt present; status=completed; validation_passed=true; timeline length 11 |
| Host this mission | ork crews --registry real | opencode + opencode-alt **healthy**; OpenCode on PATH |
| Operator loop (mock) | demo → doctor → export latest → gc | All succeeded this mission |
| Audit export | orkestrator.audit.v1 pack | schema ok; timeline present; fail-closed path unchanged |
| BH-03 CLI recipes | ork --help / operator guide | Detected≠selected + Supported-pair one-liner present |

### End-to-end confidence (Supported live path)

Documented Supported pair recipe matches cert and field Jobs. Runtime propose→validate→execute held on live evidence. Ops tooling (jobs/doctor/export/gc) works over Runtime-owned snapshots without claiming certification.

============================================================

## 3. Finding Classification

| ID | Finding | Class | Disposition |
|----|---------|-------|-------------|
| F01 | Detected OpenCode ≠ selected crews | Intentional Design | Keep; BH-03 honesty retained |
| F02 | Long Supported-pair command | Operator Experience | Recipe retained; no --live preset |
| F03 | --registry flag order | Operator Experience | Fixed in BH-03; re-verified |
| F04 | Provider vs crew vs helper | Operator Experience | Glossary retained |
| F05 | Volatile session-on-exit | Rejected | YAGNI; not built |
| F06 | Technical CLI panic | Operator Experience | Plain skin retained |
| F07 | Operator guide said "no retention GC yet" | Documentation Defect | Fixed — points to ork retention / ork gc |
| F08 | Docs claimed timeline_events line; plain skin omitted count/logbook | Documentation Defect + Operator Experience | Restored plain Timeline events + Logbook + ops tip; docs wording aligned |
| F09 | Mid-adapter hang / no process kill | Future ADR | Deferred; out of scope this mission |
| F10 | Text Boss Check spoof residual | Intentional Design / Known limitation | Unchanged; structured verdict preferred |
| F11 | FIELD-TEST-02 missing | Engineering Improvement | Optional future formal field packet; not blocking |
| F12 | Health probe cache / auto-default / TUI | Rejected | Explicitly out of scope |
| F13 | Live Job 410c49e1 COMPLETED with timeline | Intentional Design (success) | Confirms Runtime + Supported pair |
| F14 | Doctor certification:false | Intentional Design | Preserved |

No Runtime Defect found in reviewed live/mock evidence.

============================================================

## 4. Implementation Summary

| Change | Why |
|--------|-----|
| format_job_result: Timeline events N, Logbook path, ops-loop tip | Align plain CLI with documented ALPHA-009/operator loop |
| ALPHA_OPERATOR_GUIDE: GC tip; inspect-results wording; ops-loop recipe | Close documentation defects |
| CONFIGURATION_REFERENCE timeline note | Match plain wording |
| Living SoT / changelog / limitations | BH-04 status + pytest 104 |
| test_format_job_result_timeline_and_logbook | Regression for new plain lines |

**Not implemented:** live re-soak Job (existing workspace + cert evidence sufficient); --live preset; process supervision; auto-default; FIELD-TEST-02 pack.

============================================================

## 5. Engineering Assessment

- Ponytail: docs-first for F07; one skin function for F08; no new modules/deps/verbs
- Fail closed unchanged
- Smallest production-ready honesty patch

============================================================

## 6. Documentation Review

| Doc | Action |
|-----|--------|
| ALPHA_OPERATOR_GUIDE.md | Fixed GC claim; inspect/timeline/ops-loop honesty |
| CONFIGURATION_REFERENCE.md | Timeline plain wording |
| KNOWN_LIMITATIONS.md | BH-04 note |
| Living SoT / README / changelog / plans | BH-04 complete; await CTO |
| Historical cert/validation reports | Left historical |

============================================================

## 7. Regression Testing

| Suite | Result |
|-------|--------|
| New plain result regression | Pass |
| Full pytest -q | **104 passed** |
| Mock operator loop | demo + doctor + export latest + gc dry-run OK |
| Real crew health probe | opencode + opencode-alt healthy |

============================================================

## 8. Repository Impact

Presentation + living/operator docs only. No package API break. Job defaults still mocks until explicit crew map.

============================================================

## 9. Runtime Impact

**NONE.** Admission, ACP, validation, persistence, adapters unchanged.

============================================================

## 10. Risk Assessment

| Risk | Mitigation |
|------|------------|
| Operators trust doctor as cert | certification:false + wording retained |
| Stale historical docs still say timeline_events | Living operator/config guides fixed; ALPHA009 reports remain historical |
| Live providers flake on other hosts | Limitations + Supported-pair policy unchanged |

============================================================

## 11. Technical Debt Review

| Item | Status |
|------|--------|
| Mid-adapter hard kill | Future ADR — unchanged |
| Heuristic audit redaction | Unchanged |
| FIELD-TEST-02 formal packet | Optional engineering improvement |
| --live preset | Deferred (recipe enough) |
| Dual ADR trees | Historical |

============================================================

## 12. Convergence Assessment

| Question | Answer |
|----------|--------|
| Doc ↔ actual for operator loop | Aligned after F07/F08 fixes |
| Live Supported pair confidence | **Confirmed** (cert + workspace Job 410c49e1 + healthy crews) |
| Capability creep | None |
| Freeze held? | **Yes** |

**CTO assessment: PASS.**

============================================================

## 13. Recommendations

1. Keep Detected ≠ selected; do not auto-default OpenCode.
2. Optional formal FIELD-TEST-02 packet only if CTO wants recurring live soak evidence in-repo.
3. Process-supervision ADR only if hung adapters dominate.
4. Do not auto-open ALPHA-014 / BH-05.

============================================================

## STOP

Do not open another mission until Independent CTO Review.

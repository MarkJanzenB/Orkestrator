# BETA-HARDENING-03 — Convergence Report

**Date:** 2026-08-01  
**Status:** COMPLETE — await Independent CTO review  
**Phase:** Beta Hardening  
**Theme:** Operator experience & CLI ergonomics (FIELD-TEST-01 friction)  
**Runtime Freeze:** HELD · **Runtime Authority:** INTACT  
**pytest:** **103 passed**  
**Classification:** Operator Experience Only · Runtime Impact NONE

---

## 1. Architecture Assessment

| Surface | Change? | Notes |
|---------|---------|-------|
| Runtime Architecture | **NO** | Untouched |
| Provider Contract (PC-1.0) | **NO** | Untouched |
| Execution Contract (XC-1.0) | **NO** | Untouched |
| Semantic Validation | **NO** | Untouched |
| Runtime Hardening / Security | **NO** | Untouched |
| Runtime Authority | **NO** | Intact — presentation/docs only |
| Silent OpenCode auto-default | **REJECTED** | Detected ≠ selected remains intentional |

**Verdict:** ALL NO — proceed within mission scope. No ADR.

---

## 2. Implementation Summary

### FIELD-TEST-01 classification

| Finding | Class | Disposition |
|---------|-------|-------------|
| OpenCode on PATH but Job used mocks | Intentional design | Document + doctor/crews honesty; no auto-select |
| Long Supported-pair command | CLI usability / docs | One-line recipe in `ork --help` + operator guide |
| `--registry` must precede subcommand | CLI usability (+ docs that showed the reverse) | Dual flag order via argparse SUPPRESS on subparsers |
| Provider vs crew vs helper | Documentation / glossary | Epilog + operator friction table |
| Volatile session-on-exit | Intentional / YAGNI | Not built; documented as non-feature |
| Technical CLI panic | Presentation (already mitigated) | Kept plain default; `--json` for dumps |

### Delivered

| Work package | Change |
|--------------|--------|
| CLI help | Epilog: recipes, Detected≠selected, crew=helper, dual flag note |
| Flag order | `--registry` / `--workspace` before **or** after subcommand |
| Role help text | Defaults called out as practice mocks |
| Doctor / crews skin | Tips: found ≠ selected; run still defaults to mocks |
| Operator guide | §4.D friction table + one-line Supported-pair paste |
| Config reference | Flag-order + Detected≠selected notes |
| Living SoT | PROJECT_STATE / README / master plan / roadmap / changelog / limitations / packaging |

### Not delivered (rejected / deferred)

- Silent OpenCode auto-default  
- `--live` preset  
- Volatile sessions  
- Process-supervision ADR  
- Runtime / PC / XC / worker behavior changes  

### Code touchpoints

| File | Role |
|------|------|
| `src/orkestrator/cli.py` | Epilog + dual globals |
| `src/orkestrator/skin.py` | Doctor / crews tips |
| `tests/test_plain_cli.py` | Presentation + flag-order checks |
| Operator / config / living docs | Honesty + recipes |

---

## 3. Engineering Assessment

- Ponytail: reuse argparse; `default=SUPPRESS` on subparser globals so pre-command values are not clobbered  
- No new dependencies  
- No new CLI verbs  
- Smallest production-ready surface for documented friction  

---

## 4. Operator Experience Assessment

| Friction | After BH-03 |
|----------|-------------|
| Detected ≠ selected surprise | Called out in doctor, crews tip, help, operator guide |
| Copy-paste live pair | One-liner in help + guide |
| Flag order | Both orders work; docs match |
| Glossary | crew = helper = provider adapter |
| Auto-magic temptation | Explicitly refused |

---

## 5. Documentation Review

| Doc | Action |
|-----|--------|
| `ALPHA_OPERATOR_GUIDE.md` | Friction table + paste recipe |
| `CONFIGURATION_REFERENCE.md` | Dual flag order + Detected≠selected |
| `KNOWN_LIMITATIONS.md` | BH-03 note |
| Living SoT / changelog / packaging | Aligned to BH-03 / pytest 103 |
| Historical Alpha/Beta reports | Left historical |

---

## 6. Testing Summary

| Suite | Result |
|-------|--------|
| New/updated plain-CLI tests | Flag either-side + help epilog + skin tips |
| Full `pytest -q` | **103 passed** |

---

## 7. Repository Impact

Presentation/docs only. No package API break. argparse accepts more flag placements; Job defaults unchanged (still mocks until explicit crew map).

---

## 8. Runtime Impact

**NONE.** Propose → validate → execute → commit unchanged. No adapter, admission, validation, or persistence changes.

---

## 9. Risk Assessment

| Risk | Mitigation |
|------|------------|
| Operators still expect auto-OpenCode | Explicit wording in doctor/help/guide |
| Dual flags confuse “which wins” | Last explicit `--registry` wins if both sides set |
| Docs drift again | Living SoT updated this mission; pytest count in report |

---

## 10. Technical Debt Review

| Item | Status |
|------|--------|
| Mid-adapter hard kill | Deferred (ADR) — unchanged |
| Heuristic redaction | Unchanged |
| Health probe cache | Future inspiration only |
| `--live` preset | Deferred (YAGNI while recipe exists) |
| Process supervision ADR | Not opened |

---

## 11. Convergence Assessment

| Question | Answer |
|----------|--------|
| Implementation ↔ architecture | Aligned — UX only |
| Undocumented drift | Living SoT refreshed |
| Capability creep | None (no new verbs, no auto-default) |
| FIELD friction reduced? | **Yes** (honesty + ergonomics) |

**CTO assessment: PASS.**

---

## 12. Recommendations

1. Keep Detected ≠ selected; do not add silent OpenCode default.  
2. Prefer recipe/docs over `--live` preset unless operators still stumble.  
3. Open process-supervision **only** via explicit ADR if hung adapters dominate.  
4. Next mission only after CTO order — do not auto-open ALPHA-014 / BH-04.

---

## STOP

Do not open another mission until Independent CTO Review.

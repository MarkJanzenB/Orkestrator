# BETA-HARDENING-01 — Convergence Report

**Date:** 2026-07-31  
**Status:** COMPLETE — await Independent CTO review  
**Phase:** Beta Hardening (not feature expansion)  
**Batch theme:** Operator trust — diagnostics integrity + export fail-closed validation  
**Runtime Freeze:** HELD · **Runtime Authority:** INTACT  
**pytest:** **86 passed**  
**Git:** `8fa95ee`

---

## 1. Implementation work

### Chosen missions (tightly related)

| ID | Focus | Result |
|----|--------|--------|
| BH-01 | Doctor trust signals | `severity` / `exit_code` / `checks` / status counts / corrupt job scan |
| BH-02 | Export validation | Fail-closed snapshot + pack validators before emit |
| BH-03 | Regression / failure injection | `tests/test_beta_hardening_01.py` |
| BH-04 | Documentation honesty | Operator guide, limitations, living SoT, this report |

**Justification:** After ALPHA-013, operators had inspect/export/gc but doctor always looked “fine” on broken retention/corrupt JSON, and export could emit packs from incomplete snapshots. Trustworthiness > new features.

### Files added

| File | Role |
|------|------|
| `tests/test_beta_hardening_01.py` | Doctor codes + export reject + pack tamper |
| This report | Single convergence SoT |

### Files modified

| File | Role |
|------|------|
| `src/orkestrator/workspace_ops.py` | Integrity scan; doctor severity model |
| `src/orkestrator/audit.py` | `require_exportable_snapshot`, `validate_audit_pack` |
| `src/orkestrator/cli.py` | Doctor exit codes; export re-validate |
| Operator / limitations / living SoT | Docs |

### Runtime changes

**None.** No Job execution, admission, ACP, providers, or persistence model changes.

---

## 2. Architecture assessment

| Surface | Verdict |
|---------|---------|
| Runtime Authority | Preserved — tooling reads Runtime-owned JSON only |
| Frozen contracts (PC/XC/hardening/validation/security) | Untouched |
| Layering | Ops CLI skin only; validators stay in audit/workspace_ops |
| Speculative architecture | Rejected (no health cache, no process kill, no GUI) |

---

## 3. Engineering assessment

- Ponytail: reuse existing modules; stdlib `Counter`; no new deps  
- Exit model: `0=ok`, `1=warn` (integrity), `2=fail` (workspace/retention)  
- `opencode_missing` is **info** (does not fail CI on mock-only hosts)  
- Doctor explicitly sets `certification: false`

---

## 4. Documentation review

| Item | Action |
|------|--------|
| Operator guide doctor row | Updated for severity/exit |
| Known limitations | Beta Hardening-01 note |
| Living SoT | Phase → Beta Hardening |
| ARCH-001/002 lessons | Followed — no re-analysis; process kill still deferred |

---

## 5. Testing summary

| Suite | Result |
|-------|--------|
| `tests/test_beta_hardening_01.py` | 7 cases |
| Full `pytest -q` | **86 passed** (79 + 7) |

---

## 6. Repository impact

Small, localized ops/audit surface. No package API break beyond doctor JSON growth (additive fields). Existing ALPHA-013 tests remain valid.

---

## 7. Runtime impact

**None** on propose → validate → execute → commit.

---

## 8. Risk assessment

| Risk | Mitigation |
|------|------------|
| Warn exit=1 surprises operators | Documented; corrupt JSON is real signal |
| Stricter job listing skips incomplete files | Intentional; corrupt counted separately |
| Over-trusting doctor as cert | `certification: false` + stdout note |

---

## 9. Technical debt review

| Debt | Status |
|------|--------|
| Mid-adapter hard kill | Deferred (ADR) |
| Heuristic redaction | Unchanged |
| Process health cache | Future inspiration only |
| Dual ADR trees | Historical |

---

## 10. Convergence report

### What this batch adopted

- Doctor severity + integrity checks  
- Fail-closed audit export validation  
- Regression coverage for corrupt workspace / bad retention / incomplete snapshots  

### What architecture accepted

- Ops diagnostics refinement without thaw  
- Fail-closed tooling validators (same spirit as Runtime fail-closed admission)  

### What architecture rejected

- Provider-specific runtime branches  
- Autonomous healing / speculative automation  
- GUI / DB / distributed redesign  

### Conflicts

None. Implementation and architecture agreed: harden trust signals only.

### MVP / Beta readiness

Operator loop more trustworthy: `doctor` now fails closed on broken workspace/policy and warns on corrupt Job JSON; `export` refuses incomplete truth. Kernel unchanged.

### Health grades

| Area | Grade |
|------|-------|
| Repository | Good |
| Runtime | Good (untouched) |
| Documentation | Good |
| Engineering | Good |

### Overall CTO assessment

**PASS.** Trust increased without architectural complexity.

---

## 11. Recommendation — next Beta Hardening batch

**BETA-HARDENING-02** (pick one primary):

1. **Failure-injection / stress around REVISE + cancel** (mock `__ALWAYS_REVISE__`, cancel mid-loop) — deepen confidence in existing lifecycle, **or**  
2. **Config / startup validation pack** (workspace layout + retention dry-run summary in doctor) — still ops-only, **or**  
3. **ADR only** for process supervision if hung adapters dominate pain (explicit gate; not silent thaw).

Prefer (1) or (2) over features. Do **not** open TUI / cloud / plugins.

---

## STOP

Do not open the next batch until CTO approves. Mission ends with this report reflected in the repository.

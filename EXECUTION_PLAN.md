# EXECUTION_PLAN.md

**Operation:** WAAAGH (OAT-001)  
**Readiness:** CONDITIONALLY APPROVED (see `SUCCESSOR_SESSION_PLAN.md`)  
**Status:** **APPROVED via WarBoss “continue to work” (2026-07-31) — executed by OAT-001.**  
**Results:** `docs/waaagh/oat001/`  
**Date:** 2026-07-31  

---

## 0. Preconditions (must be true before start)

| # | Precondition |
|---|--------------|
| P1 | `SUCCESSOR_SESSION_PLAN.md` accepted by reviewer |
| P2 | This plan reviewed and explicitly approved |
| P3 | Scope confirmed: **architecture OAT**, not Alpha adapter build |
| P4 | Baseline `python -m pytest -q` → all pass |
| P5 | No Runtime/ACP/Role-Contract redesign in scope |

**Rollback if preconditions fail:** Stop; open/update `BLOCKING_ISSUES.md`; do not run WAAAGH.

---

## 1. Work breakdown

| Phase | Work | Owner | Output |
|-------|------|-------|--------|
| W0 | Plan review / sign-off | WarBoss / reviewer | Approval note on this file |
| W1 | Baseline health | OAT | pytest log, `ork crews` |
| W2 | Happy-path Job (representative project) | OAT via `ork` | Session + artifacts |
| W3 | Multi-provider routing demo | OAT | Crew map evidence |
| W4 | Failure battery | OAT | Probe results |
| W5 | Cross-check prior `docs/waaagh/` | OAT | Confirm / diverge matrix |
| W6 | Deliverable pack write-up | OAT | Reports under `docs/waaagh/oat001/` (or ratified update) |
| W7 | Freeze recommendation | OAT | Final summary + exactly one freeze vote |
| W8 | Close | OAT | No code changes unless ADR-gated fix required |

**Out of scope:** Real OpenCode/OpenRouter/Claude/Cursor adapters; expanding Mob roles; implementing ADR-VAL-01; git init (recommended parallel hygiene, not WAAAGH-critical).

---

## 2. Required Mobs

### Mob A — Primary happy-path Mob (runtime-created)

| Role | Mission |
|------|---------|
| Foreman | Propose Mob + mek.spawn + validate.request |
| planner | plan.md |
| developer | deliverable.md |
| reviewer | review.md |

Exact set `{planner, developer, reviewer}` — runtime-enforced. No extra roles.

### Mob B — Failure / adversarial (logical; may be separate Jobs/workshops)

Same role set where applicable; adversarial adapters or crafted ACP for:

- unhealthy crew  
- illegal ACP  
- identity spoof  
- path traversal  
- missing mek.complete  
- Boss Check substring spoof (document residual)  
- mid-pipeline exception  

### Mob C — Documentation / ratification (human OAT; not runtime Meks)

Authors of reports; does not mutate runtime state.

---

## 3. Provider assignments

| Role | Crew (MVP) | Intended real (documented only) |
|------|------------|----------------------------------|
| Foreman | mock-alpha | OpenCode (future) |
| planner | mock-alpha | OpenCode |
| developer | mock-beta | OpenRouter / alternate |
| reviewer | mock-alpha | Claude Code (future) |
| docs / test (N/A) | — | Document gap; do not invent roles |

Unhealthy fixture: `mock-fail` for provider-failure Job only.

CLI shape:

```text
ork --workspace .orkestrator-waaagh-oat001 run --foreman mock-alpha "<REQUEST>"
```

(role_crew_map defaults in CLI already split developer → mock-beta.)

---

## 4. Target WarBoss request (happy path)

Choose one representative project (do not pick trivial hello-world as the *request*, even if mocks produce stubs):

**Recommended:** Inventory CLI (`stockpile`) — SKU add/remove/list, JSON persist, argparse, tests, README, packaging notes.

**Purpose:** Stress whether Boss Check and artifacts track request complexity (expect possible semantic fail / architecture pass).

---

## 5. Expected artifacts

### Runtime / session

| Artifact | Location |
|----------|----------|
| Job snapshot | `jobs/<id>.json` + `job.json` pointer |
| plan.md, deliverable.md, review.md | `artifacts/` |
| Logbook | `logbook/shouts.jsonl` |

### OAT deliverables (write after execution)

| File | Content |
|------|---------|
| OPERATION_WAAAGH_REPORT.md | Scorecard + findings |
| EXECUTION_TIMELINE.md | Ordered lifecycle |
| MOB_COMPOSITION.md | Mob/Mek IDs |
| PROVIDER_ASSIGNMENTS.md | Crew map |
| ACP_TRACE.md | Admit/reject trail |
| FAILURE_TEST_RESULTS.md | Failure battery |
| ROLE_CONTRACT_OBSERVATIONS.md | Contract enforcement |
| LESSONS_LEARNED.md | Lessons |
| RECOMMENDED_ADRS/ | Only **new** issues; else point at existing recommended set |
| FINAL_OPERATION_SUMMARY.md | Freeze vote + 6 review answers |
| PRIOR_WAAAGH_DIFF.md | Confirm/diverge vs existing `docs/waaagh/` |

Prefer writing under `docs/waaagh/oat001/` to avoid silently overwriting prior materials until ratified.

---

## 6. Validation gates

| Gate | When | Pass rule | Fail action |
|------|------|-----------|-------------|
| G0 Plan approved | Before W1 | Written approval | Stop |
| G1 Baseline tests | W1 | pytest all green | Stop; treat as regression |
| G2 Lifecycle complete | W2 | Job reaches completed **or** failed with clear Logbook; Mob dissolved; Foreman destroyed | Investigate; do not hide |
| G3 Multi-crew | W2 | Developer crew ≠ planner crew in snapshot | Fail gate |
| G4 Authority | W4 | Spoof / forged runtime / illegal ACP rejected | Fail OAT |
| G5 Residual honesty | W4 | Boss Check spoof documented if still present | Must not claim “validation strong” |
| G6 Semantic honesty | W2/W6 | If deliverable ≠ request, score semantic FAIL even if Job completed | Required |
| G7 No redesign | End | Diff shows no unauthorized kernel change | Revert |
| G8 Freeze decision | W7 | Exactly one of Approve / Conditional / Return Hardening / Return Discovery | Incomplete otherwise |

---

## 7. Rollback points

| Point | Trigger | Action |
|-------|---------|--------|
| R0 | Plan rejected | No execution |
| R1 | pytest red at baseline | Abort WAAAGH; fix or escalate as regression |
| R2 | Accidental kernel edit | `git` N/A — restore from known good files; stop; file incident |
| R3 | Scope creep (real adapters mid-run) | Park work; update plan; re-approve |
| R4 | OAT evidence corrupt | Re-run Job in fresh workshop dir |

---

## 8. Completion criteria

Operation WAAAGH (OAT-001) is **complete** when:

1. All phases W1–W7 done under approved plan.  
2. Deliverable pack exists and cites session IDs / Logbook evidence.  
3. Success criteria from mission interpreted honestly (control plane vs product).  
4. Freeze recommendation recorded with evidence.  
5. INC-06 resolved: prior `docs/waaagh/` **ratified**, **superseded**, or **divergences explained**.  
6. pytest still green.  
7. No unauthorized architecture change.

**Success of OAT ≠ green Job.** A Job that completes with a stub deliverable while exposing Boss Check weakness can still be a **successful validation**.

---

## 9. Review checklist (approver)

- [x] Scope is architecture OAT (mocks OK)  
- [x] No Alpha adapter work in this plan  
- [x] Failure battery includes VAL-01 spoof observation  
- [x] Output path `docs/waaagh/oat001/` (or agreed equivalent)  
- [x] Approval signature / date below  

**Approved by:** WarBoss (chat: continue to work) **Date:** 2026-07-31  
**Executed:** OAT-001 — see `docs/waaagh/oat001/FINAL_OPERATION_SUMMARY.md`  

---

*Plan closed after execution.*

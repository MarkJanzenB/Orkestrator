# OPERATION WAAAGH — Operational Acceptance Test Report

**Date:** 2026-07-31  
**Mode:** Architecture validation (not a feature sprint)  
**Runtime under test:** Orkestrator / AgentOS MVP (post-Hardening)  
**Primary Job ID:** `821b9b1e-7904-4b7a-8a86-fff7c7f9905b`  
**Session:** `d692447b-7a69-40d7-8b63-bd5c91583d11`  
**Workshop:** `.orkestrator-waaagh/`

---

## Mission restatement

Determine whether AgentOS can orchestrate a realistic software project end-to-end while the Runtime remains deterministic and authoritative. Expose weaknesses; do not optimize for a pass.

---

## Target project (WarBoss request)

**stockpile** — inventory CLI: SKU add/remove/list, JSON persistence, argparse CLI, unit-testable core, README, packaging notes for a pip-installable tool.

Chosen because it requires planning, decomposition, coding, testing intent, docs, packaging, and review — representative of real engineering, not hello-world.

---

## What was executed

| Step | Actor | Observed |
|------|--------|----------|
| Request accepted | Runtime | `job.create` Shout |
| Foreman launched | Runtime → mock-alpha | `foreman.launch` (runtime-authored) |
| Mob proposed | Foreman | `mob.create` + 3× `mek.spawn` + `validate.request` |
| Mob validated / created | Runtime | Exact MVP roles enforced; Mob built |
| Role contracts assigned | Runtime | planner / developer / reviewer |
| Planning | Mek planner @ mock-alpha | `plan.md` committed |
| Implementation | Mek developer @ mock-beta | `deliverable.md` committed |
| Review | Mek reviewer @ mock-alpha | `review.md` with `Verdict: ACCEPT` |
| Boss Check | Runtime | `validate.result` ok=True |
| Packaging / dissolve | Runtime | Mob dissolved; Foreman destroyed; job persisted |
| Final result returned | CLI | status=completed |

Multi-provider routing used intentionally: Foreman+Planner+Reviewer → **mock-alpha**; Developer → **mock-beta**.

Regression suite: **23/23 passed**. Failure probes: **10/10 behaved as expected** (including one intentional residual-risk confirmation for ADR-VAL-01).

---

## Success criteria scorecard

| Criterion | Result | Evidence |
|-----------|--------|----------|
| Runtime remains deterministic | **PASS** | Same pipeline for any request; no provider-side state mutation |
| Runtime never loses authority | **PASS** | Forged runtime rejected; identity bound (ADR-SEC-01) |
| Providers remain interchangeable | **PASS** | Alpha/Beta swap via `role_crew_map`; same adapter interface |
| Role Contracts respected | **PASS** | Illegal proposals rejected (foreman≠artifact; mek≠mob.create) |
| ACP remains valid | **PASS** | All control transitions via admit/reject Logbook |
| Context survives stages | **PASS** | Developer artifact includes plan excerpt |
| Outputs validated before progression | **PARTIAL** | Gate exists; spoofable via `Verdict: ACCEPT` substring |
| Documentation matches implementation | **FAIL** | Request=inventory CLI; deliverable=hello-world stub |
| Project reaches completion | **TECHNICAL PASS / SEMANTIC FAIL** | Job completed; stockpile was not built |

---

## Architectural boundary (locked) — held

Providers proposed. Runtime validated. Runtime executed. No redesign performed.

---

## Critical OAT findings (do not redesign silently)

1. **Mock crews satisfy lifecycle, not product quality.** A complex inventory request completed with a print-hello deliverable. Boss Check does not judge semantic fit.
2. **MVP Mob lacks tester / docs / packager roles.** Mission required Testing, Documentation, Packaging as stages; runtime only sequences planner → developer → reviewer.
3. **Boss Check text gate (ADR-VAL-01)** confirmed: garbage review containing substring `Verdict: ACCEPT` still completes the Job.
4. **No real providers.** Multi-provider test used interchangeable mocks only; OpenCode / OpenRouter / Claude / Cursor adapters are absent (ADR-MVP-01).
5. **No REVISE loop.** Reviewer cannot drive replanning; Job ends at first Boss Check.

---

## Verdict (summary)

Control-plane architecture is trustworthy for orchestration **mechanics**. AgentOS is **not** yet trustworthy to deliver a real software project without human rescue.

**Freeze recommendation:** 🟡 **CONDITIONAL FREEZE** — see `FINAL_OPERATION_SUMMARY.md`.

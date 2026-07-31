# HARDENING_PLAN.md — EC-HARDENING-01

**Title:** Security Boundary & Runtime Integrity Planning  
**Status:** Proposed — Pending Approval  
**Rule:** Planning only. No implementation until ADRs approved.  
**Source of truth:** `docs/qa/FINAL_VALIDATION_REPORT.md` (+ SYSTEM / STRESS / SECURITY reports)

---

## 1. Objective

Convert adversarial QA findings into a sequenced set of approved engineering changes that restore a trustworthy provider boundary without redesigning ACP, Role Contracts, or the propose→validate→execute kernel.

---

## 2. ADR pack (this mission)

| ADR | Title | Primary findings | Disposition |
|-----|-------|------------------|---------------|
| [ADR-SEC-01](../ARCHITECTURE_DECISION_RECORDS/ADR-SEC-01-execution-bound-identity.md) | Execution-bound ACP identity | SEC-01, SEC-04 | **Fix Now** |
| [ADR-SEC-02](../ARCHITECTURE_DECISION_RECORDS/ADR-SEC-02-artifact-sandbox.md) | Artifact sandbox + size | ST-01, SEC-02, SEC-03 | **Fix Now** |
| [ADR-BUDGET-01](../ARCHITECTURE_DECISION_RECORDS/ADR-BUDGET-01-enforce-mvp-budgets.md) | Enforce MVP budgets | MS-01, MS-02, ST-12 | **Fix Now** |
| [ADR-LIFE-01](../ARCHITECTURE_DECISION_RECORDS/ADR-LIFE-01-job-mob-lifecycle.md) | Job/Mob persist + dissolve | ST-02–05, ST-09, MS-03 | **Fix Now** |
| [ADR-COMP-01](../ARCHITECTURE_DECISION_RECORDS/ADR-COMP-01-mek-complete-binding.md) | Bind MEK_COMPLETE; no force_complete | SEC-05, ST-08 | **Fix Now** |
| [ADR-VAL-01](../ARCHITECTURE_DECISION_RECORDS/ADR-VAL-01-structured-validation.md) | Structured validation / Boss Check | Content-as-trust (Medium↑) | **Fix Now** (after Critical/High identity+completion) |
| [ADR-DEFER-01](../ARCHITECTURE_DECISION_RECORDS/ADR-DEFER-01-job-queue.md) | Job queue / fail-fast | MS-04 | **Defer** (explicit; not this sprint) |

---

## 3. Priority order

| Priority | Work | Rationale |
|----------|------|-----------|
| P0 | ADR-SEC-01 | Root trust boundary; enables honest enforcement of all other gates |
| P0 | ADR-SEC-02 | Critical traversal + size DoS; independent of identity but same severity class |
| P1 | ADR-COMP-01 | Cross-complete + false-green; **depends on** SEC-01 stamp |
| P1 | ADR-BUDGET-01 | Load/DoS; Constitutional honesty |
| P2 | ADR-LIFE-01 | Audit/lifecycle; Alpha process cleanup prerequisite |
| P3 | ADR-VAL-01 | Closes content-as-trust; strongest after COMP + SEC identity |
| — | ADR-DEFER-01 | Out of scope (queue = new feature) |

Within a priority band, SEC-01 and SEC-02 may proceed in parallel (no code dependency).

---

## 4. Dependency graph

```text
ADR-SEC-01 (identity stamp)
    └──► ADR-COMP-01 (bind MEK_COMPLETE to stamped from_role)
              └──► ADR-VAL-01 (structured Boss Check; benefits from honest completion)

ADR-SEC-02 (sandbox/size) ─────────── independent ───────────► (any phase)

ADR-BUDGET-01 (meters/caps) ───────── independent ───────────► (after or parallel SEC-02)

ADR-LIFE-01 (persist/dissolve/Mob shape) ── soft-after SEC-01 (cleaner admits)
    └──► Alpha real-adapter process cleanup readiness

ADR-DEFER-01 ── no edge into this sprint
```

---

## 5. Implementation phases (post-approval only)

### Phase A — Trust boundary (P0)

- Implement ADR-SEC-01 + ADR-SEC-02.
- Acceptance: spoof probes fail; traversal/size probes fail; golden path green.

### Phase B — Completion honesty + budgets (P1)

- Implement ADR-COMP-01 + ADR-BUDGET-01.
- Acceptance: cross-role complete fails; no force_complete false-green; budget/proposal caps fail closed.

### Phase C — Lifecycle integrity (P2)

- Implement ADR-LIFE-01.
- Acceptance: per-job persist + index; dissolve/destroy Shouts; Mob triad enforced; second MOB_CREATE rejected.

### Phase D — Validation integrity (P3)

- Implement ADR-VAL-01 (framework + structured verdict preference + issues).
- Acceptance: structured REVISE beats text ACCEPT spoof; fallback preserved; validate.result structured.

### Phase E — Re-validation gate

- Re-run adversarial QA checklist mapped to Critical/High IDs.
- No Alpha / real untrusted adapters until Critical cleared and High trust-boundary items closed.

---

## 6. Acceptance criteria (sprint)

| # | Criterion |
|---|-----------|
| A1 | All six Fix-Now ADRs approved (this planning gate) before code |
| A2 | Every Critical finding (SEC-01, ST-01, MS-01) has an implemented ADR path |
| A3 | SEC-04, SEC-05, SEC-02/03, ST-02–05, ST-08, MS-02–03 closed or explicitly deferred with ADR |
| A4 | Fail closed on all new gates; runtime remains sole state authority |
| A5 | No provider-specific hardening branches; no ACP/Role redesign |
| A6 | Golden path + full unit suite green after each phase |
| A7 | KNOWN_LIMITATIONS updated honestly (e.g. time budget still reserved) |
| A8 | Independent re-validation recommended before Alpha |

---

## 7. Regression requirements

| Suite | Requirement |
|-------|-------------|
| MVP happy path / `ork demo` | Must remain COMPLETED with honest mocks |
| Existing illegal Foreman ARTIFACT_REF test | Must still reject |
| New adversarial tests per ADR “Tests required” | Must fail closed |
| Multi-job persist (post LIFE-01) | Prior job files retained |
| Boss Check (post VAL-01) | Structured spoof class covered |
| No silent API removal without test updates | `admit_and_execute` callers migrated |

---

## 8. Explicit non-goals

- Real OpenCode / CLI-Anything adapters
- Job queue / parallelism (ADR-DEFER-01)
- OS process sandbox / chroot
- Full artifact transactional rollback
- Session retention GC policy
- Adapter wall-clock timeouts (pair with live providers later)
- ACP, Role Contract, Provider Contract, or Execution Contract redesign

Architectural defects discovered during later implementation require a **new ADR** before changing architecture.

---

## 9. Medium/Low triage (summary)

| Bucket | Disposition |
|--------|-------------|
| ST-06 disk growth, ST-07 buffers, ST-10 non-atomic chain, ST-11 crash handlers | Defer (document) |
| MS MEK_ASSIGN ignored (config wins) | Intentional MVP — Reject as defect |
| SEC adapter timeout, artifact→prompt injection quarantine | Defer to real-adapter era |
| ST-13–ST-20 / Info | Defer / Alpha backlog |

---

## 10. Approval gate

| Decision | Required |
|----------|----------|
| Approve ADR pack + this plan | **Yes** before any hardening code |
| Implement Phase A–D | Only after approval |
| Begin Alpha | **No** until Phase E re-validation |

**STOP after approval.** No code changes in EC-HARDENING-01 planning.

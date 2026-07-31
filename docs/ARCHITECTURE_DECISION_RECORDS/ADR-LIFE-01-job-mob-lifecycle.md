# ADR-LIFE-01 — Job/Mob lifecycle persistence and dissolve

**Mission:** EC-HARDENING-02  
**Status:** Accepted / Implemented (EC-HARDENING-02)  
**Findings:** ST-02–05, ST-09, MS-03  
**Source:** `docs/qa/FINAL_VALIDATION_REPORT.md`

---

## Problem

Create-rich / teardown-poor lifecycle; single `job.json` overwrite; Mob shape drift.

## Current behavior (pre-fix)

Last Job only persisted; no dissolve; destroy incomplete; second MOB_CREATE replaced Mob.

## Security / architecture impact

Audit replay failure; state confusion; false shutdown claims.

## Proposed solution (implemented)

1. `jobs/<id>.json` + `jobs/index.json`; session isolation via unique `session_id`.
2. Terminal Job: incomplete Meks FAILED; `mob.destroy`; `dissolved=True`.
3. Execute `FOREMAN_DESTROY` on persist.
4. Reject second MOB_CREATE; Mob roles exactly `{planner, developer, reviewer}`.

## Alternatives rejected

Full artifact transactional rollback; retention GC; arbitrary N-role Mob.

## Migration plan

Done — persist layout + dissolve path.

## Tests required

Multi-job persist, dissolve/destroy Shouts, partial fail, second MOB_CREATE, extras, session isolation.

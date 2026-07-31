# REPOSITORY_AUDIT.md

**Mission:** ALPHA-001  
**Date:** 2026-07-31  
**Scope:** Health of tree, tracking hygiene, duplicates, naming — not runtime design.

---

## Summary

| Area | Grade | Notes |
|------|-------|-------|
| Source layout | Good | Clear `src/` + `tests/` |
| Packaging | Good | `pyproject.toml`, empty runtime deps, `ork` script |
| Git | **Fixed this mission** | Was uninitialized |
| `.gitignore` | **Improved** | Was missing `.orkestrator-*`, cert scratch, secrets |
| Docs organization | Fair | Rich but duplicated eras; dual ADR trees |
| Generated artifacts | Fair | Local workspaces present; now ignored |
| Naming | Fair | Mix of mission codes; acceptable |

**Overall:** Production-ready **foundation** after this mission’s git + ignore + contributor docs. Not “docs sprawl free.”

---

## Findings

### F-01 — Git missing (Critical for longevity) — FIXED

**Was:** No `.git`; BL-G01 open.  
**Done:** `git init`, initial commit, annotated tag `v0.1.0-MVP`, branching documented.

### F-02 — Incomplete `.gitignore` — FIXED

**Was:** Only `.orkestrator/`; left `.orkestrator-waaagh*`, cert workspace, `.env` trackable.  
**Done:** Expanded ignore list (see root `.gitignore`).

### F-03 — Ephemeral workspaces in working tree — OPEN (local only)

**Observe:** Multiple `.orkestrator*` dirs and `docs/validation/_cert_workspace/` on disk.  
**Risk:** Disk clutter; accidental `git add -f`.  
**Rec:** Delete locally when unused; keep ignored. No need to vendor them.

### F-04 — Dual ADR directories — OPEN (low)

**Paths:** `docs/ADR/` and `docs/ARCHITECTURE_DECISION_RECORDS/`.  
**Rec:** Later hygiene mission: pick one canonical tree + pointers. Do not merge blindly this mission.

### F-05 — Duplicate / pointer MVP_TAG — OK

**Paths:** `MVP_TAG.md` (root pointer) → `docs/releases/MVP_TAG.md`.  
**Rec:** Keep; discoverability is fine.

### F-06 — Historical handoff docs vs living state — OPEN (process)

**Paths:** `SESSION_HANDOVER.md`, `SPRINT_CLOSURE.md`, `SESSION_SIGNOFF.md`, older waaagh reports cite **23 passed** / ALPHA PLANNING.  
**Rec:** Treat as **immutable snapshots**. Living SoT = `PROJECT_STATE.md` + `docs/alpha/` + `docs/repository/`. See consistency report.

### F-07 — `docs/waaagh/` probe scripts mixed with reports — OPEN (low)

**Rec:** Optional later: move probes to `scripts/` or `docs/waaagh/scripts/`. Not blocking.

### F-08 — Root planning clutter — OPEN (low)

**Files:** `EXECUTION_PLAN.md`, `SUCCESSOR_SESSION_PLAN.md`, `SPRINT_CLOSURE.md`, etc.  
**Rec:** Leave historical; new work goes under `docs/alpha/` or `docs/repository/`.

### F-09 — No CONTRIBUTING / setup — FIXED

**Done:** `CONTRIBUTING.md`, `docs/DEVELOPMENT_SETUP.md`, structure guide.

### F-10 — CODE_OF_CONDUCT — SKIPPED (YAGNI)

No public community yet. Add when opening external contributions.

### F-11 — CI config missing — RECOMMENDED (not blocking)

**Rec:** ALPHA follow-up: GitHub Actions `pytest` on PR. Not required for local foundation.

### F-12 — egg-info / caches on disk — OK if ignored

Present under `src/orkestrator.egg-info`, `.pytest_cache` — covered by ignore.

---

## Recommendations (priority)

| Pri | Action | Mission |
|-----|--------|---------|
| P0 | Git + ignore + tag + CONTRIBUTING | **This (ALPHA-001)** |
| P1 | GitHub remote + Actions pytest | Ops / next DX |
| P2 | Unify ADR directories | Docs hygiene |
| P2 | Local cleanup of old `.orkestrator*` dirs | Operator machine |
| P3 | CODE_OF_CONDUCT, issue templates | When public |

---

## Constraints check

No runtime, contract, validation, adapter, or security architecture files modified for product behavior.

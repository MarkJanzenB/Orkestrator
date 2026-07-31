# DOCUMENTATION_CONSISTENCY_REPORT.md

**Mission:** ALPHA-001  
**Date:** 2026-07-31  
**Method:** Grep + spot-read of living vs historical docs. Historical snapshots not rewritten.

---

## Living sources of truth (use these)

| Topic | SoT |
|-------|-----|
| Engineering status | `PROJECT_STATE.md` |
| Alpha sequencing | `docs/alpha/ALPHA_ROADMAP_V2.md` |
| Alpha item catalog | `ALPHA_ROADMAP.md` |
| Deferred IDs | `BACKLOG.md` |
| Repo foundation | `docs/repository/` |
| MVP freeze meaning | `docs/releases/MVP_TAG.md` |
| Limitations | `docs/KNOWN_LIMITATIONS.md` |
| Certification decision | `docs/validation/ALPHA_READINESS_REPORT.md` |

---

## Inconsistencies found

### C-01 — pytest count “23” vs “48”

| Location | Says | Verdict |
|----------|------|---------|
| EC-VALIDATION / MVP_TAG / PROJECT_STATE (§17 after ALPHA-000) | 48 | **Correct (cert-era)** |
| `SPRINT_CLOSURE.md`, `SESSION_SIGNOFF.md`, `docs/hardening/TEST_RESULTS.md`, early waaagh | 23 | **Historical** — leave |
| `SUCCESSOR_SESSION_PLAN.md` | 23 | Stale plan — annotate or ignore; not rewritten (snapshot) |
| `PROJECT_STATE.md` §14 / §27 | still mentioned 23 in narrative | **Corrected this mission** to label historical vs 48 |

**Policy:** New docs cite **48** (or “≥48 / current `pytest -q`”). Old mission reports keep their numbers.

### C-02 — Milestone labels

| Doc | Status text | Action |
|-----|-------------|--------|
| `PROJECT_STATE.md` (pre-001) | AWAITING CTO → ALPHA-001 | **Updated** to ALPHA-001 complete |
| `SESSION_HANDOVER.md` | ALPHA PLANNING | Historical snapshot — leave |
| Root `MVP_TAG.md` | ALPHA PLANNING | **Updated** pointer status |
| `CHANGELOG.md` Unreleased | planning only | **Updated** for ALPHA-001 |

### C-03 — ALPHA-001 scope conflict (plan vs mission order)

| Source | ALPHA-001 meaning |
|--------|-------------------|
| `docs/alpha/ALPHA_ROADMAP_V2.md` (ALPHA-000) | Operator guide + supported-crew + structured verdict |
| **This mission order** | Repository foundation & DX |

**Resolution:** Mission order wins. V2 amended: ALPHA-001 = repo foundation; former “Alpha Entry” content → **ALPHA-002**; subsequent IDs shifted +1. Catalog IDs (DX-01, PE-01, …) unchanged.

### C-04 — Superseded roadmap references

| Doc | Issue | Action |
|-----|-------|--------|
| Root `ALPHA_ROADMAP.md` | Sequencing superseded by V2 | Header already notes; OK |
| Older `docs/NEXT_STEPS.md` | Pre-Alpha narrative | Historical; prefer `docs/alpha/` |

### C-05 — Git status claims

| Doc | Claim | Action |
|-----|-------|--------|
| PROJECT_STATE / BACKLOG BL-G01 | Git not initialized | **Updated** after init |
| MVP_TAG tagging procedure | “when git exists” | **Updated** to applied tag |

### C-06 — Duplicate architectural statements

Constitution / Architecture / Philosophy / releases summary repeat the invariant. **Acceptable** redundancy for onboarding; not conflicting.

### C-07 — BACKLOG BL-G03

“Refresh 23 → 48 on next state edit” — addressed in PROJECT_STATE; mark backlog done/partial.

---

## Corrections applied (living docs only)

- `PROJECT_STATE.md` — milestone, git, next mission, test narrative labels  
- `CHANGELOG.md` — Unreleased ALPHA-001  
- `MVP_TAG.md` (root) — status line  
- `docs/releases/MVP_TAG.md` — git/tag procedure current  
- `BACKLOG.md` — BL-G01 / BL-G03 disposition  
- `docs/alpha/ALPHA_ROADMAP_V2.md` (+ master/dependency pointers as needed) — ALPHA-001 redefined  
- `README.md` — links to CONTRIBUTING / setup / Alpha status  

**Not rewritten:** `SESSION_*`, `SPRINT_CLOSURE.md`, hardening TEST_RESULTS, waaagh operation reports.

---

## Remaining accepted drift

Historical packs will always disagree with living SoT on dates and counts. Engineers must prefer the living table above.

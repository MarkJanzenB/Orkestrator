# CONTRIBUTION_WORKFLOW.md

**Mission:** ALPHA-002  
**Complements:** [`CONTRIBUTING.md`](../../CONTRIBUTING.md) (setup, commit style, quick norms)  
**Does not replace:** Constitution, ADRs, or mission orders

---

## 1. Purpose

Define Alpha engineering process: how work is proposed, gated, reviewed, and closed — without duplicating install instructions.

---

## 2. Mission IDs

| Form | Example | Use |
|------|---------|-----|
| `ALPHA-00N` | `ALPHA-002` | Alpha product/governance missions |
| `EC-…` / `RELEASE-…` | historical | Pre-Alpha evidence packs |

**Rule:** No Alpha change without an **APPROVED** mission order (or an explicit CTO exception recorded in the final report).

Branch names should carry the ID when practical: `docs/alpha-002-governance`, `feature/alpha-003-entry-policy`.

---

## 3. Branch naming

| Pattern | Use |
|---------|-----|
| `main` | Default; releasable intent |
| `feature/<mission-or-topic>` | Product/behavior work |
| `docs/<mission-or-topic>` | Docs/governance only |
| `fix/<topic>` | Bugfixes |
| `chore/<topic>` | Repo hygiene |

Short-lived branches. Merge to `main`. No long-lived `develop` (see `docs/repository/REPOSITORY_STRUCTURE_GUIDE.md`).

---

## 4. ADR requirements

Create or amend an ADR when the change:

- Touches frozen surfaces (runtime architecture, PC-1.0, XC-1.0, validation, hardening, security model), or
- Changes Alpha sequencing / milestone meaning in a way future readers must understand, or
- Introduces a lasting engineering policy

**Alpha/governance ADRs:** prefer `docs/adr/ADR-ALPHA-NN-*.md`.  
**Hardening/runtime ADRs:** existing trees under `docs/ARCHITECTURE_DECISION_RECORDS/` and `docs/ADR/`.

No ADR → no frozen-surface edit.

---

## 5. Review gates

| Gate | Owner | Blocks |
|------|-------|--------|
| Mission order approval | Independent CTO | Starting implementation |
| Diff review | CTO or delegate | Merge of non-trivial work |
| Final report acceptance | CTO | Starting next mission |
| ADR acceptance | CTO | Landing freeze-touching work |

Docs-only missions still require order + final report + STOP.

---

## 6. Definition of Done (mission)

A mission is done when **all** hold:

1. Deliverables listed in the order exist on disk  
2. Constraints honored (especially freeze / no unintended runtime change)  
3. Success criteria checked in the final report  
4. Living SoT updated (`PROJECT_STATE.md`, roadmap status, `CHANGELOG.md` as applicable)  
5. Local git commit(s) with Conventional Commit messages  
6. `python -m pytest -q` green when the mission touches code **or** when verifying “no runtime change”  
7. Explicit **STOP** — no start of `N+1`  

---

## 7. Acceptance criteria

Mission-specific acceptance lives in the order. Cross-cutting Alpha acceptance:

- Freeze intact unless ADR says otherwise  
- Limitations remain honest  
- Navigation from README / PROJECT_STATE reaches the new docs  
- Historical reports not rewritten  

---

## 8. Mission discipline

- One primary objective per mission; park extras in `BACKLOG.md`  
- Map work to workstream / roadmap item IDs when they exist  
- Prefer config/docs over kernel special cases  
- Do not mix unrelated missions in one branch/PR  

---

## 9. STOP gate expectations

After the final report:

| Actor | Action |
|-------|--------|
| Implementer | Stop coding the next mission |
| CTO | Review report; approve or request fixes |
| Implementer | Begin `ALPHA-00(N+1)` only after approval |

Starting the next mission without approval is a process defect, not speed.

---

## 10. Quick path (docs-only mission)

```text
1. Read APPROVED order
2. Branch docs/alpha-00N-…
3. Write deliverables; update living SoT indexes
4. pytest (confirm green)
5. Commit
6. Final report + STOP
```

## 11. Quick path (product mission)

```text
1. Read APPROVED order + freeze policy
2. ADR if freeze-adjacent
3. Branch feature/alpha-00N-…
4. Minimal diff; tests for non-trivial logic
5. Update limitations / CHANGELOG / PROJECT_STATE
6. pytest
7. Commit
8. Final report + STOP
```

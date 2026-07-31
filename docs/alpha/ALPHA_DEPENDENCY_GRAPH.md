# ALPHA_DEPENDENCY_GRAPH.md

**Origin:** ALPHA-000 · **Amended:** ALPHA-001, ALPHA-002 (ADR-ALPHA-01)  
**Goal:** Minimize rework.

---

## Milestone graph

```
ALPHA-000 planning          COMPLETE
        |
ALPHA-001 repo foundation   COMPLETE
        |
ALPHA-002 entry governance  COMPLETE
        |
   CTO → ALPHA-003 product entry (policy/verdict/guide)
      /        |         \
     v         v          v
 ALPHA-004  ALPHA-005
 providers  DX/config
      \        /
       v      v
     ALPHA-006 REVISE
           |
     ALPHA-007 hard cancel
           |
     ALPHA-008 session ops
           |
     ALPHA-009+ packaging / observ / stretch
```

**Hard edges:** 002→003→004; 003→005; 003→006; 004→007; 006→007 preferred.

**Safe parallel after 003:** 004 ∥ 005.

---

## Anti-patterns

| Anti-pattern | Prefer |
|--------------|--------|
| Provider expansion before supported-crew policy | ALPHA-003 before ALPHA-004 |
| REVISE while text verdict spoof remains | ALPHA-003 RE-01 before ALPHA-006 |
| Skipping governance docs | ALPHA-002 before product entry |

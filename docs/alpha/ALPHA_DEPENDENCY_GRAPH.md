# ALPHA_DEPENDENCY_GRAPH.md

**Origin:** ALPHA-000 · **Amended through:** ALPHA-004  
**Goal:** Minimize rework.

---

## Milestone graph

```
ALPHA-000…004 COMPLETE
        |
   CTO → ALPHA-005 provider cert expansion (uses docs/provider framework)
      /        \
     v          v
 timeout     promote/demote
 knobs       via checklist only
      \
       v
     ALPHA-006 DX/config
           |
     ALPHA-007 REVISE
           |
     ALPHA-008 hard cancel
           |
     ALPHA-009+ …
```

**Hard edges:** 004→005; 003 policy classes unchanged until 005 approval; 005→008 if timeouts land in 005.

---

## Anti-patterns

| Anti-pattern | Prefer |
|--------------|--------|
| Expand Supported without checklist | `docs/provider/` workflow |
| Framework and expansion in one undifferenced PR | ALPHA-004 then ALPHA-005 |

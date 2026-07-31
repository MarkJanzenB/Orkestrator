# ALPHA_DEPENDENCY_GRAPH.md

**Origin:** ALPHA-000 · **Amended:** ALPHA-001…003 (ADR-ALPHA-01)  
**Goal:** Minimize rework.

---

## Milestone graph

```
ALPHA-000…003 COMPLETE
        |
   CTO → ALPHA-004 provider cert + timeouts
      /        \
     v          v
 ALPHA-005    (policy already documented)
 DX/config
      \
       v
     ALPHA-006 REVISE
           |
     ALPHA-007 hard cancel
           |
     ALPHA-008+ session / packaging / observ / stretch
```

**Hard edges:** 003→004 (no Supported-set expansion without cert); 004→007; 003→006 preferred before REVISE depth.

**Safe parallel after 003:** docs polish ∥ ALPHA-004 prep (creds), not Supported promotion without evidence.

---

## Anti-patterns

| Anti-pattern | Prefer |
|--------------|--------|
| Promote Experimental → Supported in chat only | Update `ALPHA_PRODUCT_ENTRY_POLICY.md` + cert |
| Claim Alpha-ready on `opencode-ollama` | Quarantine policy |
| REVISE before honest provider policy | 003 done; still prefer structured verdict ops hygiene |

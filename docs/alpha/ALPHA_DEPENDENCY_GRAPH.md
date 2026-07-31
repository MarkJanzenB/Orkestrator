# ALPHA_DEPENDENCY_GRAPH.md

**Origin:** ALPHA-000 · **Amended:** ALPHA-001 (repo foundation inserted; IDs shifted +1)  
**Goal:** Minimize rework. Higher nodes before lower.

---

## 1. Milestone graph

```
ALPHA-000 (planning) COMPLETE
        |
ALPHA-001 (repo foundation / DX) COMPLETE
        |
   CTO → ALPHA-002 (policy + verdict + operator guide)
      /        |         \
     v         v          v
 ALPHA-003  ALPHA-004   (tag already done)
 providers  DX/config    ALPHA-008 packaging
      \        /
       \      /
        v    v
     ALPHA-005 REVISE replan
           |
     ALPHA-006 hard cancel
           |
     ALPHA-007 session inspect/GC
           |
    +------+------+
    v      v      v
  008    009    010+
 pack   observ  interactive/research
```

**Hard edges:** 000→001→002; 002→003; 002→004; 002→005; 003→006; 004→005 preferred; 005→006; 007→010.

**Safe parallel after 002:** 003 ∥ 004.

---

## 2. Capability graph (product)

```
Git / install smoke          ← ALPHA-001
        ↓
Onboarding docs + supported policy + structured verdict  ← ALPHA-002
        ↓
Provider cert + timeouts     ← ALPHA-003
        ↓
DX exit codes / templates    ← ALPHA-004
        ↓
REVISE replan                ← ALPHA-005
        ↓
Hard cancel                  ← ALPHA-006
        ↓
Session inspect + retention  ← ALPHA-007
        ↓
Packaging polish             ← ALPHA-008
        ↓
Observability                ← ALPHA-009
        ↓
Interactive / TUI / research ← ALPHA-010+
```

---

## 3. Anti-patterns

| Anti-pattern | Prefer |
|--------------|--------|
| Product Alpha before git | ALPHA-001 first (done) |
| Cert more providers before supported policy | ALPHA-002 before ALPHA-003 |
| REVISE while text verdict spoof remains | ALPHA-002 RE-01 before ALPHA-005 |

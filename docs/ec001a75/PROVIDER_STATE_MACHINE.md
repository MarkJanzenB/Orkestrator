# PROVIDER_STATE_MACHINE.md

**Mission:** EC-001A.75  
**Scope:** Lifecycle states of a **Crew invocation** (one `run_role`), provider-neutral.

## States

```text
                  ┌─────────────┐
                  │  UNREGISTERED│
                  └──────┬──────┘
                         │ registry add
                         ▼
                  ┌─────────────┐
             ┌───►│   IDLE      │◄──────────────────┐
             │    └──────┬──────┘                   │
             │           │ health()?                │
             │           ▼                          │
             │    ┌─────────────┐   fail            │
             │    │  PROBING    │──────► UNAVAILABLE┤
             │    └──────┬──────┘                   │
             │           │ pass                     │
             │           ▼                          │
             │    ┌─────────────┐                   │
             │    │  AVAILABLE  │                   │
             │    └──────┬──────┘                   │
             │           │ assign + run_role        │
             │           ▼                          │
             │    ┌─────────────┐                   │
             │    │  INVOKING   │──timeout/crash───►├──► FAILED
             │    └──────┬──────┘                   │
             │           │ returns AdapterResult    │
             │           ▼                          │
             │    ┌─────────────┐                   │
             │    │ TRANSLATING │──malformed────────►├──► FAILED
             │    └──────┬──────┘                   │
             │           │                          │
             │           ▼                          │
             │    ┌─────────────┐   role/acp bad    │
             │    │  PROPOSING  │──────────────────►├──► FAILED
             │    └──────┬──────┘                   │
             │           │ runtime admit            │
             │     ┌─────┴─────┐                    │
             │     ▼           ▼                    │
             │ ACCEPTED    REJECTED ───────────────►├──► FAILED
             │     │                                │
             │     └──────────► IDLE ───────────────┘
```

## State definitions

| State | Meaning | Who advances |
|-------|---------|--------------|
| UNREGISTERED | Not in adapter registry | Ops/config |
| IDLE | Registered; not in call | — |
| PROBING | `health()` running | Adapter |
| UNAVAILABLE | health false | Adapter → runtime skips assign |
| AVAILABLE | Eligible for assign | Runtime |
| INVOKING | Vendor call in flight | Adapter |
| TRANSLATING | Parse/normalize to ACP | Adapter |
| PROPOSING | Result ready for admit | Runtime |
| ACCEPTED | Proposals admitted / artifacts committed as applicable | Runtime |
| REJECTED | Admit failed | Runtime |
| FAILED | Terminal non-productive outcome for this invocation | Adapter/Runtime |

## Guarantees

1. **No vendor call** without leaving AVAILABLE → INVOKING (except pure health probe).
2. **FAILED/REJECTED** MUST be observable (Logbook and/or traffic).
3. Adapters MUST NOT skip TRANSLATING when vendor returns bytes (parse attempt required).
4. Runtime MUST NOT enter ACCEPTED without admission rules (SEC-01, contracts, budgets).

## Relation to Job/Mek status

Provider invocation states are **finer-grained** than `MekStatus`. Mapping:

| Invocation outcome | Typical MekStatus |
|--------------------|-------------------|
| ACCEPTED + complete | `completed` |
| FAILED / REJECTED mid-role | `failed` |
| Never assigned (UNAVAILABLE) | Job fail at assign |

# Runtime Authority Principle

**Status:** Architectural invariant (ARCH-001)  
**Scope:** Orkestrator / AgentOS control plane  
**Related:** [`CONSTITUTION.md`](../CONSTITUTION.md) · [`ARCHITECTURE.md`](../ARCHITECTURE.md) · [`ARCHITECTURAL_LESSONS.md`](ARCHITECTURAL_LESSONS.md)

---

## Statement

**The Runtime owns reality. Workers only propose.**

Orkestrator (the Runtime / kernel) is the sole authority over Job truth. Providers, Foremen, Meks, Crew adapters, prompts, and UI skins may **suggest**; they never become authoritative.

---

## Runtime owns

| Domain | Meaning |
|--------|---------|
| **Lifecycle** | Job / Mob / Mek create, progress, dissolve, cancel, complete, fail |
| **Execution** | Admitted ACP commits; order of stages; when work starts or stops |
| **Persistence** | Session trees, job JSON, logbook shouts, artifacts under sandbox |
| **Side effects** | File writes, budget meters, status transitions, export/GC ops |
| **Validation** | Admission, contracts, Boss Check, schema/semantic gates |
| **Final decisions** | Terminal status (`completed` / `failed` / `cancelled`); what the WarBoss is told |

Only Runtime **commits** state.

---

## Workers may

| Action | Constraint |
|--------|------------|
| Propose ACP / plans | Must pass admission |
| Generate artifact **bodies** | Runtime still admits and stores |
| Suggest verdicts / angles / text | Runtime validates and decides Job outcome |
| Report health / capabilities | Runtime routes; never self-authorizes |

Workers **must not**:

- mutate Job/Mob/Mek state directly  
- write outside Runtime-mediated paths  
- approve Jobs, skip Boss Check, or forge `from_role=runtime`  
- declare themselves the Orkestrator  

---

## Relationship to existing canon

This principle **names** what Constitution I.1–I.6 and Architecture “propose → validate → execute” already require. It does not amend PC-1.0, XC-1.0, Semantic Validation, Hardening, or the Security Model.

One-line form for contributors:

> **Providers propose → Runtime validates → Runtime executes.**

---

## Cross-system confirmation

ARCH-RECON-001 observed the same trust model in a separate product (AI Job Scraper: host owns side effects; AI CLI returns text only). Convergence increases confidence that Runtime Authority is the correct invariant for AgentOS — not a local accident of Orkestrator’s implementation.

See [`ARCHITECTURAL_LESSONS.md`](ARCHITECTURAL_LESSONS.md).

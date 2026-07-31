# BACKLOG.md

**Status:** MVP freeze backlog (RELEASE-MVP-01)  
**Rule:** Every deferred / unresolved item lives here. Implementation only under future mission orders.

IDs map to `ALPHA_ROADMAP.md` where applicable.

---

## From hardening / QA (explicit deferrals)

| ID | Item | Source | Destination |
|----|------|--------|-------------|
| BL-H01 | Job queue / fail-fast multi-recovery | ADR-DEFER-01 / MS-04 | RE-04 |
| BL-H02 | Session disk growth / retention | ST-06 | RE-06 |
| BL-H03 | Logger / in-memory buffer growth | ST-07 | Ops / RE-06 |
| BL-H04 | Non-atomic Foreman proposal chain | ST-10 | WF-05 |
| BL-H05 | Crash / signal handlers | ST-11 | Runtime ops |
| BL-H06 | MEK_ASSIGN proposals ignored (config wins) | MS (intentional) | Document; change only via ADR |
| BL-H07 | Adapter execution timeout / hard cancel | SEC defer | RE-02 / PE-06 |
| BL-H08 | Artifact content injection into later Meks | SEC defer | DR-01 |
| BL-H09 | ST-13–ST-20 low/info items | QA Low | Triage in Alpha DX |

## From validation / Alpha limitations

| ID | Item | Destination |
|----|------|-------------|
| BL-V01 | Live-cert OpenRouter / OpenAI / Claude / Cursor | PE-02, PE-03 |
| BL-V02 | Live-cert / quarantine Ollama | PE-04 |
| BL-V03 | opencode-ollama productive canary or disable | PE-05 |
| BL-V04 | Require structured verdict (drop/gate text fallback) | RE-01 |
| BL-V05 | Broader live multi-crew soak beyond one Job | PE-01 ops |
| BL-V06 | Process RSS / richer perf telemetry | DX / PERFORMANCE follow-up |

## From contracts / XC targets (not implemented in MVP)

| ID | Item | Destination |
|----|------|-------------|
| BL-C01 | REVISE auto-replan loop | **DONE** — ALPHA-007 (bounded under Budget.retry) |
| BL-C02 | Interactive WarBoss approval | WF-02 |
| BL-C03 | Cancel semantics beyond fail Job | RE-02 / XC |
| BL-C04 | Cost budget | RE-03 |
| BL-C05 | True wall-clock preempt | RE-02 |
| BL-C06 | Parallel Meks | RE-05 |
| BL-C07 | Richer Mob role sets | WF-04 |

## From product / philosophy deferred

| ID | Item | Destination |
|----|------|-------------|
| BL-P01 | Workshop long-term memory / Brains | DR-04 |
| BL-P02 | Orky i18n / richer skin | DX later |
| BL-P03 | ACP schema version field | DR-02 |
| BL-P04 | OS sandbox | EN-04 |
| BL-P05 | GUI / multi-user / enterprise policy packs | EN-* |
| BL-P06 | Nested Foremen | DR-05 |
| BL-P07 | Semantic deliverable quality gate | DR-06 |
| BL-P08 | Cryptographic adapter attestation | DR-03 |
| BL-P09 | Escalation workflow depth | WF-03 |
| BL-P10 | Audit export / SIEM schema | EN-02 |

## Open engineering hygiene

| ID | Item | Notes |
|----|------|-------|
| BL-G01 | Initialize git + tag `v0.1.0-MVP` | **DONE** — ALPHA-001 |
| BL-G02 | Align stale narrative in older docs (ARCHITECTURE.md still says some budgets “not enforced”) | Doc drift cleanup mission |
| BL-G03 | pytest count / PROJECT_STATE historical “23 passed” | **DONE** living SoT — ALPHA-001; historical packs unchanged |

## Empty buckets

No Critical finding remains open without ADR disposition. No High trust finding remains open except **explicit** deferrals listed above.

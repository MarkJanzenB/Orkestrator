# ALPHA_ROADMAP.md

**Status:** Item catalog (sequencing → `docs/alpha/ALPHA_ROADMAP_V2.md`).  
**Do not start ALPHA-004 until CTO approves ALPHA-003 closeout.**  
**Renumber history:** `docs/ADR/ADR-ALPHA-01-milestone-renumbering.md`  
**Operator / policy:** `docs/alpha/ALPHA_OPERATOR_GUIDE.md`, `ALPHA_PRODUCT_ENTRY_POLICY.md`

Complexity: **S** small · **M** medium · **L** large · **XL** research/unknown  
Priority: **P0** Alpha entry · **P1** Alpha core · **P2** stretch · **P3** later

---

## Developer Experience

| Item | Rationale | Dependencies | Complexity | Priority |
|------|-----------|--------------|------------|----------|
| DX-01 Documented Alpha operator guide (supported crews, flags, failure playbook) | Reduce onboarding / support load | MVP freeze docs | S | P0 |
| DX-02 First-class `ork` examples + golden traffic fixtures | Reproducible demos without tribal knowledge | Traffic JSONL already exists | S | P1 |
| DX-03 Structured exit codes / machine-readable Job summary default | CI and scripting | CLI only | S | P1 |
| DX-04 Session inspect command (list jobs, artifacts, last reject) | Debug without reading raw JSON | Persist layout | M | P2 |

---

## Provider Expansion

| Item | Rationale | Dependencies | Complexity | Priority |
|------|-----------|--------------|------------|----------|
| PE-01 Re-canary OpenCode + OpenCode-alt as **supported Alpha pair** | Matches cert evidence | Credentials/health | S | P0 |
| PE-02 Live-cert OpenRouter / OpenAI when keys available | Expand routing matrix | Auth; Group B re-run | M | P1 |
| PE-03 Live-cert Claude Code + Cursor when auth works | Close adapter gap | Vendor auth/SDK | M | P1 |
| PE-04 Ollama canary + quarantine policy | Local path historically flaky | Health + productive canary | M | P1 |
| PE-05 Disable or warn `opencode-ollama` until productive canary green | Avoid false health | Registry/docs | S | P0 |
| PE-06 Provider latency/timeout knobs (config, not kernel redesign) | Real adapters hang | PC honesty; ADR if contract change | M | P1 |

---

## Runtime Enhancements

| Item | Rationale | Dependencies | Complexity | Priority |
|------|-----------|--------------|------------|----------|
| RE-01 Require structured reviewer `verdict` (retire text fallback or flag) | Close residual spoof | ADR amend VAL-01 | S | P0 |
| RE-02 Hard adapter cancel / wall-clock preempt | Phase-boundary timeout insufficient | Thread/process model ADR | L | P1 |
| RE-03 True token/cost meters (provider-reported or tokenizer) | Byte proxy is estimate | Provider telemetry | M | P2 |
| RE-04 Job queue / multi-Job scheduler | ADR-DEFER-01 | ADR + lifecycle | L | P2 |
| RE-05 Parallel Meks (where DAG allows) | Throughput | Queue + XC amend | XL | P3 |
| RE-06 Session retention / GC policy | Disk growth | Ops policy | S | P2 |

---

## Workflow Improvements

| Item | Rationale | Dependencies | Complexity | Priority |
|------|-----------|--------------|------------|----------|
| WF-01 REVISE → Foreman replan loop | XC target; closes false-terminal REVISE | XC checkpoints; ADR-WAAAGH-04 | L | P1 |
| WF-02 Interactive WarBoss approval gate (optional) | Human-in-loop Jobs | CLI UX | M | P2 |
| WF-03 Escalation workflow beyond retry consume | Escalate currently thin | Role contracts | M | P2 |
| WF-04 Richer Mob shapes (beyond triad) via ADR | MS-03 intentionally narrow | ADR-WAAAGH-03 | L | P3 |
| WF-05 Atomic Foreman proposal batch / compensating actions | Partial apply observable | Lifecycle redesign risk | L | P3 |

---

## Enterprise Features

| Item | Rationale | Dependencies | Complexity | Priority |
|------|-----------|--------------|------------|----------|
| EN-01 Multi-user / authn for CLI or daemon | Not single-operator | Identity model | XL | P3 |
| EN-02 Audit export / SIEM-friendly log schema | Compliance | Logbook stable | M | P2 |
| EN-03 Policy packs (org allow-lists for crews/roles) | Governance | Validation framework | L | P3 |
| EN-04 OS/container sandbox for artifacts & tool use | Host isolation | Platform ADR | XL | P3 |
| EN-05 GUI / dashboard | Product surface | API freeze first | XL | P3 |

---

## Deferred Research

| Item | Rationale | Dependencies | Complexity | Priority |
|------|-----------|--------------|------------|----------|
| DR-01 Artifact→prompt injection quarantine | Content trust across Meks | Research + ADR | XL | P3 |
| DR-02 ACP schema versioning field | Evolution without break | ACP ADR | M | P2 |
| DR-03 Cryptographic adapter attestation | Stronger than expected_role stamp | Crypto design | XL | P3 |
| DR-04 Workshop long-term memory / Brains store | Philosophy “Brains” | Storage ADR | XL | P3 |
| DR-05 Nested Foremen / recursive Mob | Stress feature absent by design | Architecture ADR | XL | P3 |
| DR-06 Semantic deliverable quality gates beyond presence | ADR-WAAAGH-05 | Validation evidence | L | P2 |

---

## Suggested Alpha sequencing

1. **ALPHA-004** — Provider cert expansion (PE-02–04, PE-06)  
2. **ALPHA-005** — DX / config (DX-02, DX-03)  
3. **ALPHA-006** — Workflow REVISE replan (WF-01) per V2 numbering  
4. **ALPHA-007+** — Runtime depth and selective enterprise/research  

(ALPHA-001 foundation · ALPHA-002 governance · ALPHA-003 operator/policy docs — complete. RE-01 runtime gate still deferred.)

Each Alpha mission requires its own APPROVED order. This file is the item catalog.

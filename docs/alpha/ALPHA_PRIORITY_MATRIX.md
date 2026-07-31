# ALPHA_PRIORITY_MATRIX.md

**Mission:** ALPHA-000  
**Scale:** P0 must for Alpha entry · P1 Alpha core · P2 stretch · P3 later/research

Item IDs from root `ALPHA_ROADMAP.md` / `BACKLOG.md`.

---

## P0 — Alpha entry (do before claiming Alpha product)

| ID | Item | Why P0 |
|----|------|--------|
| DX-01 | Operator guide | Without it, every user rediscovers cert limitations the hard way |
| PE-01 | OpenCode pair as supported | Only live-certified multi-crew path |
| PE-05 | Quarantine `opencode-ollama` | Health≠productive; false confidence |
| RE-01 | Require structured verdict | Residual text spoof is known trust gap |
| BL-G01 | Git + `v0.1.0-MVP` tag | History/distribution baseline |

**Why this bucket exists:** Certification said READY WITH LIMITATIONS. P0 turns limitations into **policy**, not tribal knowledge.

**Milestone:** ALPHA-003 (product Alpha Entry; governance was ALPHA-002)

---

## P1 — Alpha core (product depth on frozen kernel)

| ID | Item | Why P1 |
|----|------|--------|
| PE-02 / PE-03 | Live-cert more providers | Expand matrix with evidence, not adapters-on-disk |
| PE-04 | Ollama canary/quarantine | Local path demand; historically flaky |
| PE-06 | Timeout/latency knobs | Real adapters hang; phase-boundary alone insufficient messaging |
| DX-02 / DX-03 | Fixtures + exit codes | CI and support load |
| WF-01 | REVISE replan | XC target; false-terminal Jobs hurt trust |
| RE-02 | Hard cancel / preempt | Reliability ceiling for live crews |
| Crew templates / config | Operator maps | Productivity without Mob redesign |

**Why this bucket exists:** Delivers usable Alpha beyond “mocks + one pair” without enterprise scope.

**Milestones:** ALPHA-002 … ALPHA-005 (+ ALPHA-003 DX)

---

## P2 — Stretch (valuable, not blocking)

| ID | Item | Why P2 |
|----|------|--------|
| DX-04 | Session inspect | Debug quality of life |
| RE-06 | Session retention/GC | Disk growth real but slow burn |
| RE-03 | True token/cost meters | Byte proxy OK until billing/accuracy needed |
| RE-04 | Job queue | Explicit ADR deferral; fail-fast still valid |
| WF-02 / WF-03 | Interactive approve / escalation | Human-loop nice-to-have |
| EN-02 | Audit/SIEM export | Compliance when asked |
| DR-02 / DR-06 | ACP version field / semantic quality | Evolution aids, not entry |
| Packaging polish / PyPI | Distribution | After tag + smoke |
| Observability metrics pack | Success metrics automation | Manual OK early |

**Why this bucket exists:** Improves ops and polish; Alpha can ship value without them.

**Milestones:** ALPHA-006 … ALPHA-008 (+ parts of 009)

---

## P3 — Later / research / enterprise

| ID | Item | Why P3 |
|----|------|--------|
| RE-05 | Parallel Meks | Throughput; XC amend; high rework risk |
| WF-04 / WF-05 | Richer Mob / atomic Foreman batch | Architecture pressure |
| EN-01 / EN-03 / EN-04 / EN-05 | Multi-user, policy packs, OS sandbox, GUI | Different product |
| DR-01 / DR-03 / DR-04 / DR-05 | Injection quarantine, crypto attest, Brains, nested Foremen | Research |
| WS-15 Plugin marketplace | Ecosystem | After contract honesty proven |
| TUI as default | Presentation | CLI first |

**Why this bucket exists:** Speculation and enterprise surfaces thaw scope. Park until CTO opens a mission.

**Milestones:** ALPHA-009+ / ALPHA-010+

---

## Priority → milestone cheat sheet

| Priority | Default milestones |
|----------|-------------------|
| P0 | ALPHA-003 docs done; remaining P0 runtime verdict gate = future order |
| P1 | ALPHA-004, ALPHA-005, ALPHA-006, ALPHA-007 |
| P2 | ALPHA-008, ALPHA-009, ALPHA-010 |
| P3 | ALPHA-011, ALPHA-012+ |

Escalate an item only with evidence (incident, cert fail, CTO ask) — not vibes.

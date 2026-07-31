# ALPHA_WORKSTREAMS.md

**Mission:** ALPHA-000  
**Rule:** Workstreams organize ownership. Implementation only under milestone mission orders.

Complexity ignored here — see milestones. Every workstream lists **purpose · scope · dependencies · excluded**.

---

## WS-01 WarBoss Experience (CLI / onboarding)

| | |
|--|--|
| **Purpose** | Make first successful Job reachable without tribal knowledge |
| **Scope** | Operator guide; `ork` help/examples; onboarding path (install → demo → live supported pair); failure playbook |
| **Dependencies** | MVP freeze docs; supported-crew policy (WS-03) |
| **Excluded** | GUI; multi-user auth; redesign of ACP wording as protocol |

## WS-02 Developer Experience (DX)

| | |
|--|--|
| **Purpose** | Scriptable, debuggable CLI for engineers and CI |
| **Scope** | Golden fixtures; structured exit codes; machine-readable Job summary; session inspect; doc drift cleanup (BL-G02) |
| **Dependencies** | Persist layout stable; CLI surface |
| **Excluded** | New frameworks; IDE plugins; cloud DX portal |

## WS-03 Provider Management

| | |
|--|--|
| **Purpose** | Honest, expandable live provider matrix under PC-1.0 |
| **Scope** | Supported-crew policy; quarantine/warn flaky crews; live re-cert; latency/timeout config; health-gated assign (already fail-closed — document + enforce policy) |
| **Dependencies** | `ProviderAdapter` + registry; credentials/health on host |
| **Excluded** | Kernel provider-specific branches; PC-1.0 rewrite; marketplace |

## WS-04 Crew Management

| | |
|--|--|
| **Purpose** | Operator-facing crew selection and templates without Mob redesign |
| **Scope** | Documented role→crew maps; templates for OpenCode pair; `ork crews` clarity (supported vs present) |
| **Dependencies** | WS-03 policy |
| **Excluded** | Richer Mob shapes (WS deferred / ADR); nested Foremen |

## WS-05 Configuration

| | |
|--|--|
| **Purpose** | Local config for crews, timeouts, verdict strictness — not a control plane |
| **Scope** | File/env knobs for timeout, supported set, require-structured-verdict; workspace defaults |
| **Dependencies** | CLI; limits/runtime read paths |
| **Excluded** | Remote config service; multi-tenant policy packs (enterprise) |

## WS-06 Terminal User Interface

| | |
|--|--|
| **Purpose** | Optional interactive terminal dashboard later |
| **Scope** | Job progress / session browse if CLI outgrows flags |
| **Dependencies** | Stable Job JSON + events; WS-02 inspect first |
| **Excluded** | Alpha-entry critical path; web GUI |

## WS-07 Project Lifecycle

| | |
|--|--|
| **Purpose** | Job/session lifecycle completeness toward XC targets |
| **Scope** | REVISE replan; escalation depth; session retention/GC; cancel semantics |
| **Dependencies** | XC-1.0 docs; ADRs for any invariant change |
| **Excluded** | Job queue / parallel Meks until dedicated ADR mission |

## WS-08 Observability

| | |
|--|--|
| **Purpose** | See what the runtime did without reading internals |
| **Scope** | Traffic JSONL polish; Job summary fields; optional metrics export |
| **Dependencies** | Logbook / persist; WS-02 |
| **Excluded** | Full APM product; SaaS telemetry requirement |

## WS-09 Logging

| | |
|--|--|
| **Purpose** | Keep Logbook/Shout trustworthy and bounded |
| **Scope** | Buffer growth (BL-H03); crash/signal notes; audit-friendly schema later |
| **Dependencies** | `logging_exec.py`; lifecycle |
| **Excluded** | SIEM product integration as P0 |

## WS-10 Metrics

| | |
|--|--|
| **Purpose** | Measure Alpha success metrics (install, onboarding, latency, first-job) |
| **Scope** | Define collection method (manual → script); true token/cost later |
| **Dependencies** | Success metrics doc; optional traffic |
| **Excluded** | Billing; provider tokenizer as gate for Alpha entry |

## WS-11 Documentation

| | |
|--|--|
| **Purpose** | Canon stays true; Alpha docs don’t drift from freeze |
| **Scope** | Operator guide; supported crews; align stale ARCHITECTURE notes; keep `docs/alpha/` current |
| **Dependencies** | RELEASE-MVP-01 pack |
| **Excluded** | Marketing site; rewriting Constitution for convenience |

## WS-12 Packaging

| | |
|--|--|
| **Purpose** | Reliable install of `orkestrator` / `ork` |
| **Scope** | pyproject hygiene; version bump policy; editable + wheel path; entry-point smoke |
| **Dependencies** | Python ≥3.11; setuptools (already) |
| **Excluded** | New dependency tree unless forced by adapter; conda forge as P0 |

## WS-13 Distribution

| | |
|--|--|
| **Purpose** | How Alpha users obtain the tool |
| **Scope** | Git tag `v0.1.0-MVP`; PyPI later if wanted; install README |
| **Dependencies** | Git init (BL-G01); WS-12 |
| **Excluded** | App stores; signed enterprise MSI as Alpha blocker |

## WS-14 Testing

| | |
|--|--|
| **Purpose** | No Alpha merge without regression + targeted cert |
| **Scope** | Keep pytest green; add tests per milestone; re-run Group B when expanding providers |
| **Dependencies** | Existing suites; `docs/validation/` playbooks |
| **Excluded** | New test frameworks; flaky live tests in default CI without gates |

## WS-15 Plugin Ecosystem

| | |
|--|--|
| **Purpose** | Future third-party crews via `ProviderAdapter` only |
| **Scope** | Document adapter contract for external authors; discovery later |
| **Dependencies** | PC-1.0 stable; supported-crew policy |
| **Excluded** | Plugin marketplace; dynamic code loading without ADR |

## WS-16 Future Research

| | |
|--|--|
| **Purpose** | Park speculative depth without polluting Alpha critical path |
| **Scope** | Artifact→prompt injection; ACP schema version; crypto attestation; Brains store; nested Foremen; semantic quality gates |
| **Dependencies** | Explicit research mission + ADR |
| **Excluded** | Alpha entry / P0–P1 delivery |

## WS-17 Runtime Hardening (Alpha depth)

| | |
|--|--|
| **Purpose** | Close known residual reliability gaps without thawing trust model |
| **Scope** | Require structured verdict; mid-adapter cancel; retention; queue only via ADR |
| **Dependencies** | Hardening ADRs; cert limitations |
| **Excluded** | Reopening SEC-01/02 design |

## WS-18 Governance / Repo Hygiene

| | |
|--|--|
| **Purpose** | History and process so Alpha doesn’t lose the MVP |
| **Scope** | Git + tag; mission orders; ADR discipline; backlog hygiene |
| **Dependencies** | `MVP_TAG.md`, Constitution |
| **Excluded** | Process theater docs nobody reads |

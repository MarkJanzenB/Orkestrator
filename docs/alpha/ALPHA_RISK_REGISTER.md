# ALPHA_RISK_REGISTER.md

**Mission:** ALPHA-000  
**Severity:** H high · M medium · L low  
**Status:** Open mitigations = planning controls until missions land

---

## Architectural risks

| ID | Risk | Sev | Mitigation |
|----|------|-----|------------|
| R-A1 | Alpha “convenience” weakens `admit_proposal` / identity bind | H | Engineering guidelines: no bypass; security suite gate on every trust PR |
| R-A2 | Provider-specific branches creep into runtime | H | Adapters only; registry/policy outside kernel; code review checklist |
| R-A3 | REVISE replan or cancel redesigns lifecycle ad hoc | H | ALPHA-004/005 require ADR; no parallel lifecycle missions without CTO |
| R-A4 | Queue/parallel added early → rework Mob/XC | M | Keep P3 until ADR-DEFER-01 reopen mission |
| R-A5 | Dual ADR folders / doc drift confuse freeze | M | ALPHA-003 BL-G02 cleanup; `docs/alpha/` is Alpha plan SoT |

## UX / product risks

| ID | Risk | Sev | Mitigation |
|----|------|-----|------------|
| R-U1 | Users treat all registered crews as supported | H | ALPHA-001 supported-crew policy + `ork crews` honesty |
| R-U2 | Onboarding fails on first live Job | H | Operator guide: demo → OpenCode pair; failure playbook |
| R-U3 | Orky skin mistaken for protocol | L | Docs: presentation only; ACP stays professional |
| R-U4 | TUI/GUI started before CLI DX | M | Dependency graph: inspect/CLI before TUI |

## Maintainability risks

| ID | Risk | Sev | Mitigation |
|----|------|-----|------------|
| R-M1 | No git → lost Alpha history | H | **Mitigated ALPHA-001** — remote still recommended |
| R-M2 | Live tests flaky in default CI | M | Gate live certs; mocks default; credentials optional |
| R-M3 | Session dirs unbounded fill disk | M | ALPHA-006 retention; document now as known limit |
| R-M4 | Backlog/roadmap fork (root vs V2) | L | V2 owns sequencing; root owns item IDs; master plan says so |

## Provider risks

| ID | Risk | Sev | Mitigation |
|----|------|-----|------------|
| R-P1 | Claiming universal provider readiness | H | Cert matrix + limitations travel with every release note |
| R-P2 | `opencode-ollama` health true, Jobs fail | H | PE-05 quarantine until productive canary |
| R-P3 | Hung adapter blocks operator | H | PE-06 knobs then RE-02 hard cancel |
| R-P4 | Auth/credential variance per host | M | Group B re-run required before expanding supported set |
| R-P5 | Adapter present ≠ certified | M | Feature matrix / crews list distinguish present vs supported |

## Trust / validation risks

| ID | Risk | Sev | Mitigation |
|----|------|-----|------------|
| R-T1 | Text Boss Check spoof (`Verdict: ACCEPT`) | H | ALPHA-001 require structured verdict |
| R-T2 | Replan loop amplifies bad accepts | M | Verdict gate before ALPHA-004 |
| R-T3 | Artifact content injection across Meks | M | Park DR-01; don’t widen prompt trust early |
| R-T4 | Permissions ≠ OS sandbox | M | Document; EN-04 only with product decision |

## Product / process risks

| ID | Risk | Sev | Mitigation |
|----|------|-----|------------|
| R-X1 | Implementing Alpha without mission orders | H | CTO gate; STOP rule in master plan |
| R-X2 | Thawing PC/XC “just this once” | H | Guidelines + ADR mandatory |
| R-X3 | Scope creep into enterprise GUI | M | P3 parking; YAGNI in mission reviews |
| R-X4 | Success undefined → endless Alpha | M | `ALPHA_SUCCESS_METRICS.md` as acceptance language |

---

## Residual accepted (carry from MVP)

Documented in `docs/KNOWN_LIMITATIONS.md` — not forgotten: phase-boundary time only (until ALPHA-005), no queue, no Workshop memory, English Orky only, ACP no schema version field.

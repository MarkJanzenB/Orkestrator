# PROVIDER_CERTIFICATION_STANDARD.md

**Mission:** ALPHA-004  
**Type:** Governance / QA evidence standard  
**Does not:** certify crews, change classifications, or modify runtime  
**Companions:** `PROVIDER_CERTIFICATION_CHECKLIST.md` · `PROVIDER_CERTIFICATION_WORKFLOW.md`  
**Classification SoT (unchanged by this mission):** `docs/alpha/ALPHA_PRODUCT_ENTRY_POLICY.md`

---

## 1. Purpose

Define **what evidence is required** before changing a crew’s Alpha classification. Promotions and demotions are **documentation decisions** backed by reproducible artifacts — not registry presence, not health-alone, not anecdote.

Invariant unchanged: **Providers propose → Runtime validates → Runtime executes.** Certification never excuses weakening PC-1.0, XC-1.0, admission, or sandbox.

---

## 2. Classification transitions in scope

| Transition | Meaning |
|------------|---------|
| Experimental → Supported | Crew may be used in Alpha-supported configs and product defect claims |
| Experimental → Unsupported | Crew is quarantined / out-of-policy for Alpha product claims |
| Supported → Deprecated | Still documented, but operators warned; not for new Supported compositions; removal path defined |

Out of scope here: inventing new class names; auto-changing `ork crews` output (runtime).

---

## 3. Evidence categories (required vocabulary)

Every certification request must address these categories. **Missing category = incomplete packet.**

| ID | Category | What “good” looks like | Justification (why this category) |
|----|----------|------------------------|-----------------------------------|
| E1 | **Contract conformance** | Crew exercises `ProviderAdapter` (`health`, `run_role` → proposals/artifacts) without kernel special-cases; failures map to existing fail-closed paths | PC-1.0 / adapter boundary is the interchangeability claim |
| E2 | **Control-plane regression** | Full `python -m pytest -q` green on the revision under review | Cert must not regress MVP trust suite |
| E3 | **Role coverage** | Evidence for each role the promotion claims (foreman and/or planner/developer/reviewer as applicable) | Mob is role-shaped; one role success ≠ triad readiness |
| E4 | **Health honesty** | Document when `health()` is true/false; no Supported claim if health false on the cert host | ALPHA-003 / readiness: health gates assign |
| E5 | **Productive success** | At least one **completed** Job with `validation_passed` consistent with claim (single-role or multi-crew as claimed) | Health≠productive (`opencode-ollama` lesson) |
| E6 | **Reliability / stability** | Repeated runs or soak note: consecutive successes, or explicit failure modes observed | EC-VALIDATION used 20× mock soak + live Job; Alpha cert should state *what* was repeated and why enough |
| E7 | **Failure / error behavior** | Observed timeout, malformed ACP, unhealthy assign, or injected failure — fail-closed, cleanup where applicable | Cert without failure evidence cannot claim operational readiness |
| E8 | **Security / trust non-regression** | No request to bypass identity bind, sandbox, or MEK_COMPLETE; if touching admission-adjacent behavior, security subset still green | Freeze + SEC-* |
| E9 | **Operational readiness** | Operator-reproducible commands, env vars, versions (OpenCode/CLI), host notes | Others must replay evidence |
| E10 | **Documentation completeness** | Proposed edits to entry policy, limitations, operator guide; checklist attached | Classification is a docs artifact |

### Threshold policy (no arbitrary silent numbers)

This standard **does not** invent universal pass-rates (e.g. “95%”) without a mission citing why.

| Rule | Practice |
|------|----------|
| Baseline reference | Prefer patterns already used in `docs/validation/` (mock pipeline, security 7/7, failure injection, stability soak, Group B live) |
| Mission-set bars | The **certification mission order** may set numeric bars (N consecutive Jobs, required roles, required compositions) justified against that baseline |
| Minimum for Experimental → Supported | All categories E1–E10 addressed; **E5 productive success required**; live claim requires live evidence on a named host |
| Multi-crew Supported claim | Evidence must include a composition using the crew in the role(s) claimed, not only solo `health()` |
| Experimental → Unsupported | Needs E4/E5 (or historical packet) showing false-healthy or systemic productive failure **or** explicit product decision + rationale |
| Supported → Deprecated | Needs operator impact note, replacement Supported path (if any), and date/mission ID |

---

## 4. Experimental → Supported

### Required

1. Completed checklist (`PROVIDER_CERTIFICATION_CHECKLIST.md`).  
2. Evidence pack path under `docs/` (e.g. `docs/validation/` successor or `docs/provider/evidence/<crew>-<date>/`).  
3. E1–E10 narrative with artifacts (logs, job JSON pointers, pytest output).  
4. Explicit **claim statement**: roles + example composition + registry mode.  
5. CTO approval per workflow.  
6. **After approval only:** edit `ALPHA_PRODUCT_ENTRY_POLICY.md` (move crew), update limitations/operator guide if needed, `CHANGELOG.md`, `PROJECT_STATE.md`.

### Insufficient alone

- Adapter file exists  
- `health() == true`  
- One partial Job without validation outcome  
- Mock success used to justify **live** Supported  

---

## 5. Experimental → Unsupported

### Required

1. Checklist (Unsupported path).  
2. Rationale tied to evidence: productive failure despite health, unmaintainable auth, or product quarantine decision.  
3. Operator warning text proposed for policy.  
4. CTO approval.  
5. Policy update: class → Unsupported; operator guide warning if high confusion risk.

### Note

Unsupported is **policy**, not necessarily code removal. Runtime may still list the crew (ALPHA-003 precedent).

---

## 6. Supported → Deprecated

### Required

1. Checklist (Deprecate path).  
2. Why Supported is no longer appropriate (regression, vendor break, better replacement).  
3. Migration: what operators should use instead (another Supported crew or mock path).  
4. Deprecation window statement (immediate vs date) — set by mission order.  
5. CTO approval + policy/operator guide/`KNOWN_LIMITATIONS` updates.

Deprecated ≠ deleted. New Alpha-supported compositions should not newly depend on Deprecated crews.

---

## 7. Relationship to existing validation

| Existing pack | Role in this framework |
|---------------|------------------------|
| EC-VALIDATION-01 | Precedent for evidence *kinds*; OpenCode pair remains Supported per ALPHA-003 |
| Group B live notes | Template for live multi-crew evidence |
| pytest trust suite | Mandatory E2 gate |
| ALPHA-003 policy | Classification tables SoT until a cert mission amends them |

ALPHA-004 **does not** re-run or expand certifications; it only defines how future missions must.

---

## 8. Non-goals

- Changing PC-1.0 / XC-1.0  
- CI/GitHub Actions  
- Runtime warn/disable hooks  
- Automatic Supported promotion  

---

## 9. References

- `docs/alpha/ALPHA_PRODUCT_ENTRY_POLICY.md`  
- `docs/validation/ALPHA_READINESS_REPORT.md`  
- `docs/ec001a75/` (PC-1.0)  
- `docs/governance/CONTRIBUTION_WORKFLOW.md`  

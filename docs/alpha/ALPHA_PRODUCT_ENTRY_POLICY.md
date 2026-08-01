# ALPHA_PRODUCT_ENTRY_POLICY.md

**Mission:** ALPHA-003  
**Type:** Product governance (documentation only)  
**Does not change:** runtime, adapters, PC-1.0, XC-1.0, ADR-VAL-01, Boss Check behavior  
**Evidence base:** EC-VALIDATION-01 · `docs/validation/ALPHA_READINESS_REPORT.md`

---

## 1. Purpose

Define what “supported Alpha” means for operators and defect triage: which crew configurations are in-policy, what docs/workflows are expected, and what operators must check before filing bugs.

**Present in `ork crews` ≠ supported.**

---

## 2. Supported Alpha configuration

A configuration is **Alpha-supported** when all of the following hold:

1. **Install:** Python ≥3.11; `pip install -e ".[dev]"`; `ork doctor` + `ork practice` succeed.  
2. **Control plane:** `python -m pytest -q` green on the checkout under test.  
3. **Crews:** one of:
   - **Practice / mock path:** `--registry mock` (or `ork practice`) using `mock-alpha` / `mock-beta`; or  
   - **Live supported path:** `--registry real` (or `full` with real crews healthy) using only **Supported** crews below, typically the certified pair composition.  
4. **Honesty:** Operator does not claim results from Experimental/Unsupported crews as Alpha product readiness.  
5. **Docs:** Operator followed `ALPHA_OPERATOR_GUIDE.md` for startup and evidence capture.

Anything else may still run — it is **out of policy** for Alpha support claims.

---

## 3. Provider / crew classification

Registry names match `src/orkestrator/adapters` today. **Policy is documentation;** adapters remain registered and behave as implemented.

### 3.1 Supported

| Crew | Intended use | Stability | Support expectations | Operator warning |
|------|--------------|-----------|----------------------|------------------|
| `mock-alpha`, `mock-beta` | Practice Mode, CI, control-plane proof | High (in-process) | Defects in mock path are first-class | Not a live LLM |
| `opencode` | Live Foreman / planner / reviewer (certified pair) | Certified in EC-VALIDATION-01 Crew A | Live defects accepted **with evidence** when health true | Needs OpenCode CLI + auth |
| `opencode-alt` | Live developer (or swap) in certified pair | Same cert | Same | Same |

**Supported live pair:** `opencode` + `opencode-alt` as used in certification (example: foreman/planner/reviewer=`opencode`, developer=`opencode-alt`).

### 3.2 Experimental

| Crew | Intended use | Stability | Support expectations | Operator warning |
|------|--------------|-----------|----------------------|------------------|
| `opencode-openrouter` | Exploration when `OPENROUTER_API_KEY` set | Not live-certified this program | Best-effort; may become Supported only after Group B-style cert | Auth/health gated |
| `opencode-openai` | Exploration when `OPENAI_API_KEY` set | Not live-certified | Best-effort | Auth/health gated |
| `claude-code` | Exploration | Not live-certified | Best-effort | Vendor CLI/auth required |
| `cursor` | Exploration | Not live-certified | Best-effort | Vendor CLI/auth required |
| `ollama` | Local model exploration | Historically unreliable; not certified | Best-effort; expect failure | Do not cite as Alpha-ready |

**Intended use:** engineering experiments, future ALPHA-004 cert candidates.  
**Stability:** unknown / host-dependent.  
**Support:** no commitment; bugs may be deferred to provider-expansion missions.

### 3.3 Unsupported (quarantine / non-product)

| Crew | Intended use | Stability | Support expectations | Operator warning |
|------|--------------|-----------|----------------------|------------------|
| `opencode-ollama` | None in Alpha product | Health may be true while productive Jobs fail (A.5 history) | **Not accepted** as Alpha-supported; do not file “Alpha broken” on this crew alone | **Quarantined** until productive canary + policy update |
| `mock-fail` | Intentional failure fixture | N/A | Test-only | Not an operator crew |

**Quarantine meaning (docs-only):** operators and triage treat `opencode-ollama` as out-of-policy. Runtime still lists it if registered — **no adapter code change in this mission.**

---

## 4. Category rules (summary)

| Category | Use in demos / marketing | File Alpha product defects? |
|----------|--------------------------|-----------------------------|
| Supported | Yes | Yes, with evidence |
| Experimental | “Experimental” label required | Only as enhancement / cert candidate notes |
| Unsupported | No | No (unless security/trust on control plane with mocks) |

---

## 5. Minimum documentation expectations

Before calling a checkout “Alpha-ready” for others:

| Artifact | Expectation |
|----------|-------------|
| `README.md` | Quick start works |
| This policy + operator guide | Linked from living SoT |
| `docs/KNOWN_LIMITATIONS.md` | Limitations travel with claims |
| `CHANGELOG.md` / `PROJECT_STATE.md` | Reflect current milestone |
| Mission discipline | Changes under ALPHA-00N orders (`CONTRIBUTION_WORKFLOW.md`) |

---

## 6. Expected developer workflow (product entry)

1. Read `ALPHA_ENTRY_GUIDE.md` + freeze policy.  
2. Use mocks for day-to-day control-plane work.  
3. Exercise Supported live pair only when validating live behavior.  
4. Do not expand **Supported** set without cert evidence (future ALPHA-004) and a docs policy update.  
5. Do not weaken admission/sandbox for convenience.  
6. Commit locally with Conventional Commits; STOP between missions.

---

## 7. Operator responsibilities before reporting defects

Checklist:

- [ ] Reproduced on **Supported** configuration (mock or OpenCode pair)  
- [ ] Captured full `ork` command, `--registry`, role→crew map  
- [ ] Noted `orkestrator` / git revision (tag or commit)  
- [ ] Attached or cited session path + relevant logbook / job JSON  
- [ ] Confirmed issue is not an listed limitation  
- [ ] For live: confirmed `opencode` health and that crews are not Unsupported  

Out-of-policy configs → label report **experimental** or **unsupported crew**, not “Alpha regression.”

---

## 8. Verdict / Boss Check (explicit non-change)

ALPHA readiness *recommended* requiring structured reviewer `verdict`.  
**ALPHA-003 does not amend ADR-VAL-01 and does not change runtime validation.**

| Today | Operator policy |
|-------|-----------------|
| Structured verdict preferred | Prefer providers/prompts that emit it |
| Text `Verdict: ACCEPT` fallback | Known residual spoof risk — document in limitations; do not claim eliminated |

Runtime require-structured-verdict remains a **future mission** if CTO orders it.

---

## 9. Expanding or changing the Supported set

**Do not edit classification tables without an approved certification packet.**

Path:

1. Follow `docs/provider/PROVIDER_CERTIFICATION_STANDARD.md`  
2. Complete `docs/provider/PROVIDER_CERTIFICATION_CHECKLIST.md`  
3. CTO review per `docs/provider/PROVIDER_CERTIFICATION_WORKFLOW.md`  
4. Only after approval: update this policy + operator guide + limitations as listed in the checklist  

No silent promotion from Experimental → Supported.  
ALPHA-004 defined the framework; a later mission performs expansion.

---

## 10. References

- `docs/provider/PROVIDER_CERTIFICATION_STANDARD.md`  
- `docs/provider/PROVIDER_CERTIFICATION_CHECKLIST.md`  
- `docs/provider/PROVIDER_CERTIFICATION_WORKFLOW.md`  
- `docs/validation/ALPHA_READINESS_REPORT.md`  
- `docs/releases/MVP_LIMITATIONS.md`  
- `docs/alpha/ALPHA_OPERATOR_GUIDE.md`  
- `docs/alpha/ALPHA_ENTRY_GUIDE.md`  

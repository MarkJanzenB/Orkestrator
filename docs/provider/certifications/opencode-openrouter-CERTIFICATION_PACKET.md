# Certification Packet — `opencode-openrouter`

**Mission:** ALPHA-005  
**Crew:** `opencode-openrouter`  
**Current class (unchanged):** Experimental (`ALPHA_PRODUCT_ENTRY_POLICY.md`)  
**Requested evaluation:** Experimental → Supported readiness  
**Framework:** `docs/provider/PROVIDER_CERTIFICATION_STANDARD.md`  
**Checklist:** `docs/provider/PROVIDER_CERTIFICATION_CHECKLIST.md`  
**Workflow:** `docs/provider/PROVIDER_CERTIFICATION_WORKFLOW.md`  
**Git revision:** see `git rev-parse HEAD` at packet close  
**Host:** Windows (AgentOS Orkestrator workspace)  
**Date:** 2026-07-31

---

## Selection justification

OpenCode-backed Experimental crew; same adapter family as Supported `opencode` / `opencode-alt`. Feasible to evaluate when `OPENROUTER_API_KEY` + `opencode` CLI present. First campaign includes all Experimental crews for matrix completeness.

---

## Claim statement (evaluated)

**Not claimed for promotion.** Would require live OpenRouter-backed Job(s) with productive success for claimed roles. This packet documents **blocked** live evaluation.

---

## A. Evidence categories (E1–E10)

| ID | Category | Status | Notes / artifacts |
|----|----------|--------|-------------------|
| E1 | Contract conformance | **Pass** | `OpenCodeAdapter` via `opencode_openrouter()`; `ProviderAdapter` `health`/`run_role`; no kernel branches. Code: `adapters/opencode_crew.py`. Registry: `real_crews()`. |
| E2 | Control-plane regression | **Pass** | `python -m pytest -q` → **48 passed** (ALPHA-005). |
| E3 | Role coverage | **Fail / unmet** | No live Job for foreman/planner/developer/reviewer with this crew. |
| E4 | Health honesty | **Pass (recorded)** | This host: `health() == False` (ALPHA-005 probe). Matches EC-VALIDATION-01 (`PROVIDER_COMPATIBILITY_RESULTS.md`: credentials). `opencode` CLI present (`which`). |
| E5 | Productive success | **Fail / unmet** | No completed Job. Assign would fail-closed while unhealthy. **Not estimated.** |
| E6 | Reliability / stability | **N/A** | No productive runs to observe. Historical: Group B Crew C **SKIP** (unhealthy/credentials). |
| E7 | Failure / error behavior | **Partial** | Unhealthy gate behavior proven on control plane with `mock-fail` (cert Group C); not re-proven live for this crew this mission. |
| E8 | Security / trust non-regression | **Pass (suite)** | No admission changes; pytest trust suite green. No freeze-touching request. |
| E9 | Operational readiness | **Partial** | Requires `opencode` + valid `OPENROUTER_API_KEY` + model env optional. Key **not** usable this host (health false). Commands for future: `ork --registry real … --planner opencode-openrouter`. |
| E10 | Documentation completeness | **Pass** | Packet + summary; **no** policy class edits (mission constraint). |

**Verified vs assumption:** Health false and pytest counts are verified. Productive capability is **unknown** (blocked), not assumed failed.

---

## B. Transition-specific (Experimental → Supported)

- [ ] Live claim uses live evidence — **No (blocked)**  
- [ ] Composition matches claim — **N/A**  
- [x] Mission set no numeric soak bar beyond E1–E10 minimum  
- [x] No PC/XC/admission shortcut requested  

---

## C. Unmet requirements

E3, E5 (and thus E6) blocked by missing/invalid OpenRouter credentials on this host.

---

## D. Recommendation (advisory)

**Remain Experimental.**

Insufficient for Supported (no E5). Insufficient for Unsupported (no false-healthy/productive-failure packet; crew simply unavailable).

---

## E. Sign-off

| Role | Decision |
|------|----------|
| Requester (ALPHA-005) | Packet complete — Ready for CTO |
| Independent CTO | PENDING |

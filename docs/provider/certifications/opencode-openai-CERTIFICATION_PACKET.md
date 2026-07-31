# Certification Packet — `opencode-openai`

**Mission:** ALPHA-005  
**Crew:** `opencode-openai`  
**Current class (unchanged):** Experimental  
**Framework / checklist / workflow:** `docs/provider/PROVIDER_CERTIFICATION_*.md`  
**Policy SoT:** `docs/alpha/ALPHA_PRODUCT_ENTRY_POLICY.md`  
**Date:** 2026-07-31 · **Host:** Windows Orkestrator workspace

---

## Selection justification

OpenCode + OpenAI model path; Experimental; credential-gated like OpenRouter. Included for first-campaign matrix completeness.

---

## Claim statement

**Not claimed for promotion.** Live productive evaluation blocked.

---

## A. Evidence categories (E1–E10)

| ID | Status | Notes / artifacts |
|----|--------|-------------------|
| E1 | **Pass** | `opencode_openai()` → `OpenCodeAdapter`; PC boundary OK. |
| E2 | **Pass** | pytest **48 passed** (ALPHA-005). |
| E3 | **Fail / unmet** | No role Job evidence with this crew. |
| E4 | **Pass (recorded)** | `health() == False` this host. EC-VALIDATION-01: not in matrix — credentials. `opencode` CLI present. |
| E5 | **Fail / unmet** | No completed Job. **Not estimated.** |
| E6 | **N/A** | No productive runs. |
| E7 | **Partial** | Control-plane unhealthy fail-closed known; not crew-specific live inject. |
| E8 | **Pass (suite)** | Trust suite green; freeze untouched. |
| E9 | **Partial** | Needs `OPENAI_API_KEY` + `opencode`. Key not usable this host (health false). |
| E10 | **Pass** | Packet filed; classifications unchanged. |

**Verified vs assumption:** Health/pytest verified. Capability unknown while unhealthy.

---

## B. Unmet requirements

E3, E5, E6 blocked on credentials/health.

---

## C. Recommendation (advisory)

**Remain Experimental.**

---

## D. Sign-off

| Role | Decision |
|------|----------|
| Requester | Packet complete — Ready for CTO |
| Independent CTO | PENDING |

# Certification Packet — `ollama`

**Mission:** ALPHA-005  
**Crew:** `ollama` (direct HTTP adapter — **not** `opencode-ollama`)  
**Current class (unchanged):** Experimental  
**Framework / checklist / workflow:** `docs/provider/PROVIDER_CERTIFICATION_*.md`  
**Policy SoT:** `docs/alpha/ALPHA_PRODUCT_ENTRY_POLICY.md`  
**Date:** 2026-07-31 · **Host:** Windows Orkestrator workspace

---

## Selection justification

Local Experimental path distinct from Unsupported `opencode-ollama`. `ollama` binary present on PATH; adapter health uses HTTP `GET {OLLAMA_HOST}/api/tags`. EC-VALIDATION-01 skipped Crew B (unhealthy). First campaign re-checks health for promotion readiness.

---

## Claim statement

**Not claimed for promotion.** `health() == False` this host; no productive Job.

---

## A. Evidence categories (E1–E10)

| ID | Status | Notes / artifacts |
|----|--------|-------------------|
| E1 | **Pass** | `OllamaAdapter` HTTP JSON → ACP parse path; `ProviderAdapter`. |
| E2 | **Pass** | pytest **48 passed**. |
| E3 | **Fail / unmet** | No Job with `ollama` crew. |
| E4 | **Pass (recorded)** | `health() == False` (ALPHA-005). Aligns with EC-VALIDATION-01 compatibility table. Binary present; API not healthy. |
| E5 | **Fail / unmet** | No completed Job. Historical Group B developer=`ollama` **SKIP**. **Not estimated.** |
| E6 | **N/A** | No productive runs this mission. Historical: unreliable / skipped — cited as **prior evidence**, not new soak. |
| E7 | **Partial** | Unhealthy skip documented in `PROVIDER_COMPATIBILITY_RESULTS.md`; fail-closed assign is platform behavior. |
| E8 | **Pass (suite)** | Trust suite green. |
| E9 | **Partial** | Needs reachable Ollama HTTP + model. Not ready this host. |
| E10 | **Pass** | Packet filed; no class table edits. |

**Verified vs assumption:** Health false verified now. Do not conflate with Unsupported `opencode-ollama`.

---

## B. Unmet requirements

E3, E5, E6 blocked until Ollama HTTP healthy and a productive Job is recorded.

---

## C. Recommendation (advisory)

**Remain Experimental.**

Not Unsupported: distinct from quarantined `opencode-ollama`; current issue is availability, not documented false-healthy productive failure for **this** adapter in ALPHA-005.

---

## D. Sign-off

| Role | Decision |
|------|----------|
| Requester | Packet complete — Ready for CTO |
| Independent CTO | PENDING |

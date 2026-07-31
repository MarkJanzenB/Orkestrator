# Certification Packet — `cursor`

**Mission:** ALPHA-005  
**Crew:** `cursor`  
**Current class (unchanged):** Experimental  
**Framework / checklist / workflow:** `docs/provider/PROVIDER_CERTIFICATION_*.md`  
**Policy SoT:** `docs/alpha/ALPHA_PRODUCT_ENTRY_POLICY.md`  
**Date:** 2026-07-31 · **Host:** Windows Orkestrator workspace

---

## Selection justification

Optional SDK-backed Experimental adapter. `cursor` shim present on PATH; adapter health still requires `CURSOR_API_KEY` + importable SDK (`adapters/cursor_crew.py`). Included for matrix completeness.

---

## Claim statement

**Not claimed for promotion.** Live evaluation blocked by health false.

---

## A. Evidence categories (E1–E10)

| ID | Status | Notes / artifacts |
|----|--------|-------------------|
| E1 | **Pass** | `CursorAdapter` / `ProviderAdapter`; registry entry present (`test_ec001a_adapters` name set). |
| E2 | **Pass** | pytest **48 passed**. |
| E3 | **Fail / unmet** | No role Job evidence. |
| E4 | **Pass (recorded)** | `health() == False` this host. EC-VALIDATION-01: not in matrix — auth. |
| E5 | **Fail / unmet** | No completed Job. **Not estimated.** |
| E6 | **N/A** | No productive runs. |
| E7 | **Partial** | Platform unhealthy gate only. |
| E8 | **Pass (suite)** | Trust suite green. |
| E9 | **Partial** | Needs `CURSOR_API_KEY` + `cursor_sdk`/`cursor` package. Not satisfied this host. |
| E10 | **Pass** | Packet filed; classifications unchanged. |

**Verified vs assumption:** Health/pytest/CLI shim presence verified. SDK usability unknown while unhealthy.

---

## B. Unmet requirements

E3, E5, E6 blocked on key/SDK health.

---

## C. Recommendation (advisory)

**Remain Experimental.**

---

## D. Sign-off

| Role | Decision |
|------|----------|
| Requester | Packet complete — Ready for CTO |
| Independent CTO | PENDING |

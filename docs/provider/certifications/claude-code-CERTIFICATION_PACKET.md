# Certification Packet — `claude-code`

**Mission:** ALPHA-005  
**Crew:** `claude-code`  
**Current class (unchanged):** Experimental  
**Framework / checklist / workflow:** `docs/provider/PROVIDER_CERTIFICATION_*.md`  
**Policy SoT:** `docs/alpha/ALPHA_PRODUCT_ENTRY_POLICY.md`  
**Date:** 2026-07-31 · **Host:** Windows Orkestrator workspace

---

## Selection justification

Distinct vendor CLI adapter (`ClaudeCodeAdapter`). `claude` binary present on PATH this host (`which`), but adapter `health()` still false — auth gate. High interest Experimental candidate; included in first campaign.

---

## Claim statement

**Not claimed for promotion.** Productive live Job not executed (unhealthy).

---

## A. Evidence categories (E1–E10)

| ID | Status | Notes / artifacts |
|----|--------|-------------------|
| E1 | **Pass** | Implements `ProviderAdapter`; `health` requires `which("claude")` and `ANTHROPIC_API_KEY` (`adapters/claude_crew.py`). |
| E2 | **Pass** | pytest **48 passed**. |
| E3 | **Fail / unmet** | No Job with claude-code in any role. |
| E4 | **Pass (recorded)** | `health() == False` despite CLI present → auth/env gate (code path). EC-VALIDATION-01: not in matrix — auth. |
| E5 | **Fail / unmet** | No completed Job. **Not estimated.** |
| E6 | **N/A** | No productive runs. |
| E7 | **Partial** | Unhealthy assign fail-closed is platform behavior; no live claude failure inject this mission. |
| E8 | **Pass (suite)** | Trust suite green. |
| E9 | **Partial** | CLI present; API key / health not satisfied this host. Future: `ork --registry real … --developer claude-code` once healthy. |
| E10 | **Pass** | Packet filed; no policy class edits. |

**Verified vs assumption:** CLI presence and health false verified. Productive quality unknown.

---

## B. Unmet requirements

E3, E5, E6 blocked on health/auth.

---

## C. Recommendation (advisory)

**Remain Experimental.**

Do **not** Unsupported: lack of credentials ≠ productive failure / false-healthy quarantine case.

---

## D. Sign-off

| Role | Decision |
|------|----------|
| Requester | Packet complete — Ready for CTO |
| Independent CTO | PENDING |

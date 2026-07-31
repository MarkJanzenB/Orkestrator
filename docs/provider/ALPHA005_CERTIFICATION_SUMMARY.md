# ALPHA005_CERTIFICATION_SUMMARY.md

**Mission:** ALPHA-005 — First Provider Certification Campaign (Evidence Collection Only)  
**Date:** 2026-07-31  
**Framework:** `PROVIDER_CERTIFICATION_STANDARD.md` · Checklist · Workflow  
**Policy SoT (unchanged):** `docs/alpha/ALPHA_PRODUCT_ENTRY_POLICY.md`  
**pytest:** 48 passed  

---

## 1. Candidates selected

All **Experimental** crews (none Supported / Unsupported evaluated):

| Crew | Why selected |
|------|----------------|
| `opencode-openrouter` | OpenCode family; cred-gated; prior Group B skip |
| `opencode-openai` | OpenCode family; cred-gated |
| `claude-code` | Vendor CLI present; auth-gated health |
| `cursor` | SDK/key-gated Experimental |
| `ollama` | Local HTTP; prior cert skip; ≠ `opencode-ollama` |

---

## 2. Host snapshot (ALPHA-005)

| Crew | `health()` | Notes |
|------|------------|-------|
| opencode-openrouter | False | Credentials |
| opencode-openai | False | Credentials |
| claude-code | False | Auth (CLI present) |
| cursor | False | Key/SDK |
| ollama | False | HTTP API not healthy (CLI present) |

Supported `opencode` / `opencode-alt` were healthy but **out of scope** (already Supported). Unsupported `opencode-ollama` **out of scope**.

---

## 3. Recommendations (advisory — no policy edits)

| Crew | Recommendation | Primary reason |
|------|----------------|----------------|
| opencode-openrouter | **Remain Experimental** | E5 unmet (unhealthy) |
| opencode-openai | **Remain Experimental** | E5 unmet (unhealthy) |
| claude-code | **Remain Experimental** | E5 unmet (auth) |
| cursor | **Remain Experimental** | E5 unmet (key/SDK) |
| ollama | **Remain Experimental** | E5 unmet (HTTP down) |

**Promote to Supported:** none  
**Move to Unsupported:** none (unavailable ≠ quarantine evidence)

---

## 4. Cross-cutting E1–E10

| ID | Campaign result |
|----|-----------------|
| E1 | Pass for all (adapter contracts) |
| E2 | Pass (48 pytest) |
| E3 | Unmet all (no live Jobs) |
| E4 | Pass recorded (honest unhealthy) |
| E5 | Unmet all |
| E6 | N/A all |
| E7 | Partial (platform unhealthy gate; historical skips) |
| E8 | Pass (suite; freeze held) |
| E9 | Partial (ops recipes known; env not ready) |
| E10 | Pass (packets; no class changes) |

---

## 5. Packets

| Path |
|------|
| `docs/provider/certifications/opencode-openrouter-CERTIFICATION_PACKET.md` |
| `docs/provider/certifications/opencode-openai-CERTIFICATION_PACKET.md` |
| `docs/provider/certifications/claude-code-CERTIFICATION_PACKET.md` |
| `docs/provider/certifications/cursor-CERTIFICATION_PACKET.md` |
| `docs/provider/certifications/ollama-CERTIFICATION_PACKET.md` |

---

## 6. CTO asks

1. Accept “Remain Experimental” for all five?  
2. Authorize a follow-up campaign when credentials/Ollama HTTP are available (still no silent policy edit)?  
3. Any Experimental crew to deprioritize?

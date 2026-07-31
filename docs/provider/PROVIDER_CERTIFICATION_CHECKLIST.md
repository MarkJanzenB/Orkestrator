# PROVIDER_CERTIFICATION_CHECKLIST.md

**Mission:** ALPHA-004  
**Use:** Attach a filled copy (or section) to any mission requesting a classification change.  
**Standard:** `PROVIDER_CERTIFICATION_STANDARD.md`

---

## Packet header

| Field | Value |
|-------|--------|
| Date | |
| Requester | |
| Crew name(s) | |
| Requested transition | Experimental→Supported / Experimental→Unsupported / Supported→Deprecated |
| Git revision / tag | |
| Host OS / notes | |
| Registry mode used | mock / real / full |
| Related mission ID | |

**Claim statement** (one paragraph): roles covered, example composition, live vs mock.

---

## A. Evidence categories

Mark each: **Pass** / **Fail** / **N/A (justified)**. Attach paths to artifacts.

| ID | Category | Status | Artifact path / notes |
|----|----------|--------|----------------------|
| E1 | Contract conformance | | |
| E2 | Control-plane regression (`pytest -q`) | | |
| E3 | Role coverage | | |
| E4 | Health honesty | | |
| E5 | Productive success (completed Job + validation outcome) | | |
| E6 | Reliability / stability observations | | |
| E7 | Failure / error behavior | | |
| E8 | Security / trust non-regression | | |
| E9 | Operational readiness (commands, env, versions) | | |
| E10 | Documentation completeness (proposed diffs listed) | | |

---

## B. Transition-specific

### B1 — Experimental → Supported

- [ ] Live claim uses live evidence (not mocks alone)  
- [ ] Composition matches claim (multi-crew if claiming pair/triad use)  
- [ ] Numeric/soak bars from mission order recorded (or “mission set none; minimum E1–E10 only”)  
- [ ] No PC/XC/admission shortcut requested  

### B2 — Experimental → Unsupported

- [ ] False-healthy or systemic productive failure documented **or** explicit product quarantine rationale  
- [ ] Proposed operator warning text attached  

### B3 — Supported → Deprecated

- [ ] Replacement Supported path identified (or explicit “none — feature removed”)  
- [ ] Deprecation window stated  
- [ ] Impact on existing operator docs listed  

---

## C. Proposed documentation updates (post-approval)

List exact files to edit **after** CTO approval (do not apply before gate):

| File | Proposed change |
|------|-----------------|
| `docs/alpha/ALPHA_PRODUCT_ENTRY_POLICY.md` | |
| `docs/alpha/ALPHA_OPERATOR_GUIDE.md` | |
| `docs/KNOWN_LIMITATIONS.md` | |
| `CHANGELOG.md` | |
| `PROJECT_STATE.md` | |
| Other | |

---

## D. Sign-off

| Role | Name | Date | Decision |
|------|------|------|----------|
| Requester | | | Ready for CTO |
| Independent CTO | | | Approved / Rejected / Changes required |

**Rejection reason (if any):**

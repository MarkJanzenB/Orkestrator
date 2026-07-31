# PRIOR_WAAAGH_DIFF.md

**OAT-001 vs prior `docs/waaagh/` (pre-OAT-001 materials)**

| Finding | Prior | OAT-001 | Status |
|---------|-------|---------|--------|
| Control-plane lifecycle holds | Pass | Pass (Job `4af00cf1-…`) | **Confirm** |
| Multi-crew alpha/beta split | Pass | Pass (dev=mock-beta) | **Confirm** |
| Semantic fail (stub vs stockpile) | Fail | Fail (hello-world stub) | **Confirm** |
| Failure probes 10/10 | Pass | Pass | **Confirm** |
| Boss Check substring spoof | Residual | Residual still green-completes | **Confirm** |
| Freeze vote | 🟡 Conditional | 🟡 Conditional | **Confirm** |
| Recommended ADRs WAAAGH-01…05 | Filed | Still recommended; no new kernel issues | **Confirm** (no new ADRs) |
| Ownership | Unratified | OAT-001 owns this pack | **Supersedes ambiguity (INC-06)** |

**Disposition of prior pack:** Keep as historical evidence. **Canonical OAT-001 results live in `docs/waaagh/oat001/`**. Prior freeze recommendation **ratified** by independent re-run.

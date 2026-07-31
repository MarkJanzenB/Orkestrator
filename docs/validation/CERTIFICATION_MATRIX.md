# CERTIFICATION_MATRIX.md

| ID | Group | Scenario | Result | Notes |
|----|-------|----------|--------|-------|
| A1 | A | Simple coding | **PASS** | mocks; full pipeline |
| A2 | A | Multi-file coding | **PASS** | mocks |
| A3 | A | Documentation | **PASS** | mocks |
| A4 | A | Bug fix | **PASS** | mocks |
| A5 | A | Code review | **PASS** | mocks |
| A6 | A | Markdown generation | **PASS** | mocks |
| B_A | B | opencode / opencode-alt / opencode | **PASS** | live ~32.5s COMPLETED |
| B_B | B | opencode / ollama / opencode | **SKIP** | ollama unhealthy |
| B_C | B | openrouter / opencode / opencode-alt | **SKIP** | openrouter unhealthy (credentials) |
| C1 | C | Malformed ACP | **PASS** | fail-closed |
| C2 | C | Invalid completion | **PASS** | fail-closed |
| C3 | C | Duplicate completion | **PASS** | idempotent safe |
| C4 | C | Invalid artifact (traversal) | **PASS** | fail-closed |
| C5 | C | Oversized artifact | **PASS** | fail-closed |
| C6 | C | Budget exhaustion | **PASS** | fail-closed |
| C7 | C | Missing provider | **PASS** | Job FAILED + cleanup |
| C8 | C | Unhealthy provider | **PASS** | Job FAILED |
| C9 | C | Provider crash | **PASS** | FAILED + dissolve |
| C10 | C | Timeout budget | **PASS** | phase-boundary |
| D1–D7 | D | Adversarial security set | **PASS** | all rejected |
| E1–E20 | E | 20 consecutive Jobs | **PASS** | isolation + cleanup |
| REG | — | pytest regression | **PASS** | 48 passed |

**Raw:** `certification_raw.json`, `group_b_live.json`

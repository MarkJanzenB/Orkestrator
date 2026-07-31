# VALIDATION_COVERAGE_REPORT.md

**Date:** 2026-07-31  
**Command:** `python -m pytest -q` → **37 passed**

## Unit / integration (EC-001B)

| Area | Covered |
|------|---------|
| Framework pipeline | Yes |
| ACP schema | Yes (required fields, verdict enum, artifact name) |
| Role semantic | Yes (escalate deny) |
| Boss Check structured + fallback | Yes |
| Runtime admit schema fail | Yes |
| Runtime happy path + Logbook issues | Yes |
| Artifact emptiness | Yes |

## Regression

| Suite | Result |
|-------|--------|
| MVP | Pass |
| Hardening | Pass |
| EC-001A adapter unit | Pass |
| EC-001B | Pass |

## Residual gaps (honest)

| Gap | Notes |
|-----|-------|
| Text spoof if no structured verdict | Fallback still substring-based |
| Not all ACP types have rich payload schemas | Minimal required keys only |
| No auto-replan on REVISE | XC target |
| Live provider re-characterization under new gates | Recommended post-merge ops |

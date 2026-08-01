# Cold-start UX review — PRODUCT-POLISH-01

**Lens:** Operator who has never seen Orkestrator  
**Date:** 2026-08-01  
**Runtime changes:** None (findings + justified polish only)

============================================================

## What works

- `ork doctor` is the recommended first command (supersedes demo-first onboarding)
- Plain CLI results are readable (Level 1)
- `ork doctor` explains Detected ≠ selected
- `ork connect` and Supported-pair recipe exist in help and `/connect`
- Dual `--registry` flag order reduces foot-guns
- Product principles now give a permanent “why”

## Friction (classified)

| Area | Friction | Disposition |
|------|----------|-------------|
| Onboarding | First command after install unclear (doctor vs tui vs run) | `/onboard` in TUI + guide cold-start block |
| Discoverability | Slash commands easy to miss | `/palette` retained; onboard lists them |
| Terminology | Crew/provider/helper | Orkiness T1 + principles; Connect Helper / Practice Workshop |
| Help | CLI epilog good; TUI needed first-run hint | Splash tip |
| Defaults | No Helper Configured while OpenCode present | Intentional — keep |
| Docs | Many folders; product entry unclear | docs/product/ index; no big reorg |
| TUI navigation | No multi-pane | Deferred wireframes |
| Command completion | Shell completion absent | Deferred (not this mission) |

## Justified actions this mission

- PRODUCT_PRINCIPLES.md
- TUI `/onboard` + splash first-run tip
- Operator guide cold-start + product links
- Repo maturity note: add product/ (and optional ux/) without moving architecture/

## Follow-up (PRODUCT-ONBOARDING-01 + PRODUCTION-READINESS-02)

- Shared `ork onboard` + journey map + README production path
- Empty-line TUI nudge; empty jobs tip points to doctor / practice / onboard
- Connect Helper (`ork connect`, `/connect`) as primary; Practice Workshop secondary

## Rejected

- Auto-select OpenCode
- Multi-pane TUI implementation this mission
- Moving all docs into new trees without need

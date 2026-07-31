# MVP Feature Matrix

**Version:** v0.1.0-MVP  
**Legend:** ✓ shipped · ◐ partial / limited · ✗ out of MVP

| Area | Capability | Status | Notes |
|------|------------|--------|-------|
| CLI | `ork run` / `demo` / `crews` | ✓ | `--registry`, role crew flags, `--traffic` |
| Skin | Orky English templates | ✓ | No i18n |
| Runtime | Propose → validate → execute | ✓ | Runtime sole state writer |
| Identity | Execution-bound `from_role` | ✓ | ADR-SEC-01 |
| Admission | Schema + role semantic gates | ✓ | EC-001B |
| Foreman | Mob create / spawn / validate request | ✓ | Proposal cap enforced |
| Mob | planner / developer / reviewer | ✓ | Exact triad required |
| Artifacts | Commit under session sandbox | ✓ | Size + path + duplicate gates |
| Boss Check | Structured verdict + text fallback | ✓ | ADR-VAL-01 |
| Budgets | Token/context meters; time phase-boundary | ◐ | No mid-adapter preempt; cost deferred |
| Lifecycle | Per-job persist; Mob dissolve; destroy Shouts | ✓ | ADR-LIFE-01 |
| Completions | Bound MEK_COMPLETE; no force_complete | ✓ | ADR-COMP-01 |
| Providers (mock) | mock-alpha / mock-beta / mock-fail | ✓ | Certified |
| Providers (live) | OpenCode / OpenCode-alt | ◐ | Certified pair; others adapters exist, not all live-certified |
| Providers | Ollama / OpenRouter / Claude / Cursor | ◐ | Adapters present; health/credentials limited |
| Contracts | PC-1.0 / XC-1.0 docs | ✓ | Design complete; not redesigned in Alpha prep |
| Job queue | Multi-job scheduling | ✗ | ADR-DEFER-01 |
| Parallel Meks | Concurrent roles | ✗ | Deferred |
| REVISE replan | Auto Foreman loop | ✗ | Deferred |
| WarBoss interactive approve | Human gate | ✗ | Deferred |
| OS process sandbox | chroot / container | ✗ | Deferred |
| Workshop memory | Cross-session | ✗ | Deferred |
| GUI / multi-user | Enterprise surface | ✗ | Out of MVP |

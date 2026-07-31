# MVP Release Notes — AgentOS / Orkestrator

**Version:** v0.1.0-MVP (intended tag; see `docs/releases/MVP_TAG.md`)  
**Mission:** RELEASE-MVP-01  
**Date:** 2026-07-31  
**Certification:** EC-VALIDATION-01 — **READY FOR ALPHA WITH LIMITATIONS**

---

## Headline

AgentOS MVP is **functionally complete and operationally certified**. The deterministic runtime orchestrates interchangeable AI providers through role contracts and ACP (propose → validate → execute), with trust-boundary hardening and semantic validation in place.

## What’s in MVP

- Local CLI (`ork`) with Orky skin
- OrkestratorRuntime control plane (admit → execute → validate → persist)
- Foreman + Mob (planner / developer / reviewer) + Boss Check
- Mock crews (`mock-alpha`, `mock-beta`) and real adapters (OpenCode family, Ollama, Claude, Cursor) behind the same `ProviderAdapter` interface
- Provider Contract PC-1.0 and Execution Contract XC-1.0 (design packs)
- Semantic validation framework + ACP schema + role-aware rules (EC-001B)
- Hardening: identity bind, artifact sandbox, budgets, lifecycle, MEK_COMPLETE bind (EC-HARDENING-02)
- Operational certification pack (`docs/validation/`)

## What’s not in MVP

See `MVP_LIMITATIONS.md` and `BACKLOG.md`. Notably: unrestricted multi-provider Alpha claims, job queue, auto-replan on REVISE, OS sandbox, enterprise multi-user.

## Upgrade / freeze note

This release freezes MVP architecture and contracts. Alpha work starts only after CTO approval of RELEASE-MVP-01 and ALPHA-001 mission order. Do not silently expand MVP scope.

## Verification baseline

| Check | Result |
|-------|--------|
| pytest | 48 passed (certification era) |
| Cert Group A–E | See `docs/validation/CERTIFICATION_MATRIX.md` |
| Live multi-crew | OpenCode + OpenCode-alt Job COMPLETED |

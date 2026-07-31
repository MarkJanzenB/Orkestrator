# LESSONS_LEARNED.md

## What the OAT proved

1. **Propose → validate → execute holds under adversarial probes.** Identity spoofing, forged runtime, illegal ACP, path traversal, and cross-role completion all die at admission.
2. **Multi-crew routing works without privileged adapters.** Alpha/Beta prove interchangeability at the interface level.
3. **Lifecycle bookkeeping is solid post-Hardening.** Mob dissolve, Foreman destroy, per-job persistence, and partial-failure Mek marking all fired correctly.
4. **Completing a Job ≠ completing a product.** Mock crews + substring Boss Check can green-light nonsense.

## What prevented full automation of a real project

| Blocker | Severity |
|---------|----------|
| Mock-only Crews (no real provider adapters) | Critical for Alpha claims |
| Boss Check trusts `Verdict: ACCEPT` text | High (known ADR-VAL-01) |
| MVP Mob = 3 roles only (no test/docs/package) | High vs mission claims |
| No REVISE / replanning loop | Medium |
| No semantic check that deliverable matches request | High |
| Time budget unenforced | Low (documented) |

## What exceeded expectations

- Hardening identity binding (ADR-SEC-01) — clean and hard to bypass from provider side.
- Failure observability — unhealthy crew and mid-pipeline exceptions surface clearly with dissolved Mob.
- Logbook density — full ACP admit/reject trail in ~15 ms mock run; replayable.
- Shortest-path CLI — `ork run` exercises the entire control plane without ceremony.

## Process lesson

An Operational Acceptance Test against mocks validates the **OS**, not the **workers**. Declaring Architecture Freeze for the kernel is reasonable; declaring readiness to orchestrate real software projects is not — until workers exist and Boss Check judges structure/semantics.

## Do not do next

- Do not redesign ACP or Runtime authority model.
- Do not silently add roles without contracts + ADR.
- Do not treat mock green Jobs as product acceptance.

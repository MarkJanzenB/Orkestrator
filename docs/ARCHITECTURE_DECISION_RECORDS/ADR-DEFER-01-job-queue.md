# ADR-DEFER-01 — Job queue / fail-fast (MS-04)

## Status

Deferred (explicit)

## Finding

MS-04

## Context

First AdmissionError aborts the Job; no internal queue or parallel recovery.

## Decision

**Defer** until post-Alpha. Fail-fast single-Job CLI is intentional for MVP/hardening. A Job queue would be a new feature (prohibited this sprint).

## Consequences

- Documented; not a silent gap.
- Revisit when multi-Job scheduling ships.

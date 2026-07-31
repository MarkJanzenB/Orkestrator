# ADR-WAAAGH-04 — Reviewer REVISE / Replanning Loop

## Status

Proposed

## Context

KNOWN_LIMITATIONS and NEXT_STEPS already note no interactive Foreman replanning. OAT: first Boss Check ends the Job. Real projects need REVISE → replan/rebuild without WarBoss re-submitting entire Job.

## Decision

Post-freeze Alpha work: when structured verdict is REVISE (see ADR-WAAAGH-02), Runtime admits a bounded Foreman replan cycle under retry budget. No infinite retry (Constitution I.8).

## Consequences

+ Makes Review stage operationally meaningful  
− Complexity in Job state machine; needs ADR-LIFE alignment

"""Hardening limits — ADR-SEC-02, ADR-BUDGET-01."""

MAX_ARTIFACT_BYTES = 256 * 1024
MAX_FOREMAN_PROPOSALS = 32
REQUIRED_MOB_ROLES = frozenset({"planner", "developer", "reviewer"})

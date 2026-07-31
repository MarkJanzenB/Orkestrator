# ROLE_CONTRACT_OBSERVATIONS.md

Contracts under test: `FOREMAN`, `PLANNER`, `DEVELOPER`, `REVIEWER` in `src/orkestrator/contracts.py`.

## Enforcement observed

| Contract rule | Enforced? | How |
|---------------|-----------|-----|
| Foreman may only propose coordination ACP | Yes | FOREMAN_ALLOWED_PROPOSALS + `allows()` |
| Meks may propose artifact / complete / status / escalate | Yes | MEK_ALLOWED_PROPOSALS |
| Forbidden: spawn_process, write_state, approve_job | Yes (as action strings) | Not OS-enforced; ACP allow-list only |
| mek.complete role binding | Yes | ADR-COMP-01 |
| Providers never mutate state | Yes | Only runtime `_execute` after admit |

## What contracts do well

- Clear allow/forbid lists per role.
- Foreman cannot smuggle artifacts.
- Meks cannot create Mobs or approve Jobs.
- Same contract objects used for adapter context and admission.

## What contracts do not cover (OAT gaps)

1. **Output schema quality** — contracts list outputs (`plan_artifact`) but runtime does not validate plan structure against mission.
2. **No tester / docs / packager contracts** — mission stages have no RoleContract.
3. **Reviewer cannot block except via artifact text** — verdict is not a structured contract field consumed by Boss Check (ADR-VAL-01).
4. **Forbidden OS actions are declarative** — permissions ≠ OS sandbox (KNOWN_LIMITATIONS).
5. **Foreman `propose_mek_assign` allowed but unused** — runtime assigns crews from config; Foreman assign proposals are effectively ignored in MVP path (Foreman mock never emits MEK_ASSIGN; runtime emits assign as non-proposal).

## Role isolation

Confirmed: execution-bound identity prevents a planner-tagged execution from admitting `mob.create` even if the message claims `from_role=foreman`.

## Recommendation

Keep contracts as the behavioural source of truth. Expand set only via ADR (do not let Foreman invent roles). Promote structured reviewer verdict into contract completion criteria.

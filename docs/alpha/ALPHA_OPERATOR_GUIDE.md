# ALPHA_OPERATOR_GUIDE.md

**Mission:** ALPHA-003  
**Audience:** Operators (WarBoss) running AgentOS / Orkestrator in Alpha  
**Living companions:** `ALPHA_PRODUCT_ENTRY_POLICY.md` · `ALPHA_ENTRY_GUIDE.md` · `docs/KNOWN_LIMITATIONS.md` · **`docs/configuration/CONFIGURATION_REFERENCE.md`**  
**Architecture:** FROZEN — this guide does not change runtime behavior

**Config terms:** Use **crew**, **registry mode** (`full`/`mock`/`real`), **workspace**, **WarBoss request**, **role→crew map** — see Configuration Reference.

---

## 1. Intended Alpha audience

| You are… | This guide is for you if… |
|----------|---------------------------|
| **Operator** | You install `ork`, run Jobs, interpret results, and report defects |
| **Developer / Contributor** | Skim §2–4; use `CONTRIBUTING.md` + `docs/governance/CONTRIBUTION_WORKFLOW.md` for code |

Alpha is **single-user, local CLI**. Not multi-tenant. Not a hosted control plane.

---

## 2. Installation prerequisites

| Requirement | Notes |
|-------------|--------|
| Python | ≥ 3.11 |
| pip | Bundled with that Python |
| Git | Optional for run; required to contribute |
| Disk | Workspace under `./.orkestrator` (gitignored); grows per session |

```bash
python -m pip install -e ".[dev]"
ork --version
ork --help
ork demo
python -m pytest -q
```

Expect **`ork demo`** success and current pytest green (see `PACKAGING_GUIDE.md`; do not regress trust tests).

Full setup: [`docs/DEVELOPMENT_SETUP.md`](../DEVELOPMENT_SETUP.md).  
Flags & env: [`docs/configuration/CONFIGURATION_REFERENCE.md`](../configuration/CONFIGURATION_REFERENCE.md) · examples: [`CONFIGURATION_EXAMPLES.md`](../configuration/CONFIGURATION_EXAMPLES.md).

### Live crews (optional)

For the **supported live pair** you also need:

- `opencode` CLI on `PATH`
- Working OpenCode authentication/models for the default and alt crews

Without them, prefer **mocks** (`ork demo` / `--registry mock`).

---

## 3. Supported operating environments

| Environment | Alpha stance |
|-------------|--------------|
| Local developer workstation | **Intended** |
| CI running mocks + pytest | **Intended** |
| Shared multi-user host / SaaS | **Out of scope** |
| Hardened OS sandbox / container-as-product | **Out of scope** (permissions = contract allow-lists only) |

OS: any platform where Python ≥3.11 and (for live) the OpenCode CLI run. Cert evidence was gathered on the project’s validation host; treat other hosts as “same class” only after your own smoke.

---

## 4. Basic startup workflow

### A. Mock path (always start here)

```bash
ork demo
# or
ork --registry mock run "Build a hello-world CLI that greets the WarBoss"
```

Defaults use `mock-alpha` / `mock-beta`. Confirms install and control plane.

### B. List crews

```bash
ork crews
ork crews --registry mock
ork crews --registry real
```

**Present in registry ≠ supported.** See product entry policy for classification.

### C. Supported live multi-crew example

Certified composition class (Crew A): Foreman/planner/reviewer=`opencode`, developer=`opencode-alt` (**Supported** crews).

```bash
ork --registry real run "Tiny greeting for the WarBoss" \
  --foreman opencode --planner opencode --developer opencode-alt --reviewer opencode
```

Only claim success for this path when `ork crews --registry real` shows those crews healthy. More examples: `docs/configuration/CONFIGURATION_EXAMPLES.md`.

### D. Inspect results

After a Job, note CLI fields: `status`, `validation`, `session`, `logbook`.  
Session tree: artifacts + `jobs/*.json` under the workspace (default `./.orkestrator`).

Optional traffic capture:

```bash
ork run "…" --traffic ./traffic.jsonl
```

---

## 5. Operator responsibilities

1. **Start with mocks** before filing “install broken.”  
2. **Use supported configurations** for defect claims about Alpha product readiness (see policy).  
3. **Record evidence:** command line, registry mode, crew map, session path, logbook excerpt, health/creds status.  
4. **Read limitations** before assuming missing features are bugs (`docs/KNOWN_LIMITATIONS.md`).  
5. **Do not treat Orky skin text as protocol** — ACP/logs are the audit trail.  
6. **Prefer structured reviewer verdicts** when driving live Jobs (see §7); text `Verdict: ACCEPT` fallback remains a known residual risk — runtime unchanged in ALPHA-003.  
7. **Delete or manage** old `.orkestrator*` trees when disk grows (no retention GC yet).

---

## 6. Known limitations during Alpha

Authoritative list: [`docs/KNOWN_LIMITATIONS.md`](../KNOWN_LIMITATIONS.md).

Operator-critical highlights:

| Topic | Reality |
|-------|---------|
| Providers | Only OpenCode + OpenCode-alt live-certified as a pair |
| `opencode-ollama` | **Not Alpha-supported** (historical false-healthy / poor productive canary) |
| Boss Check | Structured verdict preferred; text fallback can be spoofed if structured omitted |
| Time budget | Phase-boundary only — stuck adapter may run until process returns |
| Queue / parallel | None |
| REVISE | Bounded auto-replan under `Budget.retry` (ALPHA-007); exhausted → fail |
| Interactive approve | None |
| Token meters | UTF-8 byte proxy, not provider tokenizer truth |

Certification decision: **READY FOR ALPHA WITH LIMITATIONS**.

---

## 7. Operator actions vs runtime guarantees

| Operator does | Runtime guarantees |
|---------------|-------------------|
| Chooses crews / flags | Assign fails closed if crew missing/unhealthy (when health false) |
| Submits request text | Providers **propose**; runtime **validates** then **executes** |
| Reads status lines | Presentation only — plain English by default; `--json` for technical detail |
| Writes under session | Artifact sandbox + size/duplicate gates |
| Completes Job | Persist job JSON; Mob dissolve; foreman destroy shouts |

**Not guaranteed:** universal provider success, mid-call hard kill, OS isolation, cross-session memory, spoof-proof text-only Boss Check.

### Cancellation (ALPHA-008)

| Action | Behavior |
|--------|----------|
| `OrkestratorRuntime.request_cancel(job_id?, reason)` | Marks Job `cancelling`; stops at next **phase boundary** |
| Ctrl+C once during `ork run` / `ork demo` | Same as `request_cancel(reason="SIGINT")` |
| Ctrl+C again | Process interrupt (KeyboardInterrupt) |
| After `completed` / `failed` / `cancelled` | No-op |

Reported in logbook (`job.cancel`, `job.cancelled`) and job JSON: `cancel_reason`, `cancel_stage`, `retries_used`, `status=cancelled`.

**Still not guaranteed:** aborting a hung vendor call mid-adapter (same class as time-budget phase-boundary limit).

### Job timeline (ALPHA-009)

Every Job records an ordered `timeline` array (also in session `jobs/<id>.json` and `ork … --json`):

| Field | Meaning |
|-------|---------|
| `ts` | UTC timestamp |
| `stage` | Phase bucket (`job`, `foreman`, `planner`, …) |
| `event` | What happened (`job.created`, `foreman.start`, `boss_check`, …) |
| `outcome` | Present when useful (`pass` / `revise` / `fail`, cancel reason, …) |

CLI also prints `timeline_events: N`. Read events top→bottom; do not sort by `ts` (list order is authoritative). Logbook mirrors entries as `job.timeline` shouts — same story, not a second system.

### Audit export (ALPHA-011)

```bash
ork export <job-id>                  # redacted pack → stdout
ork export <job-id> -o audit.json    # write file
ork --workspace PATH export <job-id>
```

Pack schema `orkestrator.audit.v1`: job metadata, timeline, outcome, validation, retries, cancellation. Secrets (API keys, Bearer tokens, `*_API_KEY=` values, etc.) become `***REDACTED***`. Still review before sharing — redaction is heuristic MVP, not perfect DLP.

**Tip:** Prefer `ork export <id> -o .orkestrator/exports/<id>.json` so ALPHA-012 GC (which only deletes under `sessions/`) cannot remove the pack. Alias: `ork export latest`.

### Workspace inspect (ALPHA-013)

| Command | Purpose |
|---------|---------|
| `ork jobs` | List Jobs (newest first); `--json` / `--limit N` |
| `ork doctor` | Readiness + integrity: severity `ok`/`warn`/`fail` (exit 0/1/2); `summary`; corrupt reasons (`json_invalid` / `missing_id` / …); job status counts; **not** certification |
| `ork export latest` | Export newest Job audit pack (fail-closed if snapshot/timeline incomplete) |

Does not run Jobs. Read-only over existing snapshots — Runtime Authority preserved.

### Session retention & GC (ALPHA-012)

| Command | Purpose |
|---------|---------|
| `ork retention show` | Print `{workspace}/retention.json` (default: retain all) |
| `ork retention set --all` | Retain everything |
| `ork retention set --last-n N` | Keep newest N sessions |
| `ork retention set --days D` | Keep sessions newer than D days |
| `ork gc` | **Dry-run** cleanup plan (default) |
| `ork gc --no-dry-run` | Apply deletions |

Never deletes non-terminal Jobs, the live runtime session (on shutdown GC), or `workspace/exports/`. No background GC. Applied deletes are permanent — export first if you need a record.


Invariant: **Providers propose → Runtime validates → Runtime executes.**

---

## 8. Troubleshooting references

| Symptom | Look at |
|---------|---------|
| `ork` missing | Re-run editable install; check venv PATH |
| Demo fails | `python -m pytest -q`; `docs/DEVELOPMENT_SETUP.md` |
| Live Job fails assign | `ork crews --registry real`; OpenCode on PATH; env keys |
| Live Job hangs | First Ctrl+C = cooperative cancel (phase boundary); if still stuck mid-adapter, second Ctrl+C / kill process; see limitations |
| Validation false | Session `review.md` / job JSON / `timeline` boss_check outcome |
| Path / size rejects | SEC-02 sandbox — intentional |
| “Is this supported?” | `ALPHA_PRODUCT_ENTRY_POLICY.md` |
| “How do we promote a crew?” | `docs/provider/PROVIDER_CERTIFICATION_WORKFLOW.md` |
| “What flags/env exist?” | `docs/configuration/CONFIGURATION_REFERENCE.md` |

Validation evidence pack: `docs/validation/`.  
Defect process: `docs/governance/CONTRIBUTION_WORKFLOW.md`.

---

## 9. Where next

| Doc | Role |
|-----|------|
| [`ALPHA_PRODUCT_ENTRY_POLICY.md`](ALPHA_PRODUCT_ENTRY_POLICY.md) | Supported / experimental / unsupported + entry rules |
| [`ALPHA_ENTRY_GUIDE.md`](ALPHA_ENTRY_GUIDE.md) | Phase governance |
| [`PROJECT_STATE.md`](../../PROJECT_STATE.md) | Living status |

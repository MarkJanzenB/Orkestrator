# First-time operator journey map

**Mission:** PRODUCTION-UX-01 + TUI-PRODUCTION-02 (builds on PRODUCTION-READINESS-02)  
**Rule:** Production-first — Install → Doctor → Detect Helpers → Connect Helper → Conversation; Practice Workshop is fallback  
**Layering:** User → TUI → CLI → Runtime (TUI never owns Jobs; TUI wraps CLI output only)

============================================================

## Journey map

| Step | Operator action | Success looks like | Confusion risk | Smallest fix |
|------|-----------------|--------------------|----------------|--------------|
| Install | pip install -e ".[dev]" | ork --version prints | Many docs, unclear first cmd | README production path first |
| First command | ork doctor | Readiness + helper detection | Expecting a "demo" | Doctor is the start |
| Detect helpers | ork crews --registry real | See ready / not ready | Found ≠ selected | Explicit in onboard + doctor tip |
| Connect | ork connect (or /connect in TUI) | Connected Helper persisted | Long flag recipe | connect saves helpers.json |
| Open console | ork tui | Calm dashboard: Workspace · Helper · Runtime · Session · Jobs | Engineering noise | Essentials on splash; /doctor /json for detail |
| First Job | describe request (connected) | Finished successfully · Quality PASS · Created · Saved · Reference · Next | Raw CLI dump | Conversation presentation wraps CLI |
| Practice fallback | ork practice | Offline workshop Job | Thinks product is demo-only | Practice Workshop labeled fallback only |
| Where outputs? | export latest / Next actions | Pack under exports/ | Session tree opaque | Paths + Next block after every Job |
| Daily | doctor → run → export | Confident loop | Disk growth | retention/gc |

============================================================

## Production-first happy path (canonical)

Install → ork doctor → ork crews --registry real → ork connect → run (or ork tui → /connect → Job text) → jobs → export latest

Fallback (no helpers / offline / CI): ork practice (Practice Workshop)

Optional: ork tui → /onboard → health check → /connect → Job text

============================================================

## Explicit non-goals

No Runtime change, no silent auto-select of live helpers, no multi-pane, no architecture reading required.
Practice Workshop helpers remain for tests and offline use.
Detected ≠ selected until Connect Helper.

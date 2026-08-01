# TUI Wireframes (ARCH-004 → TUI-UX-001 / ARCH-006)

**Status:** Conversational chat MVP — multi-pane / sidebar DEFERRED  
**Layering:** Operator → Intent mapper → CLI → Runtime → Adapter → Provider  
**Product:** [`docs/product/PRODUCT_PRINCIPLES.md`](../product/PRODUCT_PRINCIPLES.md)  
**Inspiration only:** OpenCode, Claude Code, lazygit, k9s (interaction ideas, not clones)

============================================================

## Current MVP (implemented — TUI-UX-001)

Startup dashboard (operator essentials first; registry/Orkiness deferred to `/status` or `/json`):

------------------------------------------------------------
|                 centered splash (Braille + ORK)            |
|              Runtime owns reality (Canon lines)            |
|         ✓ readiness checks → Workspace Ready, WarBoss.     |
|   Workspace · Connected Helper · Runtime Health ·        |
|   Session · Jobs                                           |
------------------------------------------------------------
| chat transcript (append-only; no full redraw)              |
| you> natural language                                      |
| [→ ork doctor|jobs|run …]                                  |
| conversational response (not raw JSON)                     |
| status footer: Workspace · Helper · Runtime · Jobs · Session    |
| >                                                          |
------------------------------------------------------------

Natural language preferred; slash commands remain shortcuts. `/json` = engineering dump.
Sidebar (Recent Jobs/Sessions/Exports): **deferred** — no architecture compromise.

## Full-screen chat (default `ork tui`)

Requires optional Textual: `python -m pip install -e ".[tui]"`.

Layout (OpenCode-style):

<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<
| Header · Orkestrator · clock                              |
| PRACTICE | LIVE   hint: talk naturally · /connect · /help            |
|-----------------------------------------------------------|
| Scrollable chat log (you + conversational results)        |
|                                                           |
|-----------------------------------------------------------|
| > input                                                   |
| status: Workspace · Helper · Runtime · Jobs · Session             |
| Footer                                                    |
>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>

Classic: `ork tui --classic` (same intent mapper + presenter). Still Operator → Intent → CLI → Runtime. Jobs on Textual worker thread (HOTFIX-TUI-001).

============================================================

## Target layout (deferred — sidebar / multi-pane)

Inspired by lazygit/k9s pane discipline + coding-assistant chat:

<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<
+------------------+------------------------+--------------+
| Helpers          | Chat history           | Status       |
| /crews summary   | user + ork output      | /status      |
| healthy/unhealthy|                        | doctor sev   |
+------------------+------------------------+--------------+
| Timeline (latest job events via export/json — read-only)   |
+----------------------------------------------------------+
| progress: phase label from plain skin lines only           |
+----------------------------------------------------------+
| > input · natural language · /palette                      |
+----------------------------------------------------------+
>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>

Rules if built later:

- Panes call CLI only (never import Runtime).
- Timeline pane reads `ork export latest` / job list — no second SoT.
- No provider health probes except via `ork crews` / `ork doctor`.
- JSON stays behind `/json on` or a Diagnostics pane.

============================================================

## Interaction ideas adopted (not copied)

| Idea | Source vibe | Adopted as |
|------|-------------|------------|
| Slash command palette | coding assistants | `/palette` / `/help` |
| Natural language ops | OpenCode / Claude Code | `tui_intent` mapper |
| Persistent status chrome | btop/k9s | splash checks + status footer |
| Pane separation | lazygit/tmux | deferred sidebar |
| Plain default / power JSON | Claude/OpenCode | `/json on|off` |

============================================================

## Explicitly not in scope

Bypassing CLI, importing Runtime, provider terminals inside TUI, speculative NLP, Runtime thaw.

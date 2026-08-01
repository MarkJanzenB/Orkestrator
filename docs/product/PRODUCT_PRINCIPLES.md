# Product Principles

**Status:** Canonical product reference  
**Mission:** PRODUCT-POLISH-01 + ARCH-005  
**Audience:** Anyone shaping CLI, TUI, docs, or operator wording  
**Companion:** [`docs/orkiness/ORKINESS_DESIGN_SYSTEM.md`](../orkiness/ORKINESS_DESIGN_SYSTEM.md) · [`docs/architecture/RUNTIME_AUTHORITY_PRINCIPLE.md`](../architecture/RUNTIME_AUTHORITY_PRINCIPLE.md)

Orkestrator is an operating system for intelligent work. Product polish improves the experience **around** the Runtime. It never replaces Runtime Authority.

============================================================

## Non-negotiables

1. **Runtime owns reality.** Workers only propose. Skins never commit Job truth.
2. **Operators remain in control.** No silent auto-default to live helpers; Detected ≠ selected.
3. **Architecture Freeze holds** for Runtime, PC, XC, validation, security, and adapters unless CTO + ADR say otherwise.

============================================================

## Product principles

### Honest defaults

Defaults must be safe and predictable. Bare `ork run` without a Connected Helper still uses Practice Workshop helpers until the operator connects. Real helpers require an explicit step: `ork connect` (persists `helpers.json`), role flags (`--foreman/…`), or TUI `/connect`. Prefer a boring correct default over a clever surprise. **Never silently auto-select** live helpers (Detected ≠ selected). **No Helper Configured** is the honest empty state — not a hidden live default.

### Connect Helper

Operators connect to a Supported helper pair once; Orkestrator remembers the selection in the workspace. CLI: `ork connect` or `ork connect opencode`. TUI: `/connect` (alias `/live`). Status surfaces as **Connected Helper** vs **No Helper Configured**. Connection is operator-initiated; detection on PATH does not imply selection.

### Practice Workshop

Practice Workshop (`ork practice`, TUI `/practice`) is the labeled fallback for learning, offline use, development, and CI — not the primary journey. It uses mock helpers behind the scenes; operator-facing copy says **Practice Workshop**, not “demo.”

### Production-first presentation

Orkestrator is presented as a product for orchestrating **real AI helpers**. The canonical path is Install → Doctor → Detect Helpers → Connect Helper → Conversation. Doctor is the recommended first command after install. When readiness checks pass, say **Workspace Ready** and give one clear next action (Connect Helper, describe a Job, or Practice Workshop).

### Progressive disclosure

Show the next useful step first. Advanced detail (`--json`, audit packs, ACP) stays one command away. Do not dump engineering dumps into the default path.

### Explain magic

If something looks automatic, say what it actually does. PATH detection, registry mode, and health checks must be explained in plain language. Hidden automation is forbidden.

### Plain language first

Default chrome is Orkiness **Level 1 Lite**. Engineering Canon (Level 0) stays in code, ADRs, and `--json`. Flavor never replaces clarity.

### Humor never hides diagnostics

Personality (splash art, light Orky nouns) may welcome the operator. Errors and fail-closed messages stay Level 1: what broke and what to run next.

### Details available on demand

`/json on`, `ork … --json`, `ork export`, and doctor JSON are first-class. Power users must not fight the product to see truth.

### Operators remain in control

Cancel, retention, export, and crew selection are operator decisions. The product assists; it does not override.

### Runtime owns reality

Presentation layers (CLI skin, TUI) drive the public CLI. They do not own lifecycle, admission, or persistence.

============================================================

## Design tests (mandatory)

| Test | Question |
|------|----------|
| Daily Driver | Would you want this wording/UX every day for months? |
| Longevity | Still clear when a new helper vendor appears? |
| Engineering Clarity | Can an engineer map the phrase to Canon in one step? |
| Diagnostics | If humor were removed, would the operator still know what failed? |

Fail any test → simplify or drop a level.

============================================================

## Layering (product view)

User → TUI (optional skin) → CLI (public control surface) → Runtime → ProviderAdapter → Provider

============================================================

## Out of scope for product polish

Runtime redesign, provider contract changes, automatic provider switching, GUI/Electron/cloud, thawing security or validation for convenience.

# Orkiness Design System

**Mission:** BETA-HARDENING-05 + ARCH-004 (Workstream C)  
**Scope:** Terminology, presentation, writing — not Runtime architecture  
**Law:** Runtime owns reality. Workers only propose. Skins never change outcomes.

============================================================

## Tiered Terminology

| Tier | Name | Audience | Rule |
|------|------|----------|------|
| T0 | Engineering Canon | Engineers, ADRs, tests, ACP | Precise, durable, no slang required |
| T1 | Presentation Labels | CLI/TUI default chrome | Plain English; maps 1:1 to Canon |
| T2 | Flavor Text | Splash, progress color, optional Orky | Optional personality; must not alter meaning |

Every operator-facing string is T1 or T2. Canon (T0) lives in docs/code identifiers.

### Canon → Label map (sample)

| Engineering Canon (T0) | Presentation Label (T1) | Flavor (T2, optional) |
|------------------------|-------------------------|------------------------|
| Orkestrator / Runtime | Orkestrator | ORK |
| WarBoss | you / operator | WarBoss |
| Crew / ProviderAdapter | helper (crew) | Crew |
| Foreman | team lead | Foreman |
| Mek | teammate / role worker | Mek |
| Mob | team | Mob |
| Job | job | Job |
| Boss Check | quality check | Boss Check |
| admit / commit | (usually hidden) | — |
| Logbook | logbook / saved under | Shouts (docs only) |

============================================================

## Orkiness Levels

| Level | Name | When |
|-------|------|------|
| 0 | Engineering | Specs, ADRs, pytest names, JSON `--json`, audit packs |
| 1 | Lite | Default CLI/TUI plain English (current production default) |
| 2 | Normal | Lite + light Orky nouns (WarBoss, Crew, Mek) without combat slang |
| 3 | WAAAGH | Maximum flavor — splash/art, optional future skin pack; never default for errors that need action |

**Product law:** [`docs/product/PRODUCT_PRINCIPLES.md`](../product/PRODUCT_PRINCIPLES.md) — honest defaults, progressive disclosure, humor never hides diagnostics.

### Daily Driver Test

Would you want this wording every day for months? If no → drop a level.

### Terminology Longevity Test

Will this still make sense when a new helper vendor appears? Prefer "helper (crew)" over vendor names in chrome.

### Engineering Clarity Test

Can an engineer map the phrase to Canon in one step? If not → rewrite.

============================================================

## Surface placement

| Surface | Default level | Notes |
|---------|---------------|-------|
| Convergence / ADR reports | 0 | Canon only |
| `--json` / audit export | 0 | Machine truth |
| CLI help / errors / tips | 1 | Actionable |
| CLI progress (`skin()`) | 1 (Lite) | Optional Full nouns already mild |
| `ork doctor` plain | 1 | Honesty > humor |
| Success / failure result block | 1 | Timeline events, Logbook paths |
| TUI chat chrome | 1 | `/palette`, status strip |
| TUI splash art + ORK tagline | 3 art / 0–1 tagline | Tagline is Canon; art is WAAAGH |
| Logs / logbook shouts | 0–1 | Prefer Canon keys |
| Onboarding recipes | 1 | Copy-paste first |

============================================================

## Writing rules

1. Never let Flavor Text change Job outcomes or hide fail-closed reasons.
2. Detected ≠ selected stays Level 0/1 honesty — no cute auto-magic.
3. Errors: Level 1 only (what broke + what to run next).
4. Success: Level 1; one optional Level 2 noun max.
5. Splash may be Level 3 art with Level 0 authority lines beneath.

============================================================

## Non-goals

No Runtime rename. No ACP slang. No forcing WAAAGH on JSON. No second skin framework this mission.

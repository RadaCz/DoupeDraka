# Nightly development state

Living handoff. **Update after every completed nightly task** (only when acceptance + matching CI are true).

## Snapshot (owner-readable)

| Field | Value |
|-------|--------|
| **Last verified green commit** | `07cdf2d` — tip before PR #51 merge (10/10); **painted Cellar plate pending tip CI** |
| **Last green CI run (nightly tip)** | [#47667480855](https://github.com/RadaCz/DoupeDraka/actions/runs/47667480855) — `success` @ `07cdf2d` |
| **Active development branch** | `agent/nightly-development` |
| **Last completed nightly task** | Complete Experience Addendum 01: Whispering Cellar **painted WebP** plate + wiring (local E2E green; tip CI pending) |
| **Current in-progress task** | Push painted-Cellar commit → wait tip CI; **do not** auto-produce next location plates |
| **Orchestration** | **Sole lead = friends-ready Closed Alpha RC** (WebView + Railway + feel). Stop new systems / rooms / Open Intent. |
| **Visual reference** | `design/visual-reference/play-screen-fantasy-target.jpg` |
| **Doc truth map** | `docs/DOC_TRUTH_MAP.md` (+ [`HISTORY_INDEX.md`](HISTORY_INDEX.md) chronology spine) |

### Owner product decisions (2026-12-06) — RC phase

1. **STOP** new game systems, locations, Open Intent modules, parallel infra.
2. Goal: get **existing** Chapter One safely in front of first real players.
3. PR #51 merged to **`main` as `b1f8fe8`**. Agent work remains on `agent/nightly-development` only (no auto-deploy).

### What a player can do now (Mini App, CI-verified)

1. Create a hero → Whispering Cellar free-text (Stage A) with **painted** scene plate (`whispering-cellar.webp`, ≥140px typical / ≥100px short) — other locations still SVG fallback.
2. Mara → Caldus → altar respect → Market Nib + pilgrim favor → vault unlock (Stage B).
3. Bandit refuse → ledger → vault descent → Bell Warden → chapter complete → reload → tell Caldus (Stage C).
4. On Overview at 0 HP: clear setback banner + Continue to revive (not “chapter over”).
5. Free text CS/EN on supported intents; engine owns outcomes; Lite free.

### Verification honesty

| Layer | Status |
|-------|--------|
| **`origin/main` HEAD** | `b1f8fe8` — Merge PR #51 (Complete RPG Experience #1 + CI repairs) |
| **Merge-commit CI @ `b1f8fe8` / tip `07cdf2d`** | **GREEN** — [#47667995702](https://github.com/RadaCz/DoupeDraka/actions/runs/47667995702) all **10** jobs |
| Nightly tip CI @ `07cdf2d` | **GREEN** — [#47667480855](https://github.com/RadaCz/DoupeDraka/actions/runs/47667480855) |
| Cellar painted plate screenshots | `docs/pr-screenshots/play-composition/` (refreshed) + provenance `design/location-art/` |
| Physical Telegram WebView | **NOT TESTED** |
| Railway runtime SHA | **NOT VERIFIED** — confirm equals `b1f8fe8` / tip before invites |
| Closed human playtest | Invites **CONDITIONAL** on WebView + Railway SHA |
| Next Complete Experience | **Judge Cellar XP first** — prefer human WebView/Railway; else Mara/Caldus/Nib consequence **or** Corridor plate (owner pick) |

## Canonical product order

**Sole lead:** Friends-ready Closed Alpha RC — Android+iOS WebView + Railway SHA confirm (+ feel blockers) → invites → Normal monetization. Open Intent rooms **STOPPED**. See [`DOC_TRUTH_MAP.md`](DOC_TRUTH_MAP.md).

## Known blockers

| Blocker | Impact | Owner |
|---------|--------|-------|
| Physical Telegram WebView **NOT TESTED** | Cannot claim device-ready closed alpha | Human |
| Railway runtime SHA unverified | Confirm build players receive matches `main` | Human |

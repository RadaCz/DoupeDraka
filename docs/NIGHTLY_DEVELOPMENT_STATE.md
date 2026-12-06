# Nightly development state

Living handoff. **Update after every completed nightly task** (only when acceptance + matching CI are true).

## Snapshot (owner-readable)

| Field | Value |
|-------|--------|
| **Last verified green commit** | `ba247ab` — sync `main` → nightly after PR #52 (Play world-stage + E2E migration); CI [#47679758860](https://github.com/RadaCz/DoupeDraka/actions/runs/47679758860) **GREEN** |
| **Last green CI run (nightly tip)** | [#47679758860](https://github.com/RadaCz/DoupeDraka/actions/runs/47679758860) — `success` @ `ba247ab` |
| **Active development branch** | `agent/nightly-development` |
| **Last completed nightly task** | Step A: fast-forward nightly to `origin/main` (`ba247ab` / PR #52). Step B in flight: Caldus chapter-end moral-path echoes |
| **Current in-progress task** | Push Caldus ending-path echoes; await tip CI (do not paint next locations; do not redesign Play) |
| **Orchestration** | **Sole lead = friends-ready Closed Alpha RC** (WebView + Railway + feel). Stop new systems / rooms / Open Intent. |
| **Visual reference** | `design/visual-reference/play-screen-fantasy-target.jpg` |
| **Doc truth map** | `docs/DOC_TRUTH_MAP.md` (+ [`HISTORY_INDEX.md`](HISTORY_INDEX.md) chronology spine) |

### Owner product decisions (2026-12-06) — RC phase

1. **STOP** new game systems, locations, Open Intent modules, parallel infra.
2. Goal: get **existing** Chapter One safely in front of first real players.
3. PR #52 merged to **`main` as `ba247ab`** (Play world-stage + E2E migration). Agent work remains on `agent/nightly-development` only (no auto-deploy).

### What a player can do now (Mini App, CI-verified)

1. Create a hero → Whispering Cellar free-text (Stage A) with **painted** scene plate (`whispering-cellar.webp`, ≥140px typical / ≥100px short) — other locations still SVG fallback.
2. Mara → Caldus → altar respect → Market Nib + pilgrim favor → vault unlock (Stage B).
3. Bandit refuse → ledger → vault descent → Bell Warden → chapter complete → reload → tell Caldus (Stage C).
4. On Overview at 0 HP: clear setback banner + Continue to revive (not “chapter over”).
5. Free text CS/EN on supported intents; engine owns outcomes; Lite free.
6. **Pending tip CI:** Caldus’s Warden report + Scene Context echo altar / bandit / captive / ledger-hush path (not a generic coda).

### Verification honesty

| Layer | Status |
|-------|--------|
| **`origin/main` HEAD** | `ba247ab` — Merge PR #52 (Play world-stage Hra + E2E migration) |
| **Merge-commit CI @ `ba247ab`** | **GREEN** — [#47679217900](https://github.com/RadaCz/DoupeDraka/actions/runs/47679217900) (main push) |
| Nightly tip CI @ `ba247ab` | **GREEN** — [#47679758860](https://github.com/RadaCz/DoupeDraka/actions/runs/47679758860) |
| Cellar painted plate screenshots | `docs/pr-screenshots/play-composition/` (refreshed) + provenance `design/location-art/` |
| Physical Telegram WebView | **NOT TESTED** |
| Railway runtime SHA | **NOT VERIFIED** — confirm equals `ba247ab` / tip before invites |
| Closed human playtest | Invites **CONDITIONAL** on WebView + Railway SHA |
| Next Complete Experience | After Caldus ending echoes tip CI: human WebView/Railway, or next NPC aftermath (Mara post-chapter / captive felt earlier) |

## Canonical product order

**Sole lead:** Friends-ready Closed Alpha RC — Android+iOS WebView + Railway SHA confirm (+ feel blockers) → invites → Normal monetization. Open Intent rooms **STOPPED**. See [`DOC_TRUTH_MAP.md`](DOC_TRUTH_MAP.md).

## Known blockers

| Blocker | Impact | Owner |
|---------|--------|-------|
| Physical Telegram WebView **NOT TESTED** | Cannot claim device-ready closed alpha | Human |
| Railway runtime SHA unverified | Confirm build players receive matches `main` | Human |

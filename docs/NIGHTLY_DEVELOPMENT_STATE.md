# Nightly development state

Living handoff. **Update after every completed nightly task** (only when acceptance + matching CI are true).

## Snapshot (owner-readable)

| Field | Value |
|-------|--------|
| **Last verified green commit** | `5be9a50` — table-feel Play slice (pre-PR #50 tip; 10/10) |
| **Last green CI run (nightly tip)** | Pre-merge tip green on push/PR @ `5be9a50` (see GitHub Actions for that SHA) |
| **Active development branch** | `agent/nightly-development` |
| **Last completed nightly task** | Cellar scene-dominant Play composition (local tip); Stage C combat harness survival fix pending tip CI |
| **Current in-progress task** | Tip CI for Stage C Bell Warden (Second Wind / Action Surge before end_turn) → then merge rest-chip to main |
| **Orchestration** | **Sole lead = friends-ready Closed Alpha RC** (WebView + Railway + feel blockers). Stop new systems / rooms / Open Intent. |
| **Visual reference** | `design/visual-reference/play-screen-fantasy-target.jpg` |
| **Doc truth map** | `docs/DOC_TRUTH_MAP.md` (+ [`HISTORY_INDEX.md`](HISTORY_INDEX.md) chronology spine) |

### Owner product decisions (2026-12-06) — RC phase

1. **STOP** new game systems, locations, Open Intent modules, parallel infra.
2. Goal: get **existing** Chapter One safely in front of first real players.
3. PR #50 merged to **`main` as `b3ba284`**. Merge CI **RED** (e2e regression). Agent work remains on `agent/nightly-development` only (no auto-merge / deploy).

### What a player can do now (Mini App, CI-verified on pre-merge tip)

1. Create a hero → Whispering Cellar free-text (Stage A).
2. Mara → Caldus → altar respect → Market Nib + pilgrim favor → vault unlock (Stage B).
3. Bandit refuse → ledger → vault descent → Bell Warden → chapter complete → reload → tell Caldus (Stage C).
4. On Overview at 0 HP: clear setback banner + Continue to revive (not “chapter over”).
5. Free text CS/EN on supported intents; engine owns outcomes; Lite free.

### Verification honesty

| Layer | Status |
|-------|--------|
| **`origin/main` HEAD** | `b3ba284` — Merge PR #50 (Closed Alpha RC table-feel + docs + Play UX) |
| **Merge-commit CI @ `b3ba284`** | **RED** — [#47655580339](https://github.com/RadaCz/DoupeDraka/actions/runs/47655580339) **9/10**; only `e2e (regression)` failed |
| **Failure detail** | Rest hang fixed through `4b69e38`; Stage C then died on Bell Warden (~64 rounds, MVP respawn, no `chapter_one_complete`) because UI combat ended turn at low HP without Second Wind / Action Surge [#47662421989](https://github.com/RadaCz/DoupeDraka/actions/runs/47662421989) |
| **Pre-merge tip @ `5be9a50`** | **GREEN** 10/10 (push + PR CI) |
| **Repair on nightly** | Stage C combat harness green on tip `a46ce35` regression; responsive follow-up: scene-dominant worldShare + short-phone plate (not 40px stub) |
| Physical Telegram WebView | **NOT TESTED** — checklist ready in `CLOSED_ALPHA_PLAYTEST_NOTES.md` + `TELEGRAM_PHONE_QA.md` |
| Railway runtime SHA | **NOT VERIFIED** — do not claim equals `b3ba284` / tip |
| Closed human playtest | Notes + [`FRIENDS_PLAYTEST_GUIDE.md`](FRIENDS_PLAYTEST_GUIDE.md); invites **BLOCKED** while merge regression is RED + WebView/Railway open |

## Canonical product order

**Sole lead:** Friends-ready Closed Alpha RC — Android+iOS WebView + Railway SHA confirm (+ feel blockers) → invites → Normal monetization. Open Intent rooms **STOPPED**. No new locations/systems. Stages A–C Mini App **DONE** on `main` product path; **merge CI must be green** before invites. See [`DOC_TRUTH_MAP.md`](DOC_TRUTH_MAP.md).

## Known blockers

| Blocker | Impact | Owner |
|---------|--------|-------|
| **`main` merge CI RED @ `b3ba284`** | Release blocker — Stage C regression | Nightly repair tip → human merge |
| Physical Telegram WebView **NOT TESTED** | Cannot claim device-ready closed alpha | Human |
| Railway runtime SHA unverified | Confirm build players receive matches `main` | Human |

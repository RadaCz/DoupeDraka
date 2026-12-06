# Nightly development state

Living handoff. **Update after every completed nightly task** (only when acceptance + matching CI are true).

## Snapshot (owner-readable)

| Field | Value |
|-------|--------|
| **Last verified green commit** | `be66406` — docs: HISTORY_INDEX + Začni tady orientation |
| **Last green CI run (nightly tip)** | [#47651969649](https://github.com/RadaCz/DoupeDraka/actions/runs/47651969649) — `success` @ `be66406` |
| **Active development branch** | `agent/nightly-development` |
| **Last completed nightly task** | (prior) Feel overhaul + chip uncap through `757988f` / docs through `be66406` |
| **Current in-progress task** | Table-feel Play slice (agency clarify chips + dice stakes + moral echo + still-open quest) — **awaiting tip CI** |
| **Orchestration** | **Sole lead = friends-ready Closed Alpha RC** (WebView + Railway + feel blockers). Stop new systems / rooms / Open Intent. |
| **Visual reference** | `design/visual-reference/play-screen-fantasy-target.jpg` |
| **Doc truth map** | `docs/DOC_TRUTH_MAP.md` (+ [`HISTORY_INDEX.md`](HISTORY_INDEX.md) chronology spine) |

### Owner product decisions (2026-12-06) — RC phase

1. **STOP** new game systems, locations, Open Intent modules, parallel infra.
2. Goal: get **existing** Chapter One safely in front of first real players.
3. PR #49 merged to **`main` as `48bfe37`**. Agent work remains on `agent/nightly-development` only (no auto-merge / deploy).

### What a player can do now (Mini App, CI-verified on merge)

1. Create a hero → Whispering Cellar free-text (Stage A).
2. Mara → Caldus → altar respect → Market Nib + pilgrim favor → vault unlock (Stage B).
3. Bandit refuse → ledger → vault descent → Bell Warden → chapter complete → reload → tell Caldus (Stage C).
4. On Overview at 0 HP: clear setback banner + Continue to revive (not “chapter over”).
5. Free text CS/EN on supported intents; engine owns outcomes; Lite free.

### Verification honesty

| Layer | Status |
|-------|--------|
| **`origin/main` HEAD** | `48bfe37` — Merge branch `agent/nightly-development` (Alpha 1.0 Chapter One Mini App) |
| **Merge-commit CI @ `48bfe37`** | **GREEN** — [#47641720403](https://github.com/RadaCz/DoupeDraka/actions/runs/47641720403) all **10** jobs |
| Alpha Stage A–C Mini App | **In critical CI path:** `chapter-one-complete-ui` (critical); Stage A/B/C specs in **regression** suite — both green on merge run |
| Critical `chapter-one-complete-ui` | **PASS** on merge CI |
| Nightly tip CI @ `be66406` | **GREEN** — [#47651969649](https://github.com/RadaCz/DoupeDraka/actions/runs/47651969649) |
| Physical Telegram WebView | **NOT TESTED** — checklist ready in `CLOSED_ALPHA_PLAYTEST_NOTES.md` + `TELEGRAM_PHONE_QA.md` |
| Railway runtime SHA | **NOT VERIFIED** — do not claim equals `48bfe37` / tip |
| Closed human playtest | Notes + [`FRIENDS_PLAYTEST_GUIDE.md`](FRIENDS_PLAYTEST_GUIDE.md); invites **CONDITIONAL** on WebView + Railway SHA |

## Canonical product order

**Sole lead:** Friends-ready Closed Alpha RC — Android+iOS WebView + Railway SHA confirm (+ feel blockers) → invites → Normal monetization. Open Intent rooms **STOPPED**. No new locations/systems. Stages A–C Mini App **DONE** on `main`. See [`DOC_TRUTH_MAP.md`](DOC_TRUTH_MAP.md).

## Known blockers

| Blocker | Impact | Owner |
|---------|--------|-------|
| Physical Telegram WebView **NOT TESTED** | Cannot claim device-ready closed alpha | Human |
| Railway runtime SHA unverified | Confirm build players receive matches `main` | Human |
| Table-feel Play tip CI | Pending after this push | Agent / CI |

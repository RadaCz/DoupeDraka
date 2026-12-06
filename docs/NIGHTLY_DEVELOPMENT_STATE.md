# Nightly development state

Living handoff. **Update after every completed nightly task** (only when acceptance + matching CI are true).

## Snapshot (owner-readable)

| Field | Value |
|-------|--------|
| **Last verified green commit** | `091afaa` — CI repair: e2e TS NodeList + mobile Scene/composer overlap |
| **Last green CI run (nightly tip)** | [#47645493147](https://github.com/RadaCz/DoupeDraka/actions/runs/47645493147) — `success` @ `091afaa` (all 10 jobs) |
| **Active development branch** | `agent/nightly-development` |
| **Last completed nightly task** | Fantasy hub feel overhaul `034c86d` + gold send `c3fc267`; CI repair 1/2 `1dbebc6`; repair 2/2 (CORE_LOOP Play feel: shell grid, journal share, What next?, demote survey chips) — **awaiting tip CI** |
| **Current in-progress task** | None — tip push pending CI gate (repair 2/2 used) |
| **Orchestration** | **Sole lead = friends-ready Closed Alpha RC** (WebView + Railway + feel blockers). Stop new systems / rooms / Open Intent. |
| **Visual reference** | `design/visual-reference/play-screen-fantasy-target.jpg` |
| **Doc truth map** | `docs/DOC_TRUTH_MAP.md` |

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
| **Merge-commit CI @ `48bfe37`** | **GREEN** — [#47641720403](https://github.com/RadaCz/DoupeDraka/actions/runs/47641720403) all **10** jobs (`backend`, `backend-postgres`, `backend-slow`, `docker-alembic`, `frontend`, `e2e` × critical/regression/responsive/visual/extended) |
| Alpha Stage A–C Mini App | **In critical CI path:** `chapter-one-complete-ui` (critical); Stage A/B/C specs in **regression** suite — both green on merge run |
| Critical `chapter-one-complete-ui` | **PASS** on merge CI |
| Nightly tip CI @ `091afaa` | **GREEN** — all 10 jobs ([#47645493147](https://github.com/RadaCz/DoupeDraka/actions/runs/47645493147)) |
| RC Play UX (chip fade / Scene Context / scenic CSS) | **CI GREEN** @ `091afaa` after repair (Scene capped on ≤430px; composer no story overlap) |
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
| (cleared) Repair tip CI | Was red @ `89e4d33`; green @ `091afaa` | — |

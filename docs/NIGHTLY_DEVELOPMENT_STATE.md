# Nightly development state

Living handoff. **Update after every completed nightly task** (only when acceptance + matching CI are true).

## Snapshot (owner-readable)

| Field | Value |
|-------|--------|
| **Last verified green commit** | `a53a5b4` — Alpha tip docs (pre-RC); `89e4d33` RC UX **failed** frontend + e2e responsive |
| **Last green CI run (nightly tip)** | [#47641143479](https://github.com/RadaCz/DoupeDraka/actions/runs/47641143479) — `success` @ `a53a5b4` |
| **Active development branch** | `agent/nightly-development` |
| **Last completed nightly task** | CI repair 1/2: TS NodeList + mobile Scene/composer overlap (local typecheck + responsive PASS) |
| **Current in-progress task** | Repair pushed — **awaiting CI on exact new tip SHA** (repair line ≤2) |
| **Orchestration** | **Sole lead = Alpha 1.0 closed-playtest readiness.** Stop new systems / rooms / Open Intent. |
| **Visual reference** | `design/visual-reference/play-screen-fantasy-target.jpg` |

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
| Nightly tip CI @ `a53a5b4` | **GREEN** (docs-only ahead of merge parent) |
| RC Play UX (chip fade / Scene Context / scenic CSS) | `89e4d33` CI fail → local repair PASS (typecheck:e2e + full responsive) — **CI pending** on repair tip |
| Physical Telegram WebView | **NOT TESTED** — checklist ready in `CLOSED_ALPHA_PLAYTEST_NOTES.md` + `TELEGRAM_PHONE_QA.md` |
| Railway runtime SHA | **NOT VERIFIED** — do not claim equals `48bfe37` / tip |
| Closed human playtest | Notes ready; invites **CONDITIONAL** on WebView + Railway SHA |

## Canonical product order

**Sole lead:** Closed Alpha RC human gates (Android+iOS WebView + Railway SHA confirm) → then Normal monetization. Open Intent rooms **STOPPED**. No new locations/systems for Alpha scope.

## Known blockers

| Blocker | Impact | Owner |
|---------|--------|-------|
| Physical Telegram WebView **NOT TESTED** | Cannot claim device-ready closed alpha | Human |
| Railway runtime SHA unverified | Confirm build players receive matches `main` | Human |
| Repair tip CI pending (Scene ≤430 caps + Array.from) | Next agent run waits for exact SHA; ≤1 repair left if red | CI |

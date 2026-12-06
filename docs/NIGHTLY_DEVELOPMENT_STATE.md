# Nightly development state

Living handoff. **Update after every completed nightly task** (only when acceptance + matching CI are true).

## Snapshot (owner-readable)

| Field | Value |
|-------|--------|
| **Last verified green commit** | `7bc413b` — Fantasy Combat + Character visual chrome |
| **Last green CI run** | [#47628974410](https://github.com/RadaCz/DoupeDraka/actions/runs/47628974410) — `success` (all 10 jobs) @ `7bc413b` |
| **Active development branch** | `agent/nightly-development` |
| **Last completed nightly task** | Fantasy P2-2 Combat/Character visual (**DONE** @ `7bc413b`); Corridor Open Intent (**DONE** @ `6ba5615`) |
| **Current in-progress task** | Goblin Market Open Intent (shipping; CI pending on new tip) |
| **Orchestration** | Continuous CI-wait loop. See `docs/NIGHTLY_AGENT_PROMPT.md` |
| **Visual reference** | `design/visual-reference/play-screen-fantasy-target.jpg` + `design/FANTASY_PLAY_VISUAL_SYSTEM.md` |

### What a player can do now

1. **Cellar / Bandit / Mara / Corridor free text** — natural CS/EN → existing engine handlers.
2. **Moral branches** — Bandit help/refuse + Shrine altar respect/take with Market payoffs.
3. **Combat ↔ exploration continuity** after flee/win.
4. **Fantasy Play + Combat + Character chrome** — same stone/gold language (screenshots under `docs/pr-screenshots/`).
5. **Goblin Market free text (local)** — ask Nib about the bell / inspect stall / ledger bargains → existing handlers. **Tip CI pending.**

### Verification honesty

| Layer | Status |
|-------|--------|
| GitHub Actions tip | `7bc413b` **GREEN**; Market product tip **pending after push** |
| Local pytest Market Open Intent | PASS |
| Physical Telegram WebView | **NOT TESTED** |

## Canonical product order

1. ~~Combat ↔ exploration~~ **DONE**
2. ~~NPC / world continuity~~ Bandit + altar **DONE**
3. Location Open Intent — ~~Corridor~~ **DONE**; **Market shipping**; Crypt next
4. Fantasy visual — Play **DONE**; Combat/Character **DONE** @ `7bc413b`; polish remain
5. Alpha 1.0 chapter UI honesty
6. Closed alpha → Normal monetization

**DONE (do not reopen without regression):** Cellar M1.3; Bandit Phase 2; Mara Phase 3; Mara→River; Combat↔exploration; Bandit aftermath; altar Market aftermath; Corridor Open Intent; Fantasy Play + Combat/Character visual slices.

## Known blockers

| Blocker | Impact | Owner |
|---------|--------|-------|
| Railway runtime SHA unverified | Confirm `main`-only deploy | Human |
| Physical Telegram WebView **NOT TESTED** | Playwright ≠ ship gate | Human |

## Quality honesty

- Green CI ≠ acceptance alone; API E2E ≠ Telegram WebView; docs ≠ product.

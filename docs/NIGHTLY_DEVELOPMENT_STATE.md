# Nightly development state

Living handoff. **Update after every completed nightly task** (only when acceptance + matching CI are true).

## Snapshot (owner-readable)

| Field | Value |
|-------|--------|
| **Last verified green commit** | `c1b9c67` — Forgotten Crypt Open Intent |
| **Last green CI run** | [#47630195360](https://github.com/RadaCz/DoupeDraka/actions/runs/47630195360) — `success` (all 10 jobs) @ `c1b9c67` |
| **Active development branch** | `agent/nightly-development` |
| **Last completed nightly task** | Crypt Open Intent (**DONE** @ `c1b9c67`); Market (**DONE** @ `58e5815`); Fantasy P2-2 (**DONE** @ `7bc413b`) |
| **Current in-progress task** | Vault of Echoes Open Intent (shipping; CI pending on new tip) |
| **Orchestration** | Continuous CI-wait loop. See `docs/NIGHTLY_AGENT_PROMPT.md` |
| **Visual reference** | `design/visual-reference/play-screen-fantasy-target.jpg` + `design/FANTASY_PLAY_VISUAL_SYSTEM.md` |

### What a player can do now

1. **Cellar / Bandit / Mara / Corridor / Market / Crypt free text** — natural CS/EN → existing engine handlers.
2. **Moral branches** — Bandit + altar + (shipping) Vault prisoner mercy.
3. **Combat ↔ exploration continuity** after flee/win.
4. **Fantasy Play + Combat + Character chrome**.
5. **Vault free text (local)** — free/leave captive + echo shard on bells → existing handlers. **Tip CI pending.**

### Verification honesty

| Layer | Status |
|-------|--------|
| GitHub Actions tip | `c1b9c67` **GREEN**; Vault product tip **pending after push** |
| Local pytest Vault Open Intent | PASS |
| Physical Telegram WebView | **NOT TESTED** |

## Canonical product order

1. ~~Combat ↔ exploration~~ **DONE**
2. ~~NPC / world continuity~~ **DONE**
3. Location Open Intent — ~~Corridor~~ ~~Market~~ ~~Crypt~~ **DONE**; **Vault shipping**; then Alpha UI honesty
4. Fantasy visual — Play + Combat/Character **DONE**; polish remain
5. Alpha 1.0 chapter UI honesty
6. Closed alpha → Normal monetization

**DONE (do not reopen without regression):** Cellar M1.3; Bandit Phase 2; Mara Phase 3; Mara→River; Combat↔exploration; Bandit/altar aftermath; Corridor/Market/Crypt Open Intent; Fantasy Play + Combat/Character.

## Known blockers

| Blocker | Impact | Owner |
|---------|--------|-------|
| Railway runtime SHA unverified | Confirm `main`-only deploy | Human |
| Physical Telegram WebView **NOT TESTED** | Playwright ≠ ship gate | Human |

## Quality honesty

- Green CI ≠ acceptance alone; API E2E ≠ Telegram WebView; docs ≠ product.

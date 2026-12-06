# Nightly development state

Living handoff. **Update after every completed nightly task** (only when acceptance + matching CI are true).

## Snapshot (owner-readable)

| Field | Value |
|-------|--------|
| **Last verified green commit** | `cc28baa` — Vault Open Intent (EN abandon E2E repair) |
| **Last green CI run** | [#47634078023](https://github.com/RadaCz/DoupeDraka/actions/runs/47634078023) — `success` (all 10 jobs) @ `cc28baa` |
| **Active development branch** | `agent/nightly-development` |
| **Tip (CI pending)** | Underground River Open Intent shipping after Vault DONE |
| **Last completed nightly task** | Vault Open Intent (**DONE** @ `cc28baa`); Crypt (**DONE** @ `c1b9c67`); Market (**DONE** @ `58e5815`) |
| **Current in-progress task** | Underground River Open Intent (shipping; CI pending on new tip) |
| **Orchestration** | Continuous CI-wait loop. See `docs/NIGHTLY_AGENT_PROMPT.md` |
| **Visual reference** | `design/visual-reference/play-screen-fantasy-target.jpg` + `design/FANTASY_PLAY_VISUAL_SYSTEM.md` |

### What a player can do now

1. **Cellar / Bandit / Mara / Corridor / Market / Crypt / Vault free text** — natural CS/EN → existing engine handlers.
2. **Vault captive mercy** — free (CS) / abandon (EN) after falling-stones hazard; echo shard → bell weakness (pytest).
3. **Moral branches** — Bandit + altar; Combat↔exploration continuity.
4. **Fantasy Play + Combat + Character chrome**.
5. **River free text (local)** — inspect/secure/balance ferry chain + echo shard / crypt travel → existing handlers. **Tip CI pending.**

### Verification honesty

| Layer | Status |
|-------|--------|
| GitHub Actions tip | `cc28baa` **GREEN** (Vault DONE); River product tip **pending after push** |
| Local pytest River Open Intent | PASS |
| Physical Telegram WebView | **NOT TESTED** |

## Canonical product order

1. ~~Combat ↔ exploration~~ **DONE**
2. ~~NPC / world continuity~~ **DONE**
3. Location Open Intent — ~~Corridor~~ ~~Market~~ ~~Crypt~~ ~~Vault~~ **DONE**; **River shipping**; then Alpha UI honesty
4. Fantasy visual — Play + Combat/Character **DONE**; polish remain
5. Alpha 1.0 chapter UI honesty
6. Closed alpha → Normal monetization

**DONE (do not reopen without regression):** Cellar M1.3; Bandit Phase 2; Mara Phase 3; Mara→River; Combat↔exploration; Bandit/altar aftermath; Corridor/Market/Crypt/Vault Open Intent; Fantasy Play + Combat/Character.

## Known blockers

| Blocker | Impact | Owner |
|---------|--------|-------|
| Railway runtime SHA unverified | Confirm `main`-only deploy | Human |
| Physical Telegram WebView **NOT TESTED** | Playwright ≠ ship gate | Human |

## Quality honesty

- Green CI ≠ acceptance alone; API E2E ≠ Telegram WebView; docs ≠ product.

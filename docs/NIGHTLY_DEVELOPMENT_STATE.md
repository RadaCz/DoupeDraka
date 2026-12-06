# Nightly development state

Living handoff. **Update after every completed nightly task** (only when acceptance + matching CI are true).

## Snapshot (owner-readable)

| Field | Value |
|-------|--------|
| **Last verified green commit** | `6ba5615` — Corridor Open Intent CS/EN API playpass |
| **Last green CI run** | [#47627927114](https://github.com/RadaCz/DoupeDraka/actions/runs/47627927114) — `success` (all 10 jobs) @ `6ba5615` |
| **Active development branch** | `agent/nightly-development` |
| **Last completed nightly task** | Sunken Corridor Open Intent + API free-text playpass (**DONE**) |
| **Current in-progress task** | Parallel visual: Fantasy P2-2 Combat + Character chrome (CI pending after push) |
| **Orchestration** | Continuous CI-wait loop. See `docs/NIGHTLY_AGENT_PROMPT.md` |
| **Visual reference** | `design/visual-reference/play-screen-fantasy-target.jpg` + `design/FANTASY_PLAY_VISUAL_SYSTEM.md` |

### What a player can do now

1. **Cellar free text** — listen/force/inspect panel in Czech/English → real engine outcomes.
2. **Bandit Camp free text** — Czech sneak → Stealth challenge; ledger path toward Market/Shrine.
3. **Talk to Mara** — warn about the waterway; later **Underground River** Scene Context remembers it.
4. **Combat → exploration** — after flee/win, Scene Context + quest chips still make sense after reload.
5. **Bandit Camp moral branches (playable)** — help → Market fence tip → packing slip → green-hand lore; refuse → camp alert + scrap IOU → Market hush gold.
6. **Shrine altar moral branches (playable)** — respect → Market pilgrim charity gold; take → washable potion heat at Nib.
7. **Fantasy Play chrome** — hero/HP/location hierarchy, CSS atmosphere band, parchment Scene Context.
8. **Sunken Corridor free text** — CS listen / EN stalker / tracks / waterway travel → existing handlers; API playpass + reload.
9. **Fantasy Combat + Character chrome** — same stone/metal/gold tokens as Play on Souboj + Postava (P2-2; CI pending).

### Verification honesty

| Layer | Status |
|-------|--------|
| Local pytest | Corridor open intent PASS |
| GitHub Actions on tip SHA | `6ba5615` **GREEN** ([#47627927114](https://github.com/RadaCz/DoupeDraka/actions/runs/47627927114)) |
| Playwright / API E2E | Corridor CS/EN free-text API playpass PASS on tip |
| Physical Telegram WebView | **NOT TESTED** |

## Canonical product order (after green tip)

1. ~~Combat ↔ exploration continuity~~ **DONE**
2. ~~NPC relationships + cross-location world continuity~~ Bandit + altar **DONE**
3. Location-scoped Open Intent — ~~Corridor~~ **DONE** @ `6ba5615`; next room (Market/Crypt) open
4. Fantasy Mini App visual — first Play slice **DONE**; further P2-1/P2-2 remain
5. Alpha 1.0
6. Closed alpha playtest → Normal DM monetization

**DONE (do not reopen without regression):** Cellar M1.3; Bandit Phase 2; Mara Phase 3; Mara→River; Combat↔exploration; Bandit mercy dialogue; Bandit help/refuse aftermath; altar Market aftermath; Fantasy Play first visual slice; **Corridor Open Intent** (`2701476` / `6ba5615`).

## Known blockers

| Blocker | Impact | Owner |
|---------|--------|-------|
| Railway runtime SHA unverified | Confirm `main`-only deploy | Human |
| Physical Telegram WebView **NOT TESTED** | Playwright ≠ ship gate | Human |

## Quality honesty

- Green CI ≠ acceptance alone; API E2E ≠ Telegram WebView; docs ≠ product.

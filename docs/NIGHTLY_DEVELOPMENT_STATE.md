# Nightly development state

Living handoff. **Update after every completed nightly task** (only when acceptance + matching CI are true).

## Snapshot (owner-readable)

| Field | Value |
|-------|--------|
| **Last verified green commit** | `2701476` — Sunken Corridor Open Intent |
| **Last green CI run** | [#47627427025](https://github.com/RadaCz/DoupeDraka/actions/runs/47627427025) — `success` (all 10 jobs) @ `2701476` |
| **Active development branch** | `agent/nightly-development` |
| **Last completed nightly task** | Sunken Corridor Open Intent (**DONE** on green tip `2701476`) |
| **Current in-progress task** | Corridor Open Intent API E2E playpass (shipping; CI pending) |
| **Orchestration** | Continuous CI-wait loop (no idle stop after push). See `docs/NIGHTLY_AGENT_PROMPT.md` |
| **Visual reference** | `design/visual-reference/play-screen-fantasy-target.jpg` + `design/FANTASY_PLAY_VISUAL_SYSTEM.md` |

### What a player can do now

1. **Cellar free text** — listen/force/inspect panel in Czech/English → real engine outcomes.
2. **Bandit Camp free text** — Czech sneak → Stealth challenge; ledger path toward Market/Shrine.
3. **Talk to Mara** — warn about the waterway; later **Underground River** Scene Context remembers it.
4. **Combat → exploration** — after flee/win, Scene Context + quest chips still make sense after reload.
5. **Bandit Camp moral branches (playable)** — help → Market fence tip → packing slip → green-hand lore; refuse → camp alert + scrap IOU → Market hush gold.
6. **Shrine altar moral branches (playable)** — respect → Market pilgrim charity gold; take → washable potion heat at Nib.
7. **Fantasy Play chrome** — hero/HP/location hierarchy, CSS atmosphere band, parchment Scene Context (short phones compress illustration).
8. **Sunken Corridor free text** — tracks / listen water / stalker / waterway travel → existing handlers (green @ `2701476`). API E2E CS/EN playpass **shipping**.

### Verification honesty

| Layer | Status |
|-------|--------|
| Local pytest for corridor open intent | PASS (`tests/test_open_intent_corridor.py`); tip `2701476` **GREEN** |
| GitHub Actions on tip SHA | `2701476` **GREEN**; API E2E tip **pending after push** |
| Playwright Mini App | Fantasy + altar on prior tips; Corridor API free-text E2E shipping |
| Physical Telegram WebView | **NOT TESTED** |

## Canonical product order (after green tip)

1. ~~Combat ↔ exploration continuity (P1-4)~~ **DONE**  
2. ~~NPC relationships + cross-location world continuity~~ Bandit + altar Market aftermath **DONE**  
3. **Location-scoped Open Intent** — Corridor slice **shipping**  
4. Fantasy Mini App visual system — first Play slice **DONE** @ `91c2440` (layout repair in `e3366c0`); further P2-1/P2-2 remain  
5. Alpha 1.0 — full chapter without API shortcuts  
6. Closed alpha playtest → Normal DM monetization  

**DONE (do not reopen without regression):** Cellar M1.3; Bandit Camp Phase 2; Mara Phase 3; Mara → River; Combat ↔ exploration; Bandit mercy dialogue; Bandit help/refuse aftermath (`39500c1`); altar Market aftermath (`965d725`+); Fantasy Play first visual slice (`91c2440` / green via `e3366c0`).

## Known blockers

| Blocker | Impact | Owner |
|---------|--------|-------|
| Railway deploy branch / runtime SHA **not verified from repo** | Confirm Railway tracks **`main` only** | Human |
| Physical Telegram WebView **NOT TESTED** | Playwright ≠ ship gate | Human |

## Quality honesty

- Green CI ≠ feature done without acceptance.
- API/pytest ≠ Mini App playpass.
- Docs ≠ product.
- Playwright ≠ Telegram WebView.

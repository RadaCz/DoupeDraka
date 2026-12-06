# Nightly development state

Living handoff. **Update after every completed nightly task** (only when acceptance + matching CI are true).

## Snapshot (owner-readable)

| Field | Value |
|-------|--------|
| **Last verified green commit** | `e3366c0` — CI repair (Nib UnboundLocalError + short Play chrome) |
| **Last green CI run** | [#47626635722](https://github.com/RadaCz/DoupeDraka/actions/runs/47626635722) — `success` (all 10 jobs) @ `e3366c0` |
| **Active development branch** | `agent/nightly-development` |
| **Last completed nightly task** | Bandit aftermath, altar Market aftermath, Fantasy Play first visual slice — tip green via repair `e3366c0` |
| **Current in-progress task** | P1-3 — Sunken Corridor location-scoped Open Intent (shipping; CI pending on new tip) |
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
8. **Sunken Corridor free text (local)** — tracks / listen water / stalker / waterway travel → existing handlers. **Tip CI pending.**

### Verification honesty

| Layer | Status |
|-------|--------|
| Local pytest for corridor open intent | PASS (`tests/test_open_intent_corridor.py`) |
| GitHub Actions on tip SHA | Prior tip `e3366c0` **GREEN**; corridor product tip **pending CI after push** |
| Playwright Mini App | Fantasy + altar on prior tips; Corridor composer playpass follow-up |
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

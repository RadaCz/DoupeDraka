# Nightly development state

Living handoff. **Update after every completed nightly task** (only when acceptance + matching CI are true).

## Snapshot (owner-readable)

| Field | Value |
|-------|--------|
| **Last verified green commit** | `39500c1` — bandit help/refuse playable aftermath |
| **Last green CI run** | [#47624818493](https://github.com/RadaCz/DoupeDraka/actions/runs/47624818493) — `success` (CI #333) @ `39500c1` |
| **Active development branch** | `agent/nightly-development` |
| **Last completed nightly task** | Bandit Camp help/refuse **playable aftermath** (**DONE** on green tip `39500c1`) |
| **Current in-progress task** | Altar → Market aftermath CI pending @ `965d725`; **Fantasy Play visual slice** shipping on next tip |
| **Orchestration** | CI-event only (no 02:00 schedule). See `docs/NIGHTLY_AGENT_PROMPT.md` |
| **Visual reference** | `design/visual-reference/play-screen-fantasy-target.jpg` + `design/FANTASY_PLAY_VISUAL_SYSTEM.md` |

### What a player can do now

1. **Cellar free text** — listen/force/inspect panel in Czech/English → real engine outcomes.
2. **Bandit Camp free text** — Czech sneak → Stealth challenge; ledger path toward Market/Shrine.
3. **Talk to Mara** — warn about the waterway; later **Underground River** Scene Context remembers it.
4. **Combat → exploration** — after flee/win, Scene Context + quest chips still make sense after reload.
5. **Bandit Camp moral branches (playable)** — help → Market fence tip → packing slip → green-hand lore; refuse → camp alert + scrap IOU → Market hush gold.
6. **Shrine altar moral branches (playable Market payoff — local)** — respect → claim pilgrim charity gold at Nib; take → pilgrim-coin potion heat until you pay Nib to wash. Scene Context / risks / reload retain both. **Tip CI pending @ `965d725`.**
7. **Fantasy Play screen (first visual slice)** — hero/HP/location hierarchy, CSS scene illustration, parchment Scene Context (place→threat→objective), gold composer/chips, play-active bottom nav. Live character + ScenePackage data.

### Verification honesty

| Layer | Status |
|-------|--------|
| Local pytest / Vitest | Altar tip: aftermath + economy PASS. Fantasy slice: `playFantasyChrome` + AdventureSceneContext PASS |
| GitHub Actions on tip SHA | Prior tip `39500c1` **GREEN**; altar tip `965d725` **pending CI**; fantasy tip **pending after push** |
| Playwright Mini App | Altar UI playpass authored; fantasy `play-fantasy-visual-slice` PASS + screenshots 320/375/430 |
| Physical Telegram WebView | **NOT TESTED** |

## Canonical product order (after green tip)

1. ~~Combat ↔ exploration continuity (P1-4)~~ **DONE** @ `f59ff29` / CI #329  
2. **NPC relationships + cross-location world continuity** (Caldus / Nib / Mara) — Bandit aftermath **DONE** @ `39500c1`; altar Market aftermath **shipping**  
3. Location-scoped Open Intent in remaining important rooms  
4. Fantasy Mini App visual system — **P2-0 plan + first Play slice shipping** (CI pending)  
5. Alpha 1.0 — full chapter without API shortcuts  
6. Closed alpha playtest → Normal DM monetization  

**DONE (do not reopen without regression):** Cellar M1.3; Bandit Camp Phase 2; Mara Phase 3; Mara → River continuity; Combat ↔ exploration continuity (P1-4); Bandit mercy→Nib/Caldus dialogue echo (`239ea4d`); Bandit help/refuse playable aftermath (`39500c1` / CI #333).

## Known blockers

| Blocker | Impact | Owner |
|---------|--------|-------|
| Railway deploy branch / runtime SHA **not verified from repo** | Confirm Railway tracks **`main` only** before unattended Automations | Human |
| Physical Telegram WebView **NOT TESTED** | Playwright ≠ ship gate | Human |
| Cursor Automations must use **Actions completed** trigger (not schedule) | Human enables in Agents Window | Human |

## Last verified player paths (automated)

| Path | Evidence |
|------|----------|
| Cellar Open Intent free text | M1.3 on main |
| Bandit Camp natural Czech sneak → Stealth challenge + reload | `test_open_intent_bandit.py` + `bandit-camp-skill.spec.ts`; CI #322 |
| Mara topical CS/EN talk → `corridor.talk_mara` + absent-NPC clarification (API) | `test_open_intent_npc.py` + `open-intent-npc-mara.spec.ts`; CI #325 / #326 |
| Mara composer UI playpass (wizard → cellar → corridor → CS/EN talk + reload) | `open-intent-npc-mara-ui-playpass.spec.ts`; CI #326 @ `677a644` |
| Mara warning → Underground River ScenePackage/journal continuity | `test_world_continuity_mara_river.py` + Mara EN E2E; CI #327 @ `0e54461` |
| Combat tactics / metres | #318 @ `d660330` |
| Combat ↔ exploration continuity (post-combat ScenePackage) | `test_combat_exploration_continuity.py` + `combat-exploration-continuity.spec.ts`; CI #329 @ `f59ff29` |
| Bandit mercy → Market/Shrine Nib+Caldus dialogue echo | pytest + API E2E; CI green @ `239ea4d` |
| Bandit help/refuse **playable** aftermath (fence tip / IOU) | `test_bandit_moral_aftermath_branches.py` + `bandit-moral-aftermath-ui-playpass.spec.ts`; CI **#333** @ `39500c1` **GREEN** |
| Shrine altar → Market pilgrim favor / coin wash | `test_altar_moral_aftermath_branches.py` + `altar-moral-aftermath-ui-playpass.spec.ts`; **CI pending** @ `965d725` |
| Fantasy Play visual slice (hero/parchment/composer) | `playFantasyChrome.test.tsx` + `play-fantasy-visual-slice.spec.ts` + `docs/pr-screenshots/play-fantasy-visual/`; **CI pending** |
| Physical Telegram | **NOT VERIFIED** |

## Telegram WebView limitations (persistent)

- Playwright Chromium mock ≠ Telegram WebView.
- Never claim WebView PASS from CI alone.

## Quality honesty

- Green CI ≠ feature done without acceptance.
- API/pytest ≠ Mini App playpass.
- Docs ≠ product.

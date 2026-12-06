# Nightly development state

Living handoff. **Update after every completed nightly task** (only when acceptance + matching CI are true).

## Snapshot (owner-readable)

| Field | Value |
|-------|--------|
| **Last verified green commit** | `f59ff29` — combat↔exploration continuity + priority docs |
| **Last green CI run** | [#329](https://github.com/RadaCz/DoupeDraka/actions/runs/47617913923) — `success` (all 10 jobs) @ `f59ff29` |
| **Active development branch** | `agent/nightly-development` |
| **Last completed nightly task** | P1-4 Combat ↔ exploration continuity (**DONE** on green tip) |
| **Current in-progress task** | P1-2c Bandit mercy → Nib/Caldus — product @ `e4ea20b` red on e2e extended; **CI repair** for potion prep (await green) |
| **Orchestration** | CI-event only (no 02:00 schedule). See `docs/NIGHTLY_AGENT_PROMPT.md` |
| **Visual reference** | `design/visual-reference/play-screen-fantasy-target.jpg` |

### What a player can do now (verified on nightly)

1. **Cellar free text** — listen/force/inspect panel in Czech/English → real engine outcomes.
2. **Bandit Camp free text** — Czech sneak → Stealth challenge; ledger path toward Market/Shrine.
3. **Talk to Mara** — warn about the waterway; later **Underground River** Scene Context remembers it.
4. **Combat → exploration** — after flee/win, Scene Context + quest chips still make sense after reload.
5. **Mercy consequence (CI repair pending)** — help a wounded bandit → Market/Shrine Scene Context + Nib/Caldus echo the choice (existing flags only).

### Verification honesty

| Layer | Status |
|-------|--------|
| Local pytest / Vitest for current tip | pytest mercy continuity PASS; E2E mercy continuity PASS after potion-prep fix |
| GitHub Actions on tip SHA | `e4ea20b` **FAILED** e2e extended (#47619165860); repair push pending green |
| Playwright Mini App | Chromium API/smoke only (not full UI playpass for mercy) |
| Physical Telegram WebView | **NOT TESTED** |

## Canonical product order (after green tip)

1. ~~Combat ↔ exploration continuity (P1-4)~~ **DONE** @ `f59ff29` / CI #329  
2. **NPC relationships + cross-location world continuity** (Caldus / Nib / Mara) — Bandit mercy → Nib/Caldus **awaiting CI repair green**  
3. Location-scoped Open Intent in remaining important rooms  
4. Fantasy Mini App visual system (explicit plan → vertical UI slices)  
5. Alpha 1.0 — full chapter without API shortcuts  
6. Closed alpha playtest → Normal DM monetization  

**DONE (do not reopen without regression):** Cellar M1.3; Bandit Camp Phase 2; Mara Phase 3; Mara → River continuity; Combat ↔ exploration continuity (P1-4).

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
| Bandit mercy → Market/Shrine Nib+Caldus continuity | Local pytest + fixed API E2E PASS; tip `e4ea20b` CI failed (potion gold); repair pending |
| Physical Telegram | **NOT VERIFIED** |

## Telegram WebView limitations (persistent)

- Playwright Chromium mock ≠ Telegram WebView.
- Never claim WebView PASS from CI alone.

## Quality honesty

- Green CI ≠ feature done without acceptance.
- API/pytest ≠ Mini App playpass.
- Docs ≠ product.

# Adventure Experience V1 — Gameplay Audit (Whispering Cellar)

> **HISTORICAL SNAPSHOT** — original audit baseline `9fa1001` (2026-12-03).
> **Do not treat §4 scores or “Missing” rows as current HEAD truth.**
> Canonical status: [`REPO_STATUS_CURRENT.md`](REPO_STATUS_CURRENT.md).
> Current reconcile: **§15** below (addendum relative to application feature baseline). Prefer §15 / REPO_STATUS when claims conflict with the historical body.

**Repository:** `RadaCz/DoupeDraka`
**Audit baseline:** `9fa1001722868f4a0ea4c38c220c566231a36b39` on `main`
**Audit date:** 2026-12-03
**Scope:** Chapter one — nine locations in `app/engine/locations.py`
**Method:** Code-backed inventory only (engine, quests, UI chips, tests). No new gameplay implemented in this step.

---

## 1. Repo state at audit start

| Check | Result |
|--------|--------|
| Branch | `main` |
| HEAD | `9fa1001722868f4a0ea4c38c220c566231a36b39` |
| Remote | `origin` → `https://github.com/RadaCz/DoupeDraka.git` |
| Tracked modifications | **None** (clean index) |
| Untracked | Local logs, billing WIP, patches — **excluded from this audit** |

**Working tree after this task:** adds `docs/ADVENTURE_EXPERIENCE_V1_AUDIT.md` and `docs/ADVENTURE_EXPERIENCE_V1_DESIGN.md` only.

---

## 2. Chapter graph and critical path

**Authoritative graph:** `app/engine/locations.py` (`LOCATIONS`, `travel_allowed`, `visible_connections`).

| # | Location | Connections (engine) | Travel gates |
|---|----------|-------------------|--------------|
| 1 | The Whispering Cellar | Sunken Corridor | — |
| 2 | The Sunken Corridor | Shrine, Cellar, Vault, Underground River | Vault/Pit need `vault_unlocked` |
| 3 | The Shrine of the Forgotten | Goblin Market, Sunken Corridor | — |
| 4 | The Goblin Market | Shrine, Bandit Camp | — |
| 5 | The Vault of Echoes | Sunken Corridor, Bell Warden's Pit, Forgotten Crypt | `vault_unlocked` |
| 6 | The Bell Warden's Pit | Vault only | `vault_unlocked` |
| 7 | The Forgotten Crypt | Vault, Underground River | — |
| 8 | The Bandit Camp | Goblin Market | — |
| 9 | The Underground River | Sunken Corridor, Forgotten Crypt | — |

**Main quest (engine):** `app/engine/quests.py` (`CHAPTER_ONE_STEPS`, `resolve_main_quest_step`).

1. Shrine — `accept_caldus` → `bell_quest_accepted`
2. Goblin Market — `ask_nib` → `bell_found`, `bell_acquired`, inventory **Shrine bell**
3. Shrine — `return_bell` → `bell_quest_complete`, **30 XP**, **10 gp** (`QUEST_BELL_RETURN_GOLD_GP`)
4. Shrine — `accept_caldus` again → `vault_hint_given`, `vault_unlocked`, **50 XP** (`award_vault_route_reveal_xp`)
5. Vault — first travel in → `begin_vault_first_descent` (scripted kobold), kill → **85 XP** once (`award_vault_first_descent_story_xp`)
6. Pit — level ≥ **3** (`BELL_WARDEN_MIN_LEVEL` in `frontend/src/chapterOneMap.ts`, `tier_allowed_for_level` in `encounters.py`), defeat **Bell Warden** → `chapter_one_complete`, **25 gp** (`CHAPTER_BOSS_GOLD_GP`)

**Verified integration test:** `tests/test_chapter_one_journey.py`.

**Side content (optional, engine):**

- Forgotten Crypt — `try_side_quest_explore` → `crypt_relic_claimed`, 10 XP, 15 gp, **Echo shard** (`quests.py`)
- Bandit Camp — stealth/social/combat evidence (`skill_challenges.py`), moral choice (`moral_choices.py`)
- Shop — `app/engine/shop.py` at Goblin Market (Nib)

**First-visit narration:** `GameEngine._travel` appends `arrival_beat` once per `visited_locations` (`service.py` ~1907–1916). Revisits: no repeat beat.

---

## 3. Global exploration model (applies to every location)

**Entry:** intent `EXPLORE` / `search` → `GameEngine._explore` (`service.py` ~1932–2012).

| D6 roll | Outcome | Persistence |
|---------|---------|-------------|
| **1** | Random encounter from location `encounter_pool` | Combat state; `exploration_cooldown` |
| **2** | Track discovery text | Once per loc: `disc_track_{slug}` |
| **3** | 1d4 gp scavenged | Once per loc: `gold_scavenge_{slug}` (`economy_balance.roll_exploration_gold`) |
| **4** | Clue discovery text | Once per loc: `disc_clue_{slug}` (+ special flags in `discoveries.py`) |
| **5–6** | Flavor “nothing immediate” | — |
| (any, if moral pending) | Moral choice **prompt** appended on rolls ≠ 1 and ≠ 3 |见 §6 |

**Cooldown:** After combat or many actions, `exploration_cooldown` → “catch your breath” (no new D6).

**Not implemented:** `GameEngine._explore_skill_for_text` / `_ability_for_action` exist but are **never called** — no generic ability-check exploration outside Bandit Camp, vault hazard, flee, and focused inspect.

**Frontend default chip:** `search ${location}` (`frontend/src/game/gameActions.ts` `buildQuickActions`). Quest travel chips when timeline active.

---

## 4. Per-location audit (nine nodes)

### 4.1 The Whispering Cellar

| Dimension | Evidence |
|-----------|----------|
| **Story role** | Safe spawn (`SAFE_RESPAWN_LOCATION` in `models.py`), long-rest allowed (`economy_balance.SAFE_LONG_REST_LOCATIONS`) |
| **Why go** | Start; only route to chapter is Sunken Corridor |
| **Discoveries** | Track/clue strings in `locations.py`; clue sets `cellar_panel_marked` (`discoveries.py`) — **HISTORICAL:** later DM-2A `cellar_passage.py` consumes panel (see §15) |
| **NPC** | None (`npc_presence.py`) |
| **Actions** | D6 explore, travel, combat from pool, rest — **HISTORICAL:** panel paths added later |
| **Skill checks** | None location-specific — **HISTORICAL:** panel Athletics/DEX later |
| **Combat** | Pool: kobold, goblin, wolf, skeleton, bandit, giant_spider |
| **Rewards** | One-time 1d4 gp; combat XP |
| **Quest tie-in** | UI `scenePrompt` nudges toward shrine (`gameActions.ts`) |
| **Revisit** | No arrival beat repeat; D6 repeats until one-shots exhausted → mostly empty rolls / random fights |
| **Failure** | Defeat → respawn here (non-hardcore) |

| Score (0–5) | Value | Reason |
|-------------|-------|--------|
| Gameplay | 2 | Only generic D6 + fights; panel clue does not open content |
| Exploration | 2 | Three one-time layers (track, clue, gold) then grind |
| Story | 2 | Single arrival beat; no chapter beats tied to flags |
| Agency | 1 | Travel vs search; no branching puzzles |
| Replay | 1 | One-shots consumed quickly |
| Reward | 2 | Small gp + fight XP |

---

### 4.2 The Sunken Corridor

| Dimension | Evidence |
|-----------|----------|
| **Story role** | Central router (4 exits); Mara warning |
| **Why go** | Reach shrine, vault (gated), river, cellar |
| **Discoveries** | Track → `shrine_trail_noted`; clue → brass token text |
| **NPC** | **Mara** — `resolve_npc_talk` or `listen`/`try_focused_inspect` → `mara_warned`, `heard_waterway_danger` (`npc_interactions.py`, `discoveries.py`) |
| **Actions** | Talk Mara, inspect waterway, **follow waterway → River** (DM-4.1), travel, D6 |
| **Skill checks** | None in Corridor; river Athletics lives at Underground River |
| **Combat** | kobold, goblin, wolf, skeleton, ghoul, shadow |
| **Rewards** | One-time gp/clues; **Folk Hero** bg at corridor (`background_features.py` → Mara bond flags) |
| **Quest** | Transit to shrine quest; optional waterway side thread |
| **Revisit** | Mara acknowledges `river_chain_secured` / `river_chain_slipped` (DM-4.1); bandit/panel follow-ups unchanged |
| **Failure** | Standard combat defeat |

| Score | Value | Reason |
|-------|-------|--------|
| Gameplay | 2 | Hub + random fights |
| Exploration | 2 | One-shot discoveries + Mara flag |
| Story | 3 | Mara arrival beat + warning flag |
| Agency | 2 | Route choice; Mara optional |
| Replay | 1 | |
| Reward | 2 | |

---

### 4.3 The Shrine of the Forgotten

| Dimension | Evidence |
|-----------|----------|
| **Story role** | Bell quest hub; vault unlock dialogue |
| **Why go** | Accept quest, return bell, unlock vault |
| **Discoveries** | D6 track/clue; **focused inspect bowl** duplicates clue (`discoveries.try_focused_inspect`) |
| **NPC** | **Caldus** — talk lines + quest steps (`npc_interactions.py`, `quests.resolve_main_quest_step`) |
| **Moral choice** | Altar gold 15 gp vs respect (`moral_choices.mc_altar_seen`) — flags only, **no Caldus reaction in engine** |
| **Actions** | Quest chips, talk, return bell, explore, rest (safe) |
| **Combat** | bandit, ghoul, wolf, skeleton, cultist |
| **Rewards** | 30 XP + 10 gp return; 50 XP vault reveal; altar 15 gp |
| **Quest** | **Required** for main arc |
| **Revisit** | Caldus thank-you lines after complete |

| Score | Value | Reason |
|-------|-------|--------|
| Gameplay | 3 | Quest-critical, moral choice |
| Exploration | 2 | D6 + bowl inspect |
| Story | 4 | Core narrative anchor |
| Agency | 3 | Moral choice; multi-step Caldus |
| Replay | 2 | |
| Reward | 4 | Largest early quest XP/gp |

---

### 4.4 The Goblin Market

| Dimension | Evidence |
|-----------|----------|
| **Story role** | Nib confrontation; economic hub |
| **Why go** | Obtain bell; shop |
| **Discoveries** | Clue sets `bell_market_rumor`; inspect stall (`discoveries.py`) |
| **NPC** | **Nib** — gated on `bell_quest_accepted` for `ask_nib` (`quests.py`, `npc_interactions.py`) |
| **Shop** | `shop.py` — healing potion 45 gp, shortsword +1 95 gp |
| **Background** | Criminal contact → `bell_market_rumor` without Caldus (`background_features.py`) |
| **Combat** | kobold, goblin, bandit, hobgoblin, dire_wolf |
| **Rewards** | Bell item; shop gear |
| **Quest** | **Required** acquire step |
| **Revisit** | Nib closed topic after bell acquired |

| Score | Value | Reason |
|-------|-------|--------|
| Gameplay | 3 | Shop + quest gate |
| Exploration | 2 | Rumor flags help Nib talk UX only |
| Story | 3 | Theft payoff |
| Agency | 3 | Must accept quest; criminal skip path |
| Replay | 2 | Shop still usable |
| Reward | 3 | Bell + shop |

---

### 4.5 The Vault of Echoes

| Dimension | Evidence |
|-----------|----------|
| **Story role** | Pre-boss dungeon; first descent milestone |
| **Why go** | Required path to pit; XP milestone |
| **Discoveries** | D6; **falling stones hazard** once on explore (`combat_effects.try_vault_hazard`, CON save) |
| **Scripted fight** | First entry `begin_vault_first_descent` → kobold (`chapter_one_progression.py`) |
| **Moral choice** | Free prisoner 30 XP vs abandon (`mc_captive_seen`) — **no later engine hook** |
| **Background** | Sage → `sage_vault_toll_lore` (narration dossier only) |
| **Combat pool** | ghoul, bandit, wolf, skeleton, orc, animated_armor, shadow |
| **Rewards** | 85 XP first clear; hazard damage risk |
| **Quest** | Step `vault_first_descent` in catalog |
| **Revisit** | No re-spawn kobold after `_vault_descent_cleared_kill` |

| Score | Value | Reason |
|-------|-------|--------|
| Gameplay | 4 | Hazard + scripted encounter + moral beat |
| Exploration | 3 | Hazard tied to search |
| Story | 4 | Vault unlock payoff |
| Agency | 3 | Moral choice; flee combat allowed |
| Replay | 2 | Many one-shots |
| Reward | 4 | Large story XP |

---

### 4.6 The Bell Warden's Pit

| Dimension | Evidence |
|-----------|----------|
| **Story role** | Chapter finale |
| **Why go** | Only `bell_warden` in pool; `monster_allowed_for_character` requires pit + `vault_unlocked` |
| **Discoveries** | D6 track/clue text only |
| **Boss** | `bell_warden` tier 3, 38 HP, AC 15 (`encounters.py`); **HISTORICAL:** phase script added later (`bell_warden_boss.py`, §15) |
| **Combat profile** | Range 30 ft (`combat_positioning.py`) — standard melee loop |
| **Rewards** | Boss XP 180 (scaled); `chapter_one_complete` + 25 gp (`_chapter_one_boss_rewards`) |
| **Gates** | UI + engine level 3 minimum |
| **Alternatives** | Flee (DEX DC 10); no talk/social win |
| **Prior choices** | **Not read** by boss logic |

| Score | Value | Reason |
|-------|-------|--------|
| Gameplay | 3 | Single elite fight |
| Exploration | 1 | No puzzle layer |
| Story | 4 | Finale location |
| Agency | 2 | Fight or flee only |
| Replay | 1 | One completion flag |
| Reward | 4 | Chapter complete + gold |

---

### 4.7 The Forgotten Crypt

| Dimension | Evidence |
|-----------|----------|
| **Story role** | Optional side reward |
| **Why go** | Echo shard / 10 XP / 15 gp (`try_side_quest_explore`) |
| **Discoveries** | D6 one-shots; side quest on any search/explore **first time** |
| **NPC** | None |
| **Skill checks** | None — **deterministic** loot on first qualifying explore |
| **Combat** | skeleton, ghoul, wolf, hobgoblin, shadow, giant_spider |
| **Items** | Echo shard in inventory — **HISTORICAL:** vault use added later (`chapter_one_prep.py`, §15) |
| **Quest UI** | Side quest in `quest_catalog` |

| Score | Value | Reason |
|-------|-------|--------|
| Gameplay | 2 | One click reward |
| Exploration | 2 | No multi-step reveal |
| Story | 2 | Arrival flavor |
| Agency | 2 | Optional detour |
| Replay | 1 | Flag `crypt_relic_claimed` |
| Reward | 2 | Shard without function |

---

### 4.8 The Bandit Camp

| Dimension | Evidence |
|-----------|----------|
| **Story role** | Optional proof of shrine-theft supply chain |
| **Why go** | Stealth/social/combat evidence; moral beat |
| **Discoveries** | `inspect bounty notice` → `bandit_bounty_read` (`discoveries.py`) |
| **Skill challenges** | Stealth DC 13 / Social DC 14 (+2 if alerted) → `bandit_shrine_evidence`, ledger, 20 gp (`skill_challenges.py`) |
| **Combat path** | `bandit_captain_defeat_rewards` grants same evidence |
| **Moral choice** | Help wounded bandit +20 XP — **does not consume potion** (`test_moral_choices.py`) |
| **Background** | Soldier rank → bounty read + layout hint |
| **UI** | Dedicated chips `resolveBanditCampChips` (`gameActions.ts`) |
| **Downstream** | Evidence **does not** alter Caldus/Nib/vault (`grep bandit_shrine_evidence`) |

| Score | Value | Reason |
|-------|-------|--------|
| Gameplay | 4 | Best multi-path content in chapter |
| Exploration | 3 | Bounty + challenges |
| Story | 3 | Links theft to market |
| Agency | 4 | Stealth / social / fight |
| Replay | 2 | One evidence bundle |
| Reward | 3 | gp + ledger (unused in main arc) |

---

### 4.9 The Underground River

| Dimension | Evidence |
|-----------|----------|
| **Story role** | Flavor connector Crypt ↔ Corridor; **DM-4.1 ferry challenge** |
| **Why go** | Follow Mara's waterway warning; secure broken ferry; Crypt travel chip when secured |
| **Discoveries** | Focused inspect chain → clue; Hermit bg may auto-set river clue |
| **NPC** | None on-site; Mara at Corridor acknowledges outcomes |
| **Puzzles** | **Athletics DC 13 secure ferry** (`try_river_chain_secure`) — success `river_chain_secured`, first fail `river_chain_slipped` (no combat) |
| **Combat** | kobold, ghoul, skeleton, orc, giant_spider |
| **Rewards** | One-time gp/clue; secured crossing unlocks Crypt travel suggestion |

| Score | Value | Reason |
|-------|-------|--------|
| Gameplay | 3 | Focused inspect + skill challenge + travel payoff |
| Exploration | 3 | Object-focused chain path |
| Story | 3 | Ties Mara warning to river consequence |
| Agency | 3 | Secure / retry / return to Mara |
| Replay | 2 | Idempotent secure; slip once |
| Reward | 2 | Crypt route chip + Mara acknowledgement |

---

## 5. NPC summary (engine-backed)

| NPC | Home | Quest / talk | Stateful branches | Narration dossier |
|-----|------|--------------|-------------------|-------------------|
| Caldus | Shrine | accept / return / vault reveal | `bell_*`, `vault_*` | `npc_presence.py` personality blocks |
| Nib | Market | ask bell (gated) | `bell_market_rumor` softens talk | yes |
| Mara | Corridor | warn waterway | `mara_warned`, `river_chain_secured` / `river_chain_slipped` (DM-4.1) | yes |

**Gap:** No engine reactions to `mc_*`, `bandit_shrine_evidence`, `cellar_panel_marked`, `mc_freed_prisoner`.

---

## 6. Moral choices (implemented)

| Location | Flag gate | Engine rewards | Downstream use |
|----------|-----------|----------------|----------------|
| Bandit Camp | `mc_wounded_bandit_seen` | Help: +20 XP; decline flag | **None** |
| Shrine | `mc_altar_seen` | Take: +15 gp | **None** |
| Vault | `mc_captive_seen` | Free: +30 XP | **None** |

Resolution: `try_moral_choice` in `resolve_action` **or** prompt on explore (`moral_choice_prompt`).

---

## 7. Encounter design reality

- **Random:** Location pool × D6=1 × level tier filter (`encounters.tier_allowed_for_level`).
- **Scripted:** Vault first kobold only.
- **Special monster abilities:** `ENEMY_SAVE_ABILITIES` in `combat_effects.py` — kobold caustic, shadow drain, etc. — **not** assigned to `bell_warden`.
- **Bandit captain** in camp pool — standard stat block, evidence on defeat only at camp.

---

## 8. Rewards & progression (chapter one)

| Source | Amount | Code |
|--------|--------|------|
| Return bell | 30 XP, 10 gp | `quests.py` |
| Vault route | 50 XP | `chapter_one_progression.py` |
| Vault first descent | 85 XP | idem |
| Crypt side | 10 XP, 15 gp | `quests.py` |
| Boss complete | 25 gp | `economy_balance.CHAPTER_BOSS_GOLD_GP` |
| Bandit evidence | 20 gp + ledger | `skill_challenges.py` |
| Explore gp | 1d4 once/location | `economy_balance.py` |

**Level gate:** Bell Warden requires character level 3 (frontend notice + `tier_allowed_for_level`).

**Class/bg variety:** Six backgrounds have **one** chapter-one feature each (`background_features.py`); six classes use global combat features — no location-specific class puzzles beyond bg chips.

---

## 9. Frontend clarity (chapter one)

| Surface | Behavior | Gap |
|---------|----------|-----|
| Quest timeline | Steps from `quest_catalog` / API | Strong for main arc |
| `playActionChips` | Quest travel, NPC, bandit, explore | Most locations only generic **Explore** |
| Map | `chapterOneMap.ts` vault lock messages | Good |
| Moral choice | Shown in explore output text | Easy to miss; no dedicated chip |
| Evidence / shard | Not surfaced in quest UI | Player may not know items matter |

---

## 10. Implemented vs partial vs missing

| Feature | Status | Reference |
|---------|--------|-----------|
| Nine-location graph | **Implemented** | `locations.py` |
| Main bell quest + vault gate | **Implemented** | `quests.py`, `travel_allowed` |
| D6 exploration | **Implemented** | `service._explore` |
| Per-loc track/clue/gold once | **Implemented** | `discoveries.py`, `economy_balance.py` |
| Bandit multi-path | **Implemented** | `skill_challenges.py` |
| Focused inspect (4 scenes) | **Partial** | `discoveries.try_focused_inspect` — not all locations |
| Moral choices | **Partial** | Rewards only; no consequence graph |
| Exploration skill checks (generic) | **Missing** | dead helpers in `service.py` |
| Echo shard / ledger use | **Missing** | inventory flavor |
| Bell Warden phases / setup payoff | **Missing** | single template fight |
| Underground River puzzle | **Implemented (DM-4.1 / Pass 1B)** | Athletics ferry secure + Mara payoff |
| Cellar hidden passage | **Missing** | flag `cellar_panel_marked` unused |
| NPC dialogue trees | **Partial** | 3–5 lines per state |

---

## 11. Top 10 gameplay problems (by player impact)

1. **Explore loop dominates** after one-shots — D6 search is repeat primary activity (`_explore`).
2. **Clues and tracks rarely change rules** — mostly journal + narrator fodder (exceptions: `bell_market_rumor`, quest gates).
3. **Finale ignores preparation** — no read of evidence, moral flags, shard, or sage lore in Bell Warden fight.
4. **Underground River & Whispering Cellar lack identity** — **HISTORICAL at `9fa1001`**; later panel + ferry secure (see §15). D6 revisit loop after one-shots **still** true.
5. **Moral choices feel cosmetic** — `mc_*` flags not consumed elsewhere (`moral_choices.py` only).
6. **Side loot without function** — Echo shard, Shrine goods ledger (`quests.py`, `skill_challenges.py`).
7. **NPC depth shallow** — Caldus/Nib/Mara do not branch on discoveries or ethics (`npc_interactions.py`).
8. **Forgotten Crypt is one button** — `try_side_quest_explore` instant reward, no investigation fantasy.
9. **Help bandit moral incoherent** — promises potion but engine does not validate inventory (`test_moral_choices.py`).
10. **UI undersells agency** — only Bandit Camp has bespoke chips (`resolveBanditCampChips`); moral choices lack chips.

---

## 12. Tests executed for this audit

```text
pytest tests/test_chapter_one_journey.py tests/test_quests_engine.py tests/test_moral_choices.py \
  tests/test_sprint23_skill_challenges.py tests/test_gameplay_consequences.py tests/test_locations.py \
  tests/test_sprint15_story_progression.py tests/test_sprint22_chapter_one_completion.py tests/test_chapter_one_boss.py -q
```

**Result:** **75 passed** in ~5s (2026-12-03 local run).

**Not run:** Full suite, E2E chapter-one Playwright, Lite vs Normal narration parity.

---

## 13. Functions that must not be duplicated (reuse in design)

| Concern | Canonical module |
|---------|------------------|
| Location graph / text | `app/engine/locations.py` |
| Quest steps | `app/engine/quests.py` |
| Exploration D6 | `GameEngine._explore` |
| Discoveries | `app/engine/discoveries.py` |
| Skill challenges pattern | `app/engine/skill_challenges.py` |
| Moral choices | `app/engine/moral_choices.py` |
| NPC talk | `app/engine/npc_interactions.py` |
| Vault descent / story XP | `app/engine/chapter_one_progression.py` |
| UI chips / quest travel | `frontend/src/game/gameActions.ts` |
| Map gating | `frontend/src/chapterOneMap.ts` |

---

## 14. Unverified assumptions

- Playtime “~2h chapter” from `design/CHAPTER_ONE_PLAYTEST_V1.md` — not re-measured at HEAD.
- Whether Czech UI clearly explains D6 outcomes on mobile — not device-tested here.
- Normal (paid) narration enriching moral/NPC moments without contradicting engine — provider-dependent.
- Balance of grind to level 3 without bandit/crypt side XP — sim in `tools/progression_scenarios.py` not re-run.

---

*End of historical audit body. Design response: `docs/ADVENTURE_EXPERIENCE_V1_DESIGN.md`.*

---

## 15. Status addendum — application feature baseline (2026-12-05)

Reconcile against application feature baseline
`617c8ac385b9669630d2c568e52cd52a6b4709f7` (not necessarily current Git HEAD). Application CI:
[47487730761](https://github.com/RadaCz/DoupeDraka/actions/runs/47487730761) 6/6. For Git HEAD vs app baseline, see [`REPO_STATUS_CURRENT.md`](REPO_STATUS_CURRENT.md).

| Location / system | Classification | Notes |
|-------------------|----------------|-------|
| Whispering Cellar panel | **IMPLEMENTED** | `cellar_passage.py` multi-path; travel **chip** only (no new edge) |
| Corridor / Mara waterway (DM-4.1) | **IMPLEMENTED** | Warn → River secure → Mara payoff; stalker hazard still planned |
| Shrine altar + Caldus | **IMPLEMENTED** | Bell gold penalty / respect heal; ledger brief |
| Nib bargain + owed price | **IMPLEMENTED** | `nib_ledger_bargain.py`; `mc_bandit_owed` potion +10 gp |
| Vault hazard + prisoner prep | **IMPLEMENTED** | Hazard; freed prisoner blocks Warden reaction R1 |
| Bell Warden phases + prep | **IMPLEMENTED** | Phase II chorus; brief/weakness modifiers |
| Crypt relic chain + Echo shard | **IMPLEMENTED** | Inspect→skill→loot; shard use in Vault |
| Bandit Camp paths + downstream | **IMPLEMENTED** | Evidence feeds Nib/Caldus/Mara/prep |
| Underground River ferry | **PARTIAL** | Athletics secure **yes**; DEX/Acrobatics/Echo river paths **no**; Crypt travel always legal |
| Generic D6 explore | **IMPLEMENTED (still present)** | After one-shots — not eliminated |
| Campaign Memory (DM-3) | **IMPLEMENTED** | Facts + provenance + recall; Lite NPC = flag templates |
| GEN-1 CampaignBlueprint | **NOT IMPLEMENTED** | — |
| DM-4 full milestone | **PARTIAL** | DM-4.1 slice shipped; revisit continuity remains |

**Top problems from §11 that remain true:** D6 revisit loop after one-shots; some moral/UI affordances still thin; Uncanny Dodge UI/engine mismatch and Darkvision-without-lighting are combat/exploration gaps outside the original AE table.
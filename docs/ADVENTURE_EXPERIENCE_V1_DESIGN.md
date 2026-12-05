# Adventure Experience V1 — Design & Implementation Plan

**Based on:** `docs/ADVENTURE_EXPERIENCE_V1_AUDIT.md` (historical @ `9fa1001`)
**Status:** **Mixed** — many AE items shipped on `main` (application feature baseline and later docs tip: see [`REPO_STATUS_CURRENT.md`](REPO_STATUS_CURRENT.md)); remaining rows below are still design/proposed.
**Principles:** Engine owns state; smallest safe extensions; no new random frameworks; Lite must remain fully playable offline.

---

## 1. Design goals (player-facing)

1. Every **main hub** (Cellar, Corridor, Shrine, Market, Vault) offers at least one **problem with multiple solution paths** or a **clear reason to return** after a failure.
2. **Discoveries and side choices** must change **at least one** of: quest hints, NPC lines, combat setup, or map access — not journal text alone.
3. **Finale** must acknowledge **2–3 preparatory signals** (items, flags, or NPC intel) in engine-visible outcomes, not narration-only retcon.
4. Reduce **pure D6 grinding** by converting wasted revisits into **focused interactions** (inspect / skill challenge / item use) with once-per-location structure already in `discoveries.py` and `skill_challenges.py`.

---

## 2. Location identities (target state)

### 2.1 The Whispering Cellar — *“Sealed threshold”*

**Identity:** Tutorial danger + mystery of **why** the cellar connects to a flooded underworld.

| P0 change | Engine | Player effect |
|-----------|--------|----------------|
| **Panel puzzle (3 paths)** | Extend `try_focused_inspect` or new `cellar_passage.py` hooked from `resolve_action` **before** UNKNOWN | After `cellar_panel_marked` or inspect panel: (A) STR DC 14 force → alert noise flag; (B) Thieves' tools / DEX DC 12 → `cellar_panel_opened` (shortcut **lore XP 15**, not new map edge); (C) already found track → auto-success recall. **No fake edges** — shortcut is faster **narrative travel hint** to Corridor chip only. |
| **Narrator dossier** | Set flag consumed by `npc_presence` (optional) | Caldus mentions panel if hero brings `shrine_trail_noted`. |

**Dependencies:** `discoveries.location_slug`, existing `skill_check`.
**Risk:** Players expect real map shortcut — UI must say “you know a faster path” = travel chip emphasis, not new node.

---

### 2.2 The Sunken Corridor — *“Waterway stalker”*

**Identity:** Tension route — something follows the water.

| P1 change | Engine | Player effect |
|-----------|--------|----------------|
| **Waterway hazard once** | Pattern `try_vault_hazard`: CON or DEX save on `listen` after `heard_waterway_danger` | Failure: 1d4 damage + `corridor_stalker_spooked` (disadvantage on next D6=1 encounter only). Success: `stalker_trail_found` → UI chip “Follow the disturbance toward the shrine”. **Still planned (D7).** |
| **Mara waterway thread (DM-4.1)** | `npc_interactions` + ScenePackage | Warning → `corridor.follow_waterway` → River challenge → Mara acknowledges secured/slipped. **Implemented.** |
| **Mara branch** | `resolve_npc_talk` | If `bandit_shrine_evidence`, Mara mentions bandits using the corridor — **does not spawn fight**. **Implemented.** |

---

### 2.3 The Shrine of the Forgotten — *“Sacred trust”*

**Identity:** Moral weight of the bell quest hub.

| P0 change | Engine | Player effect |
|-----------|--------|----------------|
| **Altar consequence** | `quests.resolve_main_quest_step` + `npc_interactions` | If `mc_took_altar_gold`: return bell grants **same** 30 XP but **5 gp** less (deterministic). If `mc_respected_altar`: one-time **Caldus heals 1d4** on next talk (not full rest). |
| **Evidence hook** | Caldus talk | If `bandit_shrine_evidence`, extra line unlocks `vault_briefed_bandits` — **Bell Warden opening save DC −2** (one save, see §8). |

---

### 2.4 The Goblin Market — *“Stolen brass economy”*

**Identity:** Social pressure + gear.

| P1 change | Engine | Player effect |
|-----------|--------|----------------|
| **Nib bargaining** | `resolve_npc_talk` / new step | With ledger **in inventory**, optional `show ledger to Nib` → refund 5 gp or discount potion (once). |
| **Criminal path** | Already sets `bell_market_rumor` | Document as valid **agency** in Quest UI hint. |

---

### 2.5 The Vault of Echoes — *“Echoing toll”*

**Identity:** Dungeon that **trains saves** before the boss.

| P0 change | Engine | Player effect |
|-----------|--------|----------------|
| **Prisoner consequence** | On `mc_freed_prisoner`, set `vault_prisoner_safe` | First Bell Warden round: Warden **cannot** use reaction (flag consumed). If `mc_abandoned_prisoner`, hazard DC +2 on next vault explore (once). |
| **Echo shard use** | `USE_ITEM` or inspect handler | At vault with `Echo shard` in inventory: one-time `use echo shard` → reveals `warden_bell_weakness` (player advantage on **first attack** vs Bell Warden only). |

---

### 2.6 The Bell Warden's Pit — *“Toll of bells”* (finale)

**Identity:** Boss encounter with **phase shift**, not HP sponge.

| P0 change | Engine | Player effect |
|-----------|--------|----------------|
| **Two-phase script** | `service._enemy_turn` or `combat_effects` keyed on `bell_warden` HP ≤ 50% | Phase 1: normal melee. Phase 2 (**“Bell chorus”**): once/combat WIS save DC 13 or **dazed** (existing condition path) — telegraphed in journal if `sage_vault_toll_lore`. |
| **Preparation modifiers** | Read flags at fight start | `vault_briefed_bandits` −2 first save DC; `warden_bell_weakness` advantage first player attack; freed prisoner blocks one Warden reaction. |
| **Non-combat out** | **Not in V1** | Flee remains; no boss talk win (would need new intent). |

**Do not change:** Level 3 gate, `chapter_one_complete` idempotency, gold 25 (`_chapter_one_boss_rewards`).

---

### 2.7 The Forgotten Crypt — *“Nameless dead”*

| P1 change | Engine | Player effect |
|-----------|--------|----------------|
| **Three-step relic** | Replace instant `try_side_quest_explore` with chain flags: `crypt_sarcophagus_inspected` → skill History/Investigation DC 12 → then loot | Failure: spawn **shadow** (pool key) once. Success: existing 10 XP / 15 gp / shard. |
| **Shard** | See vault use §2.5 | |

---

### 2.8 The Bandit Camp — *“Proof, not grind”*

**Keep** stealth/social/combat trinity (`skill_challenges.py`).

| P0 change | Engine | Player effect |
|-----------|--------|----------------|
| **Help bandit fix** | `try_moral_choice` | Require **healing potion** in inventory; consume on accept. If refuse, unchanged. Set `mc_bandit_owed` → Nib **raises** potion price 10 gp until chapter complete (economic consequence). |
| **UI** | Already has chips | Add moral choice chips when prompt pending (frontend only). |

---

### 2.9 The Underground River — *“Broken crossing”*

| P0 change | Engine | Player effect |
|-----------|--------|----------------|
| **Crossing challenge** | New `try_river_crossing` called like `try_skill_challenge` | After clue or Hermit bg: (A) Athletics DC 13 wade; (B) DEX DC 14 balance on chain; (C) use **rope** (future) or **Echo shard** resonance to part water — **C** only if shard held. Failure: 1d6 damage + washed to Cellar **or** stay with ½ HP (pick one in implementation). Success: `river_crossed_safely` → faster travel chip to Crypt. |
| **Shipped path (Pass 1B + DM-4.1)** | `try_river_chain_secure` | Single Athletics DC 13 secure after chain inspect; fail slips once (no combat); success → `river_chain_secured` + Crypt travel chip + Mara acknowledgement. Multi-path wade/DEX/shard **still planned**. |

---

## 3. NPC branches (engine text only, Lite-safe)

### Caldus

| Condition | New line / mechanic |
|-----------|---------------------|
| `bell_market_rumor` && !accepted | Urges formal accept before confronting Nib |
| `bandit_shrine_evidence` | Vault briefing flag (boss save) |
| `mc_took_altar_gold` | Colder tone; reduced return gold |
| `mc_respected_altar` | Minor heal on talk |

### Nib

| Condition | New line / mechanic |
|-----------|---------------------|
| `bandit_shrine_evidence` + ledger item | Bargain chip |
| `mc_bandit_owed` | Potion price modifier |

### Mara

| Condition | New line |
|-----------|---------|
| `stalker_trail_found` | Points to shrine light |
| `folk_hero_mara_bond` | Extra safe-rest flavor (no mechanics) |

**Implementation home:** `npc_interactions.py` only — quest state changes stay in `quests.py`.

---

## 4. Encounter catalog (meaningful fights)

| Encounter | Location | Idea | Engine hook |
|-----------|----------|------|-------------|
| Corridor stalker | Sunken Corridor | Optional save penalty → next spawn | quest flag modifier on D6=1 pick |
| Crypt shadow | Forgotten Crypt | Punish failed relic puzzle | `build_monster` on fail |
| Vault first kobold | Vault | **Keep** onboarding fight | `chapter_one_progression` |
| Bandit captain | Bandit Camp | Evidence on kill | existing |
| Bell Warden phases | Pit | Save + pressure | `combat_effects` / enemy turn |
| Pit random | Pit | **Disable** random D6=1 while `chapter_one_complete` false and boss alive? **No** — keep pool; optional P2 reduce bell_warden in pool until boss dead |

**Rewards:** Tie optional fights to **flags**, not extra XP inflation.

---

## 5. Rewards & progression (adjusted, no power creep)

| Reward | Change | Rationale |
|--------|--------|-----------|
| Echo shard | One combat/save boon vs Warden | Gives crypt a reason |
| Ledger | Caldus/Nib branches | Proof matters |
| Moral altar | Trade gold for trust | Agency |
| Cellar panel | 15 lore XP once | Exploration payoff |
| Boss | Same XP/gold totals | Phase fight adds **tension**, not stats |

**Paid narration:** May describe phase shift; engine flags remain source of truth.

---

## 6. Frontend & clarity (minimal)

| P0 | File | Change |
|----|------|--------|
| Location chip packs | `gameActions.ts` | `resolveLocationChips(location)` mirroring bandit pattern: cellar panel, river crossing, vault prisoner, moral pending |
| Quest hints | Quest screen | Show “Ledger may convince Caldus” when `bandit_shrine_evidence` |
| Item callouts | Inventory / journal | Badge “Usable in Vault” on Echo shard |

**No visual redesign.**

---

## 7. Priority matrix

| ID | Item | Priority | Player visibility | Risk |
|----|------|----------|-------------------|------|
| D1 | Shrine altar + Caldus economic branch | **P0** | High | Low |
| D2 | Bell Warden two-phase + prep flags | **P0** | High | Med — combat regression |
| D3 | Echo shard vault use + crypt chain | **P0** | Med | Low |
| D4 | Bandit moral potion + Nib price | **P0** | Med | Low |
| D5 | Underground River crossing skill block | **P0** | High | Med — travel edge cases |
| D6 | Cellar panel multi-path inspect | **P1** | Med | Low |
| D7 | Corridor waterway save once | **P1** | Med | Low |
| D8 | Nib ledger bargain | **P1** | Low | Low |
| D9 | NPC line expansions | **P1** | Med | Low |
| D10 | UI location chip packs | **P0** | High | Low |

---

## 8. Implementation sprints (approve before coding)

Each sprint = one PR-sized slice, engine tests required, no duplicate systems.

### Sprint AE-1 — *Consequences that stick* (P0)

**Deliverables:** D1 altar gold; D4 potion moral + Nib price flag; Caldus/Nib lines.

| Layer | Files |
|-------|-------|
| Engine | `moral_choices.py`, `quests.py`, `npc_interactions.py`, `shop.py` (price fn) |
| Tests | Extend `test_moral_choices.py`, `test_quests_engine.py`, `test_gameplay_consequences.py` |
| Frontend | Optional price display if API exposes modifier |

**Acceptance:** Returning bell after altar theft yields 5 gp less; helping bandit removes potion; Nib potion +10 gp when `mc_bandit_owed`.

---

### Sprint AE-2 — *Relic and prisoner payoff* (P0)

**Deliverables:** D3 crypt three-step (replace instant loot); Echo shard `use` at vault; D2 prisoner flags for boss.

| Layer | Files |
|-------|-------|
| Engine | `quests.py`, `discoveries.py` or `crypt_relic.py`, `service._use_item` or inspect, `service` boss start read flags |
| Tests | `test_quests_engine.py`, new `test_echo_shard_vault.py`, boss flag unit test |

**Acceptance:** Crypt requires inspect + check; shard consumed/used once; freed prisoner flag consumed on Warden turn 1.

---

### Sprint AE-3 — *Bell Warden finale* (P0)

**Deliverables:** D2 phase script + preparation DC mods.

| Layer | Files |
|-------|-------|
| Engine | `combat_effects.py`, `encounters.py` (if needed), `service._enemy_turn` |
| Tests | `test_chapter_one_boss.py`, `test_sprint37_3_1_bell_warden_e2e.py` |
| Frontend | `bellWardenLevelGateNotice` + optional prep checklist in quest hint |

**Acceptance:** At ≤50% HP Warden triggers one save; sage/brief/weakness flags alter first save/attack deterministically.

---

### Sprint AE-4 — *River & cellar agency* (P0/P1)

**Deliverables:** D5 river crossing; D6 cellar panel paths.

| Layer | Files |
|-------|-------|
| Engine | New `river_crossing.py`, extend `discoveries.py`, wire in `service._resolve_action_core` |
| Tests | `test_locations.py`, new river/cellar tests |
| Frontend | chips in `gameActions.ts` |

**Acceptance:** River cannot be “skipped” without risk; cellar panel sets at least one persistent flag used by travel hint.

---

### Sprint AE-5 — *UI clarity* (P0)

**Deliverables:** D10 chips; moral choice chips; quest hints for evidence/shard.

| Layer | Files |
|-------|-------|
| Frontend | `gameActions.ts`, quest components, i18n strings |
| Tests | Vitest `gameActions` / layout tests |

**Acceptance:** Player at Bandit Camp / Vault / River sees **non-generic** primary chip when interaction available.

---

### Sprint AE-6 — *Corridor & market polish* (P1)

**Deliverables:** D7 waterway save; D8 ledger bargain; Mara branches.

| Layer | Files |
|-------|-------|
| Engine | `discoveries.py`, `npc_interactions.py`, optional hazard dataclass |
| Tests | Skill/save tests with monkeypatch rolls |

---

## 9. Test strategy (per sprint)

- **Deterministic rolls** via `GameEngine(rng=Random(seed))` or monkeypatch `skill_check`.
- **Persistence:** encode/decode character quest_flags after each new flag.
- **Idempotency:** repeat actions do not double-reward.
- **Lite:** all new lines must appear in engine events (offline narrator can speak them).
- **Skip:** no E2E per text variant; one Playwright path after AE-3 optional.

---

## 10. Recommended first sprint

**Start with AE-1 (Consequences that stick).**

Reason: Smallest diff, immediately makes **choices feel real**, uses existing moral + quest + shop systems, low combat regression risk, validates design direction before boss phase work.

---

## 11. Explicit non-goals (V1 design)

- New locations or map edges
- WebSockets / multiplayer
- Mandatory LLM calls on actions
- Generic “exploration framework”
- Removing Normal paid narration
- Changing MVP level cap or Bell Warden minimum level
- Full dialogue trees (>2 branches per NPC per location)

---

---

## 12. Implementation status — Mara waterway thread (DM-4.1)

| Item | Status | Notes |
|------|--------|-------|
| Mara warning (`mara_warned` / `heard_waterway_danger`) | **Implemented** | Talk or listen; Campaign Memory fact; not re-discovered as new |
| Corridor → River guidance chip | **Implemented** | `corridor.follow_waterway` after warning until chain secured |
| River chain inspect + Athletics secure | **Implemented** (Pass 1B) | DC 13; failure sets `river_chain_slipped` once; no combat |
| Success payoff (secured ferry → Crypt travel chip) | **Implemented** | `river.travel_crypt`; Mara + ScenePackage acknowledge |
| Mara return acknowledgement of secured / slipped | **Implemented** | Engine talk lines from authoritative flags |
| Campaign Memory facts for river outcomes | **Implemented** | `challenge:river:ferry_chain_*` via existing schema |
| Corridor waterway save (D7 stalker hazard) | **Still planned** | Optional CON/DEX once — not in DM-4.1 |
| Multi-path river crossing (wade / balance / shard) | **Partial / superseded** | Design §2.9 broader options; Pass 1B + DM-4.1 ship single Athletics chain path |

### Shipped AE / chapter depth (summary vs application feature baseline; see REPO_STATUS_CURRENT)

| Design ID | Status |
|-----------|--------|
| D1 Altar + Caldus economic branch | **Implemented** |
| D2 Bell Warden phases + prep | **Implemented** |
| D3 Echo shard vault use + crypt chain | **Implemented** |
| D4 Bandit moral potion + Nib price | **Implemented** |
| D5 River Athletics ferry path | **Implemented** (single path) |
| D6 Cellar panel multi-path | **Implemented** |
| D7 Corridor stalker hazard | **Not implemented** (candidate DM-4.2) |
| D8 Nib ledger bargain | **Implemented** |
| Broader multi-path river (DEX/shard) | **Not implemented** (candidate DM-4.2) |

---

## 13. Proposed next — DM-4.2 Waterway Arc Completion (NOT IMPLEMENTED)

**Objective:** finish the Corridor/River adventure thread as a coherent player-facing experience.

**Candidate scope:**

- Corridor Stalker one-time challenge/payoff from the existing waterway warning (D7)
- Meaningful alternative approaches to the River challenge; Athletics ferry-chain remains valid
- Investigate DEX/Acrobatics and Echo shard approaches
- Persistent, truthful outcomes; Mara return dialogue reflects actual outcome
- Context-sensitive ScenePackage chips; Lite and Normal use identical authoritative engine state

**Acceptance criteria (proposed):**

1. After Mara warning, Corridor offers a stalker/waterway beat that sets a persistent flag used later.
2. At the River, at least one non-Athletics approach can secure/cross with its own success/fail persistence.
3. Failed attempts remain retryable where designed; success cannot be undone.
4. Mara never claims success when the chain/crossing was not secured.
5. ScenePackage chips appear/disappear with prerequisites; no new hard map gate unless explicitly approved.
6. Focused tests cover success, fail, retry, reload, and Mara acknowledgement for each approach.
7. Generic D6 exploration remains available after focused content — not silently removed.

**Also remaining under DM-4 (broader):** exploration continuity after one-time discoveries; revisits still fall back to generic D6.

*Do not start DM-5 or GEN-1 from this document alone — requires explicit authorization.*
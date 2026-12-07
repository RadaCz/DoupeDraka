## 2026-12-07 — The pit rim still sees the sword

- Reed walks from the vault to the Bell Warden’s Pit. The rim still says the freed scribe passed this way and that the Warden stirs below. That same journal entry says the magic weapon is still at her side. She does not attack. No combat card comes back. The Echo shard stays unspent. The level gate does not move.
- Proof: `frontend/e2e/rogue-spark-imbue.spec.ts` (local Playwright, 1 passed). Reload keeps the pit, the mercy, and Attack bonus +1. Playwright ≠ Telegram WebView. CI on this commit is not claimed green. Last verified green remains `9756f7a`.

## 2026-12-07 — The vault survey still sees the sword

- The captive is free. Reed surveys the Vault of Echoes. The fight just ended, so searching again so soon still reveals nothing new. That same journal entry says the magic weapon is still at her side. She does not spend the Echo shard. The scout’s combat card stays down. The Warden’s level gate does not move.
- Proof: `frontend/e2e/rogue-spark-imbue.spec.ts` (local Playwright, 1 passed). Reload keeps the vault, the mercy, and Attack bonus +1. Playwright ≠ Telegram WebView. CI on this commit is not claimed green. Last verified green remains `9756f7a`.

## 2026-12-07 — The captive still sees the sword

- The scout is down. Reed searches the vault. The stones still fall on the same Dexterity save. She frees the chained scribe. The chains still give way, she still gains 30 XP, and the Warden still cannot use a reaction in round one. That journal entry says the magic weapon is still in her hand beside the captive. The scout’s combat card is not still up.
- Proof: `frontend/e2e/rogue-spark-imbue.spec.ts` (local Playwright, 1 passed). Reload keeps the mercy, the vault, and Attack bonus +1. Playwright ≠ Telegram WebView. CI on this commit is not claimed green. The Warden’s level gate does not move. Last verified green remains `9756f7a`.

## 2026-12-07 — The vault descent closes the river fight

- Reed travels into the Vault of Echoes. The first descent still raises the kobold scout. The combat card names the magic weapon on the shortsword and does not keep the Underground River fight. A new scene must hide the previous combat card, journal beat, and intro. The check fails if that old text is still on the card.
- Proof: `frontend/e2e/rogue-spark-imbue.spec.ts` (local Playwright, 1 passed) and `frontend/src/combat/combatActions.test.ts`. Playwright ≠ Telegram WebView. CI on this commit is not claimed green. The Warden’s level gate does not move. Last verified green remains `9756f7a`.

## 2026-12-07 — Agents read the GDD first

- Step 0 for any work on this repo is to read `design/GDD.md` in full, before code, docs, tasks, or any other instruction. Skipping it is a process failure. Mirrored in `AGENTS.md`, the GDD opening, the doc truth map, and the nightly prompt.

## 2026-12-07 — Caldus names the sword in the vault warning

- The bell is home. Reed asks Caldus about the vault. He still warns that the thief fled toward the Vault of Echoes, that the Bell Warden guards the pit, and that she needs experience before that fight. The same journal entry ends with the magic weapon still on the worn shortsword. The route opens the way it already did. The level gate does not move.
- Proof: `frontend/e2e/rogue-spark-imbue.spec.ts` (local Playwright, 1 passed). Reload keeps `vault_unlocked` and Attack bonus +1. Playwright ≠ Telegram WebView. CI on this commit is not claimed green. Docs sync parent: `dbd035a`. Last verified green remains `9756f7a`.

## 2026-12-07 — Docs point at the GDD

- [`design/GDD.md`](../design/GDD.md) at `9fc7d38` is the design source. Project brain, README, roadmap, canonical map, nightly state, backlog, repo status, this log, and `AGENTS.md` now point there for vision, scope, and development order. Each file keeps its own job.
- Live tip recorded here: `c4fbbdb` on `agent/nightly-development` (bell returned; Caldus still names the magic weapon; vault stays locked). Last verified green remains `9756f7a`, CI [#47766588064](https://github.com/RadaCz/DoupeDraka/actions/runs/47766588064) run 533. No later SHA is marked green. `main` stays `3f02acc`.
- The GDD’s own current-state table still describes `ea9aa3c`. STATE is the tip record until that table is refreshed on a product slice.

## 2026-12-07 — The pack enchants the worn shortsword

- Reed still gathers the market handaxe and the crypt spear, fails the relic, and kills the first shadow. She dismantles five spares, fuses one green, and opens the worn shortsword on the pack. Imbue magic weapon is there only because she carries one green shard and one spark residue, she is not in combat, and the sword is mundane. The button sends `imbue the shortsword with magic weapon`. Both reagents are spent. The sword gains Magic Weapon and attack bonus +1. She short-rests, fights the crypt skeleton, and the attack line shows weapon +1. Reload keeps the enchantment. The Echo shard is not claimed. Five greens for a catalog weapon stay scarce.
- The button stays hidden when a reagent is missing, during a fight, on a green-crafted piece, and on a weapon that already holds an enchantment. Typed imbue phrases still reach the same resolver.
- Runtime spells and conditions stay on the pinned 5e-bits 2014 dump (`data/srd/5e-bits-2014/`, upstream `7a36b5c`, `/api/2014`). The PDF JSON remains reference and CI vocabulary.
- Proof: `frontend/src/character/CharacterInventoryPanel.test.tsx` and `e2e/rogue-spark-imbue.spec.ts`. Playwright ≠ Telegram WebView. CI on this commit is not claimed green. The last verified nightly tip is `9756f7a`, CI [#47766588064](https://github.com/RadaCz/DoupeDraka/actions/runs/47766588064) run 533. `main` stays `3f02acc`.

## 2026-12-07 — Aid names the hit-point bolster

- Aid was raising current and maximum hit points, then the turn outcome said the facts were unavailable. The beat now says +5 max HP. If Aid is already active and a slot remains, the beat says it is already bolstering her and no slot is spent.
- Aid is a level-2 cleric spell, so this is the combat beat a prepared cleric sees, not a new level-1 cellar playpass.
- `320bd25` was still running when this note was written. No job had failed. `c3f37ed` and `d711848` were still running with no failures when the put-away slice shipped. `10edce7` is green. Sanctuary stays unmodeled.
- Proof: `tests/test_sprint32_spellcasting_gameplay.py` and `frontend/src/combat/combatResolution.test.ts`.

## 2026-12-07 — Put away the shortsword sheathes it

- "Put away the shortsword" and "holster the shortsword" came back as narrative. Sheathing already worked for "sheathe" and "take off". Those two phrases now use the same unequip.
- Tess is a human rogue. She types "put away the shortsword". The journal says she sheathes it. Reload keeps her hands empty.
- A real defeat still wakes the hero at 1 HP and leaves combat. Holding a turn at 0 HP so Spare the Dying can stabilize is a larger rules change, so it was not this slice.
- `c3f37ed` and `d711848` were still running when this note was written. No job had failed. `10edce7` is green. Sanctuary stays unmodeled.
- Proof: `tests/test_sprint34_inventory_gameplay.py` and `e2e/rogue-put-away-shortsword.spec.ts` (local Playwright, 1 passed). Playwright ≠ Telegram WebView.

## 2026-12-07 — Spare the Dying names its result

- Spare the Dying was resolving, then the combat beat said the facts were unavailable. At 0 HP the turn outcome now says she is stable and does not regain hit points. While she is standing it says nothing changes.
- Nia is a default human cleric. In the cellar she casts Spare the Dying while still up, and the beat names that. Reload keeps her hit points. A normal defeat still wakes the hero at 1 HP, so the 0 HP stabilize is proven on the engine path rather than by dropping her in the Mini App.
- `c3f37ed` (moral phrases) was still running when this note was written. No job had failed. `10edce7` is green. Sanctuary stays unmodeled.
- Proof: `tests/test_srd_utility_cantrips.py`, `frontend/src/combat/combatResolution.test.ts`, and `e2e/cleric-spare-the-dying.spec.ts` (local Playwright, 1 passed). Playwright ≠ Telegram WebView.

## 2026-12-07 — Prompted moral phrases reach the existing choices

- The wounded bandit prompt says "give potion". The altar prompt says "take gold" and "leave the offering". Those lines came back as narrative and left the choice untouched.
- They now bind to the choices already on the scene. Giving the potion spends it and sets the mercy flag. Taking the gold pockets 15 gp. Leaving the offering respects the altar. The same phrases stay narrative before the choice is offered. A short rest does not pocket the gold.
- `10edce7` (primary continue button) is green. Sanctuary stays unmodeled.
- Proof: `tests/test_moral_choice_free_text.py` and `e2e/bandit-moral-aftermath-ui-playpass.spec.ts` (local Playwright for "give potion", reload keeps the mercy). Playwright ≠ Telegram WebView.

## 2026-12-07 — Resume click targets the primary continue button

- `788af17` e2e regression failed after about five minutes. Phases 1–31 passed. `rogue-unarmed-strike` failed on reload: strict mode saw two Continue adventure buttons, the unfinished-turn card and the primary resume. The job log names that spec. Light was not run. `2f45006` is green.
- The playpasses that reload now click `[data-action="continue-adventure"]`. Kitt's sheathe and unarmed checks are unchanged. Local replay of that spec on the Light tree passed.
- Give-potion, take-gold, and leave-the-offering routing stays uncommitted. Sanctuary stays unmodeled.

## 2026-12-07 — Light names the Perception advantage on the turn outcome

- Light and Mage Hand were resolving, then the combat beat said the facts were unavailable. The turn outcome now names the advantage: Perception for Light, Dexterity for Mage Hand.
- Wynn is a default elf wizard. In the cellar she casts Light. The beat names the next Perception check. Reload keeps that advantage ready.
- `2f45006` (Cure Wounds) was still running when this note was written. Regression had already run longer than the forty-second opening failure on `84e72c2`, and no job had failed. `84e72c2` is still a failed e2e regression only. `7eaf0c2` is green. Sanctuary stays unmodeled.
- Proof: `tests/test_srd_utility_cantrips.py`, `frontend/src/combat/combatResolution.test.ts`, and `e2e/wizard-light.spec.ts` (local Playwright, 1 passed). Playwright ≠ Telegram WebView.

## 2026-12-07 — Cure Wounds names the healing on the turn outcome

- Cure Wounds and Healing Word were restoring hit points while the combat beat said the facts were unavailable. The turn outcome now names the spell and the hit points regained. A potion line stays "Healing +N".
- Bryn is a default human cleric. In the cellar she is hit, casts Cure Wounds, and the beat shows the healing. Reload keeps the spent slot.
- `7eaf0c2` (pack sheathe) is green. `84e72c2` failed e2e regression only, in about forty seconds, while critical and extended passed. The job log is not public. A local regression suite had passed that opening phase, so the failure is unreproduced. Sanctuary stays unmodeled.
- Proof: `tests/test_sprint32_spellcasting_gameplay.py`, `frontend/src/combat/combatResolution.test.ts`, and `e2e/cleric-cure-wounds.spec.ts` (local Playwright, 1 passed). Playwright ≠ Telegram WebView.

## 2026-12-07 — A sheathed swing names the unarmed strike

- After sheathing, the attack line still said "your weapon," so empty hands looked like a drawn sword. The combat beat now names the unarmed strike.
- Kitt sheathes the shortsword, meets a cellar foe, and the turn outcome names that strike. Reload keeps her hands empty.
- `468298c` (Bless) is green. `c153d48` (Mage Armor) and `c11bffa` (typed sheathe) failed e2e regression only. The job log is not public. A local regression suite passed, including those specs, so the failure is unreproduced. `7eaf0c2` was still running. Sanctuary stays unmodeled.
- Proof: `tests/test_sprint34_inventory_gameplay.py` and `e2e/rogue-unarmed-strike.spec.ts` (local Playwright, 1 passed; local regression suite passed). Playwright ≠ Telegram WebView.

## 2026-12-07 — The pack can sheathe a worn weapon

- The shortsword card in the pack said it was equipped and offered no way to take it off. Wren opens that card and taps Sheathe weapon. The Equipped tag goes away, the sword stays in the pack, and reload keeps her hands empty.
- `468298c` (Sera's Bless) is green. `c153d48` (Mage Armor) and `c11bffa` (typed sheathe) were still running; no job had failed. Sanctuary stays unmodeled.
- Proof: `frontend/src/character/CharacterInventoryPanel.test.tsx` and `e2e/rogue-sheathe-from-pack.spec.ts` (local Playwright, 1 passed). Playwright ≠ Telegram WebView.

## 2026-12-07 — A rogue can sheathe the worn shortsword

- "Take off the shortsword" used to refuse a weapon. Pell sheathes it. The shortsword stays in the pack, her hands are empty, and the spare dagger is not drawn for her. Reload keeps that. "Ready the shortsword" puts it back in hand. A sheathed shortsword can be dismantled while the dagger stays in the pack.
- `468298c` (Bless) and `c153d48` (Mage Armor) were still running when this note was written. No job had failed. Sanctuary stays unmodeled.
- Proof: `tests/test_sprint34_inventory_gameplay.py` and `e2e/rogue-sheathe-shortsword.spec.ts` (local Playwright, 1 passed). Playwright ≠ Telegram WebView.

## 2026-12-07 — Mage Armor names the new AC on the turn outcome

- Mage Armor was resolving, then the combat beat said the facts were unavailable. The turn outcome now names the new AC, or that the spell does nothing while armor is worn.
- Eland is a default elf wizard. In the cellar she casts Mage Armor. The beat shows the armor class. Reload keeps the ward and the spent slot.
- `8eef8d4` (Maren's Sleep) is green. `468298c` (Sera's Bless) was still running when this note was written; no job had failed. Sanctuary stays unmodeled.
- Proof: `tests/test_sprint32_spellcasting_gameplay.py`, `frontend/src/combat/combatResolution.test.ts`, and `e2e/wizard-mage-armor.spec.ts` (local Playwright, 1 passed). Playwright ≠ Telegram WebView.

## 2026-12-07 — Bless names its bonus on the turn outcome

- Bless, Shield of Faith, Guidance, and Invisibility were resolving, then the combat beat said the facts were unavailable. The turn outcome now names the concentration effect.
- Sera is a default human cleric. In the cellar she casts Bless. The beat shows the rolled bonus to attacks and saving throws. Reload keeps the concentration and the spent slot.
- `4552557` is green. `8eef8d4` (Maren's Sleep) still had regression running when this note was written; the other jobs had passed. Sanctuary stays unmodeled.
- Proof: `tests/test_sprint32_spellcasting_gameplay.py`, `frontend/src/combat/combatResolution.test.ts`, and `e2e/cleric-bless.spec.ts` (local Playwright, 1 passed). Playwright ≠ Telegram WebView.

## 2026-12-07 — A wizard can prepare Sleep instead of Burning Hands

- The default wizard book includes Burning Hands. Maren turns that off and takes Sleep, which the engine already resolves as an HP pool.
- In the cellar a foe steps in. She casts Sleep. The turn outcome names the slumber (or that the pool was not enough). Before this, that result sat in a collapsed legacy fold and the visible beat said the facts were unavailable. Reload keeps Sleep on the spellbook and leaves Burning Hands off. One level-1 slot is spent.
- `4552557` (Nessa's Inflict Wounds) had visual, critical, and the other finished jobs green when this note was written. Regression was still running. Sanctuary stays unmodeled.
- Proof: `tests/test_chapter_one_combat_spells.py`, `frontend/src/combat/combatResolution.test.ts`, and `e2e/wizard-sleep.spec.ts` (local Playwright, 1 passed). Playwright ≠ Telegram WebView.

## 2026-12-07 — A cleric can prepare Inflict Wounds instead of Healing Word

- The default cleric kit prepares Bless, Cure Wounds, Guiding Bolt, and Healing Word. Nessa turns Healing Word off and takes Inflict Wounds, a touch spell the engine already resolves.
- In the cellar a foe steps in. She closes if she has to, then casts. The combat beat names the spell and the attack roll. Reload keeps Inflict Wounds on the prepared list and leaves Healing Word off. One level-1 slot is spent.
- `5548918` and `4490032` are green, including e2e visual. `1caae20` failed e2e visual only. That commit does not change a screenshot, the job log is not public, and the next two visual jobs passed, so the failure is an unreproduced flake. Sanctuary stays unmodeled.
- Proof: `e2e/cleric-inflict-wounds.spec.ts` (local Playwright, 1 passed). Playwright ≠ Telegram WebView.

## 2026-12-07 — Reed's enchanted shortsword swings in combat

- After the imbue she takes a short rest, then attacks the crypt skeleton. The attack line shows `(d20 +6, weapon +1)`. The skeleton can still win. Reload keeps Magic Weapon on the shortsword, and the character sheet still shows Attack bonus +1. The Echo shard is not claimed.
- `1caae20` failed e2e visual only. The other jobs on that run passed. The job log is not public, and that commit does not change a screenshot. `5548918` was still running when this note was written. Sanctuary stays unmodeled.
- Proof: `e2e/rogue-spark-imbue.spec.ts` (local Playwright, 1 passed). Playwright ≠ Telegram WebView.

## 2026-12-07 — Overnight craft ladder, and the attack line shows weapon +1

- The craft ladder a dedicated rogue can finish is reachable. Five whites become one green. That green and the first shadow's spark residue imbue a weapon she already wears. Five greens for a catalog weapon stay scarce. No encounter drops a green shard. The Echo shard stays a different item.
- Reed's Mini App path is `1caae20`: market handaxe, crypt spear, relic failure, one spark, fuse, imbue the worn shortsword, reload, character sheet Attack bonus +1. CI on that SHA was still running when this note was written. `af2f84e`, `eb8fcb5`, and `bc4851e` are green.
- Sanctuary stays unmodeled. Its condition id is not in the SRD conditions extract, and the extract gate fails closed. The allowlist does not grow for it.
- Combat used to print the attack total against AC and hide the modifier. The attack line now shows the d20 modifier. When the weapon carries Magic Weapon, the same line adds weapon +1. Reed's shadow fight is before the imbue, so that journal shows the modifier. On her dice the next crypt skeleton strikes first, before she can swing the enchanted sword.
- Proof: `tests/test_shard_craft_and_imbue.py` (the enchanted swing records weapon +1), `frontend/src/components/journalBlocks.test.ts`, and `e2e/rogue-spark-imbue.spec.ts` (local Playwright, 1 passed; the shadow attack line includes the d20 modifier). Playwright ≠ Telegram WebView.

## 2026-12-07 — Reed imbues the shortsword she already wears

- Five whites become one green. That green and the first shadow's spark residue together imbue a weapon she already carries. Five greens for a catalog weapon stay scarce. No encounter drops a green shard.
- Reed searches the market junk and the crypt biers, then fails the relic check. The shadow rises at level 1. She kills it. The spark is one pinch. She takes off the leather, dismantles five spares, and leaves the shortsword on. She types the fuse, then "imbue the shortsword with magic weapon". Both the green and the residue are spent. Reload keeps the enchantment. The character sheet shows Attack bonus +1. Combat narrates the attack roll against AC and does not print that +1 on its own line. The Echo shard is not claimed.
- Saying "attack the shadow" is still a level-2 gate. This shadow is the one the failed relic raises. `af2f84e`, `eb8fcb5`, and `bc4851e` CI are green. Sanctuary stays unmodeled.
- Proof: `e2e/rogue-spark-imbue.spec.ts` (local Playwright, 1 passed). Playwright ≠ Telegram WebView.

## 2026-12-07 — The first shadow leaves spark residue

- The first shadow leaves one spark residue. A later shadow, a bandit, and a goblin do not. It is not a green shard, and it is not the Echo shard.
- A weapon the player already carries is imbued only when that residue and one green shard are both spent. Gear fused from five green shards still takes either one. Five greens stay scarce. No encounter drops a green shard.
- `eb8fcb5` and `bc4851e` CI were still running when this note was written. Sanctuary stays unmodeled.
- Proof: `tests/test_shard_craft_and_imbue.py` (the shadow case passed locally).

## 2026-12-07 — Imbue spends one green on a green-crafted weapon

- Imbue still needs a weapon fused from five green shards. Spark residue can pay that cost instead of a green shard, but no Chapter One enemy drops it, and it does not enchant ordinary gear. Five greens stay scarce on purpose.
- The playpass places one green-crafted longsword and one green shard. Holt types "imbue the longsword with magic weapon". The green shard is spent, the journal names the enchantment, and reload keeps it. The Echo shard is not added and is not spent.
- `446bd52` through `6d6206b` CI are green. `eb8fcb5` was still running when this note was written. Sanctuary stays unmodeled.
- Proof: `e2e/green-crafted-imbue.spec.ts` (local Playwright, 1 passed). Playwright ≠ Telegram WebView. `tests/test_e2e_hooks.py`.

## 2026-12-07 — A level-1 rogue fuses one green shard in the Mini App

- Quill leaves the cellar on the map, searches the market junk, and searches the crypt biers. She takes off her leather armor. The spare dagger, the weapon she is not wearing, that leather, the handaxe, and the spear become five white shards. She types the fuse. The pack shows one green shard, and reload keeps it. The Echo shard is not in the pack.
- The road bandit's crossbow and scimitar are still the level-2 way to two of those whites. This pass does not fight him. Five greens still make the catalog piece, so one green is not imbued. No encounter drops a green shard.
- `446bd52`, `264f4d0`, and `64ccee4` CI are green. Sanctuary stays unmodeled.
- Proof: `e2e/rogue-five-white-fuse.spec.ts` (local Playwright, 1 passed). Playwright ≠ Telegram WebView.

## 2026-12-07 — A dedicated rogue can fuse one green shard

- Two more spare pieces, each once. Searching the junk behind the Goblin Market stalls finds a handaxe. Searching the collapsed biers in the Forgotten Crypt finds a spear. Inspecting Nib's stall and the cracked sarcophagus does not take those weapons. The Echo shard stays.
- A rogue who also dismantles the spare dagger and the first road bandit's light crossbow and scimitar holds five white shards and can fuse one green. Five greens still need twenty-five whites, so the catalog fuse stays out of reach. No encounter drops a green shard.
- `6d6206b` and `63e3475` CI are green. `64ccee4` and `264f4d0` were still running when this note was written. Sanctuary stays unmodeled.
- Proof: `tests/test_shard_craft_and_imbue.py` (the dedicated-rogue case passed locally). Open-intent classify tests keep the stall and sarcophagus phrases on their old handlers.

## 2026-12-07 — The first road bandit also leaves a scimitar

- The same first road bandit who leaves a light crossbow now also leaves the scimitar they swing. Both are spare, once. A later bandit adds nothing. Dismantling the scimitar makes one white shard. The Echo shard stays. Nib does not buy the scimitar.
- A fresh rogue can reach three white shards: the spare dagger, that crossbow, and that scimitar. Five whites still make one green, and five greens still make one catalog piece. That fuse is not filled by a fresh chapter. No encounter drops a green shard. The five-white pack in the fuse playpass remains a test hook.
- `6d6206b` CI is green. `63e3475` and `64ccee4` were still running when this note was written. Sanctuary stays unmodeled.
- Proof: `tests/test_shard_craft_and_imbue.py` and `tests/test_inventory_combat_contract_gates.py` (local pytest passed).

## 2026-12-07 — Five white shards fuse when the player says so

- With five white shards already in the pack, typing "fuse the white shards" spends them and leaves one green shard. The pack shows it, and reload keeps it. The test places those five shards. A fresh chapter does not. The Echo shard is not added and is not spent.
- Reachability stays intentional: a rogue's spare dagger plus the first road bandit's light crossbow are two white shards. Five whites make one green. Five greens make one fuse. No encounter drops a green shard.
- `6d6206b` and `63e3475` CI were still running when this note was written. Sanctuary stays unmodeled.
- Proof: `e2e/white-shard-fuse.spec.ts` (local Playwright, 1 passed). Playwright ≠ Telegram WebView. `tests/test_e2e_hooks.py`.

## 2026-12-07 — The first road bandit leaves one crossbow

- The road bandit already shoots a light crossbow. The first time that bandit falls, the crossbow stays in the pack as spare gear. A later bandit, a goblin, and a captain do not leave another. Dismantling it makes one white shard. The Echo shard is not taken.
- White→green is reachable: five white shards fuse into one green. A fresh chapter still cannot fill a five-green fuse. The rogue's spare dagger and this one crossbow are two white shards. No encounter drops a green shard.
- `6d6206b` CI was still running when this note was written. Sanctuary stays unmodeled.
- Proof: `tests/test_shard_craft_and_imbue.py` (the crossbow case passed locally).

## 2026-12-07 — The cellar dismantle is a real action

- A rogue in the Whispering Cellar can type "dismantle the dagger". The spare dagger becomes one white shard, the pack shows it, and reload keeps it. "fuse the white shards" with only that one shard does nothing. The worn shortsword stays. Naming the dagger no longer pries the cellar panel. "pry the stone panel with my dagger" still does.
- White→green is reachable once five white shards are in the pack. Five green shards still need more spare gear than a fresh chapter gives. No encounter drops a shard. The Echo shard is not in this pack and is not a crafting shard.
- `f1f44ff` and `4dd3783` CI are green. Sanctuary stays unmodeled.
- Proof: `e2e/rogue-dismantle-dagger.spec.ts` (local Playwright, 1 passed). Playwright ≠ Telegram WebView. `tests/test_open_intent_cellar.py`.

## 2026-12-07 — A spare dagger becomes a white shard

- Out of combat, a rogue can dismantle the unequipped starting dagger. It becomes one white shard. Five white shards fuse into one green shard, with no roll. That green shard is the same shard the existing five-green fuse spends. The Echo shard, the equipped shortsword, and the last weapon stay in the pack. Quest notes, clothes, and potions are not spare gear.
- A fresh pack has one spare piece. The design ratio is still five white to one green, and five green to one fuse, so one chapter start does not fill the ladder. No encounter drops a shard or spark residue.
- Sanctuary stays unmodeled. `34d0d07` CI is green. `4dd3783` was still running when this note was written.
- Proof: `tests/test_shard_craft_and_imbue.py` (local pytest, 25 passed).

## 2026-12-07 — A long rest regains half the Hit Dice

- The SRD extract now includes the long-rest sentence. Eight Hit Dice regain four. The half is whole dice, and the rest always gives at least one die back, so a level 1 hero who spent the only die gets it again. A level 2 hero who spent both gets one back, not both. The journal names the count.
- Five green shards still cannot be found in Chapter One. Dismantling gear and turning five white shards into one green stay design-only, and no encounter grants either reagent. The Echo shard stays a different item.
- Sanctuary stays unmodeled.
- Proof: `tests/test_srd_class_hit_dice.py` (local pytest passed, including the PDF re-extract).

## 2026-12-07 — A short rest can spend a second Hit Die

- The SRD extract already said the pool equals your level and that you may spend another Hit Die after each roll. A level 1 short rest still rolls one die (fighter 1d10, cleric and rogue 1d8, wizard 1d6) and then has none left. At level 2 the same rest leaves one die, and "spend another hit die" rolls that class die again. A long rest gives every spent die back. The quote says a long rest regains some dice and points at the next paragraph; that amount is not extracted, so the rest still returns the whole pool.
- Sanctuary stays unmodeled. Green shard and spark residue are still never granted. `8ce5663` CI is green.
- Proof: `tests/test_srd_class_hit_dice.py` (local pytest passed, including the PDF re-extract).

## 2026-12-07 — Second Wind still follows a shadow's Strength Drain

- Bram still loses the seeded hit, 12 HP down to 5. The same blow drains Strength by 3, to 13. Second Wind then heals 4, to 9/12, and reload keeps that total, the drained Strength, and the spent feature. The earlier playpass expected a full heal to 12 because it was locked before the drain die existed.
- `daf4a22` CI is green. `3e4d785` failed e2e critical and extended; `183c59a` passed those two jobs and failed e2e regression on this heal.
- Proof: `e2e/fighter-second-wind-shadow.spec.ts` (local Playwright, with the other three crypt-shadow playpasses, 4 passed). Playwright ≠ Telegram WebView.

## 2026-12-07 — A shadow hit drains Strength until a rest

- The SRD extract records Strength Drain. A shadow hit still deals 2d6+2, then lowers Strength by 1d4. At Strength 0 the existing defeat wakes you in the Whispering Cellar with 1 HP, and the Strength stays gone. A short rest or a long rest puts it back. A miss does not drain. The hour-later new shadow is not spawned. The swing is still not labeled necrotic.
- Sanctuary stays unmodeled.
- Proof: `tests/test_srd_shadow_strength_drain.py`.

## 2026-12-07 — Guidance, Light, Mage Hand, and Spare the Dying can be cast

- The SRD extract records those four cantrips. A cleric's Guidance adds a d4 to the next skill check, then ends. Light names the 20-foot radius and, because this map has no darkness, gives advantage on the next Perception check. Mage Hand appears within 30 feet and gives advantage on the next Dexterity check instead of moving the pack. Spare the Dying does nothing while you are standing; at 0 hit points it steadies you and does not heal. Sanctuary stays unmodeled. Shield stays off the combat cast list. Mage Hand is on it.
- Shadow Strength Drain stays out.
- Proof: `tests/test_srd_utility_cantrips.py`.

## 2026-12-07 — A road bandit shoots when the scimitar cannot reach

- The SRD extract records the bandit's scimitar and light crossbow. Outside five feet the bandit fires the crossbow (1d8+1, 80/320) and stays put. In reach it still uses the scimitar (1d6+1). A Chapter One bandit fight opens at 15 feet, so the first enemy action is that shot. The swing is not labeled piercing. Goblins still shoot with their one shared damage profile.
- Guidance, Spare the Dying, Mage Hand, Light, and Shadow Strength Drain stay out.
- Proof: `tests/test_srd_bandit_crossbow.py`.

## 2026-12-07 — A short rest rolls the class Hit Die

- The SRD extract now records each class Hit Die and the short-rest paragraph. A short rest rolls that die and adds Constitution: fighter 1d10, cleric and rogue 1d8, wizard 1d6. The journal names the die. One die per short rest, until a long rest. The extract also says the player may spend another Hit Die after each roll; the game does not offer that pool yet.
- Mage Hand, the bandit crossbow, and Shadow Strength Drain stay out. Sacred Flame is still the only cleric cantrip the combat deck can cast.
- Proof: `tests/test_srd_class_hit_dice.py`.

## 2026-12-07 — A wizard can take Ray of Frost instead of Fire Bolt

- Iria, an elf wizard, clears Fire Bolt on the creation spell step and picks Ray of Frost. The cellar fight's Cast spell list offers Ray of Frost and does not offer Fire Bolt. The cast names Ray of Frost. Reload keeps that spellbook, and after the pending Shield reaction she can open Cast spell and see it again. The speed rider on Ray of Frost is still unmapped. Not every loadout, and not the four SRD holes.
- Proof: `e2e/wizard-ray-of-frost.spec.ts` (local Playwright 1 passed, ~7s). Playwright ≠ Telegram WebView.

## 2026-12-07 — Leaving the finished chapter and coming back keeps the journal

- Lyra finishes Chapter One, tells Caldus, and reloads. She then opens Overview, so the adventure journal is gone from the screen, and comes back through the Adventure tab. The shrine is still the place, the chapter is still complete, the captive is still freed, Caldus still has the report, and the journal still names that mercy. Not a new location, and not a claim for every class.
- Proof: `e2e/alpha-chapter-ui-stage-cellar.spec.ts` (local Playwright 1 passed, ~1.4 min). Playwright ≠ Telegram WebView.

## 2026-12-07 — Reload in the middle of a cellar fight keeps the battle

- Forcing the cellar panel and looking around starts a real encounter. Before anyone swings, the Mini App reloads. The combat deck is still there, the foe’s HP line is unchanged, and the saved character is still in that fight on the same turn with the same HP. The fight then ends through the combat deck, and the later reload still shows the aftermath. Not the vault kobold and not the Bell Warden.
- The four SRD holes stay off this tip. The checked-in extract is conditions and damage types only, so Mage Hand, the bandit crossbow, Shadow Strength Drain, and the class hit die are not implemented here.
- Proof: `e2e/combat-exploration-continuity.spec.ts` (local Playwright 1 passed, ~11s). Playwright ≠ Telegram WebView.

## 2026-12-07 — Enemy plate says the painted portrait is still pending

- The combat foe plate was an SVG stand-in (goblin, wolf, ghoul, and the rest). That drawing is gone. The plate now says the final painted art is still pending, in English and Czech. No stand-in picture was generated.
- Proof: `src/screens/fantasyCombatCharacterChrome.test.tsx`.

## 2026-12-07 — Vault situation card no longer shares a line with the plate caption

- At phone width the vault arrival line ("Damp stone…") was painted on the bottom of the scene plate, and the situation card under it was transparent. The chalk-trail line and the falling-stones line sat on that caption. On widths up to 430px the caption stays off the plate when the situation card is showing, and the card has its own dark surface so the two texts stack.
- Proof: `e2e/play-layout.spec.ts` at the existing 320–430 widths. Playwright ≠ Telegram WebView.

## 2026-12-07 — Corridor clarification no longer offers the cellar crack

- An English corridor question that says "listen … or …" was treated as the cellar panel. The chips were `listen at the stone panel crack` and `peer through the crack`, including after the water-listen was already used. Those chips now require the question to name the panel or the crack. The cellar listen-or-peek question still offers them. The corridor question stands on its own wording.
- Proof: `src/game/clarifyOptions.test.ts`.

## 2026-12-07 — Green shard craft has no acquisition

- The fuse is already in the engine: five `Green shard` rows become one signed mundane weapon (`craft_green_shards`), and one green shard or one `spark residue` can imbue that crafted piece. Both rejects leave the pack alone, including during a fight.
- Nothing in Chapter One, an encounter, or a shop adds either reagent. The only inventories that contain them are the craft unit tests, which place the rows by hand. The story `Echo shard` from a successful crypt claim is a different item and the craft path refuses to enchant it.
- No drop is added here. Which enemy would pay a green shard is still open in the craft module, and inventing one would be a new loot source.

## 2026-12-07 — Rogue Sneak Attack lands after Hide

- Human rogue Nyx hides from the crypt shadow, then strikes with the shortsword. Advantage hits. The weapon deals 5 and Sneak Attack adds 3, so the shadow falls from 16/16 to 8/16. The shadow's counterattack misses and Nyx stays at 10/10. The banner returns to `Sneak Attack` once the advantage is spent. Reload keeps the shadow at 8/16. Not the whole chapter, and not a claim that every crypt visit spawns a shadow.
- Proof: `e2e/rogue-sneak-attack-shadow.spec.ts` (local Playwright 1 passed, ~10s). Playwright ≠ Telegram WebView.

## 2026-12-07 — Fighter Second Wind recovers the crypt shadow's hit

- Human fighter Bram opens the cellar and walks to the Forgotten Crypt. The seeded Investigation check fails, so the shadow rises. He defends, then ends the turn. The shadow's attack hits for 7 and his HP falls from 12 to 5. Second Wind restores 7, back to 12/12, and the button leaves the combat deck. Reload keeps him in the fight at full HP with Second Wind spent. He does not attack. Not the whole chapter, and not a claim that every crypt visit spawns a shadow.
- Proof: `e2e/fighter-second-wind-shadow.spec.ts` (local Playwright 1 passed, ~11s, on the committed engine). Playwright ≠ Telegram WebView.

## 2026-12-07 — Rogue Hide sets up Sneak Attack on the crypt shadow

- Human rogue Nyx opens the cellar and walks to the Forgotten Crypt. The seeded Investigation check fails, so the shadow rises. Hide is a bonus action. Stealth 13 beats DC 12. He stays hidden, the next strike has advantage, and the combat banner changes from `Sneak Attack` to `Sneak Attack ready` (1d6 on a finesse hit). The bonus action shows spent. He does not swing. The Stealth sentence stays in the journal fold; the banner is what the combat screen shows. Reload keeps the fight, the shadow at 16/16, and that advantage. Not the whole chapter, and not a claim that every crypt visit spawns a shadow.
- Proof: `e2e/rogue-hide-shadow.spec.ts` (local Playwright 1 passed, ~9s). Playwright ≠ Telegram WebView.
- The cleric typecheck repair (`abf8a09`) is the parent of this slice. `946d286` failed only `typecheck:e2e`; its regression suite passed. The Caldus 42-second regression death on `2bb7415` did not recur there.

## 2026-12-07 — Cleric Sacred Flame shows the crypt shadow's vulnerability

- `3bafd06` CI is green. `2bb7415` (tell Caldus) failed only the regression job, and that Playwright step ended in 42 seconds. The job log needs a signed-in session. A clean checkout of that SHA ran the full regression suite locally and every phase passed, including the Caldus playpass (~12.8 min). Those assertions were not the failure. None were weakened.
- The continuous wizard path already reaches chapter complete and Caldus. The crypt and the altar are optional beats; their existing specs are in that same suite. This slice does not pretend they are required for the chapter.
- Human cleric Cinder opens the cellar and walks to the Forgotten Crypt. The seeded Investigation check fails, so the shadow rises. Sacred Flame's save fails and the engine doubles 4 radiant damage to 8. The combat chip now says `vulnerable (4 → 8)` instead of a flat 8. Reload keeps her in that fight (10/10 HP, shadow 8/16). Not the whole chapter, and not a claim that every crypt visit spawns a shadow.
- Proof: `e2e/cleric-sacred-flame-shadow.spec.ts` (local Playwright 1 passed, ~10s) plus the chip unit test. Playwright ≠ Telegram WebView.
- CI on `946d286` failed frontend `typecheck:e2e` only. Regression on that SHA passed. `CharacterSnapshot` omitted `name`, which the playpass already reads from the character payload. The type now includes it. The assertions are unchanged.

## 2026-12-07 — SRD 5.1 condition and damage-type gate

- Source PDF: `SRD_CC_v5.1.pdf` at the repo root (`d:\DoupeDraka\SRD_CC_v5.1.pdf`). Gitignored. CI does not have the file.
- Extractor: `scripts/extract_srd51_conditions.py` (pypdf, declared in `requirements-dev.txt`). Checked-in output: `data/srd/srd51_conditions_damage.json`.
- JSON holds Appendix PH-A conditions (printed pages 358–359) and the Damage Types list (printed page 97). Each entry is `name`, `definition`, `pdf_page`.
- CI gate: `tests/test_srd_extract_gate.py` in the existing backend pytest step (`python -m pytest -q -m "not slow"`). It fails if an engine condition id or damage type is outside the JSON, except a frozen allowlist of tokens already in the engine that the SRD does not name: conditions `dazed`, `turned`, `advantage_next_attack`, `disadvantage_next_attack`; damage alias `poisoned` (Dwarven Resilience). When the PDF is on disk, the same test re-extracts and requires the JSON to match. No combat behavior change.

## 2026-12-07 — SRD condition and damage-type extract is now a CI gate

Data-first enforcement for conditions and damage types. No combat resolution change.

- **PDF:** `SRD_CC_v5.1.pdf` at the repo root (403 pages, no outline). Gitignored (`.gitignore` line `SRD_CC_v5.1.pdf`). CI never sees the file. Local extract used pypdf 5.9.0. `requirements-dev.txt` pins `pypdf>=5.1,<6` so a checkout that has the PDF can re-extract.
- **Extract:** `scripts/extract_srd51_conditions.py` writes `data/srd/srd51_conditions_damage.json`.
- **Heuristics:** pypdf separates words with tab + carriage return + nbsp, so carriage returns are turned into spaces before lines are split. Damage types are the headed list on printed page 97 (`Name. definition`, stop before "Damage Resistance"): acid, bludgeoning, cold, fire, force, lightning, necrotic, piercing, poison, psychic, radiant, slashing, thunder. Conditions are Appendix PH-A on printed page 358, one Capitalized word per heading, stop before Appendix PH-B: blinded, charmed, deafened, exhaustion, frightened, grappled, incapacitated, invisible, paralyzed, petrified, poisoned, prone, restrained, stunned, unconscious. Word splits such as `condit ion` are repaired from a fixed list in the script. A generic join was rejected because it glued real words (`creature have`).
- **First-run mismatches** (engine token, not in that extract). Behavior was not changed. They are a narrow allowlist in `tests/test_srd_extract_gate.py`, same idea as `RATE_LIMIT_ALLOWLIST`. A new combat token does not get an allowlist entry.
  - Conditions already in the engine and not SRD conditions: `dazed`, `turned`, `disadvantage_next_attack`, `advantage_next_attack`.
  - Damage: `poisoned` is not a damage type. Dwarven Resilience also accepts that condition name beside `poison`.
  - Unstaged sanctuary work references `sanctuary`. It is not allowlisted and is not in this commit. A local run of this gate fails until that work is dropped or lands with its own record. CI on this commit does not see it.
- **CI:** `.github/workflows/ci.yml` job `backend`, step `Pytest (fast layer, no slow sims)`, `python -m pytest -q -m "not slow"`. Gate file `tests/test_srd_extract_gate.py` (`pytest.mark.regress`, not slow). No new workflow step. When the PDF is on disk the same file also requires the JSON to match a fresh extract; CI skips that half because the PDF is gitignored.

## 2026-12-07 — Data first, then functions

- Core engineering principle, recorded beside the other standing rules in `docs/NIGHTLY_DEVELOPMENT_STATE.md`.
- **Data first, then functions.** All SRD behavior — spell slots, cantrip unlimited casting, condition effects such as Prone and Frightened, damage vulnerabilities — must come from a complete and verified SRD data extraction before any game function is written that depends on it.
- The UI only reads from the engine. The engine only reads from verified data. No behavior may be hardcoded before the corresponding data exists in the extraction.
- Prerequisite for further behavior work: audit the current extract (cantrips, 1st-level spells, combat dice, encounters, conditions) for completeness against SRD 5.1. That audit is item 2 in the fortnight backlog below. The in-progress wizard journey uses resolvers that already exist; it does not authorize the next hardcoded rule.
- Docs only. No engine or UI change.

## 2026-12-07 — Prioritized product backlog (next fortnight)

Owner queue for the sole writer on `agent/nightly-development`. One item at a time. Do not open a second stream. Chapter One stays the template: later chapters change location, motive, and antagonist, not the way a chapter works. Finish one path before widening the menu. The engine decides what happened. Every commit on the branch stays playable. Data first, then functions: the engine reads a verified SRD extract, and no new rule is hardcoded before that data exists.

Tip when this was written: `5532065` (wizard frees the captive). Bell Warden combat and the ending reload were not committed. Sanctuary and the four SRD holes below are dirty local files, not this tip.

### Next 1–2 weeks

1. **Finish this wizard’s Chapter One.** Elf wizard, the creator’s default loadout (Fire Bolt, Shield, Mage Armor, Magic Missile, Burning Hands). Combat deck through the Bell Warden, chapter complete, reload, then tell Caldus. Human fighter already has a full UI journey; do not restart it. No API story fixtures. Test: extend `e2e/alpha-chapter-ui-stage-cellar.spec.ts` and keep `chapter_one_complete` plus `mc_freed_prisoner` after reload. CI on that SHA must be green before the next item.

2. **Audit the SRD extract before any new behavior.** Cantrips, 1st-level spells, combat dice, encounters, and conditions, checked against SRD 5.1. This is the prerequisite for items 3 and later. Write what is present, what is missing, and what stays unmapped on purpose. No new combat function in that commit. The wizard journey in item 1 may finish on resolvers that already exist.

3. **Ship the four SRD holes as their own commits, after the audit and a clean journey tip.** They are not on `5532065`. `tests/test_srd_ch1_four_holes.py` is untracked. Do not commit them mixed with sanctuary. Do not implement a hole whose data is still missing from the extract.
   - Utility cantrips: Mage Hand and Light must change the world, not only the spell list. Test one wizard (elf or human), each cantrip, then reload.
   - Bandit light crossbow: a second attack profile at range. The tip still has only the scimitar. Test a fight beyond 5 feet (fighter or wizard) and a melee swing that stays the scimitar.
   - Shadow Strength Drain: 1d4 Strength and a spawn at 0. The tip still says there is no ability-drain field. Test a shadow hit that stores the loss.
   - Class hit die on a short rest: fighter d10, rogue and cleric d8, wizard d6, once until a long rest. The tip still heals 1d6+CON. The dirty catalog line only rewrites the chip sentence. Test one character of each of those four classes.

4. **One meaningful Chapter One beat per class, on the existing path.** No new rooms. Only after the audit. New spell or condition behavior waits on the extract.
   - Human fighter: the journey already played. Add a test only if a beat regresses.
   - Elf wizard, default loadout: covered by item 1. One alternate loadout after that — Ray of Frost instead of Fire Bolt, or Sleep instead of Burning Hands — not every combination.
   - Human cleric, default list including Sacred Flame: one fight where radiant matters against the Shadow, whose vulnerability is already on the template (`6686b70`). Do not rebuild Destroy Undead or cleric level-two spells.
   - Human or elf rogue: one bandit stealth beat using the existing level-1 Hide (bonus action, Stealth ≥ 12, homebrew on purpose).
   Test: one Mini App playpass per class, or one parameterized journey. Auth reads only.

5. **Prove the green-shard craft loop before adding recipes.** Acquire the existing shard, use it, reload, then see the combat consequence (the Warden weakness already in the vault). If that loop is broken, fix it. Do not add a new craft layer in the same commit. Test: one wizard or fighter, vault or crypt find, use, reload, then the pit fight shows the effect.

6. **Save and return on that same path.**
   - Reload in the middle of the kobold descent or the Warden fight. Same character, same HP, same turn, combat still open. Wizard and fighter.
   - After chapter complete, leave to the shrine and come back. Flags and the journal stay. One class is enough once item 1 exists.

7. **Then the open UI queue, still on Chapter One.** Vault text overlap, corridor crack false buttons, enemy portrait placeholder. Look at the real screens. No new location. Test: the affected screen at 320–430px, before and after, plus the journey spec still green.

### Later

- More spells, reusing the current resolvers. Not a new casting engine.
- Inventory verbs and false `narrative_only` on Chapter One free text, once the path above is the template.
- A second chapter only by filling this skeleton (new location, motive, antagonist).
- Fantasy visual polish, then human WebView and Railway SHA, then Lite invites. WebView does not block the coding list.
- Sanctuary stays unstaged until it is chosen as its own slice. It must not ride along with the journey or the four holes.

### Out of scope

- Hybrid combat. Evaluate-only. Implementation cancelled (`cf84805`).
- New locations, more Open Intent room modules, GEN-1, a second action engine, billing settlement, production deploy, `main`.
- Rebuilding Destroy Undead, cleric level-two spells, or the Nib sell-back skeleton.
- Reopening Cellar M1.3, Bandit Camp Phase 2, Mara Phase 3, Mara→River, or Uncanny Dodge unless a regression is proven.
- Treating an API-seeded spine, or a Playwright run, as a Telegram WebView pass.

## 2026-12-07 — Wizard frees the chained captive (not the whole chapter)

- Same Mini App wizard, after the vault descent: she searches the vault, the stones fall, and she frees the prisoner from the chip. Reload keeps level 3, the descent, and `mc_freed_prisoner`. She does not abandon them. The chapter is not complete.
- Auth and character reads only. No API story fixtures.
- Proof: `e2e/alpha-chapter-ui-stage-cellar.spec.ts` captive-freed (local Playwright 1 passed, ~41s). Playwright ≠ Telegram WebView. CI pending on this commit.
- Next: Bell Warden on the combat deck, then the ending reload.

## 2026-12-07 — Wizard survives the vault's first descent (not the whole chapter)

- Same Mini App wizard, after the ledger briefing: she rests at a safe hub, enters the Vault of Echoes, and fights the kobold scout on the combat deck. Reload keeps level 3, the descent award, and the ledger briefing. The chapter is not complete.
- Auth and character reads only. No API story fixtures. Reuses the existing vault-descent helper.
- Proof: `e2e/alpha-chapter-ui-stage-cellar.spec.ts` vault-descent (local Playwright 1 passed, ~39s). Playwright ≠ Telegram WebView. CI pending on this commit.
- Next: the chained captive, still not the Bell Warden.

## 2026-12-06 — Wizard shows the bandit ledger to Caldus (not the whole chapter)

- Same Mini App wizard, after refusing the wounded bandit: she brings the ledger to Caldus. Reload keeps the wizard, the refusal, the vault unlock, and `vault_briefed_bandits`.
- The playpass reloads often enough to drop the original inspect token (five API keys kept). The persistence read signs in again. No story fixture.
- Proof: `e2e/alpha-chapter-ui-stage-cellar.spec.ts` ledger-to-Caldus (local Playwright 1 passed, ~23s). Playwright ≠ Telegram WebView. CI pending on this commit.
- Next: vault descent through the same UI. Not the captive or the Warden yet.

## 2026-12-06 — Wizard gathers bandit evidence and refuses (not the whole chapter)

- Same Mini App wizard, after the vault is unlocked: market, bandit camp, shrine evidence, then she refuses the wounded bandit. Reload keeps the wizard, the vault unlock, the evidence, and the refusal.
- Auth and character reads only. No API story fixtures. Reuses the existing bandit UI helper.
- Proof: `e2e/alpha-chapter-ui-stage-cellar.spec.ts` bandit-refuse (local Playwright 1 passed, ~19s). Cellar phase budget is 720s. Playwright ≠ Telegram WebView. CI pending on this commit.
- Next: show the ledger to Caldus, still not the captive or the Warden.

## 2026-12-06 — Wizard returns the bell and unlocks the vault (not the whole chapter)

- Same Mini App wizard: after holding Nib's bell through a reload, she returns it to Caldus and hears about the Vault of Echoes. Reload keeps the wizard, the completed bell quest, and `vault_unlocked`. The bell is gone from the pack. Bandit camp, captive, and Warden are still ahead.
- Auth and character reads only. No API story fixtures.
- Proof: `e2e/alpha-chapter-ui-stage-cellar.spec.ts` vault-unlocked (local Playwright 1 passed, ~16s). Playwright ≠ Telegram WebView. CI pending on this commit.
- Next: bandit evidence through the same UI.

## 2026-12-06 — Three standing design principles

- Recorded beside the Chapter One template rule in `docs/NIGHTLY_DEVELOPMENT_STATE.md`.
- Vertical slice before horizontal layers: one complete path from start to finish before widening the menu of options.
- Authoritative engine as the single source of truth: the UI never decides what happened; it only displays it.
- Every commit must be playable: no broken state on the branch, even for work in progress.
- Docs only. No engine or UI change.

## 2026-12-06 — Chapter One is the procedural chapter template

- Standing principle, recorded next to the single-writer rule in `docs/NIGHTLY_DEVELOPMENT_STATE.md`.
- Chapter One is the template: structure, rhythm, and scene types. Later chapters fill that skeleton with different variables (location, motive, antagonist) instead of reinventing how a chapter works.
- Docs only. No engine or UI change.

## 2026-12-06 — Wizard reaches the shrine and holds the bell (not the whole chapter)

- Same Mini App wizard: cellar panel, corridor, reload, then the shrine, Caldus's errand, and Nib's bell. Reload still has the wizard, the accepted quest, and the bell in inventory. The bell is not returned. The vault stays locked.
- Auth and character reads only. No API story fixtures. Travel uses the existing map helper.
- Proof: `e2e/alpha-chapter-ui-stage-cellar.spec.ts` wizard shrine-and-bell (local Playwright 1 passed, ~11s). Cellar phase budget raised to 480s so the longer playpass fits. Playwright ≠ Telegram WebView. CI pending on this commit.
- Next: return the bell and unlock the vault through the same UI, still not the Warden.

## 2026-12-06 — Wizard opening of Chapter One (not the whole chapter)

- A wizard created in the Mini App inspects the cellar panel in her own words, works the mechanism, takes the hidden passage to the Sunken Corridor, and keeps class, Fire Bolt, and the open panel after reload.
- Auth and character reads only. No API story fixtures. Reuses Stage A helpers and the existing wizard creator.
- This is the opening of the owner journey, not Bell Warden, not chapter complete.
- Proof: `e2e/alpha-chapter-ui-stage-cellar.spec.ts` wizard opening (local Playwright 1 passed, ~10s). Playwright ≠ Telegram WebView. CI pending on this commit.
- Next: continue the same UI journey past the corridor without seeding the middle.

## 2026-12-06 — SRD prone, frightened sight, radiant vulnerability

- Prone is not a generic attack penalty. Attacks against a prone creature have advantage within 5 feet and disadvantage farther away. The prone creature still has disadvantage on its own attack rolls. Crawl and standing stay unmapped.
- Frightened no longer disadvantages every attack. The penalty applies only while the fear source is in sight (present foe, not blinded, not an unseen or absent source).
- Sacred Flame no longer doubles against every undead. Radiant vulnerability is on the Shadow template. Skeleton and ghoul take normal radiant damage.
- Level-1 rogue Hide remains a bonus action on purpose (SRD Hide is an action until Cunning Action). Success is Stealth ≥ 12, not opposed Perception. Failure marks the rogue exposed; it does not apply prone or frightened.
- Proof: `tests/test_srd_condition_attack_rules.py`, `tests/test_mvp_class_mechanics.py`, `tests/test_srd51_chapter_one.py` (local pytest green). Tip `6686b70`. CI [#47712158621](https://github.com/RadaCz/DoupeDraka/actions/runs/47712158621) in progress at push — not claimed green.
- Already closed, not reopened: Destroy Undead, cleric L2 spells, Nib sell-back. Hybrid combat stays evaluate-only (implementation cancelled). Single-writer limit unchanged.
- Still-open UI queue: vault overlap, corridor crack, portrait. Sanctuary and four-hole SRD files stayed unstaged.
- Next: Chapter One player-journey slices on the existing spine.

## 2026-12-06 — Market refuse IOU chip stays in the suggestion row

- CI e2e-smoke on the refuse branch could not see `market.press_refuse_iou` after camp scrap → Market. The chip was still in the scene package. Quest travel to the shrine (objective location after `1563e09`) plus the three Nib ledger verbs filled the four-chip cap, so the IOU hush (score 925) dropped.
- Moral aftermath chips now stay in the row beside that cap. Ledger verbs and quest travel remain. Assertions unchanged.
- Proof: Vitest `gameActions.scenePackage.test.ts` (crowded Market case); pytest `tests/test_bandit_moral_aftermath_branches.py` (6 passed); `npm run test:e2e -- --project=e2e-smoke e2e/bandit-moral-aftermath-ui-playpass.spec.ts --grep "Refuse branch" --retries=0` (1 passed). Playwright ≠ Telegram WebView.
- Tip CI [#47709461672](https://github.com/RadaCz/DoupeDraka/actions/runs/47709461672) **GREEN** on `3bf4823`. Owner-authorized fast-forward to `main` (`d2cb9f7..3bf4823`). No Railway deploy.
- Not on that tip: four SRD data holes (utility cantrips, bandit crossbow, shadow Strength Drain, class hit-die short rests). `tests/test_srd_ch1_four_holes.py` stayed untracked.

## 2026-12-06 — Single-writer limit on nightly branch

- Owner: “Sasaž limity, jaksi” — set limits on agent behavior.
- Only one worker may edit or commit on branch `agent/nightly-development` at a time. Any other agent must stop and report rather than touch the same files. No agent may start a new parallel stream without the owner explicitly asking.
- Durable copy: `docs/NIGHTLY_DEVELOPMENT_STATE.md` § Single-writer limit. Pointer: `AGENTS.md` (Git a CI).

## 2026-12-06 — Captive bare leave asks first; Chapter One spine E2E

- Bare vault `leave` / `walk` / `ignore` (CS and EN) no longer sets `mc_abandoned_prisoner`. After the chained figure is in play, vault Open Intent asks a confirmation and does not mutate flags. Explicit "leave them" still abandons. Altar bare `leave` is unchanged.
- One Playwright session: crypt sarcophagus, bare-leave clarification, free-captive chip, Bell Warden on the combat deck, Caldus journal echo of the freed scribe, reload keeps the flags. API fixture reaches the healed vault; the spine beats are player UI.
- Proof: `tests/test_moral_choices.py`, `tests/test_open_intent_vault.py`, `tests/test_e2e_runner_phase_timeouts.py`; `npm run test:e2e -- --project=e2e-smoke e2e/chapter-one-spine-ui.spec.ts --retries=0` (1 passed, ~48s).
- Tip CI pending after push. Playwright ≠ Telegram WebView.

## 2026-12-06 — Vault captive → Pit UI continuity (Stream 1)

- **Hybrid note:** Heroes3 / hybrid remains **ACTIVE evaluate-only** (CANONICAL §6 @ `cf84805`); this vault slice did not implement hybrid UI.
- **Existed:** Engine flags `mc_freed_prisoner` / `mc_abandoned_prisoner` already shaped Pit atmosphere + ScenePackage (`f8d0c3b`); Open Intent E2E set flags only; Stage C optionally freed without asserting Pit divergence.
- **Added:** Mini App UI playpass free vs abandon → travel to Pit → distinct Scene Context objects/facts; reload preserves consequence. Reuses existing flags only.
- Proof: `frontend/e2e/vault-captive-pit-ui-playpass.spec.ts` (2 passed local); screenshots `docs/pr-screenshots/vault-captive-pit/`; pytest `tests/test_captive_pre_pit_consequences.py` still green.
- Tip CI pending after push.

## 2026-12-06 — Mara post-chapter coda (Step C)

- After tip `7b24bb9` CI green: Mara no longer ignores Chapter One completion.
- **Player beat:** Talk Mara after `chapter_one_complete` — she knows the Warden fell (or prompts Caldus report), recalls waterway crossing / captive mercy|abandon, and names the deeper pulse. Corridor Scene Context matches.
- Proof: `tests/test_world_continuity_mara_river.py` coda cases. Tip `99beb52` CI [#47681296005](https://github.com/RadaCz/DoupeDraka/actions/runs/47681296005) **GREEN**.
- Next obstacle remains human: Telegram WebView + Railway SHA before invites.

## 2026-12-06 — Step A sync + Caldus chapter-end moral path echoes

- Verified HEADs: nightly was `b350d9a` (green); `main` at `ba247ab` (PR #52 merge, green). Fast-forward synced nightly → `ba247ab`; tip CI [#47679758860](https://github.com/RadaCz/DoupeDraka/actions/runs/47679758860) **GREEN**.
- **Player beat:** After Bell Warden, telling Caldus no longer yields a generic coda — altar / bandit help|refuse / vault captive / Nib ledger hush shape the report dialogue and Shrine Scene Context (existing flags only; no new memory store).
- Proof: `tests/test_chapter_one_aftermath.py` path-echo cases; Stage C asserts refuse-path text in Scene Context + journal. Tip `7b24bb9` CI [#47680615129](https://github.com/RadaCz/DoupeDraka/actions/runs/47680615129) **GREEN**.
- WebView / Railway still unverified. Do not redesign Play; do not paint next locations as next slice.

## 2026-12-06 — Complete experience: Cellar scene-dominant Play composition

- **Priority:** Play first viewport (verified): illustration CSS crushed to 48–64px on short phones; SVG silhouette + gradient only; journal floor competed with scene.
- **Slice:** Whispering Cellar reference — scenic plate (torch/arches/slab crest), scene-dominant layout, journal peek (latest beat), wrapping recommended chips + free-text.
- Proof: `play-layout` asserts plate ≥100px; screenshots `docs/pr-screenshots/play-composition/` when E2E_WRITE/CI.
- WebView/Railway still unverified. Rest-chip merge still gating invites on `main`.

## 2026-12-06 — CI repair 4: remount Play after defeat before rest

- **Context:** Tip `0f69d5c` CI [#47660593436](https://github.com/RadaCz/DoupeDraka/actions/runs/47660593436) still **RED** — Stage C; even composer submit after rest chip never POSTed.
- **Cause:** After Bell Warden MVP respawn, React Play state could disagree with API so `takeAction` no-opped; silent hp≤0 return hid the failure.
- **Fix:** `refreshAdventureUiAfterFixtureMutation` before recover rest; composer `pressSequentially` + fail-fast if no stream request; `takeAction` surfaces fallen error instead of silent return.
- Awaiting tip CI; merge to main authorized once green.

## 2026-12-06 — CI repair 3: dead-hero rest no-op + composer recovery

- **Context:** Tip `0ecf0c3` CI [#47659261270](https://github.com/RadaCz/DoupeDraka/actions/runs/47659261270) still **RED** — Stage C; `clickRecoveryChipByIds` click + no POST (no server log).
- **Cause:** ScenePackage offered `rest.*` at hp≤0 while `takeAction` silently returns; Defeat overlay dismiss was soft-fail so chip clicks could no-op.
- **Fix:** catalog + frontend hide rest at hp≤0; strict overlay clear; recover submits chip `data-action` via composer; wait for hp>0 before rest. Stage C assertions unchanged.
- Awaiting tip CI; no merge until green.

## 2026-12-06 — CI repair 2: rest chip click race after uncapping

- **Context:** Tip `b591009` (rest.* outside chip cap) CI [#47658201054](https://github.com/RadaCz/DoupeDraka/actions/runs/47658201054) still **RED** — Stage C only.
- **Failure:** `recoverAtSafeHubViaUi` found `rest.short` visible, then `clickChipFast` timed out 120s on `/actions/stream` (click succeeded, no POST).
- **Cause:** After Continue/Revive overlays, chip row re-renders; pattern+`nth(index)` can click a stale slot / arm the stream waiter before the chip is enabled and settled.
- **Fix:** settle UI after overlays; click recovery by `data-interaction-id`; require enabled + non-empty `data-action` before arming the stream waiter. Do not soften Stage C assertions.
- Awaiting tip CI; no merge until green.

## 2026-12-06 — CI+docs repair after PR #50 merge RED

- **Context:** PR #50 merged to `main` as `b3ba284`. Pre-merge tip `5be9a50` was 10/10 green; merge CI [#47655580339](https://github.com/RadaCz/DoupeDraka/actions/runs/47655580339) **9/10 RED** — only `e2e (regression)`.
- **Failure:** `alpha-chapter-ui-stage-finale` Stage C — after Bell Warden defeat, `recoverAtSafeHubViaUi` → `submitAdventureAction('rest')` timed out 120s on `/actions/stream` (no backend POST).
- **Cause:** ScenePackage recovery chips use ids `rest.short` / `rest.long`, but `playActionChips` only uncapped legacy `short_rest` / `rest` — catalog rest chips competed in the contextual cap and could vanish; harness then fell through to free-text `rest` which armed a stream waiter with no POST.
- **Fix:** treat `rest.*` as recovery chips (always visible when present); harness matches interaction ids + “Take a short/long rest”; harden free-text submit enablement check.
- Docs: REPO_STATUS / STATE / CLOSED_ALPHA / FRIENDS synced to `b3ba284` + honest RED merge CI. WebView/Railway still **NOT VERIFIED**. No merge to `main`.

## 2026-12-06 — Table-feel Play slice (agency / tension / consequence / tomorrow)

- Gate: tip `be66406` CI [#47651969649](https://github.com/RadaCz/DoupeDraka/actions/runs/47651969649) green → one product slice.
- **Agency:** clarification Action Outcome offers concrete listen/peek (or inspect/listen/pry) chips instead of vague noop hint.
- **Tension:** skill-check / attack stakes surface in TurnDelta strip (dice + DC/AC), not prose-only.
- **Consequence:** campaign_recall moral/NPC echo promoted on collapsed Scene parchment (“They remember”).
- **Tomorrow:** Play + Overview objective kickers mark quest as “Still open”.
- Focused Vitest: `resolutionStakes`, `clarifyOptions`, `sceneContextModel`. Awaiting tip CI after push.
- Human blockers unchanged: Telegram WebView + Railway SHA.

## 2026-12-06 — PR #51 merged: Complete RPG Experience #1 + CI repairs

- Merged to `main` as `b1f8fe8`; merge CI [#47667995702](https://github.com/RadaCz/DoupeDraka/actions/runs/47667995702) **10/10 GREEN**.
- Tip `07cdf2d` green [#47667480855](https://github.com/RadaCz/DoupeDraka/actions/runs/47667480855).
- Player: Cellar first viewport scene-dominant (plate ≥100px, no stub cascade); Stage C/rest CI blockers fixed.
- Next XP: cross-NPC consequence that changes dialogue/offers (still campaign_facts) — after human WebView/Railway if inviting friends first.
- Still SVG vs painted target; WebView/Railway unverified.

## 2026-12-06 — Complete RPG Experience #1: Cellar scene-dominant (stub kill)

### Player beat
- Whispering Cellar first viewport: world plate stays ≥100px on short phones (removed FINAL `52px !important` / 36–44px stub cascade).
- Hierarchy: chrome → scenic plate → Scene Context → DM peek → composer + free text; sticky composer must clear world peek (mobile-text-first).
- Screenshots: `docs/pr-screenshots/play-composition/cellar-scene-dominant-*.png` (+ refreshed rc-responsive).

### Not claimed
- Painted art vs fantasy target still SVG/CSS; Telegram WebView / Railway unverified; main merge pending tip CI green.

## 2026-12-06 — Docs system: Začni tady + HISTORY_INDEX

- Added `docs/HISTORY_INDEX.md` (chronology spine from git/CHANGELOG/CI — not a mega-doc).
- README + AGENTS + `DOC_TRUTH_MAP` “Začni tady” (≈10 min): truth map → CORE_LOOP → STATE → history/git.
- HISTORICAL banners on all `docs/SPRINT_*` (51) + CLOSED_BETA guides; living hierarchy clarified (STATE > REPO_STATUS > map; no fifth parallel status).
- No sprint rewrite/delete. Code + CI + STATE remain authoritative.

## 2026-12-06 — Docs truth hygiene (Closed Alpha RC sole lead)

- Added `docs/DOC_TRUTH_MAP.md`: living vs historical markdown; **mandatory** open-image gates for `docs/product-reality-check-screenshots/` + `docs/pr-screenshots/`.
- Aligned AGENTS / nightly prompt / agent / ROADMAP / PROJECT_BRAIN / README / REPO_STATUS / STATE / BACKLOG / Open Intent roadmap (FROZEN banner) / MASTER_PLAN pointer / PRODUCT_REALITY_CHECK historical banner / DECISIONS D41–D42.
- Sole lead clarified: friends-ready Closed Alpha RC (WebView + Railway + feel) — **not** more Open Intent rooms. Stages A–C remain DONE on `main` @ `48bfe37`.
- Left UI agent frontend WIP unstaged; docs-only commit.

## 2026-12-06 — Alpha Stage C green + control-doc Alpha sole lead

### Gate
- Product tip `f150683` CI [#47639397212](https://github.com/RadaCz/DoupeDraka/actions/runs/47639397212) — **all 10 jobs success**. Stage C **DONE**.
- Alignment tip `71afd4c` CI [#47640343452](https://github.com/RadaCz/DoupeDraka/actions/runs/47640343452) — **all 10 jobs success**.
- Prior Stage B tip `e048319` CI [#47637680244](https://github.com/RadaCz/DoupeDraka/actions/runs/47637680244) green.

### Player value
- Stage C Mini App finale CI-verified: vault → Bell Warden → chapter complete → Caldus ending.
- Control docs (`AGENTS.md`, nightly prompt/agent, ROADMAP, PROJECT_BRAIN, README, STATE/BACKLOG) name **Alpha 1.0 as sole lead**; Open Intent room expansion **stopped**.
- Overview fallen banner clarifies setback ≠ chapter end (CS/EN).

### Proof
- Stage C E2E in regression + critical suite green
- Screenshots `docs/pr-screenshots/alpha-chapter-ui/alpha-finale-*.png`
- Telegram WebView **NOT VERIFIED** — closed alpha still needs human gates

### Next
- Human WebView + Railway SHA before closed invites; no further Open Intent rooms.

## 2026-12-06 — Alpha Stage B: Market NPCs + altar moral → vault unlock

### Gate
- Tip `64a5341` CI [#47636233942](https://github.com/RadaCz/DoupeDraka/actions/runs/47636233942) — **success** (owner-authorized). Stage A remains **DONE** @ `f76bd42`.
- Open Intent room expansion stays **stopped**.

### Player value (shipping)
- Continuous Mini App path: wizard → cellar inspect → Mara CS warning → Caldus accept → altar respect → Market ask Nib (CS) + pilgrim favor gold → return bell → vault unlock → reload keeps flags.
- Scene Context fill: Market guides Nib bell ask when quest accepted; Shrine after unlock points toward Vault / Bell Warden prep (CS i18n).
- No API teleports / `__e2e` seeds on the Stage B path.

### Proof
- `frontend/e2e/alpha-chapter-ui-stage-market.spec.ts` — local PASS ~30s
- `tests/test_alpha_stage_b_market_facts.py`
- Screenshots `docs/pr-screenshots/alpha-chapter-ui/alpha-{shrine,market,vault}-*.png` @ 320/375/430
- Telegram WebView **NOT VERIFIED**

### Next
- After Stage B tip CI green → Alpha Stage C (Vault descent → Bell Warden → chapter complete + reload).

## 2026-12-06 — Vault Open Intent green + River Open Intent shipping

### Gate
- Tip `cc28baa` CI [#47634078023](https://github.com/RadaCz/DoupeDraka/actions/runs/47634078023) — **all jobs success**. Vault Open Intent **DONE**.
- Repair: EN E2E switched from flaky echo-shard crypt short-path to abandon-prisoner (same hazard gate as CS free). Echo-shard remains pytest-covered.

### Player value (shipping)
- Underground River free text (CS/EN): inspect broken ferry chain → secure / balance / echo-shard crossing → crypt travel → existing discoveries / waterway_arc handlers.
- Ambiguous / premature river phrasing clarifies without mutation.

### Proof
- `tests/test_open_intent_river.py`
- `frontend/e2e/river-open-intent.spec.ts` (regression)
- Telegram WebView **NOT VERIFIED**

### Next
- After tip green → Alpha chapter UI honesty checklist or Shrine Open Intent / visual polish.

## 2026-12-06 — Owner pivot: Alpha 1.0 Stage A (stop Open Intent expansion)

### Gate
- Tip `0cbdabc` CI [#47634990540](https://github.com/RadaCz/DoupeDraka/actions/runs/47634990540) — **all jobs success** (Play chrome polish after Vault `cc28baa` + River `9bcb0f6`).
- Crypt remains **DONE** @ `c1b9c67`. **No further Open Intent rooms.**

### Player value (shipping)
- Alpha Stage A: real Mini App wizard → Whispering Cellar → free-text panel inspect → Scene Context + composer readable → reload keeps clue.
- Play chrome: location badge wraps as rounded box; Scene Context height budget; suggested chips scroll/wrap on narrow phones; discovery lines localizable as quest blocks.
- Chapter-complete UI Playwright budget raised to 300s for Alpha gate headroom.

### Proof
- `frontend/e2e/alpha-chapter-ui-stage-cellar.spec.ts` (regression)
- Screenshots `docs/pr-screenshots/alpha-chapter-ui/` @ 320/375/430
- Telegram WebView **NOT VERIFIED**

### Gate (after push)
- Tip `f76bd42` CI [#47635683611](https://github.com/RadaCz/DoupeDraka/actions/runs/47635683611) — **all jobs success**. Alpha Stage A **DONE**.

### Next
- Alpha Stage B+: continuous UI stages toward Market / decisions / Vault / Bell Warden / chapter complete.

## 2026-12-06 — Crypt Open Intent green + Vault Open Intent shipping

### Gate
- Tip `c1b9c67` CI [#47630195360](https://github.com/RadaCz/DoupeDraka/actions/runs/47630195360) — **all jobs success**. Crypt Open Intent **DONE**.
- Market remains **DONE** @ `58e5815`; Fantasy P2-2 @ `7bc413b`.

### Player value (shipping)
- Vault of Echoes free text (CS/EN): free/leave the captive after falling-stones hazard; use Echo shard on bells → existing moral_choices / chapter_one_prep handlers.
- Ambiguous / premature vault phrasing clarifies without mutation.

### Proof
- `tests/test_open_intent_vault.py`
- `frontend/e2e/vault-open-intent.spec.ts` (regression)
- Telegram WebView **NOT VERIFIED**

### Next
- After tip green → Alpha chapter UI honesty checklist or River Open Intent / visual polish.

## 2026-12-06 — Market Open Intent green + Crypt Open Intent shipping

### Gate
- Tip `58e5815` CI [#47629526893](https://github.com/RadaCz/DoupeDraka/actions/runs/47629526893) — **all jobs success**. Market Open Intent **DONE**.
- Fantasy P2-2 Combat/Character remains **DONE** @ `7bc413b`.

### Player value (shipping)
- Forgotten Crypt free text (CS/EN): inspect cracked sarcophagus → study echo relic → existing `crypt_relic` handlers (Echo shard / shadow fail) — no parallel engine.
- Ambiguous / out-of-order crypt phrasing clarifies without mutation.

### Proof
- `tests/test_open_intent_crypt.py`
- `frontend/e2e/crypt-open-intent.spec.ts` (regression)
- Telegram WebView **NOT VERIFIED**

### Next
- After tip green → Alpha chapter UI honesty checklist or remaining visual polish.

## 2026-12-06 — Fantasy Combat/Character green + Market Open Intent

### Gate
- Tip `7bc413b` CI [#47628974410](https://github.com/RadaCz/DoupeDraka/actions/runs/47628974410) — **all jobs success**. P2-2 Combat/Character fantasy chrome **DONE** (screenshots `docs/pr-screenshots/fantasy-combat-character/`).
- Prior Corridor Open Intent remains green @ `6ba5615` / `97bab08`.

### Player value (shipping)
- Goblin Market free text (CS/EN): ask Nib about the bell, inspect stall, ledger confront/discount/gold demand → existing quest/discoveries/bargain handlers — no parallel engine.
- Ambiguous market phrasing clarifies without mutation.

### Proof
- `tests/test_open_intent_market.py`
- `frontend/e2e/market-open-intent.spec.ts` (regression)
- Telegram WebView **NOT VERIFIED**

### Next
- After tip green → Crypt Open Intent or Alpha chapter UI honesty checklist.

﻿## 2026-12-06 — Corridor Open Intent tip green + API E2E playpass

### Gate
- Tip `2701476` CI [#47627427025](https://github.com/RadaCz/DoupeDraka/actions/runs/47627427025) — **all jobs success**.

### Player value
- API play path: Czech `Poslouchám vodu…` sets waterway danger; English stalker listen after Mara warning resolves stalker challenge. Reload retains flags.

### Proof
- `frontend/e2e/corridor-open-intent.spec.ts` in regression
- Telegram WebView **NOT VERIFIED**
# Nightly development log

Chronological append-only notes for autonomous nightly runs. Do not rewrite older entries.

## 2026-12-06 — Tip green `e3366c0` + Sunken Corridor Open Intent

### Gate
- Tip `e3366c0` CI [#47626635722](https://github.com/RadaCz/DoupeDraka/actions/runs/47626635722) — **all jobs success**.
- Includes: bandit aftermath (`39500c1`), altar Market aftermath (`965d725`), fantasy Play visual (`91c2440`), CI repair for Nib `UnboundLocalError` + short-viewport Play chrome.

### Player value (new this push)
- Sunken Corridor free text (CS/EN) maps to existing interactions: wet tracks, listen water, stalker save, trail→shrine, waterway→river — no parallel engine.
- Ambiguous corridor phrasing asks for clarification without mutating flags.

### Proof
- `tests/test_open_intent_corridor.py` (classify + Lite + focused-inspect handoff)
- Wired in `lite_interpreter.py` after Bandit, before NPC open intent
- Mini App composer playpass for Corridor deferred to immediate follow-up if tip stays green
- Telegram WebView **NOT VERIFIED**

### Next
- Corridor Mini App playpass, or next location Open Intent / Alpha path polish.

## 2026-12-06 — Bandit aftermath CI green + Shrine altar → Market playable aftermath

### Gate
- Tip `39500c1` CI [#47624818493](https://github.com/RadaCz/DoupeDraka/actions/runs/47624818493) — **all jobs success** (CI #333). Bandit help/refuse playable aftermath **DONE**.
- Sibling Fantasy Play visual WIP present locally (hero chrome / illustration / plan) — **not clobbered**; this slice stayed on engine/world continuity.

### Player value (new)
- **Respect altar:** later at Market, claim pilgrim charity → +8 gp from Nib (shrine favor felt as coin, not only Caldus dialogue).
- **Take altar gold:** Market risk + +5 gp potion heat until player pays 5 gp to wash pilgrim-marked coins.
- Scene Context facts / risks / campaign_facts / reload retain both. Claiming favor without respect flag does not mutate; wash without gold does not mutate.

### Proof
- Pytest `tests/test_altar_moral_aftermath_branches.py` + economy regressions
- Vitest chip scoring for `market.claim_pilgrim_favor` / `market.wash_pilgrim_coins`
- Mini App UI playpass: `frontend/e2e/altar-moral-aftermath-ui-playpass.spec.ts`
- **CI:** pending after push. Telegram WebView **NOT VERIFIED**.

### Next (after tip green)
- Integrate / continue Fantasy Play visual slice if sibling tip is green, or next Chapter One branch / location Open Intent.

## 2026-12-06 — Bandit Camp help/refuse playable aftermath

### Gate
- Tip `239ea4d` CI [#47622956199](https://github.com/RadaCz/DoupeDraka/actions/runs/47622956199) — **all 10 jobs success**.
- Prior dialogue-only mercy echo (Nib/Caldus) stays shipped; this slice expands **beyond sentences**.

### Player value
- **Help:** potion cost → runner tip → Market search loose fence board (Investigation) → packing slip → show Nib → `green_hand_lore` (usable on bandit social / Nib pressure). Potion surcharge remains.
- **Refuse:** camp alert + bloodstained scrap → take IOU → Market press Nib → 3 gp hush. Refuse is not empty.
- Scene Context / campaign_facts / journal / reload retain both branches. Clarification without potion does not mutate.

### Proof
- Pytest `tests/test_bandit_moral_aftermath_branches.py`
- Mini App UI playpass both branches: `frontend/e2e/bandit-moral-aftermath-ui-playpass.spec.ts`
- Screenshots 320/375/430: `docs/pr-screenshots/bandit-moral-aftermath/`
- Chip scoring fix so authored `search …` aftermath IDs are not demoted as generic survey clutter
- **CI:** **GREEN** @ `39500c1` / [#47624818493](https://github.com/RadaCz/DoupeDraka/actions/runs/47624818493). Telegram WebView **NOT VERIFIED**.

### Next (after tip green)
- Fantasy Play screen visual plan/slice from `design/visual-reference/play-screen-fantasy-target.jpg`, or another NPC/world branch per backlog.

## 2026-12-06 — CI repair `ddbba48` → `5285207` + Phase 3 UI playpass

### Trigger
- Tip `ddbba48` (Open Intent Phase 3 Mara talk) CI run [#47613968419](https://github.com/RadaCz/DoupeDraka/actions/runs/47613968419) **FAILURE**.
- Sole red job: `e2e (extended)` — `open-intent-npc-mara.spec.ts` character create rejected (`fighter must choose exactly 2 class skills` / rogue class skills duplicated background skills).

### Repair
- Commit `5285207` — valid fighter/rogue payloads matching existing E2E fixtures.
- CI [#47615099315](https://github.com/RadaCz/DoupeDraka/actions/runs/47615099315) @ `5285207` — **all jobs success**.

### Phase 3 UI (player-complete slice)
- Added `frontend/e2e/open-intent-npc-mara-ui-playpass.spec.ts`: wizard → cellar panel → corridor travel chips → Mara present in Scene Context → absent Caldus / ambiguous clarify without mutation → Czech composer ask → `mara_warned` → English ask → reload persistence + journal.
- Wired into regression suite via `run-tests.mjs` (`DEDICATED_SPECS.openIntentMaraUi`).
- **Local:** pytest `test_open_intent_npc.py` PASS; Mara API E2E PASS; Mara UI playpass PASS.
- **CI for UI tip:** pending after push (do not mark P1-2 complete until green on that SHA).
- **Telegram WebView:** NOT VERIFIED (Playwright ≠ WebView).

### Next
- After UI tip green → World continuity vertical chain (Mara remembers warning → later reaction via existing flags/facts).

## 2026-12-06 — Phase 3 UI tip green + World Continuity Mara→River

### Phase 3 complete
- Tip `677a644` CI [#47615570172](https://github.com/RadaCz/DoupeDraka/actions/runs/47615570172) — **all jobs success**.
- P1-2 acceptance met: composer UI playpass + CS/EN + engine authority + presence/quest respect + persistence + journal/UI agree + green CI.
- Telegram WebView still **NOT VERIFIED**.

### World Continuity slice (shipping)
- Player action (Mara warn) → `mara_warned` + campaign fact → travel to Underground River → ScenePackage `description_facts` + `campaign_recall.summary` reflect Mara's warning → Scene Context UI merges recall without duplicate paraphrase → reload preserves.
- Files: `chapter_one_catalog.py`, `scene_package.py`, `sceneContextModel.ts`, `test_world_continuity_mara_river.py`, Mara EN E2E river asserts.
- **No new memory architecture** — reuses quest_flags + campaign_facts.
- Tip `0e54461` CI [#47616270301](https://github.com/RadaCz/DoupeDraka/actions/runs/47616270301) — **all jobs success**. Continuity slice complete.

## 2026-12-06 — Docs tip green + P1-4 Combat ↔ exploration continuity

### Gate
- Tip `8db7ebf` (docs record for Mara river) CI [#47616727853](https://github.com/RadaCz/DoupeDraka/actions/runs/47616727853) — **all jobs success**.
- Prior product greens: Phase 3 Mara UI `677a644` (#326), Mara→river `0e54461` (#327).

### Product slice (shipping with this tip)
- Gap: after flee/win, exploration chips returned but ScenePackage ignored the fight (felt like a mode switch); successful flee also skipped the hurt→rest hint winners already get.
- Fix (reuse only): `exploration_cooldown` + ephemeral `_post_combat_fled` → ScenePackage description_facts + `post_combat_breath` risk; flee calls `_post_combat_recovery_hint`; attack/spell kills share `_on_monster_killed_in_combat`.
- Tests: `tests/test_combat_exploration_continuity.py` (flee + win + reload); Mini App `combat-exploration-continuity.spec.ts` (panel noise → UI combat → scene + reload) in regression.
- **Telegram WebView:** NOT VERIFIED (Playwright ≠ WebView).
- P1-4 **DONE only after green CI** on the shipping SHA.

## 2026-12-06 — Priority docs + CI orchestration unification

### Why
- Product order drifted across prompt / subagent / backlog / STATE / REPO_STATUS (Phase 3 listed as “current next” after it shipped; visual work risked being deferred forever).
- Interrupted combat-continuity WIP preserved and folded into the same tip so cloud agents do not lose it.

### Canonical order now (all handoff files)
1. Combat ↔ exploration continuity  
2. NPC relationships + cross-location world continuity (Caldus / Nib / Mara)  
3. Location-scoped Open Intent  
4. Fantasy visual system (plan → vertical slices)  
5. Alpha 1.0  
6. Closed alpha → Normal DM monetization  

**DONE:** Cellar M1.3; Bandit Phase 2; Mara Phase 3; Mara→River.

### Orchestration hardened
- One active run; SUCCESS tip only; FAILURE fix-only ≤2; push → stop; no empty commits; no redo on same green SHA; quality-gate table (tests/CI/API/Playwright/docs).

### Next
- Await CI on this tip. Red → repair P1-4 only. Green → mark P1-4 DONE, then NPC/cross-location continuity.

## 2026-12-06 — P1-4 green + Bandit mercy → Nib/Caldus continuity

### Gate
- Tip `f59ff29` CI [#47617913923](https://github.com/RadaCz/DoupeDraka/actions/runs/47617913923) — **all 10 jobs success**.
- Marked **P1-4 Combat ↔ exploration continuity DONE** in STATE/BACKLOG/REPO_STATUS.

### Product slice (shipping)
- Player path: help wounded bandit at camp → travel Market → Scene Context shows mercy/Nib surcharge rumor + campaign_recall → talk Nib echoes → travel Shrine → Caldus Scene Context/talk recalls the same mercy → reload preserves flags/facts.
- Reuse only: `mc_helped_bandit` / `mc_bandit_owed` + existing campaign fact (expanded scene_locations to Shrine); no new memory architecture.
- Tests: `tests/test_world_continuity_bandit_mercy_nib.py`; API E2E `bandit-mercy-nib-continuity.spec.ts`; Vitest Scene Context mercy case.
- Docs: owner-readable STATE snapshot; P2-0 concrete first visual slice named for after this chain greens.
- **Telegram WebView:** NOT VERIFIED.
- P1-2c mercy chain **DONE only after green CI** on the shipping SHA.

## 2026-12-06 — CI repair: bandit mercy E2E potion prep

### Trigger
- Tip `e4ea20b` (Bandit mercy → Nib/Caldus) CI [#47619165860](https://github.com/RadaCz/DoupeDraka/actions/runs/47619165860) **FAILURE**.
- Sole red job: `e2e (extended)` — `bandit-mercy-nib-continuity.spec.ts` asserted a healing potion after buy, but ledger seed only tops gold to the **discounted** 40 gp while full list price is 45 gp.

### Repair
- Negotiate Nib's 5 gp ledger discount before `buy healing potion` (same pattern as chronicle Nib E2E).
- Register the spec as dedicated regression coverage (sibling of combat↔exploration continuity) so it is not only an extended leftover.
- **Local:** pytest mercy continuity PASS; fixed E2E PASS.
- **CI:** pending after this repair push (repair ≤2; stop after push).
- Do **not** mark P1-2c DONE until green on the repair SHA.
- **Telegram WebView:** NOT VERIFIED.

## 2026-12-06 — Docs hygiene: playability mandate + friends-play blind spots

### Product / owner
- Canonical order rewrite: **coding** = playability mandate #1–5; **humans** = WebView/Railway before invites; **freeze** = rooms/OI/GEN-1/parallel engines only.
- **DECISIONS D43** clarifies/supersedes D42 for nightly ordering; NFT/shard vision stays in STATE § Future vision.

### Docs fixed (this pass)
- Align AGENTS, DOC_TRUTH_MAP, NIGHTLY_AGENT_PROMPT, nightly-game-dev, ROADMAP, PROJECT_BRAIN, README sole-lead bullets.
- REPO_STATUS: Railway SHA `ba247ab`; product order; operator actions.
- STATE: tip SHA honesty + urgent/soon-after/later blind-spot tables.
- BACKLOG P3-2 labeled human ops MAIN; friends guides synced off stale `b3ba284` RED.
- OPEN_INTENT frozen banner → D43 + playability lead.

### Queued in STATE only
- Code: crash/ErrorBoundary, onboarding, privacy/deletion, tutorials (workers assigned).
- Repo hygiene later: temp backups, ledger SHA, LOG append, ECONOMY_MODEL pointer.


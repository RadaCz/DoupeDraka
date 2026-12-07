# Game design — Doupě Draka (Roll&Die)

**This is the first document any agent reads.** Before code, docs, tasks, or any other instruction, read this file in full. That step is mandatory. Skipping it is a process failure, and review should catch it.

It does not replace code, CI, or [`docs/NIGHTLY_DEVELOPMENT_STATE.md`](../docs/NIGHTLY_DEVELOPMENT_STATE.md). If this file and the code disagree, believe the code, then fix this file.

Shorter briefs that still drive a slice: [`chapter-1-requirements.md`](chapter-1-requirements.md), [`chapter-1-integrated-pass.md`](chapter-1-integrated-pass.md).  
Player loop one-pager: [`docs/CORE_LOOP.md`](../docs/CORE_LOOP.md). Chronology spine: [`docs/HISTORY_INDEX.md`](../docs/HISTORY_INDEX.md).

Written 2026-12-07 from the repo’s living docs, `design/`, `docs/`, `AGENTS.md`, the pinned SRD tree, and the agent transcripts for this project (compaction indexes and the overnight Chapter One chain). History below is what those records actually say. It is not a reconstructed sprint novel.

---

## Vision / north star

A player opens a Telegram Mini App because they want another adventure, not another AI feature.

They stand in a real place, act in their own Czech or English, and the engine — not the narrator — changes hit points, gold, inventory, quests, rolls, and the world. When they come back, that world is still true.

The north star, from the core-loop brief: *I played a dungeon, my words mattered, the dice were real, and when I came back my hero was still there.*

The competitive bet is not a longer spell list, a bigger map, or more prose. It is one chapter that becomes a different game because of what the player spent, spared, refused, and carried out. Two stories sit on top of each other: a story someone wrote, and a story that emerges from play. The second one is the product.

---

## Complete Player Experience mode

**Ship finished player stages, not microfeatures.** Keep the product vision; change how we ship. Do not throw away the Mini App, engine, craft path, Stages A–C, or the Reed craft→story chain. Stop treating “another Caldus sentence / pack button / spell” as progress. Progress = a finished player stage with real consequences and a UI-through-engine proof.

**One product line:** finishing Chapter One. Larger coherent stages. No microfeature commit stream. No system expansion unless this chapter needs it. Primary proof = a real Mini App path from create to chapter end. CI stays a safety gate (exact SHA). Success = playability and return, not commit count.

**Competitive bar:** same chapter, different outcomes — captive, bandits, craft investment — so players tell each other what happened. Not “eight more spells.”

### Five conditions every stage must state before work starts

1. **Player value** — what the player newly experiences
2. **Integration** — which existing systems cooperate (reuse; do not invent a parallel chapter/consequence/E2E framework)
3. **Consequences** — what actually changes in world state (mechanical: flags, inventory, combat options — not only NPC prose)
4. **Proof** — full path through UI + engine + persistence. Primary journey e2e must not API-seed story state, inventory, materials, or quest flags (auth + read-only verify OK). Supporting unit/e2e stay; they do not replace the primary path.
5. **Quality** — interesting decision vs technical checkbox

### Architectural recurrence

The **second** independent occurrence of the same defect type triggers a shared-cause check. Do not wait for five local patches. That does not auto-refactor — it requires verifying whether the fix belongs one layer up (scene close, shared beat, resolver), then the smallest correct repair.

### Forbidden while Phase 1 is open

- More catalog spells; Sanctuary while unpinned
- More NPC variants whose only job is commenting on the enchanted weapon
- More isolated tests without the main journey
- New locations / further Open Intent rooms
- Combat engine rewrite / second combat UI / GEN-1 / second memory or action engine
- Docs-only sprint; big UI redesign before the experience is clear
- Lowering vault or Warden gates; inventing green loot drops; spending the Echo shard on craft

### Phase 1 stages (only active product work)

| Stage | Done when |
|-------|-----------|
| **A — Unify the Rogue journey** | Fresh Rogue via UI; reagents via gameplay; imbue; weapon used in a later fight; story spine; **engine `chapter_one_complete`** (no substitute ending); Caldus report matches real state; reload keeps inventory, craft, and decision residue. If the legitimate spine cannot finish under existing gates, stop and report the concrete blocker — do not invent a fake ending. |
| **B — Consequences** | One moral fork + craft change later options/state on that same playthrough (mechanical, not only text). |
| **C — Finish and resume** | Path asserts chapter end + reload consistency; STATE/GDD tip honesty. |
| **Human playtest** | After Stage C: 2–3 non-developers, unguided — where they stall, whether they invent solutions, whether consequences read, whether they want to continue. Required before calling the product foundation done; runs **in parallel** with Phase 2 coding and does **not** block it. |

Phases 2–5 (class styles, Open Intent depth, combat feel, fantasy presentation) proceed after Phase 1 Stage C. Owner authorized Phase 2 while playtest runs in parallel.

---

## Development principles

These are lessons from work that already happened, written as rules. They override older “one commit, then wait” habits in nightly prompts when the two conflict. `AGENTS.md` and [`chapter-1-integrated-pass.md`](chapter-1-integrated-pass.md) carry the same locks.

1. **The playable chapter is the only product line.** Documentation, craft-button polish, SRD extracts, and spell catalogs are service. Touch them only when they block the chapter a player can finish. Do not open a side stream. Prefer Complete Player Experience stages above over “next tiny task.”

2. **The owner gives ideas. The agent triages.** The owner names the chapter, the constraints, and the taste. The agent chooses the next player-visible gap on that line. Do not ask permission between slices.

3. **Scene, then wiring, then one test.** Write what the player sees and does, as text and layout, before code. Connect that scene to the existing engine, and only as far as the scene needs. One verification at the end, on the path the player actually walks. Do not start from a test matrix, and do not add a test for every sentence.

4. **Do not stop-wait-repeat on CI.** After a coherent slice lands, start the next one. CI runs in the background. A red result pauses only that slice (repair, then stop that slice after two failed repairs). It does not pause the chapter. End the session only when the Chapter One handoff is complete, or a real blocker cannot be worked around. The old nightly loop — push, idle until Actions, then one more commit — burned sessions without moving the story.

5. **Vertical slice before horizontal sprawl.** One complete path, start to payoff, before widening the menu. The vertical path in front of us is a rogue who crafts a weapon and still meets that weapon later in the chapter. Other classes are the same chapter afterwards, not four parallel feature programs. New rooms, new craft engines, and new spell catalogs are horizontal sprawl.

6. **A craft that the story forgets is not a craft.** Enchanting a sword is unfinished until a later scene the player can actually reach still treats that sword as true — mechanically (combat, inventory, flags), not only as NPC chatter. Another craft button is not that scene. Circling the pack UI while Caldus and Nib ignore the blade was the failure mode.

7. **Do not buy reach by changing the gates.** The Vault of Echoes and the Bell Warden’s Pit stay behind `vault_unlocked`. The Warden stays a tier-3 fight (level 3). A level-1 or level-2 rogue on the craft path does not get those gates lowered. Find a scene she can already enter — or earn level 3 through existing chapter XP.

8. **The engine is the only mechanics authority.** The UI displays outcomes. The narrator describes them. Free text becomes an existing resolver or a real clarification. Rejected and unclear actions do not mutate the world. No second action engine, no second memory store, no GEN-1. Do not invent a new chapter engine, consequence framework, or E2E framework for this mode — connect what exists; if architecture is wrong, prove it and propose the smallest correct-layer fix.

9. **Every commit on the branch should be playable.** One coherent product stage (or CI repair), one commit. Do not weaken a test to make CI green. Do not claim a SHA green until Actions says so.

10. **Chapter One is the template.** Later chapters reuse its rhythm — place, pressure, people, a fork, a payoff, a loose end — with different variables. They do not invent a new way the game works.

11. **Lite stays free. Normal narration billing stays the current contract.** Spell slots are not Adventure Mana. Adventure Mana is not hit points. Do not settle billing Sprint 37.4 without an explicit owner ask. Do not deploy. Do not merge to `main` unless the owner explicitly authorizes that one merge.

12. **Playwright is not a Telegram phone.** Android and iOS WebView smoke, plus a confirmed Railway SHA, are the human gate before closed invites. They do not block the next coding slice. Automated journey ≠ fun; human playtest after Stage C is required before calling the foundation done, and it runs in parallel with Phase 2 — it does not pause class-identity development.

13. **Data for the seven rules domains comes from the pinned 5e-bits 2014 dump, not from another PDF extract.** See the SRD map below. Sanctuary is not in that pin. Do not allowlist it to make a dirty tree pass.

14. **A new scene closes the previous screen.** Combat cards, journals, and intros from the place she just left must be hidden before the next scene’s content is shown. Do not leave that to a later glance. Every such transition needs a check that fails if the previous screen’s DOM or state is still visible or active when the new scene starts. The vault descent used to keep the river fight’s last swing on the card; that is the failure this rule exists to catch.

---

## History the principles come from

Condensed from [`docs/HISTORY_INDEX.md`](../docs/HISTORY_INDEX.md), living state, and the agent transcripts. Code and `git log` win if a row here drifts.

### What was built and stayed

- A Telegram Mini App solo RPG. The player reads a scene, acts in Czech or English, and resumes after reload. Overview, Adventure, Character, and More (journal, quests, map, settings).
- A deterministic Python engine for HP, XP, inventory, rolls, combat, rests, and quests. AI narration describes the outcome. It does not grant loot or change DC.
- Chapter One on the existing map: Whispering Cellar, Sunken Corridor, Shrine of the Forgotten, Goblin Market, Bandit Camp, Underground River, Forgotten Crypt, Vault of Echoes, Bell Warden’s Pit. Open Intent was wired for those rooms, then **further rooms were stopped**.
- Mini App Stages A–C (cellar inspect, Mara/Caldus/altar/Nib, vault through Warden and the report to Caldus) landed on `main` and are not reopened without a regression.
- Moral residue that survives reload: altar respect or theft, bandit help or refusal, captive freed or abandoned, ledger and hush gold. NPCs (Mara, Caldus, Nib) echo those flags after the chapter in commits the history index names.
- Combat that is a real turn, not a chat coin-flip: distance, action economy, reactions, flee. Fantasy play/combat/character chrome exists; the painted target is still ahead of the live screen.
- Character creation for the four played classes (fighter, rogue, cleric, wizard), with a reference catalog that is wider than play.
- Craft that the engine already resolved: dismantle a spare into a white shard, five whites into one green, imbue Magic Weapon on a worn mundane weapon with one green and one spark residue. The Echo shard is never spent. No encounter drops a green shard. Five greens for a catalog weapon stay scarce.
- The pack offers that imbue only when the resolver would accept it (`532e41e` in the transcript). The button does not mark the sword enchanted; the journal does after the engine spends both reagents.
- The enchanted shortsword stays visible in the fight the player is in (`8d2fd8b` on the crypt skeleton) and after she leaves for the river (`d89f09d`, kobold, even when the kobold strikes first).
- Caldus, when she takes the bell errand, says the magic weapon is still on that sword (`fc0bb5a`). Nib, when he hands her the bell, does the same (`ea9aa3c`). Local Playwright on the natural Reed path passed for those slices. This document does not certify their CI.

### What was attempted and stopped or left unfinished

- **PDF extraction as the rules pipeline.** `data/srd/srd51_*.json` and `srd51_bible_manifest.json` are a section inventory of SRD 5.1 (the manifest names `SRD_CC_v5.1.pdf`, 403 pages). That extract is reference and CI vocabulary. It is not how spells, conditions, equipment, races, classes, monsters, or magic items load at runtime. Resuming the extract for those domains was abandoned in favor of the pin.
- **Spell-modeling as its own chain.** Overnight work put several spells on one shared beat (Aid, Bless, Sleep, Mage Armor, Spare the Dying, Cure Wounds, Light, Mage Hand, and the pin). The owner then stopped further spell-only commits. Detect Magic is still not a mechanical effect. Sanctuary was modeled in a dirty working tree and **must stay unstaged**: the pin’s condition list has no sanctuary id, and the extract gate fails closed if that id is allowlisted.
- **Hybrid / Heroes-of-Might-style combat.** Evaluated. The owner cancelled implementation. It stays evaluate-only. Do not build a second combat UI.
- **GEN-1, a campaign blueprint generator, a second action engine.** Forbidden. Not the product.
- **Green-shard drops and a five-green catalog craft as the play line.** Designed, then refused. The honest Chapter One craft is one green from spares the rogue can already find, plus the first shadow’s spark.
- **Waiting on CI between slices.** The nightly prompt said push and stop until the exact SHA went green. Sessions idled, then repeated. The owner replaced that with continuous slices (principle 4).
- **Test-first and test-everything.** Suites grew around craft buttons and spell names while the chapter conversation still ignored the sword. Replaced by scene → wire → one test.
- **Craft without a later scene.** The sword was true in the pack and in combat, and still invisible to Caldus. That is the gap the current story slices are closing.
- **Friends invites.** Checklist exists. Physical Telegram WebView and the Railway runtime SHA are not confirmed. Do not call Chromium a phone pass.
- **Living status docs lag the branch.** `docs/NIGHTLY_DEVELOPMENT_STATE.md` and `docs/REPO_STATUS_CURRENT.md` still describe `9756f7a` as the last verified green and the pack enchant as awaiting CI. The branch tip is ahead of that prose. Do not “fix” those files with a guessed green checkmark. Update them only when Actions has actually finished on the SHA you name.
- **Returning the bell while Caldus still sees the sword.** Written into the working tree after `ea9aa3c` and not committed when this document was written. The Playtest for that return was interrupted. It is not shipped until a commit exists.

### What failed in ways worth remembering

- A journal line that contains both “an enemy appears” and the hero’s attack used to keep the combat intro up and hide the weapon bonus. The strike has to win over the intro (`8d2fd8b`).
- When an enemy wins initiative, the first attack beat is theirs. The stakes line used to show only that miss and hide her enchanted hit (`d89f09d`).
- Map travel in the test harness can call a place unreachable while the adventure chip for the same hop is sitting on screen. Prefer the chip the player sees. Do not “fix” reach by opening the vault.
- A dirty Sanctuary tree fails the SRD extract gate and a “not modeled” assertion. Deselect it. Do not weaken the assertion.
- README’s “these spells have real effects” list is shorter and older than the engine. Do not treat README as the spell contract.

---

## Current state (honest)

| | |
|---|---|
| **Mode** | **Complete Player Experience** — Phase 1 A–C closed. Phase 2 Class Identity shipped. Phase 3A Open Intent accepted. **Alternate Chapter One playthrough accepted** (help bandit + abandon captive → distinct Caldus ending). Expand the world only with real adventure depth on the existing map — not Market/Nib as the lead. Human playtest runs in parallel. |
| **Branch** | `agent/nightly-development`. Tip and CI honesty live in [`docs/NIGHTLY_DEVELOPMENT_STATE.md`](../docs/NIGHTLY_DEVELOPMENT_STATE.md) — believe that file and `git log` over any SHA frozen here. |
| **`main`** | Believe `git` / `origin/main`. No further agent merge. No production deploy from an agent run. |
| **Last green this file will claim** | Do not claim green here. STATE records the last verified Actions SHA. |
| **What the player can newly trust** | Rogue primary: craft → Magic Weapon → free captive → Warden → `chapter_one_complete` (`rogue-spark-imbue.spec.ts`). Refuse-bandit spine (`chapter-one-complete-ui`). Class Vertical Finishes. Bandit Open Intent (`phase3a-bandit-open-intent`). Alternate help+abandon spine is the live CPE cut (`chapter-one-alternate-path.spec.ts`). |
| **Honest remaining gap** | Automated journey ≠ fun. WebView/Railway uncertified. Human playtest still required for foundation sign-off. Alternate finish must prove the chapter is replayable for different decisions — not a pile of functional-only paths. Expand rooms only after that alternate finish is real. |
| **Uncommitted** | Sanctuary and related spell WIP stay dirty and unstaged. Do not stage Sanctuary to “clean the tree.” |

---

## Player loop

**Minute to minute.** She sees a place and one obligation. She taps a chip that is a real action, or she types. The engine resolves. The journal and the scene show what stuck. Combat, when it starts, is the same hero with the same gear, not a separate game.

**Session to session.** Create a hero in the cellar. Follow the bell. Meet Mara, Caldus, Nib, the bandits, the river, the crypt. Choices about mercy, greed, and craft remain after reload. The payoff is the bell home, the report to Caldus, and the gear she actually made — not a summary paragraph.

**Pipeline.** Player text → structured proposal → scene validation → existing resolver → action outcome and saved state → narrator describes only.

---

## Content pillars

- **A written situation.** Cellar, stolen shrine bell, market fence, bandit camp, vault, Warden. People want something.
- **Words that resolve.** Czech and English. A sentence that only becomes narration is a failed turn.
- **Dice and resources that are real.** AC, attack bonus, slots, gold, shards, HP. The character sheet and the journal must match.
- **Consequences.** Altar, bandit, captive, ledger, and now the enchanted weapon, still true in a later scene.
- **One chapter someone can finish,** rough first, then professional. Polish does not outrun the path.
- **A reason to play again.** The same places, a different state, because of what they did. Sharing a card comes after that state is real.

---

## In scope and out of scope

**In, until the chapter handoff is real**

- The existing Chapter One map and resolvers.
- Craft the engine already allows, carried into later scenes she can reach.
- Distinct ways through that same chapter (mercy, refusal, talk, craft), held by flags and items at the ending.
- Combat readability on the fights she is actually in.
- Visual work that makes this path feel like the fantasy play target, after the path is playable. Not instead of it.
- Czech and English for what the player reads.

**Out**

- New locations and further Open Intent room modules.
- A second combat game, hybrid-combat UI, GEN-1, a parallel memory or action engine.
- Spell-modeling commits whose only job is another spell. Sanctuary until the pin contains it.
- Another SRD PDF extract for the seven pinned domains. `/api/2024`.
- Green-shard drops. Spending the Echo shard on craft. A five-green catalog weapon as the next feature.
- Lowering the vault or Warden gates.
- Billing changes, production deploy, merge to `main`, force-push.
- Calling a Playwright run a Telegram WebView pass.
- Docs-only commits that are not the design record the owner just asked for, and that do not unblock the chapter.

---

## Chapter One, as the game

The story on the map today:

The cellar is the door. The stolen shrine bell is the obligation. Caldus at the shrine names it. Nib at the market has it. The corridor, the river, and the crypt are how a careful or a violent player moves. The bandit camp and the altar are moral forks. The vault and the pit are the escalation, and they stay locked until the quest says the route is open. The Warden is the fight that asks for more experience than the first craft path has. Caldus hears how it ended.

The four games the requirements brief asks for, still the target, not all proven on one craft path:

1. Free the prisoner, and that help is still there later.
2. Free them, then abandon them, and the help is gone.
3. Avoid the bandit fight, persuade, leave with supplies.
4. Defeat a shadow, break down gear, and carry a crafted weapon into the final confrontation.

(1)–(3) have engine flags and later NPC echoes from the Alpha work. (4) is in progress: the weapon is true in combat, at Caldus’s errand, and at Nib’s handoff. It is not yet true at the Warden, because she cannot reach him without the gates. Do not fake that confrontation by editing the gates.

---

## The full game after Chapter One

Chapter One is the template. A later chapter changes location, motive, and antagonist. It does not change who owns the dice.

**Classes are horizontal, after the rogue vertical.** Finish one rogue’s chapter with the crafted sword still mattering. Then the same chapter for a fighter (a reliable blow, not a spell crutch), a cleric (the undead and the prayer), and a wizard (a cantrip every turn, slots as a choice). The design-research note already names those floors. They are the next horizontal pass, not a reason to open twelve class trees now.

The reference catalog already holds 12 classes and 9 races, and the Mini App plays 4 classes and a smaller race set. Subclasses and feats outside that MVP stay reference. Do not implement the catalog to look complete.

Later, when a playthrough is actually theirs: a shareable card of the character, the decisions, and the crafted gear. Not a feed. Not a new chapter. Only after the four games are states the engine holds.

Blue shards, NFTs, extra equipment slots, and durability are written as later layers in [`equipment-five-layer.md`](equipment-five-layer.md). They are not this chapter.

---

## Development order — the correct way forward

**Phase 1 A–C are coded.** Do not reopen microfeature sword glances or catalog spells as the lead.

1. ~~**Phase 1 Stage A — Unify the Rogue journey.**~~ Done in code: primary e2e through `chapter_one_complete`.
2. ~~**Phase 1 Stage B — Consequences.**~~ Done in code: captive mercy + craft are mechanical on that path (reaction deny + weapon +1 + Caldus report).
3. ~~**Phase 1 Stage C — Finish and resume.**~~ Done in code: mid/end reload asserts; STATE/GDD tip honesty.
4. **Phase 2 — Class Identity** (shipped): Fighter + Cleric + Wizard Vertical Finish on the same chapter.
5. ~~**Phase 3A — Generalized Open Intent**~~ Accepted: Bandit Camp free-text → evidence → Caldus.
6. ~~**Alternate Chapter One playthrough**~~ Accepted: help wounded + abandon captive vs refuse/free through chapter end with mechanical teeth and distinct Caldus echoes (`chapter-one-alternate-path.spec.ts`).
7. **Human playtest** (2–3 non-devs, unguided) — parallel quality gate; required before calling the product foundation done; does **not** block alternate-path coding.
8. **Then** further living-world / Open Intent depth on existing rooms → combat readability → fantasy presentation.
9. Humans confirm WebView and Railway before invites. Lite invites, then Normal narration, unchanged contract.

Stop only for a blocker that cannot be walked around. Do not pile functional-only test paths; each cut must deepen the adventure a player can replay differently.

---

## SRD content map

**Runtime, Chapter One and the rules the engine reads**

Pinned dump: `data/srd/5e-bits-2014/` (`SOURCE.json`).

- Upstream `5e-bits/5e-srd-api` git `7a36b5c14508eec72b9acfc804a485fed403cff6`.
- Path `packages/5e-database/src/2014/en`. API `/api/2014` only. Not `/api/2024`.
- CC-BY-4.0. System Reference Document 5.1, Wizards of the Coast; JSON packaging from that pin.
- Files and counts in `SOURCE.json`: spells 319, conditions 15, damage types 13, equipment 237, races 9, classes 12, monsters 334, magic items 362.

What play actually consumes today is narrower than those files. Spell *facts* and condition *ids* load from the pin. Equipment, races, classes, monsters, and magic items are vendored and loadable, and gameplay still uses engine templates for most of them. A spell that is not in the engine’s modeled set does not gain an effect because its name is in the JSON. Sanctuary is not one of the 15 conditions.

**Reference only — not the runtime pipeline**

`data/srd/srd51_*.json` plus `srd51_bible_manifest.json`. Vocabulary and CI locks (including conditions). Built as a structured reading of the SRD 5.1 PDF. Do not regenerate it to add a spell, and do not point runtime loaders back at it.

**Chapter One scope versus later**

| Now (the chapter) | Later (after the vertical path) |
|---|---|
| The fights, items, and spells the existing chapter already calls | The rest of the 319 spells, as an effect is needed by a scene |
| Four played classes at low level | The same chapter for fighter, cleric, wizard, after the rogue path is whole; other classes stay catalog |
| Conditions the pin lists and the engine enforces | A condition the pin does not list (Sanctuary) stays out |
| Magic Weapon as an imbue on a carried weapon | The 362 magic items as a catalog browse |
| Monsters the chapter spawns (shadow, skeleton, kobold, bandits, Warden, …) | The 334-monster book |
| SRD 2014 / 5.1 | Not the 2024 revision |

---

## Competitors, briefly

This pass could not fetch the live web. The comparison is the one already written in [`docs/PRODUCT_FUN_THESIS.md`](../docs/PRODUCT_FUN_THESIS.md) and [`docs/DESIGN_RESEARCH.md`](../docs/DESIGN_RESEARCH.md) (2026-12-06), which matches the failure modes those transcripts kept running into.

People come to D&D for agency, a character, dice tension, discovery, and a consequence that is still there next session. Digital solo RPGs and Telegram bots lose them to chat wallpaper, three-button prisons, narrators who invent loot, NPCs with no memory, and combat that is one purple paragraph.

The answer already chosen: a place on screen, free text that hits an engine, chips that are real shortcuts, Lite that is free, and a chapter that remembers. Do not answer by growing the spell book until it looks like a rules database.

---

## If you are an agent about to start

1. Read this file in full before any other step. Skipping it is a process failure. Then the two chapter briefs, then STATE. If STATE’s tip is older than `git log`, believe git.
2. Stay on `agent/nightly-development`. One writer. No `main`.
3. Active work = stage named in STATE (alternate Ch1 playthrough after Phase 3A; playtest parallel). State the five gates. Connect existing systems — do not invent architecture. Commit a coherent product stage (or CI repair). Push. Start the next stage.
4. Leave Sanctuary unstaged. Leave the gates alone. Leave the Echo shard alone.
5. When the scene changes, close the previous combat card, journal beat, and intro before showing the new one. A test must fail if that old DOM or state is still visible.

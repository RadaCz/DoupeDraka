# Game design — Doupě Draka (Roll&Die)

**This is the first document any agent reads.** Before code, docs, tasks, or any other instruction, read this file in full. That step is mandatory. Skipping it is a process failure, and review should catch it.

It does not replace code, CI, or [`docs/NIGHTLY_DEVELOPMENT_STATE.md`](../docs/NIGHTLY_DEVELOPMENT_STATE.md). If this file and the code disagree, believe the code, then fix this file.

Chapter One reference briefs: [`chapter-1-requirements.md`](chapter-1-requirements.md), [`chapter-1-integrated-pass.md`](chapter-1-integrated-pass.md). They inform the design; they are not a competing product roadmap.

Player loop one-pager: [`docs/CORE_LOOP.md`](../docs/CORE_LOOP.md). Chronology spine: [`docs/HISTORY_INDEX.md`](../docs/HISTORY_INDEX.md). Campaign content inventory: [`docs/CONTENT.md`](../docs/CONTENT.md).

**Product vision alignment: 2026-12-09.** This GDD is the sole product bible. The owner’s Complete Game / Product / Development Specification (v1.0) is incorporated here — do **not** create `MASTER_PRODUCT_SPEC.md` or a competing mega-doc. Live operational tip: [`docs/NIGHTLY_DEVELOPMENT_STATE.md`](../docs/NIGHTLY_DEVELOPMENT_STATE.md). Code, exact-SHA CI, player-path verification, Telegram WebView checks, and human playtests remain different evidence levels; see “Current evidence snapshot” below.

---

## Product vision

Roll&Die is a long-running solo fantasy RPG played in short sessions through a Telegram Mini App. The player returns to an ongoing campaign with the same hero, a world altered by earlier choices, and people who remember what happened.

**North star:** A player opens a Telegram Mini App because they want another adventure, not another AI feature.

The player creates the adventure through decisions. The experience should feel like responding to a living situation, not unlocking the next prepared scene. Players can describe an intent in Czech or English, or choose a useful contextual action. The existing game engine decides what succeeds and what changes. NPCs and the world respond to the actual outcome, including what the player gains, spends, risks, saves, or loses.

This is the product direction and a testable hypothesis, not a claim that the current product already delivers it or that the market has validated it. The promise is: *I understood the situation, chose how to act, saw the real consequence, and when I returned my hero and the world still remembered.*

### First release: Chapter One

Chapter One is the first complete adventure in a longer campaign. It needs a clear beginning, growing pressure, meaningful alternatives, a satisfying resolution, and a reason to return. Its ending should complete this adventure while leaving the campaign open. Chapter One is not the whole product, and Chapter Two is not part of this release.

The product line is the long-term Roll&Die campaign and the shared game systems that make it possible. Chapter One is the current primary delivery and the first complete player experience. It does not create a blanket freeze on shared engine development. A foundational system may be developed alongside Chapter One when its reuse across future adventures is concrete and the work extends the existing architecture rather than creating a parallel system. Avoid speculative breadth without a player need or a clear reduction in future duplication.

The adventure must carry forward enough state that a continuation can honor what happened:

- The hero’s identity, class, level, abilities, resources, equipment, and inventory.
- Major choices, quest facts, discoveries, and unresolved obligations.
- Relationships and knowledge held by important NPCs.
- World changes caused by the player, including gains, losses, and costs.

The save is not just a transcript. Future play must be able to act on these facts through the existing campaign and engine contracts.

### Players and learning

We are designing for three groups whose needs may differ. These are hypotheses to validate, not personas proven by research:

- **Tabletop RPG players** may expect rules transparency, tactical choices, and room to try unconventional plans.
- **RPG video-game players** may expect clear progression, responsive controls, readable combat, and reliable saving.
- **Fantasy newcomers** may need plain-language explanations, examples of possible actions, and gradual teaching of rules and terms.

Do not assume that one onboarding flow or difficulty level serves all three groups. Let newcomers learn by playing without taking agency away from experienced players. Human playtests should observe where each group understands the situation, rules, and consequence without coaching.

## Integrated player experience

The product is one loop used in exploration, social situations, and combat:

1. **See the situation.** The player gets a clear, illustrated view of the place, immediate pressure, and people or objects that matter.
2. **Choose an intent.** They can type what they want to do in Czech or English, or take a relevant contextual action. Suggestions make likely actions easier to discover; they do not limit play.
3. **Interpret and validate.** The existing intent pipeline maps the request to a structured proposal and checks that it is legal in the current scene.
4. **Resolve in the engine.** Existing resolvers own rules, rolls, DCs, reach, resources, combat, and state changes. A rejected or unclear request does not mutate the world.
5. **Show the true outcome.** The player sees what succeeded or failed, what it cost, and what changed. The narrator describes the result; it cannot grant mechanics by itself.
6. **Let the world answer.** NPCs react to facts the engine holds. Exploration reveals or changes something; social play changes trust, access, or risk; combat changes position, health, resources, and the path forward.
7. **Persist and return.** The saved state, journal, next scene, and later NPC reactions agree. After leaving and returning, the player can continue the same campaign.

The target pipeline uses the existing architecture:

```text
player text or contextual action → StructuredActionProposal → ScenePackage validation
  → existing engine resolver → Action Outcome + persisted state
  → narrator describes only → NPC/world response → next scene
```

Canonical modules: `app/director/*`, `app/engine/service.py`, specialized handlers (`cellar_passage`, `npc_interactions`, `quests`, `skill_challenges`, …). Do **not** invent a parallel Open Action Engine.

All game surfaces must support this loop. Character, inventory, journal, map, combat, and narration are not independent feature collections; their displayed facts must agree with the engine and with the world the player sees next.

### Mobile presentation

The Play screen should make the fantasy situation legible at a glance. The target composition is a prominent location or encounter illustration at the top, concise scene text, and three prominent contextual action chips below it, with free-text input easy to find and use. Three is a layout target for the primary suggestions, not a limit on what the player can do or on how many valid actions a scene can offer. Show additional useful actions when the situation calls for them; free text remains available throughout. Every suggestion must be valid in the current scene and lead into the same engine path as typed intent.

Combat keeps this same scene-first presentation while making turn, target, distance, action, and resource state readable. Avoid turning the main play surface into a dense text dashboard or substituting generic SVG silhouettes for finished location art. Use responsive layouts, safe areas, accessible labels, and touch targets appropriate to Telegram Mini Apps; Telegram supports full-screen portrait and landscape experiences and exposes safe-area information in its [Mini Apps documentation](https://core.telegram.org/bots/webapps).

The fantasy target is [`visual-reference/play-screen-fantasy-target.jpg`](visual-reference/play-screen-fantasy-target.jpg). It is a design reference, not proof that the current UI matches it. Chapter One’s visual target covers all nine existing locations as a coherent set of scene illustrations; one finished painted plate is not chapter-wide completion. Illustration, atmosphere, hierarchy, and mobile interaction are part of the game experience, not a polish phase after mechanics.

**Scene-first build contract (master queue 20):** ORIENT (place + plate) → STAKES (objective, risks, focal NPCs/objects, echo) → affordance (chips + composer) on one Play shell, with quiet bottom nav and engine-backed resume. Machine registry: [`docs/friend-player-scene-first-ux-contract.json`](../docs/friend-player-scene-first-ux-contract.json). STATE § **Scene-first UX build contract** lists acceptance checkboxes for items **21–24**. Visual system detail: [`FANTASY_PLAY_VISUAL_SYSTEM.md`](FANTASY_PLAY_VISUAL_SYSTEM.md).

## Complete Player Experience mode — definition of progress

The unit of product progress is an integrated player experience: a situation the player understands, a decision with real alternatives, an engine-resolved outcome, a world or NPC response, a consequence that matters, and persistence that lets the player return to it. This must work in exploration, social play, and combat. A new mechanic, catalog entry, chip, line of dialogue, or passing test contributes when it closes a visible gap in this experience. Shared engine foundations also contribute when they have a concrete current or future campaign use, reduce proven duplication, and remain within the existing architecture.

Implementation can happen in reviewable steps, but no step is the product outcome by itself. Before work starts, the active product stage should state:

1. **Player value:** the experience the player will now have.
2. **Integration:** which existing UI, intent, engine, persistence, and world-response systems must cooperate; for shared foundations, name the current or future player capabilities that will reuse them.
3. **Consequence:** what changes mechanically and how the player can notice it later.
4. **Proof:** a player-facing capability needs a primary Mini App path through the engine and a reload or continuation check; the journey must not seed story facts or inventory through APIs. A shared foundation may first be proven by focused contract checks, but it is not a finished player capability until an integrated journey uses it.
5. **Quality:** why the choice is interesting and the outcome feels like an adventure rather than a checkbox.

### Evidence levels

Keep these claims separate when describing the game:

| Evidence level | What it means |
|---|---|
| **Hypothesis** | A product or fun claim we intend to test. It is not user evidence. |
| **Designed** | The intended behavior or presentation is described in this GDD or a linked brief. |
| **Implemented** | The behavior exists in the checked code. This alone does not prove that the full player journey works. |
| **Locally verified** | A specific command or manual check passed in a local environment. Name the check and its scope. |
| **Exact-SHA CI** | Automated CI passed for a named commit SHA. This proves that CI passed on that code, not that the product is fun or accepted. |
| **Integrated player path** | A real UI journey drives the engine, observes consequences, and checks persistence or reload. API setup of story facts does not count as primary-path proof. |
| **Telegram WebView** | The journey was inspected on a real Telegram Android or iOS WebView. Playwright Chromium is not this evidence. |
| **Human playtest** | A player who did not build the game played without guidance, with observations recorded. Automated success is not a substitute. |

Do not promote a claim to a higher evidence level because a nearby test passed. Automated paths and human playtests can run in parallel; the absence of a human test does not freeze implementation, but it does prevent calling the experience user-validated.

### Architectural and product constraints

- The existing engine is the sole authority for mechanics. AI/DM may interpret intent and narrate; it cannot independently change HP, XP, inventory, quests, rolls, DCs, range, or world state.
- Reuse the current intent pipeline and specialized resolvers. Do not introduce a parallel action engine, memory store, chapter system, or consequence framework.
- Keep `Action Outcome`, `EventRecord`, saved state, journal, NPC reaction, and next scene consistent. Ambiguous or rejected actions do not mutate state.
- Lite remains free. Preserve the existing Normal narration and billing contract; this vision does not authorize billing work.
- Keep the Vault and Bell Warden gates intact. Do not invent loot, spend the Echo shard as a mandatory key, or lower a gate to satisfy a test.
- Do not confuse a catalog of spells, classes, abilities, or items with a working RPG system. A rule matters when a real scene can use it and the resulting state can be observed.
- The long-term product line is the persistent Roll&Die campaign. Chapter One on the existing map is the current delivery focus, not a limit on shared engine foundations that meet the criteria above. Chapter Two story content remains outside this release.
- Physical WebView and Railway SHA checks remain required before closed invites. Human playtesting is required before calling the experience validated; neither blocks implementation on known gaps.

---

## Development principles

The following are design and quality constraints drawn from project history. Branch rules, CI workflow, and single-writer rules live in [`AGENTS.md`](../AGENTS.md) and [`docs/NIGHTLY_DEVELOPMENT_STATE.md`](../docs/NIGHTLY_DEVELOPMENT_STATE.md); they are not a second product roadmap.

1. **The campaign is the product line.** Roll&Die is a long-term campaign. Chapter One is the current primary delivery. Neither makes a standalone commit, test, mechanic, or scene a complete player experience.
2. **Player authorship comes from consequences.** The player’s choices must change what is possible, what it costs, how people respond, or what remains true when they return. Reaching the next prepared scene is not enough.
3. **One game across modes.** Exploration, social play, and combat use the same character, action pipeline, engine authority, state, and world. Combat is not a separate game; narration is not a substitute resolver.
4. **A rule is real when play can use it.** A spell, class feature, item, or craft matters when the player can use it in a reachable situation and see an authoritative consequence. Catalog breadth is not system depth.
5. **The world remembers through state.** Consequences must survive reload and be available to later scenes and NPCs. Do not rely on a narrator remembering unstructured chat.
6. **Keep progression meaningful and gates intact.** The Vault of Echoes and Bell Warden’s Pit stay behind `vault_unlocked`. The Warden stays a tier-3 fight (level ≥ 3). The player must earn access through meaningful adventure events, never by being forced to repeat the same search or action for XP. Do not lower gates or add fake loot.
7. **Reuse the engine and intent pipeline.** Route free text to existing resolvers or a meaningful clarification. Rejected and unclear actions do not mutate state. Do not add a second action engine, memory store, or parallel consequence framework.
8. **Keep the player informed.** The scene, action, roll, outcome, inventory, journal, NPC reaction, and next scene must agree. On a scene transition, close or hide the previous combat card, journal, or intro before the new scene becomes active.
9. **Art and mobile UX carry meaning.** A location illustration, readable hierarchy, responsive controls, and concise scene text help the player understand where they are and what is at stake. They are part of the player experience, not decoration after mechanics.
10. **Validate both function and feel.** Automated paths prove specific behavior at a specific code revision. Real Telegram WebView checks and unguided playtests answer different questions and must be recorded separately.
11. **Preserve product and billing constraints.** Lite remains free. Preserve the existing Normal narration and billing contract. Spell slots, Adventure Mana, and hit points remain distinct systems.
12. **Keep the pinned rules source honest.** Data for the seven pinned rules domains comes from the 5e-bits 2014 dump, not a second PDF extract. Sanctuary is not in that pin; do not weaken the gate to make a dirty tree pass.
13. **Check for shared causes.** The second independent occurrence of the same defect type triggers a shared-cause review before another local patch. Keep the fix in the smallest correct layer.

---

## History the principles come from

Condensed from [`docs/HISTORY_INDEX.md`](../docs/HISTORY_INDEX.md), living state, and the agent transcripts. Code and `git log` win if a row here drifts.

### What was built and stayed

- A Telegram Mini App solo RPG. The player reads a scene, acts in Czech or English, and resumes after reload. Overview, Adventure, Character, and More (journal, quests, map, settings).
- A deterministic Python engine for HP, XP, inventory, rolls, combat, rests, and quests. AI narration describes the outcome. It does not grant loot or change DC.
- Chapter One on the existing map: Whispering Cellar, Sunken Corridor, Shrine of the Forgotten, Goblin Market, Bandit Camp, Underground River, Forgotten Crypt, Vault of Echoes, Bell Warden’s Pit. Open Intent was wired for those rooms, then **further rooms were stopped**.
- Mini App Stages A–C (cellar inspect, Mara/Caldus/altar/Nib, vault through Warden and the report to Caldus) landed on `main` and are not reopened without a regression.
- Moral residue that survives reload: altar respect or theft, bandit help or refusal, captive freed or abandoned, ledger and hush gold. NPCs (Mara, Caldus, Nib) echo those flags after the chapter.
- Combat that is a real turn, not a chat coin-flip: distance, action economy, reactions, flee. Fantasy play/combat/character chrome exists; scenic SVG plates cover most locations; the painted WebP commission is still 1 of 9 vs the fantasy target.
- Character creation for the four played classes (fighter, rogue, cleric, wizard), with a reference catalog that is wider than play.
- Craft that the engine already resolved: dismantle a spare into a white shard, five whites into one green, imbue Magic Weapon on a worn mundane weapon with one green and one spark residue (`app/engine/item_crafting.py`). The Echo shard is never spent by craft. No encounter drops a green shard. Five greens for a catalog weapon stay scarce.
- The pack offers that imbue only when the resolver would accept it. The button does not mark the sword enchanted; the journal does after the engine spends both reagents.
- The enchanted shortsword stays visible in combat and after travel; Caldus and Nib name it on the bell errand and related scenes when those paths run.
- Phase 2 Vertical Finish: Fighter, Cleric, and Wizard complete the Chapter One spine with class-identity features (`fighter-dueling-finish.spec.ts`, `cleric-channel-finish.spec.ts`, `wizard-cantrip-finish.spec.ts`). All four class finishes report the Warden fall to Caldus.
- Cleric Bless concentration reaches Bell Chorus (`32b4737`). Wizard Mage Armor stays live through the Warden fight and reload (`b86c05b`). Magic Weapon +1 attack and damage arithmetic is engine-proven (`tests/test_magic_weapon_combat_arithmetic.py`, `468e99e`).

### What was attempted and stopped or left unfinished

- **PDF extraction as the rules pipeline.** `data/srd/srd51_*.json` and `srd51_bible_manifest.json` are a section inventory of SRD 5.1 (the manifest names `SRD_CC_v5.1.pdf`, 403 pages). That extract is reference and CI vocabulary. It is not how spells, conditions, equipment, races, classes, monsters, or magic items load at runtime. Resuming the extract for those domains was abandoned in favor of the pin.
- **Spell-modeling as its own chain.** Overnight work put several spells on one shared beat (Aid, Bless, Sleep, Mage Armor, Spare the Dying, Cure Wounds, Light, Mage Hand, and the pin). The owner then stopped further spell-only commits. Detect Magic is still not a mechanical effect. Sanctuary was modeled in a dirty working tree and **must stay unstaged**: the pin’s condition list has no sanctuary id, and the extract gate fails closed if that id is allowlisted.
- **Hybrid / Heroes-of-Might-style combat.** Evaluated. The owner cancelled implementation. It stays evaluate-only. Do not build a second combat UI.
- **GEN-1, a campaign blueprint generator, a second action engine.** Forbidden. Not the product.
- **Green-shard drops and a five-green catalog craft as the play line.** Designed, then refused. The honest Chapter One craft is one green from spares the rogue can already find, plus the first shadow’s spark.
- **Waiting on CI between commits.** The nightly prompt said push and stop until the exact SHA went green. Sessions idled, then repeated. This history explains the move toward continuous work; it is not a definition of product progress.
- **Testing detached from the player journey.** Suites grew around craft buttons and spell names while the chapter conversation still ignored the sword. The lesson is to prove the integrated player outcome, not just the presence of a mechanic or catalog entry.
- **Friends invites.** Checklist exists. Physical Telegram WebView and the Railway runtime SHA are not confirmed. Do not call Chromium a phone pass.
- **Status docs can lag the branch.** When operational docs drift, use code and exact-SHA CI for implementation truth, then update the handoff as part of the relevant work.

### What failed in ways worth remembering

- A journal line that contains both “an enemy appears” and the hero’s attack used to keep the combat intro up and hide the weapon bonus. The strike has to win over the intro.
- When an enemy wins initiative, the first attack beat is theirs. The stakes line used to show only that miss and hide her enchanted hit.
- Map travel in the test harness can call a place unreachable while the adventure chip for the same hop is sitting on screen. Prefer the chip the player sees. Do not “fix” reach by opening the vault.
- A dirty Sanctuary tree fails the SRD extract gate and a “not modeled” assertion. Deselect it. Do not weaken the assertion.
- README’s “these spells have real effects” list is shorter and older than the engine. Do not treat README as the spell contract.

---

## Current evidence snapshot — 2026-12-09 (Ch1 coding tip lineage)

This is a dated snapshot, not a second operational status document. For newer runtime facts, consult code, the exact Actions run, and [`docs/NIGHTLY_DEVELOPMENT_STATE.md`](../docs/NIGHTLY_DEVELOPMENT_STATE.md).

| Claim | Evidence and limit |
|---|---|
| **Product direction** | Designed here: a persistent solo campaign, with Chapter One as its first complete adventure. Retention, fun, and the strength of the differentiator remain hypotheses. |
| **Code revision (agent tip)** | `agent/nightly-development` tip records live in STATE. Product line includes Echo-shard Warden advantage (`d934466`), Czech paralyzed locale race fix (`03c0f93`), and combat-tiles settings-PATCH durability (`3f4a09c`). Sanctuary / spell WIP in a dirty tree is **not** part of any tip. |
| **Exact-SHA CI** | Tip `03c0f93` — [CI #602](https://github.com/RadaCz/DoupeDraka/actions/runs/48385104735) success. CI repair `3f4a09c` pending exact-SHA CI after push. Prior Mage Armor `b86c05b` — [#598](https://github.com/RadaCz/DoupeDraka/actions/runs/48367706654). |
| **`main` merge honesty** | Owner merge `7a57620` (tree-identical to `03c0f93`) failed [CI #603](https://github.com/RadaCz/DoupeDraka/actions/runs/48391606636) on **e2e(extended)** — `combat-tiles-320` missing `.combat-tactical-hint-deck` after narration-language settings PATCH clobbered a GET `page.route` patch. Classified as **test harness race** (same tree green on #602), not product regression. Repair on nightly: `3f4a09c`. Agent does not merge/deploy. |
| **Integrated automated paths** | Primary Rogue: [`rogue-spark-imbue.spec.ts`](../frontend/e2e/rogue-spark-imbue.spec.ts). Refusal/IOU: [`chapter-one-complete-ui.spec.ts`](../frontend/e2e/chapter-one-complete-ui.spec.ts). Alternate mercy/abandon: [`chapter-one-alternate-path.spec.ts`](../frontend/e2e/chapter-one-alternate-path.spec.ts). Phase 3A Bandit Open Intent: [`phase3a-bandit-open-intent.spec.ts`](../frontend/e2e/phase3a-bandit-open-intent.spec.ts). Class Vertical Finish + Caldus report. Optional Echo vault prep: [`echo-shard-warden-advantage.spec.ts`](../frontend/e2e/echo-shard-warden-advantage.spec.ts). Chromium ≠ WebView or fun. |
| **Combat / class proof** | Magic Weapon +1 arithmetic; Cleric Bless → Chorus; Wizard Mage Armor through Warden; Echo weakness advantage in beats/chips when spent; authoritative saves → journal. |
| **Rules and pacing detail** | Bell Warden remains level ≥ 3 / tier 3 behind `vault_unlocked`. Story XP is designed for L3 without survey grind; some E2E helpers may still repeat Vault searches — open pacing concern, not a gate-lowering excuse. |
| **Illustrated presentation** | Painted WebP: **1 of 9**. Remaining locations use scenic SVG plates. See [`LOCATION_ART_BRIEFS.md`](../docs/LOCATION_ART_BRIEFS.md). |
| **Telegram WebView / Railway** | Physical Android/iOS WebView and Railway runtime SHA are not verified. |
| **Human playtest** | Not yet validated by unguided non-developer playtests. Does not freeze coding. |

The current UI paths demonstrate meaningful parts of the loop, but they do not prove the full product vision. In particular, they do not certify painted image-led presentation across locations, fun for the three target groups, or a later chapter consuming all carried-forward state.

---

## Player loop

**During a session.** The player sees an illustrated place and a concise, understandable situation. They type an intention or choose a relevant action chip. The existing engine decides the outcome. The scene and NPCs respond to that result; the journal and character surfaces show the same state.

**Between sessions.** The player can leave after a meaningful beat and return to the same hero, campaign facts, inventory, and obligations. A later scene uses that state, so the player sees that earlier choices mattered.

**Across modes.** Exploration, social interaction, and combat use the same action → engine → outcome → world response → persistence loop. The action controls and scene presentation adapt to the situation without changing who owns the rules.

---

## Content pillars

Content is organized as **three play pillars** inside one player loop. Chips and free text are the same contract in every pillar.

### Three pillars (player loop)

1. **Exploration.** Places, objects, hazards, and travel. Focused inspect / Open Intent handlers own spotlight progress; generic D6 `_explore` is a fallback, not the feel of advancement (`docs/CONTENT.md`, `docs/CORE_LOOP.md`).
2. **Social.** Talk, pressure, evidence, and moral choices with Mara, Caldus, Nib, bandits, and the captive. Outcomes write quest flags and/or `campaign_facts` that later scenes can recall (`app/campaign_facts.py`, `app/director/chapter_one_catalog.py`).
3. **Combat.** Turn economy, distance, class features, spells, flee, and boss prep. Combat is the same engine and character as exploration — not a separate minigame (`app/engine/service.py`, combat UI deck).

### Product pillars (what must stay true)

- **An understandable situation.** Every scene makes clear where the player is, what is happening, and what is at stake.
- **Player-authored action.** Czech and English text and contextual actions lead to the same real game. Free text that only produces flavor while ignoring a valid intent is a broken promise.
- **Rules with consequences.** Rolls, abilities, equipment, resources, and combat decisions change what can happen and what the world records.
- **People and places that remember.** NPC knowledge, relationships, quest facts, and physical state agree with the saved engine state.
- **A complete first adventure.** Chapter One reaches a satisfying ending and leaves a credible continuation for the campaign.
- **A reason to return.** The player can resume a persistent world and discover how earlier decisions shape later situations.
- **A mobile fantasy presentation.** Illustrated scenes, concise text, readable actions, and usable free-text input work together in short sessions.

---

## Player agency

- **Open Intent is the primary authored path.** Free text in Czech or English maps through `StructuredActionProposal` → ScenePackage validation → an existing engine resolver. Bandit Camp Phase 3A is the accepted multi-approach proof (`phase3a-bandit-open-intent.spec.ts`, director + `skill_challenges`).
- **Chips are shortcuts, not a prison.** ScenePackage suggestions must be legal in the current scene and hit the same resolvers as typed intent. Extra chips are allowed when the situation needs them; three prominent chips is a layout target, not a hard cap.
- **Clarify without mutation.** Ambiguous intent returns a meaningful clarification. Clarification does not spend resources, roll the world forward, or write quest flags.
- **Reject without mutation.** Illegal or unsupported actions reject cleanly. Rejected outcomes must not change HP, XP, inventory, RNG state, or world flags.
- **Class features pass through.** Scene handlers must not swallow available class powers (e.g. Second Wind mid-fight at Bandit Camp reaches `GameEngine`).

---

## Stakes and fairness

- **Visible stakes before the roll when the UI can show them.** Combat distance, action/bonus/reaction availability, prepared spells, and pending reactions (Shield, Uncanny Dodge) should be readable before the player commits.
- **Engine-owned rolls.** Attack, damage, skill, and saving throws resolve in the engine. Journals and combat chips must show the same totals the resolver used (`beat_saving_throw`, `modifier_breakdown`).
- **Failure is real.** A failed Hide exposes the rogue (`attack_disadvantage` until turn reset in `try_hide_in_combat`). A failed skill check does not invent success flavor.
- **Fail-forward where Chapter One already wires it.** Vault hazards, river slips, and moral residue change later DCs, atmosphere, or NPC tone without soft-locking the spine (e.g. abandon guilt tremor DC+2 in vault; Pit atmosphere from captive flags).
- **Hidden vs visible information.** Monster exact HP bars and unrevealed prep may stay opaque; the player’s own AC, slots, gold, inventory, quest state, and journal facts must not lie. Echo-shard Warden advantage is optional prep — primary paths leave the shard unspent.
- **No fake XP loops as design.** Story XP awards in `chapter_one_progression.py` are the intended L3 path. Repeating “search the vault” to farm level is an E2E helper concern and a pacing smell, not the desired player loop.

---

## In scope and out of scope

**Current delivery focus — Chapter One**

- The existing Chapter One map, intent pipeline, resolvers, and persistence.
- A complete player journey that integrates exploration, social play, and combat on the same character and campaign state.
- Distinct ways through Chapter One (mercy, refusal, negotiation, craft, abandon) that change later possibilities and remain true at the ending and after reload.
- Combat readability and resource decisions in the fights the player actually reaches.
- Scene illustration and mobile presentation alongside gameplay, so the current journey communicates the intended fantasy experience.
- Czech and English player-facing text and action input.
- A clear Chapter One ending plus a defined set of facts that can carry into future campaign play.
- Shared ability, spell, item, or other engine foundations when a concrete Chapter One need or a demonstrated campaign-wide reuse case justifies them. Extend the existing engine and prove the player value; do not create a parallel resolver or speculative catalog.

**Outside this release**

- Chapter Two story content and new campaign locations are not part of the Chapter One release. They remain part of the long-term product and can be prioritized as the campaign develops.
- Shared engine development is not excluded by the Chapter One focus; use the player-value, reuse, and architecture criteria above.
- A second combat game, hybrid-combat UI, GEN-1, or a parallel memory, action, chapter, or consequence engine.
- Spell, class, ability, or item catalog expansion whose only proof is that the entry exists. Sanctuary until the pinned data source contains it.
- Another SRD PDF extract for the seven pinned domains. `/api/2024`.
- Green-shard drops, spending the Echo shard on craft, or a five-green catalog weapon as a stand-alone feature.
- Lowering the Vault or Warden gates.
- Billing changes, production deployment, or a merge to `main` from an agent run.
- Treating Playwright as a Telegram WebView pass, or treating automated acceptance as evidence of fun.

---

## Chapter One — the first complete adventure

The existing map provides the material for this adventure: the Whispering Cellar opens the campaign; the stolen shrine bell gives the player a concrete obligation; Caldus names the problem; Nib and the Goblin Market connect it to the underworld; the corridor, river, crypt, bandit camp, altar, Vault, and Bell Warden’s Pit offer danger, discovery, and alternatives. The Vault and Pit remain gated by the real quest and level state (`vault_unlocked`, level ≥ 3).

Chapter One should let the player choose how to deal with people and threats, rather than only choose which prepared scene to unlock. Important paths in code include freeing or abandoning the captive, refusing the bandits or helping and negotiating with them, gathering evidence, investing in a crafted weapon, and finishing as any of the four playable classes. These choices must change mechanical state and later reactions, not just dialogue.

**What current automated paths prove (Ch1 coding tip lineage through `d934466` / `03c0f93`):** the primary Rogue journey carries craft and captive decisions into the Warden encounter and chapter completion; refusal preserves IOU / hush-gold residue through Caldus; alternate mercy can use the green hand for social evidence; abandon leaves Pit residue; Mara has a corridor coda after the Caldus Warden report; all four classes report the Warden fall; optional Echo-shard vault spend surfaces first-attack advantage in structured beats/chips. Linked E2Es also check reload state. This is meaningful integrated evidence, not proof that the whole Chapter One experience is complete or enjoyable.

**Friend player beat map (item 17):** verifiable journey beats for invites and machine acceptance layer A — each tied to a named E2E spec, pytest anchor, or documented gap — live in [`docs/friend-player-journey-beats.json`](../docs/friend-player-journey-beats.json) and [`docs/NIGHTLY_DEVELOPMENT_STATE.md`](../docs/NIGHTLY_DEVELOPMENT_STATE.md) § Friend player definition.

**Current product gap:** painted presentation is not delivered chapter-wide. [`LOCATION_ART_BRIEFS.md`](../docs/LOCATION_ART_BRIEFS.md) records painted art for 1 of 9 locations; scenic SVG plates cover the rest. The Play screen still needs to read as the painted fantasy target across locations while preserving engine proof.

### 1. Classes in Chapter One

Four MVP classes are playable at creation: fighter, rogue, cleric, wizard (`app/engine/ruleset_v1.py`, `character_creation.py`). Scene-relevant features are modeled (Second Wind / Action Surge / Dueling; Sneak Attack and Hide; Channel Divinity and Bless; cantrips and Mage Armor). Reference catalog classes beyond these four are tooltips only. Vertical Finish E2Es prove each class can complete the spine without API story seeds.

### 2. Spine and moral forks

Spine: Cellar → Corridor/Mara → Shrine/Caldus + altar moral → Market/Nib + bell → Bandit evidence and wounded moral → optional River/Crypt → Vault prep (captive) → Pit / Bell Warden → report to Caldus → `chapter_one_complete`. Forks that must remain mechanical: altar take/respect, help/refuse bandits (IOU / ledger), free/abandon captive, craft or skip Magic Weapon imbue. Aftermath: Mara coda, Caldus tone, Pit atmosphere, Nib prices where flagged.

### 3. Encounter structure (SRD-shaped)

Random pools live in `app/engine/locations.py`. Scripted beats include first shadow (spark residue), crypt relic, vault descent spawn, and Bell Warden boss with phase-II Bell Chorus save. Chapter One may award different XP than raw SRD CR tables when `encounters.py` documents the house amount. Prep flags (ledger brief, freed prisoner, optional Echo-shard weakness) modify the Warden fight without becoming mandatory keys.

### 4. Economy (SRD-derived, chapter-tuned)

Gold, shop prices, and quest payouts are engine-owned (`app/engine/economy_balance.py`, `quests.py`). Bell return grants XP plus gold (`QUEST_BELL_RETURN_GOLD_GP`, reduced if `mc_took_altar_gold`). Nib bargain / `mc_bandit_owed` can change prices until chapter complete. Craft consumes white/green shards and spark residue — never the Echo shard (`item_crafting.py`). No green-shard combat drops.

### 5. Progression

MVP level cap is `MAX_MVP_LEVEL = 5` (`ruleset_v1.py`). Level-up threshold is 100 XP (`XP_THRESHOLD` / `XP_PER_LEVEL` in `service.py` and `chapter_one_progression.py`). Story XP awards (bell, vault route reveal, bandit evidence, first descent) are the designed path to the Warden’s level-3 gate. Hitting the vault gate by repeating search actions is a known pacing concern when helpers or players grind surveys.

### 6. Memory surfaces

Authoritative long-term memory is quest flags plus `campaign_facts` (`app/campaign_facts.py`). Lite NPC lines are **quest-flag templates** and do not iterate every Campaign Memory row ([`docs/CONTENT.md`](../docs/CONTENT.md)). ScenePackage may expose `campaign_recall` for Normal/presentation; Lite must stay free and honest about what it knows.

---

## Implementation contracts (code ↔ GDD names)

These names are frozen to match code. Do not reintroduce older wording that contradicts them.

### Magic Weapon craft imbue (house rule, not cast spell)

Chapter One “Magic Weapon” on a worn sword is a **craft imbue**: one green shard + one `spark residue` via `imbue_crafted_gear` / `_imbue_carried_weapon` in `app/engine/item_crafting.py`, applied through equipment enchantment fields (`equipment.py` attack/damage bonus helpers). It is **not** casting the SRD Magic Weapon spell from a slot. Bless and other concentration spells remain SRD-shaped spell casts. Echo shard cannot be dismantled or spent as an imbue reagent.

### Hide in combat (L1 house, L2+ Cunning Action label)

`try_hide_in_combat` in `app/engine/class_features.py`: Rogues may Hide as a **bonus action from level 1** (intentional Ch1 deviation — SRD Hide is an action until Cunning Action at rogue 2). At level ≥ 2 the same action is labeled **Cunning Action: Hide**. Success is Stealth total ≥ 12 (not opposed Perception). Failure sets `attack_disadvantage` (homebrew “exposed”), not prone/frightened. Older “L1-only Hide” docs are obsolete; L2+ Dash/Disengage Cunning options are separate (`use_cunning_dash`, `use_cunning_disengage`).

### Healing Word action economy (ENGINE vs RULESET)

**ENGINE authority:** `SPELL_META["Healing Word"].casting_time == "bonus"` in `app/engine/spells.py`; spend path via `BONUS_ACTION_SPELLS` in `app/engine/combat_action_economy.py` and `frontend/src/combat/combatEconomy.ts` (`spellEconomySlot`). Play UI states that Healing Word uses the bonus action (`sharedPlayUI.tsx`). **RULESET / pin:** `data/srd/5e-bits-2014/5e-SRD-Spells.json` lists `"casting_time": "1 bonus action"`. Thin `app/engine/srd_spells.json` omits casting_time — display and economy must follow ENGINE + pin, never invent “1 action” from the thin file.

### Uncanny Dodge UI / engine state

Rogue Uncanny Dodge is implemented as a reaction window: `uncanny_dodge_offer_available` / `open_uncanny_dodge_reaction_window` in `app/engine/reactive_spells.py`, resolution in `GameEngine._resolve_uncanny_dodge_reaction` / `beat_reaction_uncanny_dodge`. Gate: rogue, level ≥ 5, reaction free, `uncanny_dodge_available`. Combat UI can offer `uncanny_dodge` when pending (`chapter-one-complete-ui-helpers.ts`). Chapter One’s Warden gate is level 3; Uncanny Dodge is reachable only near the MVP level cap, not on the default L3 boss path.

### campaign_facts vs Lite NPC flag templates

`app/campaign_facts.py` stores structured recall rows (with legacy backfill from quest flags). Lite NPC dialogue uses **quest-flag templates** and does not walk every `campaign_facts` row ([`docs/CONTENT.md`](../docs/CONTENT.md)). Do not require Lite to narrate full Campaign Memory; do not treat a Lite line as proof that a fact is absent from `campaign_facts`.

### Painted plates 1/9 vs visual target

Only The Whispering Cellar ships a painted WebP (`locationPlateSrc` → `/locations/whispering-cellar.webp`). Other Chapter One locations use scenic SVG plates (`PlaySceneIllustration.tsx`, scene previews). Fantasy target JPG remains the design bar, not current completion.

### XP / vault search pacing

Designed progression uses idempotent story XP in `chapter_one_progression.py`. Some E2E helpers still loop `search the vault` to reach level 3 when awards fall short (`chapter-one-complete-ui-helpers.ts` / `chapter-one-e2e-helpers.ts`). That helper behavior is not the intended player fantasy; fixing natural pacing without gate-lowering remains an open concern.

### Echo shard — not consumed by craft, not a mandatory key

Crypt relic can grant an Echo shard. Optional uses: vault bells prep (`chapter_one_prep.try_echo_shard_vault` — advantage on first Warden attack) or river parting (`waterway_arc.try_river_echo_shard`, consumes). Primary completion paths intentionally skip spending it. Craft dismantle/imbue must refuse Echo (`item_crafting.py`). Chapter completion does not require the shard.

---

## The campaign after Chapter One

Chapter One is the first adventure, not the campaign’s final scope. A continuation should treat the hero, abilities, equipment, inventory, important decisions, NPC relationships, and unresolved obligations as real inputs. No Chapter Two content or implementation is promised by this GDD.

The reference catalog includes more classes, races, spells, monsters, and items than the Mini App currently plays. A catalog entry is not a player experience. Extend those systems when a reachable situation needs them and the player can use them to change what happens. Blue shards, NFTs, extra equipment slots, and durability remain later-layer concepts in [`equipment-five-layer.md`](equipment-five-layer.md), not requirements for Chapter One’s core loop.

---

## Product direction for current delivery

The product line is the long-term Roll&Die campaign. The current delivery focus is to make the existing Chapter One adventure feel like one coherent, persistent game across exploration, social situations, and combat. Shared engine foundations can progress alongside it when they have concrete reuse across that campaign and stay within the existing architecture. The accepted primary and alternate journeys are foundations to deepen and present well; they are not a declaration that all of Chapter One or the campaign product is finished.

Prioritize gaps where the player cannot understand the scene, express a valid intent, see the engine’s true consequence, recognize an NPC’s memory, or resume the same world. Keep the human playtest running alongside implementation. Use its observations to correct the product hypotheses, without treating untested assumptions as facts.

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

**Chapter One scope versus campaign continuation**

This table describes player-facing scope, not a ban on building shared foundations before a later adventure needs them. Extend the existing engine when a real Chapter One requirement or a demonstrated campaign-wide reuse case calls for it.

| Chapter One (first release) | Campaign continuation (later) |
|---|---|
| The fights, items, and spells the existing chapter already calls | The rest of the 319 spells, as an effect is needed by a scene |
| Four playable classes at low level, with only scene-relevant features modeled | More class depth when a reachable adventure situation needs it; other classes can remain reference catalog |
| Conditions the pin lists and the engine enforces | A condition the pin does not list (Sanctuary) stays out |
| Magic Weapon as a craft imbue on a carried weapon | The 362 magic items as a catalog browse |
| Monsters the chapter spawns (shadow, skeleton, kobold, bandits, Warden, …) | The 334-monster book |
| SRD 2014 / 5.1 | Not the 2024 revision |

---

## Owner frozen mandate (incorporated — do not fork)

Frozen 2026-12-09 as the last Chapter One completion instruction. Finish the adventure; do not reinvent the product.

1. **RPG ≠ story route alone.** Class, abilities, equipment, and judgment must matter — or we shipped an interactive story, not an RPG.
2. **Freedom with engine trust.** The player may propose solutions; the engine decides legality, cost, roll, and outcome.
3. **Chapter One is not a feature checklist.** Systems must be good where the player needs them. No grind, no mandatory enchanted weapon, no single correct path.
4. **Do not move the finish line.** Once the agreed DoD is met, new ideas are future work — not new blockers.

**Content item dimensions (never collapse):** reference → mechanical → rules-correct → integrated in a player path → presented → persisted → reusable (second natural case). A catalog row is not a working ability.

**Softlock gate before calling Ch1 player-ready:** required items recoverable; gates understandable; optional routes do not silently void the spine; L3 reachable without grind; no hidden developer-only actions; reject/clarify never mutate; UI/journal/world agree.

**Release readiness is a separate gate** from coding DoD: Railway SHA, Android + iOS Telegram WebView, auth/resume, Lite free / Normal billing integrity, then unguided human playtest. Playwright ≠ WebView.

### Visual direction — owner decision needed

Two design authorities still conflict:

| Source | Claim |
|---|---|
| [`direction.md`](direction.md) | Light parchment / printed-module / Literata+Source Serif / oxblood accent; “do not hand-edit.” |
| [`FANTASY_PLAY_VISUAL_SYSTEM.md`](FANTASY_PLAY_VISUAL_SYSTEM.md) + shipped UI | Telegram-dark stone/metal/gold chrome; parchment only on Scene Context; Literata + Manrope; fantasy target JPG. |

**Proposal (needs owner pick — agents must not rewrite both):** keep **Fantasy Play / dark chrome** as the live Mini App visual system; mark `direction.md` **historical / deferred light theme** in [`docs/DOC_TRUTH_MAP.md`](../docs/DOC_TRUTH_MAP.md). Do not re-skin Play to parchment-light without an explicit owner decision.

## Known gaps (code short of GDD intent)

| Gap | Remediation (one line) |
|---|---|
| Painted plates still 1/9 vs fantasy target | Commission remaining WebPs per `LOCATION_ART_BRIEFS.md`; wire via `locationPlateSrc`. |
| Vault survey as XP path (helpers used to grind) | Story budget reaches L3 without evidence; UI helpers fail loudly instead of surveying — do not lower Warden gate. |
| Detect Magic still not a mechanical effect | Model a real scene effect or keep it catalog-only — no fake success. |
| Sanctuary dirty / unpinned | Keep unstaged until pin + condition contract exist. |
| Telegram WebView + Railway SHA unverified | Human invite gate; run device + runtime SHA checks before closed invites. |
| Human playtest not yet recorded | Run 2–3 unguided non-dev sessions; feed clarity/difficulty notes into fixes. |
| Generic D6 `_explore` still present as progress feel | Demote survey chips; keep focused Open Intent / quest handlers as the spotlight. |
| `direction.md` vs Fantasy Visual System | Owner decides; proposal above — Fantasy live, direction deferred. |

---

## CONTRADICTIONS (hard design decisions kept against naive SRD)

These are intentional. Do not “fix” them to match a pure SRD reading without an owner decision.

1. **Rogue L1 bonus-action Hide** — SRD makes Hide an action until Cunning Action (L2); Ch1 grants bonus Hide at L1 for solo Sneak Attack setup (`try_hide_in_combat`).
2. **Magic Weapon via craft imbue** — not a leveled spell cast; house craft route with green shard + spark (`item_crafting.py`).
3. **Hide success DC 12 flat** — not a contest vs passive Perception; failure applies exposed disadvantage, not SRD conditions.
4. **Echo shard optional** — may be consumed for vault advantage or river crossing, but is never a mandatory chapter key and never a craft reagent.
5. **Chapter XP ≠ always SRD CR XP** — `encounters.py` documents house awards where the chapter differs.
6. **Lite NPC memory ≠ full `campaign_facts` walk** — flag templates only; structured facts still persist for Normal/recall and future chapters.
7. **Warden level gate stays** — tier 3 / level ≥ 3 and `vault_unlocked` are not lowered for pacing convenience.

---

## Competitors and product distinction

**Public feature scan checked 2026-12-08.** These sources describe what the products say they offer. This is not an independent usability review, a market-size study, or evidence that Roll&Die is better.

| Product | Publicly described capabilities | What it means for Roll&Die |
|---|---|---|
| [AI Dungeon](https://help.voyage.io/faq/the-memory-system) | Its current Memory System describes automatic story summaries and retrieval of relevant story details. | Persistent story memory is already part of the category; “the AI remembers” is not a differentiator by itself. |
| [Friends & Fables](https://fables.gg/) | Markets an AI Game Master, campaign memory and customization, branching quests, tactical 5e combat, maps, world tools, image generation, and cross-platform play. | AI narration, tactical rules, world tools, and imagery already coexist in a competitor’s offer. Do not claim those ingredients alone make Roll&Die unique. |
| [AI Game Master](https://www.aigamemaster.app/) | Markets a D&D-inspired solo or group mobile RPG with typed actions, turn-based dice combat, progression, and imagery. | Mobile solo fantasy, free-form text, dice, progression, and images are also not unique on their own. |
| [RealmTap](https://realmtap-official.itch.io/realmtap) | Describes a solo-developed fantasy RPG playable inside Telegram, with hero progression, creature collection, expeditions, builds, and PvP. | Telegram is an existing venue for fantasy RPGs, not an advantage without a strong player experience. |

The product bet is the complete integration: an illustrated situation that is easy to understand on a phone; free text and contextual actions that reach real rules; an engine that owns outcomes; NPCs and later scenes that react to stored facts; and a persistent campaign that can be resumed in short sessions. The player should feel that their decisions create the adventure. This is a distinction to test through real play and comparison, not a proven competitive advantage.

---

## How to use this GDD

1. Read this document in full before making a product decision. Use it for the intended player experience and design constraints.
2. Use code and tests to establish what is implemented. Use an exact-SHA Actions result for CI, real Telegram devices for WebView evidence, and unguided players for usability and fun evidence.
3. Use [`docs/NIGHTLY_DEVELOPMENT_STATE.md`](../docs/NIGHTLY_DEVELOPMENT_STATE.md) for the current operational handoff, and [`docs/HISTORY_INDEX.md`](../docs/HISTORY_INDEX.md) for chronology. If a status document lags the checked branch, say so instead of repeating its old claim as current.
4. Treat Chapter One as the current delivery focus and the persistent campaign as the product line. Preserve engine authority, campaign state, and gates. Develop shared foundations when their player value and campaign reuse are concrete; do not invent a parallel engine or mistake catalog breadth for a finished player experience.
5. On every scene transition, hide or close the previous combat card, journal, or intro before the next scene becomes active. Verify that the previous screen is no longer visible or active.
6. When code and this GDD disagree on an implementation claim, update this file and cite the path or symbol. Put intentional SRD deviations in CONTRADICTIONS, not in silent prose.

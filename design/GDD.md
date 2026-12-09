# Game design — Doupě Draka (Roll&Die)

**This is the first document any agent reads.** Before code, docs, tasks, or any other instruction, read this file in full. That step is mandatory. Skipping it is a process failure, and review should catch it.

It does not replace code, CI, or [`docs/NIGHTLY_DEVELOPMENT_STATE.md`](../docs/NIGHTLY_DEVELOPMENT_STATE.md). If this file and the code disagree, believe the code, then fix this file.

Chapter One reference briefs: [`chapter-1-requirements.md`](chapter-1-requirements.md), [`chapter-1-integrated-pass.md`](chapter-1-integrated-pass.md). They inform the design; they are not a competing product roadmap.

Player loop one-pager: [`docs/CORE_LOOP.md`](../docs/CORE_LOOP.md). Chronology spine: [`docs/HISTORY_INDEX.md`](../docs/HISTORY_INDEX.md).

**Product vision alignment: 2026-12-08.** This revision records the owner’s product direction and separates that target from implementation evidence. Code, exact-SHA CI, player-path verification, Telegram WebView checks, and human playtests are different kinds of evidence; see “Current evidence snapshot” below.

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

All game surfaces must support this loop. Character, inventory, journal, map, combat, and narration are not independent feature collections; their displayed facts must agree with the engine and with the world the player sees next.

### Mobile presentation

The Play screen should make the fantasy situation legible at a glance. The target composition is a prominent location or encounter illustration at the top, concise scene text, and three prominent contextual action chips below it, with free-text input easy to find and use. Three is a layout target for the primary suggestions, not a limit on what the player can do or on how many valid actions a scene can offer. Show additional useful actions when the situation calls for them; free text remains available throughout. Every suggestion must be valid in the current scene and lead into the same engine path as typed intent.

Combat keeps this same scene-first presentation while making turn, target, distance, action, and resource state readable. Avoid turning the main play surface into a dense text dashboard or substituting generic SVG silhouettes for finished location art. Use responsive layouts, safe areas, accessible labels, and touch targets appropriate to Telegram Mini Apps; Telegram supports full-screen portrait and landscape experiences and exposes safe-area information in its [Mini Apps documentation](https://core.telegram.org/bots/webapps).

The fantasy target is [`visual-reference/play-screen-fantasy-target.jpg`](visual-reference/play-screen-fantasy-target.jpg). It is a design reference, not proof that the current UI matches it. Chapter One’s visual target covers all nine existing locations as a coherent set of scene illustrations; one finished plate is not chapter-wide completion. Illustration, atmosphere, hierarchy, and mobile interaction are part of the game experience, not a polish phase after mechanics.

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
- Keep the Vault and Bell Warden gates intact. Do not invent loot, spend the Echo shard, or lower a gate to satisfy a test.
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
6. **Keep progression meaningful and gates intact.** The Vault of Echoes and Bell Warden’s Pit stay behind `vault_unlocked`. The Warden stays a tier-3 fight (level 3). The player must earn access through meaningful adventure events, never by being forced to repeat the same search or action for XP. Do not lower gates or add fake loot.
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
- **Waiting on CI between commits.** The nightly prompt said push and stop until the exact SHA went green. Sessions idled, then repeated. This history explains the move toward continuous work; it is not a definition of product progress.
- **Testing detached from the player journey.** Suites grew around craft buttons and spell names while the chapter conversation still ignored the sword. The lesson is to prove the integrated player outcome, not just the presence of a mechanic or catalog entry.
- **Craft without a later scene.** The sword was true in the pack and in combat, and still invisible to Caldus. Later UI and engine work connected the sword to more scenes; the current evidence snapshot describes what the automated journeys prove now.
- **Friends invites.** Checklist exists. Physical Telegram WebView and the Railway runtime SHA are not confirmed. Do not call Chromium a phone pass.
- **Status docs can lag the branch.** At the 2026-12-08 alignment check, `docs/NIGHTLY_DEVELOPMENT_STATE.md` named `fe53d1c` while the branch tip had advanced to `6d5cdc0`; `docs/REPO_STATUS_CURRENT.md` was older still. The dated evidence snapshot below records the current checked SHA and exact CI run. When these documents drift again, use code and exact-SHA CI for implementation truth, then update the operational handoff as part of the relevant work.
- **Returning the bell while Caldus still sees the sword.** Written into the working tree after `ea9aa3c` and not committed when this document was written. The Playtest for that return was interrupted. It is not shipped until a commit exists.

### What failed in ways worth remembering

- A journal line that contains both “an enemy appears” and the hero’s attack used to keep the combat intro up and hide the weapon bonus. The strike has to win over the intro (`8d2fd8b`).
- When an enemy wins initiative, the first attack beat is theirs. The stakes line used to show only that miss and hide her enchanted hit (`d89f09d`).
- Map travel in the test harness can call a place unreachable while the adventure chip for the same hop is sitting on screen. Prefer the chip the player sees. Do not “fix” reach by opening the vault.
- A dirty Sanctuary tree fails the SRD extract gate and a “not modeled” assertion. Deselect it. Do not weaken the assertion.
- README’s “these spells have real effects” list is shorter and older than the engine. Do not treat README as the spell contract.

---

## Current evidence snapshot — 2026-12-08

This is a dated snapshot, not a second operational status document. For newer runtime facts, consult code, the exact Actions run, and [`docs/NIGHTLY_DEVELOPMENT_STATE.md`](../docs/NIGHTLY_DEVELOPMENT_STATE.md). At the time of this alignment the live state document still named `fe53d1c`, while the checked branch tip was one commit ahead.

| Claim | Evidence and limit |
|---|---|
| **Product direction** | Designed here: a persistent solo campaign, with Chapter One as its first complete adventure. Retention, fun, and the strength of the differentiator remain hypotheses. |
| **Code revision** | `agent/nightly-development` at `6d5cdc0da57db5f87dbb3d8db04e7d62c348009e`. The working tree also had unrelated spell and combat work in progress; it is not part of this SHA or proof. |
| **Exact-SHA CI** | GitHub Actions CI run [47918002713](https://github.com/RadaCz/DoupeDraka/actions/runs/47918002713) completed successfully for that exact SHA. This is CI evidence only. |
| **Integrated automated paths** | [`rogue-spark-imbue.spec.ts`](../frontend/e2e/rogue-spark-imbue.spec.ts) covers a fresh Rogue journey through gameplay crafting, weapon use in combat, a captive choice, the Warden, `chapter_one_complete`, Caldus, and reload. [`chapter-one-complete-ui.spec.ts`](../frontend/e2e/chapter-one-complete-ui.spec.ts) covers the refusal and IOU path. [`chapter-one-alternate-path.spec.ts`](../frontend/e2e/chapter-one-alternate-path.spec.ts) covers mercy, a green-hand social success, chapter completion, Caldus, and reload. [`phase3a-bandit-open-intent.spec.ts`](../frontend/e2e/phase3a-bandit-open-intent.spec.ts) covers free-text evidence, Caldus’s reaction, and reload. These are automated Chromium journeys, not proof of enjoyment or mobile WebView quality. |
| **Rules and pacing detail** | The primary path reaches and defeats the Warden under the existing level gate. If other XP awards leave the Rogue short, its test helper can repeat Vault searches up to eight times to reach level 3. That proves a route through the gate, not that the intended play feels well paced; repetitive search is an open gameplay concern. The path verifies Magic Weapon in an earlier fight; it does not assert the +1 bonus on a specific Warden hit. |
| **Illustrated presentation** | The current commission record says 1 of 9 Chapter One locations has a shipped painted WebP; the remaining locations use SVG illustrations. The target image-led Play composition is designed but not yet delivered across the chapter. See [`LOCATION_ART_BRIEFS.md`](../docs/LOCATION_ART_BRIEFS.md). |
| **Telegram WebView / Railway** | Physical Android and iOS Telegram WebView play and the Railway runtime SHA are not verified. |
| **Human playtest** | The target groups and fun claims have not been validated by unguided non-developer playtests. This evidence gap does not prevent implementation from continuing. |

The current UI paths demonstrate meaningful parts of the loop, but they do not prove the full product vision. In particular, they do not certify the image-led presentation across locations, fun for the three target groups, or a later chapter consuming all carried-forward state.

---

## Player loop

**During a session.** The player sees an illustrated place and a concise, understandable situation. They type an intention or choose a relevant action. The existing engine decides the outcome. The scene and NPCs respond to that result; the journal and character surfaces show the same state.

**Between sessions.** The player can leave after a meaningful beat and return to the same hero, campaign facts, inventory, and obligations. A later scene uses that state, so the player sees that earlier choices mattered.

**Across modes.** Exploration, social interaction, and combat use the same action → engine → outcome → world response → persistence loop. The action controls and scene presentation adapt to the situation without changing who owns the rules.

---

## Content pillars

- **An understandable situation.** Every scene makes clear where the player is, what is happening, and what is at stake.
- **Player-authored action.** Czech and English text and contextual actions lead to the same real game. Free text that only produces flavor while ignoring a valid intent is a broken promise.
- **Rules with consequences.** Rolls, abilities, equipment, resources, and combat decisions change what can happen and what the world records.
- **People and places that remember.** NPC knowledge, relationships, quest facts, and physical state agree with the saved engine state.
- **A complete first adventure.** Chapter One reaches a satisfying ending and leaves a credible continuation for the campaign.
- **A reason to return.** The player can resume a persistent world and discover how earlier decisions shape later situations.
- **A mobile fantasy presentation.** Illustrated scenes, concise text, readable actions, and usable free-text input work together in short sessions.

---

## In scope and out of scope

**Current delivery focus — Chapter One**

- The existing Chapter One map, intent pipeline, resolvers, and persistence.
- A complete player journey that integrates exploration, social play, and combat on the same character and campaign state.
- Distinct ways through Chapter One (mercy, refusal, negotiation, craft) that change later possibilities and remain true at the ending and after reload.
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

The existing map provides the material for this adventure: the Whispering Cellar opens the campaign; the stolen shrine bell gives the player a concrete obligation; Caldus names the problem; Nib and the Goblin Market connect it to the underworld; the corridor, river, crypt, bandit camp, altar, Vault, and Bell Warden’s Pit offer danger, discovery, and alternatives. The Vault and Pit remain gated by the real quest and level state.

Chapter One should let the player choose how to deal with people and threats, rather than only choose which prepared scene to unlock. The important paths already represented in code include freeing or abandoning the captive, refusing the bandits or helping and negotiating with them, gathering evidence, and investing in a crafted weapon. These choices must change mechanical state and later reactions, not just dialogue. An alternative is meaningful when it changes at least one future possibility and leaves a consequence the player can recognize later.

**What current automated paths prove:** the primary Rogue journey carries craft and captive decisions into the Warden encounter and chapter completion; the refusal route preserves its IOU and hush-gold residue; the alternate route can use the green hand to secure social evidence without fighting the captain. The linked E2Es also check Caldus’s report and reload state. This is meaningful integrated evidence, not proof that the whole Chapter One experience is complete or enjoyable.

**Current product gap:** the full visual presentation is not delivered. [`LOCATION_ART_BRIEFS.md`](../docs/LOCATION_ART_BRIEFS.md) records painted art for 1 of 9 locations and SVG illustrations for the rest; all nine existing locations are in the Chapter One visual target. The Play screen still needs to read as an illustrated adventure scene with concise context, prominent suggestions, and free text, while preserving the engine proof described above.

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
| Magic Weapon as an imbue on a carried weapon | The 362 magic items as a catalog browse |
| Monsters the chapter spawns (shadow, skeleton, kobold, bandits, Warden, …) | The 334-monster book |
| SRD 2014 / 5.1 | Not the 2024 revision |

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

# Chapter One requirements

## Mission

The goal for Roll&Die is to create a fantasy RPG that a player starts because they want to experience another adventure, not because they want to try another AI feature.

Every design decision should be judged by whether it serves a player who comes back for the adventure itself.

This is why the brief exists, and why the active execution order exists: close out crafting, deliver one coherent first chapter, make the play styles truly distinct, finish open intent and the living world, finish the combat experience, and finish the visual intent.

## Use this brief

This file is not documentation to leave behind. It drives the work.

Review it before starting any new work. The active execution order is the six-item list below. Each item should have a concrete next action derived from this brief, not from the last small fix that was easy to commit. The earlier four priorities are refined into that list. They are not a second queue.

Owner brief for what the first chapter has to be. Not a status log. Not a license for new rooms, a second engine, or more spell-modeling commits.

Related records, not substitutes: [`chapter-1-integrated-pass.md`](chapter-1-integrated-pass.md), [`equipment-five-layer.md`](equipment-five-layer.md), [`FANTASY_PLAY_VISUAL_SYSTEM.md`](FANTASY_PLAY_VISUAL_SYSTEM.md), [`CHAPTER_ONE_PLAYTEST_V1.md`](CHAPTER_ONE_PLAYTEST_V1.md), [`docs/NIGHTLY_DEVELOPMENT_STATE.md`](../docs/NIGHTLY_DEVELOPMENT_STATE.md).

---

## North star

Do not try to be better than the competition by having more spells, more locations, or more text. Be better by making the player live through something other games cannot offer.

This governs the active execution order below.

## Competitive advantage

You play a story someone wrote. You play a story that emerges from what you actually do.

The second line is the game. The chapter is not a script the player walks. It is a situation that changes because of what they chose, what they spent, what they spared, and what they carried out.

What we offer instead of a longer list:

- **Real freedom.** The player acts in their own words, in Czech or English, and the engine resolves a real action. A sentence that only becomes narration is a failure of this promise.
- **A living world.** Places, people, and objects remember. Help, refusal, gold, and a sheathed blade are still true after reload.
- **Real RPG mechanics.** The engine owns hit points, slots, rolls, reach, inventory, and craft. The narrator describes the outcome. It does not invent one.
- **An adventure with consequences.** Escalation, surprises, and the ending have to be able to go another way. A decision that cannot change the next scene is not a decision.
- **A reason to play again.** The payoff and the loose end should make a second visit feel different, not like a replay of the same paragraphs.

## Four different games from the same situation

Same chapter. Same places. Four players, four games, because the story is what they did.

1. One player frees a prisoner. That person later stands with them as an ally.
2. Another releases the prisoner, then abandons them. Later they find out the help they needed is gone.
3. A third avoids the fight, persuades the bandits, and leaves with their supplies.
4. A fourth defeats a Shadow, breaks down its equipment, and crafts weapons that matter in the final confrontation.

None of these is a bonus paragraph. Each one has to be a different state the engine still holds when the ending arrives.

## After the campaign — sharing

Later, when a playthrough is actually theirs, the player can show it. This is not a feed and not a new chapter. It is the story the engine already kept.

- A shared character card, and the story that belongs to that character.
- A short visual summary of the adventure.
- The interesting moments.
- The decisions from the campaign.
- A comparison of different solutions to the same situation.
- A simple invite that brings a friend into one's own adventure.

Sharing only works if the four games above are real. A card that retells a script is the first kind of story. A card that shows who they freed, what they spent, and what they crafted is the second.

---

## First-chapter story requirements

The chapter needs a real story rhythm.

- **One true beginning.** The player knows where they are, why they are there, and what the first pressure is. The cellar is that door, not a menu of systems.
- **A reason the danger escalates progressively.** Each stretch should be harder or more costly than the last for a reason the player can feel: a wound, a debt, a darker room, a choice that closed a door. Difficulty does not jump because a new location was added.
- **Interesting characters.** Mara, Nib, Caldus, the bandit, the captive, and the Warden have to want something. They are not signposts.
- **Surprises.** At least one turn of the chapter should not be the outcome the player assumed, and it should come from the situation, not from a paragraph dropped on top.
- **Consequences.** Mercy, greed, and retreat have to remain true in a later scene and after reload.
- **Decisions.** The player chooses. The scene offers a real fork, and both paths are played by the engine.
- **A satisfying payoff / reward.** The ending pays the risk: the bell, the report to Caldus, the gear or gold they actually earned. The reward is something they can hold or remember, not a summary.
- **A reason to return.** Something unfinished, owed, or changed should make coming back matter.

No new locations. The rhythm is played on the chapter that already exists.

## Active execution order

This six-item list is the active execution order. It replaces the earlier four priorities. These are the things to build next, in this order, because they serve a player who comes back for the adventure itself. Do not start the next item by abandoning the one above it half-finished.

1. **Close out crafting.** Finish the ladder already in [`equipment-five-layer.md`](equipment-five-layer.md): spare gear to white shards, five white to one green, imbue with the green and the first shadow's spark. Five green to one mundane catalog piece stays scarce. Echo stays protected. Do not add a second craft system, a green drop, or the blue / NFT rung.
2. **Deliver one coherent, professional first chapter.** One hero, own words, from the true beginning through the payoff, with reload keeping the truth. The story rhythm in this brief is the standard. Free text that the scene already supports must hit the existing resolver. No new locations.
3. **Ensure truly distinct play styles.** Different ways to solve the same situations, as in the four emergent examples already in this brief. Each one has to be a different state the engine still holds when the ending arrives, not a bonus paragraph.
4. **Finish open intent and the living world.** The player acts in their own words, in Czech or English, and the engine resolves a real action. Places, people, and objects remember after reload. A sentence that only becomes narration is a failure of this item. No second engine, and no new rooms as the way to finish it.
5. **Finish the combat experience.** A fight the player can read, lose, and learn. Not a longer spell list, and not a second combat engine. Hybrid combat stays evaluate-only.
6. **Finish visual intent.** The play screen should become the fantasy target (`design/visual-reference/play-screen-fantasy-target.jpg`), and the places the player already visits should look like those places. Chrome and plates, not new rooms.

**Spell-modeling is stopped as its own chain.** Do not add commits whose only job is to name another spell result or to model another spell. In-flight spell work, including anything still unstaged, stays unstaged unless a later item in this list actually needs it. Sanctuary stays unmodeled until an extract actually contains it. Do not ship it to fill a list.

## Commit discipline

Fewer, more meaningful commits. A commit has to change what the player can do, see, or rely on.

Do not ship a commit whose substance is a small wording fix of the kind already complained about: labels such as "drop", "extract", or "use unbroken attack". Wording rides along inside a slice that has a player-visible result. It is not the slice.

One reviewable slice is one commit. A CI repair is a separate commit, and only for a real failure. Do not stack another spell-naming or copy tweak on top to keep the branch moving.

---

Work stays on `agent/nightly-development`. No merge to `main`. No production deploy. Engine and director stay the only resolvers.

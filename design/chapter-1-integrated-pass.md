# First chapter — integrated gameplay and replayability pass

Living mandate for autonomous work on `agent/nightly-development`. The authoritative design, including history and development principles, is [`GDD.md`](GDD.md). This pass does not replace [`chapter-1-requirements.md`](chapter-1-requirements.md). That brief stays the north star: adventure over another AI feature. The active order is inventory crafting, the Chapter One journey, distinct play styles, consequences on the existing chapter, combat, then visual identity. Fewer commits. Each one has to change what the player can do.

The full Czech wording of this pass was not attached to the handoff that recorded it. The sections below are the owner instructions as given for this pass. If a later Czech original arrives, this file is updated to match it. It is not a second ruleset.

## What this pass is for

Roll&Die should be one first chapter a player can live through more than once, because what they did is still true. Not a longer spell list, not a new map, not a narrator feature.

## Audit before new work

Before a slice, load the real `HEAD` of `main` and `agent/nightly-development`. Do not assume an old SHA. Check tip CI. Look at crafting and enchantment, economy and inventory, combat, spells and classes, Open Intent, ScenePackage, NPC memory, flags, journal, the Chapter One quest flow, and Mini App end-to-end coverage. Use evidence that already exists. Pick the largest player-facing gap that the priority order allows.

## Autonomous cycle

One bounded slice. Real player value. Existing engine and director only. Czech and English when the player speaks. Prove it. One meaningful commit. Push `agent/nightly-development` only. Update this file's "now" note. Then begin the next slice.

## Keep moving

After each coherent slice lands, begin the next coherent slice immediately.

- Do not pause for CI between slices.
- Do not ask for permission between slices.
- Do not end the work session between slices.
- CI is checked in the background. A red result pauses only that slice, not the whole line.
- Stop only when the Chapter One handoff is complete, or a real blocker cannot be worked around.

The owner gives ideas and product direction. The agent triages and completes coherent player stages across existing layers. Local commits remain small and atomic; related work is verified together and batch-pushed. The playable chapter is the only product line.

## Hard limits

No parallel engine. No second combat system. No billing changes. No production deploy and no secrets. No force push. No automatic merge to `main` after the one authorized fast-forward that brought `main` up to the green Aid tip. Do not weaken tests. Sanctuary stays unstaged unless an extract actually contains it and the chapter playthrough needs it. The engine owns mechanics.

Spell-modeling commits stay stopped unless that spell is required for the chapter playthrough being finished.

## How a slice is built

The game develops in three layers, in this order:

1. **Scene** — what the player sees and does, written as text and layout, before code.
2. **Wiring** — connect that scene to the existing engine, only as much as the scene needs.
3. **Safety net** — one test at the end that the wiring held. Not a test at the start, and not a test for every detail.

Player experience leads. Technical work serves it.

## Scene — shrine bell, sword still true

Reed is at the Shrine of the Forgotten. The shortsword she enchanted is still on her hip. She talks to Caldus about the stolen bell, with the chip that is already there: “Talk to Caldus about the shrine bell” / “Promluvit s Caldusem o chrámovém zvonu”. He still gives her the errand and still names Nib at the Goblin Market. The next sentence of that same journal entry, in the story card under the shrine, is:

“Caldus notices the magic weapon still resting on your shortsword.”

In Czech that line is: “Caldus si všímá magické zbraně, kterou stále neseš: krátký meč.”

No new chip, panel, gold, or XP. The vault stays locked. If she asks about the bell again while she still wears that sword, the reminder about Nib keeps the same sentence. An ordinary weapon gets no glance. A worn weapon she crafted, or one that carries a different enchantment, gets one matching sentence in that same place.

## Scene — Nib hands over the bell

Reed is at the Goblin Market with that same shortsword still worn and Caldus’s errand accepted. She asks Nib about the shrine bell, with the chip already there: “Ask Nib about the shrine bell” / “Zeptat se Niba na chrámový zvon”. He still admits the theft and still hands her the bell. The next sentence of that same journal entry is:

“Nib's eyes stick on the magic weapon still resting on your shortsword.”

In Czech: “Nibovi utkví pohled na magické zbrani, kterou stále neseš: krátký meč.”

No new chip, gold, or XP. The vault stays locked. An ordinary weapon gets no glance. A crafted weapon, or a different enchantment, gets one matching sentence in that same place.

## Scene — the bell comes home

Reed walks back to the shrine with the bell and the same shortsword. She returns the bell, with the chip already there: “Return the shrine bell” / “Vraťit chrámový zvon”. Caldus still takes the bell and still pays the same gold. The same journal entry ends with the sentence he used when she took the errand:

“Caldus notices the magic weapon still resting on your shortsword.”

No new reward. The vault stays locked until she asks him about it later. An ordinary weapon gets no glance.

## Scene — the vault warning

The bell is home. Reed is still at the shrine, still wearing the enchanted shortsword. She asks Caldus about the vault, with the chip already there: “Ask Caldus about the Vault” / the words “talk to Caldus about the vault of echoes”. He still warns that the thief fled toward the Vault of Echoes, and he still says the Bell Warden guards the pit and that she will need experience before that fight. The same journal entry ends with:

“Caldus notices the magic weapon still resting on your shortsword.”

The route opens the way it already did. The Warden’s level gate does not move. An ordinary weapon gets no glance.

## Scene — the vault descent

The route is open. Reed is still wearing the enchanted shortsword. From the shrine she takes the corridor she already knows, then the chip “Travel to The Vault of Echoes” / the words “travel to The Vault of Echoes”. The first descent still starts. The journal still says the vault tests every pilgrim, a kobold scout still darts from the bell-chains, and the creature still has not attacked yet. The same entry ends with:

“On the vault's first descent, the magic weapon still resting on your shortsword catches the bell-light.”

The fight opens on that card, so the same sentence is on the combat story she is reading, not only in the log. The kobold is still that scout. The Warden’s level gate does not move. An ordinary weapon gets no extra line.

## Scene — the captive after the stones

The scout is down. The combat card from that fight is gone. Reed searches the vault. Loose stones still shake free from the ceiling, and she still makes the same Dexterity save. The chained figure is then there. She frees the prisoner, with the chip already there: “Free the prisoner” / the words “free the prisoner”. The chains still give way, the scribe still escapes, she still gains 30 XP, and the Bell Warden still cannot use a reaction in round one. That journal entry ends with:

“The magic weapon still resting on your shortsword is still in your hand beside the captive.”

The falling-stone save is unchanged. The Warden’s level gate does not move. An ordinary weapon gets no extra line.

## Scene — the vault survey

The captive is free. Reed is still in the Vault of Echoes, still wearing the enchanted shortsword. She surveys, with the chip already there: “Survey the area” / the words “search The Vault of Echoes”. The fight just ended, so the engine still answers that searching again so soon reveals nothing new. The Echo shard stays in the vault; she does not spend it. The same journal entry ends with:

“On this survey, the magic weapon still resting on your shortsword is still at your side.”

If that roll starts a fight, the new combat card shows that sentence and does not keep the river fight. The Warden’s level gate does not move. An ordinary weapon gets no extra line.

## Scene — the pit rim

The survey is done. Reed is still wearing the enchanted shortsword. The vault route is already open, so she can walk to the Bell Warden’s Pit. She does, with the words “travel to The Bell Warden's Pit”. The rim still says the freed scribe passed this way and that the Warden stirs below. The same journal entry ends with:

“On the pit's rim, the magic weapon still resting on your shortsword is still at your side.”

She does not attack. The fight still asks for level 3. That gate does not move. The Echo shard stays unspent. No combat card comes back. An ordinary weapon gets no extra line.

## Report

SHA and branch. The player problem. What the player can newly do. Systems touched. How it stays one game. Test evidence, and whether that evidence is API or the Mini App. CI on the exact SHA. Remaining risks. The next priority and why.

## Now

The pack offers the craft steps the engine already resolves. A spare weapon, armor, or shield sends `dismantle the …`. Five white shards on the card send `fuse the white shards` and become one green shard. A worn mundane weapon, with one green shard and one spark residue in the pack, sends `imbue the … with magic weapon` and spends both. Fewer than five whites, a missing reagent, a green-crafted piece, and an already enchanted weapon do not offer that button. The Echo shard stays. Five greens for a catalog weapon stay scarce. Do not add a green drop.

The button does not mark the weapon enchanted. The journal does, after the engine spends the green shard and the spark residue. Free text still reaches the same resolver. Runtime spells and conditions load from `data/srd/5e-bits-2014/` (upstream `7a36b5c`, `/api/2014` only). `data/srd/srd51_*.json` stays reference and CI vocabulary.

Caldus’s errand, Nib’s handoff, the bell’s return, the vault warning, the first descent, freeing the captive, the vault survey, and the walk to the pit rim all name the worn enchanted or crafted weapon. The Warden’s fight stays a level-3 gate. The Echo shard stays off this path. She does not attack the Warden on this path. Do not lower that tier. Do not start a five-green catalog craft. Do not start another SRD extract.

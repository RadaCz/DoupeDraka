# First chapter — integrated gameplay and replayability pass

Living mandate for autonomous work on `agent/nightly-development`. It does not replace [`chapter-1-requirements.md`](chapter-1-requirements.md). That brief stays the north star: adventure over another AI feature. The active order is inventory crafting, the Chapter One journey, distinct play styles, consequences on the existing chapter, combat, then visual identity. Fewer commits. Each one has to change what the player can do.

The full Czech wording of this pass was not attached to the handoff that recorded it. The sections below are the owner instructions as given for this pass. If a later Czech original arrives, this file is updated to match it. It is not a second ruleset.

## What this pass is for

Roll&Die should be one first chapter a player can live through more than once, because what they did is still true. Not a longer spell list, not a new map, not a narrator feature.

## Audit before new work

Before a slice, load the real `HEAD` of `main` and `agent/nightly-development`. Do not assume an old SHA. Check tip CI. Look at crafting and enchantment, economy and inventory, combat, spells and classes, Open Intent, ScenePackage, NPC memory, flags, journal, the Chapter One quest flow, and Mini App end-to-end coverage. Use evidence that already exists. Pick the largest player-facing gap that the priority order allows.

## Autonomous cycle

One bounded slice. Real player value. Existing engine and director only. Czech and English when the player speaks. Prove it. One meaningful commit. Push `agent/nightly-development` only. Check CI on that exact SHA. Update this file's "now" note. Stop.

## Hard limits

No parallel engine. No second combat system. No billing changes. No production deploy and no secrets. No force push. No automatic merge to `main` after the one authorized fast-forward that brought `main` up to the green Aid tip. Do not weaken tests. Sanctuary stays unstaged unless an extract actually contains it and the chapter playthrough needs it. The engine owns mechanics.

Spell-modeling commits stay stopped unless that spell is required for the chapter playthrough being finished.

## Report

SHA and branch. The player problem. What the player can newly do. Systems touched. How it stays one game. Test evidence, and whether that evidence is API or the Mini App. CI on the exact SHA. Remaining risks. The next priority and why.

## Now

The pack offers the craft steps the engine already resolves. A spare weapon, armor, or shield sends `dismantle the …`. Five white shards on the card send `fuse the white shards` and become one green shard. A worn mundane weapon, with one green shard and one spark residue in the pack, sends `imbue the … with magic weapon` and spends both. Fewer than five whites, a missing reagent, a green-crafted piece, and an already enchanted weapon do not offer that button. The Echo shard stays. Five greens for a catalog weapon stay scarce. Do not add a green drop.

The button does not mark the weapon enchanted. The journal does, after the engine spends the green shard and the spark residue. Free text still reaches the same resolver. Runtime spells and conditions load from `data/srd/5e-bits-2014/` (upstream `7a36b5c`, `/api/2014` only). `data/srd/srd51_*.json` stays reference and CI vocabulary.

Next, still priority 1 only if a player still cannot finish a craft step the engine already allows. Otherwise the next gap is one coherent chapter playthrough: a choice the player makes has to still be true later. Do not start a five-green catalog craft. Do not start another SRD extract.

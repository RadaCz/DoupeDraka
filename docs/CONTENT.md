# Campaign Content

> Canonical HEAD/CI: [`REPO_STATUS_CURRENT.md`](REPO_STATUS_CURRENT.md). Engine data in `app/engine/locations.py` is authoritative for connections and pools.

## Connected locations

Location names, connections, encounter pools, discovery text, and arrival beats are
engine-owned data in `app/engine/locations.py`.

| Location | Forward routes | Encounter pool | First-visit beat |
|---|---|---|---|
| The Whispering Cellar | The Sunken Corridor | Kobold, goblin, wolf, bandit | A cold draft curls around the old stone stairs. |
| The Sunken Corridor | Shrine, cellar, river; **The Vault of Echoes** (after Caldus reveals it) | Kobold, goblin, wolf, ghoul | Mara warns that something follows the waterway. |
| The Shrine of the Forgotten | The Goblin Market; back to the corridor | Bandit, ghoul, wolf | Caretaker Caldus asks you to return a stolen shrine bell. |
| The Goblin Market | Shrine; Bandit Camp; **Moonbroken Landing** (after Caldus Warden report) | Kobold, goblin, bandit | Goblin trader Nib watches from a stall of stolen bells. |
| The Moonbroken Landing | Goblin Market | Bandit, goblin, hobgoblin | False Green Hand toll rope; fence Rell — post–Chapter One beat |
| The Soft Ledger Cut | Goblin Market (after courier) | Bandit, goblin | Soft ledger page — outcome depends on persuade / pay / fight at Landing |
| The Vault of Echoes | The Bell Warden's Pit; corridor; Forgotten Crypt | Ghoul, bandit, wolf | Broken bells hang from rusted chains. |
| The Bell Warden's Pit | Back to the vault | **Bell Warden**, ghoul | The Bell Warden stirs in the pit. |

### Optional chapter-one sites

| Location | Routes | Notes |
|---|---|---|
| The Forgotten Crypt | Vault, Underground River | Multi-step sarcophagus relic (`crypt_relic.py`) → Echo shard; shard usable in Vault for Bell Warden prep |
| The Bandit Camp | Goblin Market | Stealth/social/combat evidence + wounded-bandit moral; ledger feeds Nib/Caldus |
| The Underground River | Sunken Corridor, Forgotten Crypt | DM-4.1 ferry-chain Athletics challenge; Crypt travel **chip** after secure — map edges always legal |

Ruleset v1 character creation supports **four races** and **four classes** in the engine; the `/reference` catalog lists more SRD entries for tooltips only.

The game screen reads connected routes from `GET /reference` and offers contextual
quick actions (ScenePackage). Travel can also be typed directly (`travel to …`). Revisited locations
do not repeat their first-visit beat.

## Chapter one quests

### Shrine bell (branching intro)

At the Shrine of the Forgotten, Caldus offers a quest to recover the stolen bell. At
the Goblin Market, Nib returns it only after the player accepts the request. Returning
the bell grants 30 XP and **10 gp** by default (`QUEST_BELL_RETURN_GOLD_GP`); **5 gp** if
`mc_took_altar_gold`. Flags: `bell_quest_accepted`,
`bell_found`, `bell_acquired`, `bell_quest_complete`. The bell stays marked as obtained after delivery.

Travel to **The Vault of Echoes** and **The Bell Warden's Pit** is blocked until the player
returns the bell, speaks with Caldus again, and the engine sets `vault_unlocked` (together with
`vault_hint_given`).

### Vault finale (after the bell)

After the bell is returned, speaking with Caldus again reveals the route to
**The Vault of Echoes**. First descent and falling-stones hazard train the player. The
**Bell Warden** miniboss has a phase-II Bell Chorus save; prep flags (Caldus bandit brief,
Echo shard weakness, freed prisoner) modify the fight. Defeat sets
`chapter_one_complete`, awards bonus gold, and closes the first chapter arc.

## Location identities (current code)

| Location | Purpose | Meaningful interactions | Persistent consequences | Gaps |
|----------|---------|-------------------------|------------------------|------|
| Whispering Cellar | Spawn / panel puzzle | Inspect/force/DEX/recall panel | `cellar_panel_opened`, noise alert | No new map edge — travel chip only |
| Sunken Corridor | Hub + Mara thread | Talk Mara; follow waterway; tracks | `mara_warned`; Mara reacts to river/panel/evidence | Corridor stalker hazard still planned (DM-4.2) |
| Shrine | Bell quest hub | Caldus quest/talk; altar moral; bowl inspect | Altar gold/respect; vault brief | — |
| Goblin Market | Bell + shop | Ask Nib; ledger bargain; shop | Bargain flags; `mc_bandit_owed` potion price | Thin shop catalog |
| Vault of Echoes | Mid-dungeon | Descent fight; hazard; prisoner; Echo shard use | Prisoner/prep flags; hazard | Random pool still active |
| Bell Warden's Pit | Finale | Boss fight (level ≥ 3) | Phase + `chapter_one_complete` | Random pit encounters while incomplete |
| Forgotten Crypt | Side relic | Inspect → skill → loot | `crypt_relic_claimed` + shard | — |
| Bandit Camp | Evidence | Stealth/social/fight; help wounded | Ledger + owed price | Refuse chip thinner than help |
| Underground River | Ferry challenge | Inspect/secure chain | `river_chain_secured` / `slipped` | Athletics only; no hard Crypt gate |

## NPC dialogue (Chapter One)

- **Mara** (`The Sunken Corridor`): warning sets `mara_warned` / `heard_waterway_danger`;
  return talk acknowledges `river_chain_secured` / `river_chain_slipped`; follow-ups for
  `bandit_shrine_evidence`, `cellar_panel_opened`.
- **Caldus** (`The Shrine of the Forgotten`): altar tone, market rumor, ledger brief →
  `vault_briefed_bandits`, respect heal once (`caldus_respect_heal_used`). Quest steps stay explicit.
- **Nib** (`The Goblin Market`): bell gate; ledger bargain gold/discount; `mc_bandit_owed` shop price until chapter complete.

ScenePackage exposes chips, `npc_presence`, and **campaign_recall**; see
`app/director/chapter_one_catalog.py`, `app/engine/npc_presence.py`, `app/campaign_facts.py`.

Lite NPC lines are **quest-flag templates** — they do not iterate every Campaign Memory fact.

## Exploration layers

1. ScenePackage contextual chips / suggestions
2. Deterministic discoveries and focused handlers
3. Generic D6 `_explore` after one-shots — **still present** (not eliminated)

## Current narrative limits

No open-world dialogue graph, procedural NPC roster, or `CampaignBlueprint` (GEN-1 **not implemented**).
Optional sites are richer than early chapter-one docs claimed, but revisit loops still lean on D6.

The bestiary is a small SRD-derived set plus the Bell Warden. The combat balance calculator is separate and does not start encounters.

## SRD reference

The spell/race/class/feat/background catalog is reference material. Only mechanics
explicitly implemented in `app/engine/` are playable. Required attribution and
license details are in the root [README](../README.md).

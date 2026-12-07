# Five-layer equipment — design proposal

**Status:** design record plus a narrow engine slice. Not a playability-mandate replacement. Not a second inventory, not a second combat engine, not billing, not a merge to `main`.

**Coded this slice:** layer 3 green craft (5 Green shard → 1 item from the signed loot table), layer 3 dismantle (one spare unequipped weapon, armor, or shield → 1 White shard) and 5 White shard → 1 Green shard, and layer 5 imbue (Magic Weapon or Fire Bolt on gear flagged `crafted_from_green`, paid with 1 Green shard or 1 `spark residue`). Authored spare gear beyond a starting kit: the first defeated road bandit leaves one light crossbow and one scimitar; later bandits do not. A junk handaxe sits once behind the Goblin Market stalls, and a spear lies once on a collapsed bier in the Forgotten Crypt. A rogue who dismantles those five pieces reaches one green shard. That is not a shard drop, and it does not fill five green shards. The first defeated shadow leaves one spark residue. Together with that one green shard, it imbues a weapon the player already carries. Later shadows add nothing. Five green shards are still required for a catalog weapon.

**Design only this slice:** layer 4 durability, extra equip slots (helm / boots / rings), Nib prices that move with condition and rarity. Dismantle and 5 white → 1 green are coded. Market-only dismantle stays open; this slice follows craft and works anywhere out of combat.

**Hybrid combat** stays evaluate-only (CANONICAL §6). Enchantment damage is an extra roll on the existing weapon attack, not a new resolver and not hybrid UI.

**No new HTTP route** in this slice. Verbs are free text → existing intent passthrough → `GameEngine`. A later route would need SlowAPI, `app/rate_limit_policy.py`, and `tests/test_api_rate_limits.py` in the same change.

There was no separate three-layer file. The short shard sketch lives in [`docs/NIGHTLY_DEVELOPMENT_STATE.md`](../docs/NIGHTLY_DEVELOPMENT_STATE.md) under Future vision. This document is the equipment record. The blue / NFT rung in that sketch stays deferred.

---

## Layers

### Layer 1 — SRD gear catalog

Catalog authority today is `app/engine/equipment.py` (`INVENTORY_GEAR`, `WEAPONS`, `ARMORS`). The rules PDF the owner named is `D:/DoupeDraka/SRD_CC_v5.1.pdf` (repo root, gitignored). There is no `soridescv5.1.pdf` / `SoRiDescV5.1.pdf` file; CANONICAL’s alias points at the same local PDF. Engine labels win until a catalog pass says a row is missing. This slice does not import new SRD rows.

### Layer 2 — Equip, use, Nib sell (unchanged contract)

Existing paths stay the contract:

- equip / unequip: `equip_item_from_query`, `unequip_item`, `set_equipped_weapon` / armor / shield
- use: potion drink in `GameEngine._use_item`
- Nib: `listing_sellback_gp` / `GEAR_SELLBACK_GP` (flat gold, not condition)

Layer 3 and layer 5 add or remove rows only through `add_carried_item` and `remove_carried_item` in `equipment.py` (append or delete one label, then `sync_item_instances`). They do not open a second bag or a second shop.

### Layer 3 — Shards

White and green shards are ordinary inventory rows: labels `White shard` and `Green shard`. `sync_item_instances` marks those rows `item_kind: "shard"` and `shard_tier: "white"|"green"`. That is the shard flag. It is not a second list.

The story item `Echo shard` (crypt relic, vault bells, river parting) is not an economy shard. Craft and imbue never remove it and never treat it as a reagent.

| Step | Rule | This slice |
|------|------|------------|
| Dismantle spare non-quest gear | 1 White shard | **Coded** (`dismantle_spare_gear`). Out of combat. Equipped gear and the last weapon stay. Echo shard is refused. |
| 5 White shard | 1 Green shard | **Coded** (`craft_white_shards`). No roll. |
| 5 Green shard | 1 random item from the signed table | **Coded** (`app/engine/item_crafting.py`) |
| Fewer than 5 Green shard | Reject, no inventory / gold / Echo change, RNG not drawn | **Coded** |
| Verbs | fuse / recombine / combine / craft + shard word; CS slouč / slož / spoj / překov + střep | **Coded**, Open Intent passthrough |

Craft runs out of combat. In combat it rejects with no change. Market-only crafting is not required. `GameEngine.rng` chooses the item (`rng.choice` on the signed tuple) after the five-shard check, so a seeded `GameEngine(random.Random(seed))` repeats.

The new row gets `crafted_from_green: true` so layer 5 can see it after the label-only rebuild. Duplicate labels are still allowed because layer 2 appends; whether a second copy *should* be refused is open question 9.

### Layer 4 — Durability (design only)

SRD weapons and armor gain a condition that drops after combat. Broken gear is the natural reason to dismantle into white shards (layer 3). Nothing in this slice changes combat wear, AC decay, or damage decay.

`sync_item_instances` rebuilds `item_instances` from inventory labels. A condition field written only on the dict and not listed in the preserve queues is wiped on the next sync. The same preserve path that keeps `enchantment` and `crafted_from_green` is where condition must live when durability is built. Do not store it in a side bag.

Suggested shape, not implemented:

```text
condition: "pristine" | "worn" | "damaged" | "broken"
```

Broken means the piece no longer grants its attack or AC until it is repaired or dismantled. Rates, bands, and whether a hit or a finished combat ticks the state are open.

### Layer 5 — Enchantment

An enchantment is a property on the existing item row, not a new item and not a second inventory. Gear fused from green shards takes one Green shard or one spark residue. A weapon the player already carries takes both: the one green shard they can fuse, and the one spark residue from the first shadow. The Echo shard is never a target.

First-slice spells (not the whole SRD list):

| Player words | `enchantment` | Combat path |
|--------------|---------------|-------------|
| magic weapon / magická zbraň / +1 | `attack_bonus: 1` | Added into the equipped weapon’s `attack_bonus`, which `item_attack_bonus` already reads |
| fire bolt / fire / ohnivý / oheň | `damage_dice: "1d4"`, `damage_type: "fire"` | Extra `GameEngine.roll` on a hit, after the weapon damage roll |

Cost, first slice, provisional until a reagent table is signed: **1 Green shard, or else 1 inventory row `spark residue`**. Green shard is spent first when both are present. Echo shard is never accepted as the reagent. If neither cost is carried, the action rejects and nothing is removed. A second imbue on a row that already has `enchantment.spell` rejects with no charge (stacking is open).

Verbs: imbue / enchant / očaruj / napusť / zaklej. Mechanical passthrough, same as craft. Out of combat only.

### Unified slots (design only)

`item_instances[].equipped_slot` is already the one slot map. The engine accepts `weapon`, `armor`, and `shield` only. The proposal is to grow that same set to `weapon`, `armor`, `shield`, `helm`, `boots`, `rings` — not a second dictionary. Rings may need two indices; that is open. This slice does not equip helm, boots, or rings.

### Nib prices (design only)

Sell-back stays the flat `GEAR_SELLBACK_GP` table. Later, price should fall with poor condition and sit low for white-tier gear, higher for green-crafted gear. Shards themselves are proposed unsellable (open question 4). This slice does not change Nib’s numbers. Shortsword +1 stays off the signed craft table and stays `sellable=False` on the buy shelf.

---

## Signed loot table

**Decided: approved.** Five Green shards craft one uniform draw from this mundane pool. Not class-filtered. Shortsword +1 is excluded. Echo shard, Shrine bell, Shrine goods ledger, healing potion, and arrow bundles are excluded.

| Label |
|-------|
| shortsword |
| longsword |
| rapier |
| mace |
| dagger |
| longbow |
| shortbow |
| light crossbow |
| heavy crossbow |
| javelin |
| spear |
| handaxe |
| quarterstaff |
| leather armor |
| studded leather |
| scale mail |
| chain mail |
| shield |

Code constant: `GREEN_CRAFT_LOOT` in `app/engine/item_crafting.py`. Each label is already an `INVENTORY_GEAR` key.

---

## Data shape (survives sync)

`sync_item_instances` / `default_item_instances` rebuild rows from labels. Slots, attack bonus, and instance id were already kept by name. This slice also queues, per casefolded name in row order:

- `enchantment`
- `crafted_from_green`
- `shard_tier`

Equipped weapon `attack_bonus` is recomputed as catalog bonus (so Shortsword +1 stays +1) plus `enchantment.attack_bonus`. The combat attack path is unchanged: it still calls `item_attack_bonus`.

```text
{
  "instance_id": "gear-2",
  "definition_id": "longsword",
  "name": "longsword",
  "item_kind": "weapon",
  "equipped_slot": "weapon",
  "equipped": true,
  "attack_bonus": 1,
  "crafted_from_green": true,
  "enchantment": {
    "spell": "magic weapon",
    "attack_bonus": 1,
    "damage_dice": "",
    "damage_type": ""
  }
}
```

Shard row:

```text
{
  "name": "Green shard",
  "item_kind": "shard",
  "shard_tier": "green",
  "equipped_slot": null,
  "attack_bonus": 0
}
```

Name-keyed queues still mis-assign extras if a duplicate label is deleted from the middle of a stack. That is the same rebuild limit as today. Question 9 is still open; craft does not add a uniqueness rule.

---

## Open questions

1. **PDF path — open as a catalog pass, file observed.** `SRD_CC_v5.1.pdf` is at the repo root. No `soridescv5.1.pdf`. Confirming the path is not the same as signing every SRD row into `equipment.py`.
2. **Random craft — decided: approved.** The “stop before a loot table” gate is closed. The table above is the signed pool. 5 Green shard → one draw.
3. **Open.** Refuse dismantling the last weapon and anything still equipped?
4. **Open.** Shards unsellable at Nib — yes? (Not coded; sell contract unchanged.)
5. **Open.** Is the 5-and-5 ladder canonical for white → green, and does STATE’s “seven greens → blue / NFT” stay deferred? This doc treats 5 white → 1 green as the described ladder (not coded) and leaves blue / NFT deferred.
6. **Higher-tier pool — decided with the loot table.** Mundane catalog only. Not class-filtered. Shortsword +1 excluded.
7. **Open.** Dismantle anywhere out of combat, or only at Goblin Market? (Craft and imbue in this slice are anywhere out of combat; that does not close dismantle.)
8. **Open.** Free text only at first, chips later? This slice is free text only.
9. **Open.** If they already carry that item, is a second copy allowed? Craft appends, because layer 2 appends. No new uniqueness rule.

### Layer 4

10. **Open.** How fast does durability drop (per hit, per round, per combat), and what do the bands do to attack and AC before broken?
11. **Open.** Where is condition stored so `sync_item_instances` will not wipe it? Same preserve queues as enchantment; name-keyed rows still collide on duplicates (question 9).
12. **Open.** Helm, boots, and rings versus the current 3-slot equip. Extend `equipped_slot` only — do not add a second map. Not coded.

### Layer 5

13. **Narrow decision.** The first defeated shadow leaves one `spark residue`. Later shadows, bandits, and goblins do not. A carried weapon spends that residue and one Green shard together. Green-crafted gear still spends either one. A full reagent table remains open.
14. **Open.** Which SRD spells are imbuable beyond Magic Weapon (+1 attack) and Fire Bolt (1d4 fire)? Other spells reject with no mutation.
15. **Open.** Re-imbue, stacking, and removing an enchantment. The first slice refuses a row that already has `enchantment.spell` and does not spend the cost.
16. **Open.** Does an enchantment on armor or a shield change AC, or only weapon attack / on-hit damage? This slice does not change AC.

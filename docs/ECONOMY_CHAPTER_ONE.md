# Chapter One economy — paper catalog (krok 1)

**Purpose:** Single **paper ceník** for the **Kapitola 1 — Ekonomika** vertical slice (STATE row **1**). Engine authority today lives in `app/engine/economy_balance.py`, `app/engine/shop.py`, `app/engine/equipment.py`, and `app/engine/chapter_one_srd_data.py` (Nib / healing potion hooks). **Krok 2+** wires these rows into a data module and shop tests — not in scope for this document alone.

**SRD pin:** `data/srd/5e-bits-2014/` (`5e-SRD-Equipment.json`, `5e-SRD-Magic-Items.json`). **House** = Chapter One pacing or Nib stall markup/discount — not the SRD equipment table.

**Legend — engine column**

| Label | Meaning |
|-------|---------|
| **Buy** | Nib `SHOP_LISTINGS` purchase at listed gp (dynamic surcharges may apply). |
| **Sell** | Nib `SELL_BACK_LISTINGS` / `gear_sellback_gp` only. |
| **Apply** | Item or effect works in inventory/combat (`service.py`, `equipment.py`). |
| **Service** | One-shot market/shrine interaction with gp movement. |
| **Gap** | Not sold or not modeled yet — catalog target for krok **2**. |

---

## Zbroj (10)

Chapter One list prices use **SRD equipment pin** gp unless noted. Nib currently **buys back** modeled armor at `GEAR_SELLBACK_GP`; **armor buy** at catalog prices is **Gap** until ekonomika krok **2**.

| # | id / inventory label | Name | Ch1 price (gp) | SRD pin | Engine |
|---|----------------------|------|----------------:|---------|--------|
| 1 | `padded_armor` | Padded armor | 5 | `padded-armor` | **Gap** — no `ArmorDefinition`; not in sell-back table |
| 2 | `leather_armor` | Leather armor | 10 | `leather-armor` | **Sell** 4 gp · **Apply** (light, AC 11) · **Gap** buy |
| 3 | `studded_leather` | Studded leather | 45 | `studded-leather-armor` | **Sell** 6 gp · **Apply** (light, AC 12) · **Gap** buy |
| 4 | `hide_armor` | Hide armor | 10 | `hide-armor` | **Gap** — not in `ARMORS` |
| 5 | `chain_shirt` | Chain shirt | 50 | `chain-shirt` | **Gap** — not in `ARMORS` |
| 6 | `scale_mail` | Scale mail | 50 | `scale-mail` | **Sell** 12 gp · **Apply** (medium, AC 14) · **Gap** buy |
| 7 | `ring_mail` | Ring mail | 30 | `ring-mail` | **Gap** — not in `ARMORS` |
| 8 | `chain_mail` | Chain mail | 75 | `chain-mail` | **Sell** 20 gp · **Apply** (heavy, AC 16) · **Gap** buy |
| 9 | `splint_armor` | Splint armor | 200 | `splint-armor` | **Gap** — not in `ARMORS` |
| 10 | `shield` | Shield | 10 | `shield` | **Sell** 5 gp · **Apply** (+2 AC) · **Gap** buy |

**Also at Nib (not in the 10 armor rows):** `shortsword +1` — **95 gp** **Buy** (`SHORTSWORD_PLUS_ONE_PRICE_GP`); house magic weapon, not SRD mundane gear price list.

---

## Lektvary (5)

SRD healing variants are **magic-item** pins (no gp in pin JSON); **reference buy values** below follow common SRD/DMG tables for documentation. **Nib sell price** for standard healing uses **house** `HEALING_POTION_PRICE_GP` (**45 gp** base) with surcharges/discounts in `healing_potion_price_gp()` — see `CHAPTER_ONE_HEALING_POTION_ECONOMY` in `chapter_one_srd_data.py`.

| # | id / key | Name | Ch1 list (gp) | SRD pin / reference | Engine |
|---|----------|------|--------------:|---------------------|--------|
| 1 | `healing_potion` | Potion of healing | **45** base (50 ref.) | `potion-of-healing-common` | **Buy** / **Sell** 20 gp · **Apply** `2d4+2` HP (`service.py`) · dynamic price |
| 2 | `greater_healing` | Potion of greater healing | 150 (ref.) | `potion-of-healing-greater` | **Gap** — not in shop; no separate use handler |
| 3 | `superior_healing` | Potion of superior healing | 450 (ref.) | `potion-of-healing-superior` | **Gap** |
| 4 | `supreme_healing` | Potion of supreme healing | 1350 (ref.) | `potion-of-healing-supreme` | **Gap** |
| 5 | `antitoxin` | Antitoxin | 50 | `antitoxin` (equipment pin) | **Gap** — poison save mechanic not Ch1 shop |

---

## Služby (3)

Paid or priced **interactions** at **The Goblin Market** (Nib) or tied to Nib pricing — not inventory rows.

| # | Service id | Name | Price (gp) | SRD / house | Engine |
|---|------------|------|------------:|-------------|--------|
| 1 | `market.wash_pilgrim_coins` | Wash pilgrim-marked altar coins | **5** (player pays) | House (`ALTAR_COIN_WASH_COST_GP`) | **Service** — `altar_moral_aftermath.py`; clears altar coin potion heat |
| 2 | `market.nib_ledger_bargain_gold` | Shrine goods ledger — hush compensation | **5** (player receives) | House (`NIB_LEDGER_COMPENSATION_GP`) | **Service** — `nib_ledger_bargain.py` |
| 3 | `market.nib_ledger_bargain_discount` | Shrine goods ledger — one-time potion markdown | **−5** on next healing potion buy | House (`NIB_LEDGER_POTION_DISCOUNT_GP`) | **Service** — mutually exclusive with row **2**; consumed on purchase |

**Related (not counted in the 3 services):** **Bloodstained IOU** press at Nib pays **3 gp** to the player (`REFUSE_IOU_GP`, `bandit_moral_aftermath.py`) and ends refuse-path potion heat — documented for moral economy, not a fourth catalog service row.

**Free shrine service:** Caldus **respect heal** (one-time, no gp) when `mc_respected_altar` — `npc_interactions.py`; blocked while refuse heat active.

---

## Quest gold (context only — not shop rows)

House pacing constants in `economy_balance.py`: bell return **10** gp, crypt relic **15**, boss **25**, bandit evidence **20**; altar/bandit/vault/market flags adjust potion surcharges (±5–10 gp) until chapter end or flag cleared.

---

## Next slice (STATE ekonomika **2**)

Import catalog prices into `app/engine` (same pattern as `chapter_one_srd_data` + `economy_balance`), extend `SHOP_LISTINGS` for armor buys, pytest Nib afford/not-afford (**3**).
"""Chapter 1 gold pacing, shop prices, and rest location rules (engine authority)."""

from __future__ import annotations

from .chapter_one_economy_prices import list_price_gp as _catalog_list_price_gp
from .discoveries import location_slug
from .models import CharacterState
from .srd_chapter_one_facts import (
    FLAG_BELL_MARKET_RUMOR,
    FLAG_BELL_QUEST_ACCEPTED,
    FLAG_CALDUS_RESPECT_HEAL_USED,
    FLAG_CHAPTER_ONE_COMPLETE,
    FLAG_MC_ABANDONED_PRISONER,
    FLAG_MC_ALTAR_COINS_WASHED,
    FLAG_MC_BANDIT_OWED,
    FLAG_MC_BANDIT_REFUSE_IOU_COLLECTED,
    FLAG_MC_FREED_PRISONER,
    FLAG_MC_FREED_PRISONER_NOISY,
    FLAG_MC_HELPED_BANDIT,
    FLAG_MC_REFUSED_BANDIT,
    FLAG_MC_TOOK_ALTAR_GOLD,
    FLAG_NIB_SHOP_HEALING_POTION_BOUGHT,
    FLAG_NIB_SHOP_SHORTSWORD_PLUS_1_BOUGHT,
    FLAG_RIVER_CHAIN_SECURED,
)

# --- One-time quest gold (Chapter 1) ---
QUEST_BELL_RETURN_GOLD_GP = 10
CRYPT_RELIC_GOLD_GP = 15
CHAPTER_BOSS_GOLD_GP = 25
BANDIT_CAMP_EVIDENCE_GOLD_GP = 20

# --- AE-1: altar trust & bandit mercy consequences ---
ALTAR_BELL_RETURN_GOLD_PENALTY_GP = 5
ALTAR_PILGRIM_FAVOR_GP = 8
ALTAR_COIN_WASH_COST_GP = _catalog_list_price_gp("market.wash_pilgrim_coins")
ALTAR_COIN_HEAT_SURCHARGE_GP = 5
BANDIT_OWED_POTION_SURCHARGE_GP = 10
# Refuse path: Nib heats potions until the IOU hush closes (mirrors mercy owed, smaller heat).
BANDIT_REFUSE_POTION_SURCHARGE_GP = 5
# Quiet vault free softens Nib; abandon heats the stall (noisy free grants neither).
VAULT_SCRIBE_MERCY_DISCOUNT_GP = 5
VAULT_ABANDON_HEAT_SURCHARGE_GP = 5
# Mara's secured ferry route — goods move safer, Nib softens potions until chapter end.
WATERWAY_SAFE_ROUTE_DISCOUNT_GP = 5
# Unsanctioned market brass rumor (stall inspect / bounty) — Nib heats potions until Caldus trusts you.
MARKET_BRASS_RUMOR_SURCHARGE_GP = 5
# Green Hand climax: quiet end cools Nib; steel at Vex heats the stall.
GREEN_HAND_QUIET_DISCOUNT_GP = 5
GREEN_HAND_STEEL_HEAT_GP = 5
# Echo Ward residue — bind cools brass talk; silence is hush Nib likes (and Caldus hates).
ECHO_WARD_BOUND_DISCOUNT_GP = 3
ECHO_WARD_SILENCED_SURCHARGE_GP = 3


def green_hand_quiet_market_active(quest_flags: dict) -> bool:
    """Quiet path residue — lasting coda favor wins; else transient quiet beats while heat is low."""
    if quest_flags.get("green_hand_lasting_steel_heat"):
        return False
    if quest_flags.get("green_hand_lasting_quiet_favor"):
        return True
    if quest_flags.get("green_hand_vex_defeated"):
        return False
    if quest_flags.get("broken_moon_sera_defeated"):
        return False
    if quest_flags.get("green_hand_camp_fallout_fought"):
        return False
    if quest_flags.get("river_brass_scavenge_fought"):
        return False
    quiet_vex = bool(
        quest_flags.get("green_hand_adventure_complete")
        and (
            quest_flags.get("green_hand_vex_persuaded")
            or quest_flags.get("green_hand_vex_bought_off")
            or quest_flags.get("green_hand_vex_exposed")
        )
    )
    quiet_wharf = bool(
        quest_flags.get("broken_moon_wharf_complete")
        and (
            quest_flags.get("broken_moon_sera_persuaded")
            or quest_flags.get("broken_moon_sera_bought")
            or quest_flags.get("broken_moon_sera_exposed")
        )
    )
    quiet_camp = bool(
        quest_flags.get("green_hand_camp_fallout_deal")
        or quest_flags.get("green_hand_camp_fallout_paid")
    )
    quiet_river = bool(
        quest_flags.get("river_brass_scavenge_deal")
        or quest_flags.get("river_brass_scavenge_paid")
        or quest_flags.get("river_brass_scavenge_recovered")
    )
    return quiet_vex or quiet_wharf or quiet_camp or quiet_river


def green_hand_steel_heat_active(quest_flags: dict) -> bool:
    """Steel residue — lasting coda heat wins; else transient steel beats."""
    if quest_flags.get("green_hand_lasting_quiet_favor"):
        return False
    if quest_flags.get("green_hand_lasting_steel_heat"):
        return True
    return bool(
        quest_flags.get("green_hand_vex_defeated")
        or quest_flags.get("broken_moon_sera_defeated")
        or quest_flags.get("green_hand_camp_fallout_fought")
        or quest_flags.get("river_brass_scavenge_fought")
    )
def vault_scribe_mercy_active(quest_flags: dict) -> bool:
    """Quiet free reached the market — Nib softens potions until chapter end."""
    return bool(
        quest_flags.get(FLAG_MC_FREED_PRISONER)
        and not quest_flags.get(FLAG_MC_FREED_PRISONER_NOISY)
        and not quest_flags.get(FLAG_CHAPTER_ONE_COMPLETE)
    )


def vault_abandon_heat_active(quest_flags: dict) -> bool:
    """Abandoned chains still answer — Nib charges heat until chapter end."""
    return bool(
        quest_flags.get(FLAG_MC_ABANDONED_PRISONER)
        and not quest_flags.get(FLAG_CHAPTER_ONE_COMPLETE)
    )


def waterway_safe_route_active(quest_flags: dict) -> bool:
    """Secured ferry (Mara's waterway) softens Nib until chapter end."""
    return bool(
        quest_flags.get(FLAG_RIVER_CHAIN_SECURED)
        and not quest_flags.get(FLAG_CHAPTER_ONE_COMPLETE)
    )


def bandit_refuse_heat_active(quest_flags: dict) -> bool:
    """Hard justice at camp — Nib charges potion heat until IOU hush gold is paid."""
    return bool(
        quest_flags.get(FLAG_MC_REFUSED_BANDIT)
        and not quest_flags.get(FLAG_MC_BANDIT_REFUSE_IOU_COLLECTED)
        and not quest_flags.get(FLAG_MC_HELPED_BANDIT)
        and not quest_flags.get(FLAG_CHAPTER_ONE_COMPLETE)
    )


def market_unsanctioned_rumor_heat_active(quest_flags: dict) -> bool:
    """Stall gossip / bounty rumor without Caldus's bell quest — Nib heats prices until sanctioned."""
    return bool(
        quest_flags.get(FLAG_BELL_MARKET_RUMOR)
        and not quest_flags.get(FLAG_BELL_QUEST_ACCEPTED)
        and not quest_flags.get(FLAG_CHAPTER_ONE_COMPLETE)
    )

# --- Shop (Nib's stall) ---
HEALING_POTION_PRICE_GP = _catalog_list_price_gp("healing_potion")
SHORTSWORD_PLUS_ONE_PRICE_GP = 95
# Sell-back at Nib's stall (fixed; not affected by buy surcharges).
HEALING_POTION_SELLBACK_GP = 20


def bell_return_gold_gp(quest_flags: dict) -> int:
    """Gold for returning the shrine bell; reduced if the hero took altar offerings."""
    gold = QUEST_BELL_RETURN_GOLD_GP
    if quest_flags.get(FLAG_MC_TOOK_ALTAR_GOLD):
        gold = max(0, gold - ALTAR_BELL_RETURN_GOLD_PENALTY_GP)
    return gold


def nib_market_heat_surcharge_gp(quest_flags: dict) -> int:
    """Moral/market heat on Nib buys except potion-only discounts (ledger, waterway, vault mercy)."""
    extra = 0
    if quest_flags.get(FLAG_MC_BANDIT_OWED) and not quest_flags.get(FLAG_CHAPTER_ONE_COMPLETE):
        extra += BANDIT_OWED_POTION_SURCHARGE_GP
    if bandit_refuse_heat_active(quest_flags):
        extra += BANDIT_REFUSE_POTION_SURCHARGE_GP
    if (
        quest_flags.get(FLAG_MC_TOOK_ALTAR_GOLD)
        and not quest_flags.get(FLAG_MC_ALTAR_COINS_WASHED)
        and not quest_flags.get(FLAG_CHAPTER_ONE_COMPLETE)
    ):
        extra += ALTAR_COIN_HEAT_SURCHARGE_GP
    if vault_abandon_heat_active(quest_flags):
        extra += VAULT_ABANDON_HEAT_SURCHARGE_GP
    if market_unsanctioned_rumor_heat_active(quest_flags):
        extra += MARKET_BRASS_RUMOR_SURCHARGE_GP
    if green_hand_steel_heat_active(quest_flags):
        extra += GREEN_HAND_STEEL_HEAT_GP
    if quest_flags.get("echo_ward_silenced") and not quest_flags.get("echo_ward_bound"):
        extra += ECHO_WARD_SILENCED_SURCHARGE_GP
    return extra


def shortsword_plus_one_price_gp(quest_flags: dict) -> int:
    """Enchanted blade at Nib's stall; moral heat stacks like potion surcharges (no potion discounts)."""
    return SHORTSWORD_PLUS_ONE_PRICE_GP + nib_market_heat_surcharge_gp(quest_flags)


def healing_potion_price_gp(quest_flags: dict) -> int:
    """Nib's potion price; surcharge while the bandit owes a favor (until chapter ends)."""
    from .nib_ledger_bargain import FLAG_NIB_LEDGER_DISCOUNT_AVAILABLE, NIB_LEDGER_POTION_DISCOUNT_GP

    price = HEALING_POTION_PRICE_GP + nib_market_heat_surcharge_gp(quest_flags)
    if quest_flags.get(FLAG_NIB_LEDGER_DISCOUNT_AVAILABLE):
        price = max(0, price - NIB_LEDGER_POTION_DISCOUNT_GP)
    if vault_scribe_mercy_active(quest_flags):
        price = max(0, price - VAULT_SCRIBE_MERCY_DISCOUNT_GP)
    if waterway_safe_route_active(quest_flags):
        price = max(0, price - WATERWAY_SAFE_ROUTE_DISCOUNT_GP)
    if green_hand_quiet_market_active(quest_flags):
        price = max(0, price - GREEN_HAND_QUIET_DISCOUNT_GP)
    if quest_flags.get("echo_ward_bound"):
        price = max(0, price - ECHO_WARD_BOUND_DISCOUNT_GP)
    return price


def healing_potion_sellback_gp() -> int:
    """Gold Nib pays for a healing potion sell-back."""
    return HEALING_POTION_SELLBACK_GP


# Sell-back for gear the hero already owns (fraction of typical value — Nib's stall).
GEAR_SELLBACK_GP: dict[str, int] = {
    "shortsword": 5,
    "longsword": 8,
    "rapier": 8,
    "mace": 4,
    "dagger": 2,
    "longbow": 12,
    "shortbow": 10,
    "light crossbow": 8,
    "heavy crossbow": 10,
    "javelin": 2,
    "spear": 3,
    "handaxe": 3,
    "quarterstaff": 1,
    "leather armor": 4,
    "studded leather": 6,
    "scale mail": 12,
    "chain mail": 20,
    "shield": 5,
}


def gear_sellback_gp(inventory_label: str) -> int | None:
    return GEAR_SELLBACK_GP.get(inventory_label.casefold())

# --- Exploration scavenging: one 1d4 haul per location, not a farm loop ---
def gold_scavenge_flag(location_name: str) -> str:
    return f"gold_scavenge_{location_slug(location_name)}"


def roll_exploration_gold(character: CharacterState, amount: int) -> tuple[str, bool]:
    """Grant scavenged gold once per location; repeats are flavor only."""
    key = gold_scavenge_flag(character.location)
    if character.quest_flags.get(key):
        return (
            "You pick over stones and debris, but this area has no loose coin left to find.",
            False,
        )
    character.quest_flags[key] = True
    character.gold += amount
    return (
        f"You find {amount} gold pieces tucked beneath loose stones (a one-time find here).",
        True,
    )


# --- Rest ---
SAFE_LONG_REST_LOCATIONS = frozenset({
    "The Whispering Cellar",
    "The Shrine of the Forgotten",
    "The Goblin Market",
})

SHORT_REST_FLAG = "short_rest_since_shelter"


def long_rest_allowed(character: CharacterState) -> bool:
    return character.location in SAFE_LONG_REST_LOCATIONS


def short_rest_allowed(character: CharacterState) -> bool:
    return not character.quest_flags.get(SHORT_REST_FLAG)


def mark_short_rest(character: CharacterState) -> None:
    character.quest_flags[SHORT_REST_FLAG] = True


def clear_short_rest_gate(character: CharacterState) -> None:
    character.quest_flags.pop(SHORT_REST_FLAG, None)

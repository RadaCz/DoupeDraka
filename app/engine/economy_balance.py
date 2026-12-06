"""Chapter 1 gold pacing, shop prices, and rest location rules (engine authority)."""

from __future__ import annotations

from .discoveries import location_slug
from .models import CharacterState

# --- One-time quest gold (Chapter 1) ---
QUEST_BELL_RETURN_GOLD_GP = 10
CRYPT_RELIC_GOLD_GP = 15
CHAPTER_BOSS_GOLD_GP = 25
BANDIT_CAMP_EVIDENCE_GOLD_GP = 20

# --- AE-1: altar trust & bandit mercy consequences ---
ALTAR_BELL_RETURN_GOLD_PENALTY_GP = 5
ALTAR_PILGRIM_FAVOR_GP = 8
ALTAR_COIN_WASH_COST_GP = 5
ALTAR_COIN_HEAT_SURCHARGE_GP = 5
BANDIT_OWED_POTION_SURCHARGE_GP = 10
FLAG_MC_BANDIT_OWED = "mc_bandit_owed"
FLAG_CALDUS_RESPECT_HEAL_USED = "caldus_respect_heal_used"

# --- Shop (Nib's stall) ---
HEALING_POTION_PRICE_GP = 45
SHORTSWORD_PLUS_ONE_PRICE_GP = 95
# Sell-back at Nib's stall (fixed; not affected by buy surcharges).
HEALING_POTION_SELLBACK_GP = 20


def bell_return_gold_gp(quest_flags: dict) -> int:
    """Gold for returning the shrine bell; reduced if the hero took altar offerings."""
    gold = QUEST_BELL_RETURN_GOLD_GP
    if quest_flags.get("mc_took_altar_gold"):
        gold = max(0, gold - ALTAR_BELL_RETURN_GOLD_PENALTY_GP)
    return gold


def healing_potion_price_gp(quest_flags: dict) -> int:
    """Nib's potion price; surcharge while the bandit owes a favor (until chapter ends)."""
    from .nib_ledger_bargain import FLAG_NIB_LEDGER_DISCOUNT_AVAILABLE, NIB_LEDGER_POTION_DISCOUNT_GP

    price = HEALING_POTION_PRICE_GP
    if quest_flags.get(FLAG_MC_BANDIT_OWED) and not quest_flags.get("chapter_one_complete"):
        price += BANDIT_OWED_POTION_SURCHARGE_GP
    # Pilgrim-marked altar coin heat (see altar_moral_aftermath) — keep check local to avoid import cycles.
    if (
        quest_flags.get("mc_took_altar_gold")
        and not quest_flags.get("mc_altar_coins_washed")
        and not quest_flags.get("chapter_one_complete")
    ):
        price += ALTAR_COIN_HEAT_SURCHARGE_GP
    if quest_flags.get(FLAG_NIB_LEDGER_DISCOUNT_AVAILABLE):
        price = max(0, price - NIB_LEDGER_POTION_DISCOUNT_GP)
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

"""Playable aftermath of the Shrine altar moral choice (beyond Caldus dialogue).

Respect → Market pilgrim charity gold from Nib (shrine favor felt at the stall).
Take → pilgrim-marked coin heat (potion surcharge) until you pay Nib to wash the coins.

Reuses quest_flags + campaign_facts only (no second memory store).
"""
from __future__ import annotations

import re
from typing import TYPE_CHECKING

from .economy_balance import (
    ALTAR_COIN_WASH_COST_GP,
    ALTAR_PILGRIM_FAVOR_GP,
    healing_potion_price_gp,
)
from .models import CharacterState, TurnResult

if TYPE_CHECKING:
    from .service import GameEngine

MARKET = "The Goblin Market"
SHRINE = "The Shrine of the Forgotten"

FLAG_RESPECTED = "mc_respected_altar"
FLAG_TOOK = "mc_took_altar_gold"
FLAG_FAVOR_CLAIMED = "mc_altar_favor_claimed"
FLAG_COINS_WASHED = "mc_altar_coins_washed"


def _fold(action: str) -> str:
    return re.sub(r"\s+", " ", action.casefold()).strip()


def altar_coin_heat_active(flags: dict[str, bool]) -> bool:
    return bool(
        flags.get(FLAG_TOOK)
        and not flags.get(FLAG_COINS_WASHED)
        and not flags.get("chapter_one_complete")
    )


def pilgrim_favor_eligible(character: CharacterState) -> bool:
    flags = character.quest_flags
    return (
        character.location == MARKET
        and not character.in_combat
        and bool(flags.get(FLAG_RESPECTED))
        and not flags.get(FLAG_FAVOR_CLAIMED)
        and not flags.get("chapter_one_complete")
    )


def coin_wash_eligible(character: CharacterState) -> bool:
    flags = character.quest_flags
    return (
        character.location == MARKET
        and not character.in_combat
        and altar_coin_heat_active(flags)
    )


def _is_pilgrim_favor_claim(folded: str) -> bool:
    if "claim the shrine pilgrim favor" in folded:
        return True
    if "ask nib for pilgrim charity" in folded:
        return True
    if "ask nib about the pilgrim favor" in folded:
        return True
    favor = any(
        token in folded
        for token in (
            "pilgrim favor",
            "pilgrim charity",
            "shrine favor",
            "poutnick",
            "milodar",
            "charitu",
            "charity",
        )
    )
    nib_or_claim = any(
        token in folded
        for token in ("nib", "claim", "ask", "remind", "vyžádej", "vyzadej", "získej", "ziskej")
    )
    return favor and nib_or_claim


def _is_coin_wash(folded: str) -> bool:
    if "pay nib to wash the pilgrim coins" in folded:
        return True
    if "wash the pilgrim-marked coins" in folded:
        return True
    wash = any(
        token in folded
        for token in ("wash", "launder", "clean", "vyper", "vyčist", "vycist", "pročist", "procist")
    )
    coins = any(
        token in folded
        for token in ("coin", "gold", "pilgrim", "altar", "minc", "zlato", "poutnick")
    )
    nib = "nib" in folded or "pay" in folded or "zaplať" in folded or "zaplat" in folded
    return wash and coins and (nib or "pay" in folded or "zapla" in folded)


def try_altar_moral_aftermath(
    engine: "GameEngine",
    character: CharacterState,
    action: str,
) -> TurnResult | None:
    """Resolve altar respect/take Market aftermath; None if unrelated."""
    del engine  # reserved for future skill checks; keep signature parallel to bandit
    if character.in_combat or not action.strip():
        return None
    folded = _fold(action)
    flags = character.quest_flags

    if _is_pilgrim_favor_claim(folded):
        if character.location != MARKET:
            return None
        if not flags.get(FLAG_RESPECTED):
            return TurnResult(
                action,
                [
                    "Nib snorts — without Caldus's word that you left the pilgrims' offering, "
                    "there is no charity waiting at this stall."
                ],
                False,
                costs_adventure_mana=False,
            )
        if flags.get(FLAG_FAVOR_CLAIMED):
            return TurnResult(
                action,
                ["Nib already paid the pilgrim charity for leaving the shrine offering untouched."],
                False,
                costs_adventure_mana=False,
            )
        flags[FLAG_FAVOR_CLAIMED] = True
        character.gold += ALTAR_PILGRIM_FAVOR_GP
        from app.campaign_facts import record_fact_for_quest_flag

        record_fact_for_quest_flag(character, FLAG_FAVOR_CLAIMED)
        return TurnResult(
            action,
            [
                "You remind Nib that Caldus trusts pilgrims who leave the cracked altar alone.",
                f"He grudgingly counts {ALTAR_PILGRIM_FAVOR_GP} gp from a tin labeled for shrine travelers.",
                "Respect at the altar bought you real market coin — not only kinder words from Caldus.",
            ],
            True,
            costs_adventure_mana=False,
        )

    if _is_coin_wash(folded):
        if character.location != MARKET:
            return None
        if not flags.get(FLAG_TOOK):
            return TurnResult(
                action,
                [
                    "Nib sees nothing pilgrim-marked in your purse — only altar thieves carry heat "
                    "that needs washing here."
                ],
                False,
                costs_adventure_mana=False,
            )
        if flags.get(FLAG_COINS_WASHED):
            return TurnResult(
                action,
                ["Nib already washed the pilgrim-marked coins; the surcharge is gone."],
                False,
                costs_adventure_mana=False,
            )
        if character.gold < ALTAR_COIN_WASH_COST_GP:
            return TurnResult(
                action,
                [
                    f"Nib wants {ALTAR_COIN_WASH_COST_GP} gp to wash pilgrim-marked coins — "
                    f"you have only {character.gold} gp. Come back with the fee; nothing changes yet."
                ],
                False,
                costs_adventure_mana=False,
            )
        character.gold -= ALTAR_COIN_WASH_COST_GP
        flags[FLAG_COINS_WASHED] = True
        from app.campaign_facts import record_fact_for_quest_flag

        record_fact_for_quest_flag(character, FLAG_COINS_WASHED)
        price = healing_potion_price_gp(flags)
        return TurnResult(
            action,
            [
                f"Nib rakes {ALTAR_COIN_WASH_COST_GP} gp into a scrubbing bowl and swirls the pilgrim marks away.",
                f"Healing potions at his stall drop back to {price} gp now that the heat is gone.",
            ],
            True,
            costs_adventure_mana=False,
        )

    return None

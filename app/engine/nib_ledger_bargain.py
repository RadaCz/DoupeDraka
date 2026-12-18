"""Goblin Market — one-time Nib negotiation with Shrine goods ledger evidence."""

from __future__ import annotations

import re

from .chapter_one_economy_prices import list_price_gp as catalog_list_price_gp
from .srd_chapter_one_facts import BANDIT_SHRINE_EVIDENCE_FLAG
from .models import CharacterState, TurnResult
from .quests import grant_shrine_bell
from .srd_chapter_one_facts import (
    FLAG_NIB_BELL_DECEPTION_USED,
    FLAG_NIB_BELL_INTIMIDATION_USED,
    FLAG_NIB_LEDGER_TRADED_FOR_BELL,
)

MARKET = "The Goblin Market"
LEDGER_ITEM_LABEL = "Shrine goods ledger"

FLAG_NIB_LEDGER_BARGAIN_RESOLVED = "nib_ledger_bargain_resolved"
FLAG_NIB_LEDGER_DISCOUNT_AVAILABLE = "nib_ledger_discount_available"
FLAG_NIB_LEDGER_BARGAIN_GOLD = "nib_ledger_bargain_gold"
FLAG_NIB_LEDGER_BARGAIN_DISCOUNT = "nib_ledger_bargain_discount"
FLAG_NIB_LEDGER_DISCOUNT_CONSUMED = "nib_ledger_discount_consumed"

NIB_LEDGER_COMPENSATION_GP = catalog_list_price_gp("market.nib_ledger_bargain_gold")
NIB_LEDGER_POTION_DISCOUNT_GP = abs(catalog_list_price_gp("market.nib_ledger_bargain_discount"))


def _fold(action: str) -> str:
    return re.sub(r"\s+", " ", action.casefold()).strip()


def _carries_ledger(character: CharacterState) -> bool:
    return any(LEDGER_ITEM_LABEL.casefold() in item.casefold() for item in character.inventory)


def nib_ledger_bargain_outcome(flags: dict[str, bool]) -> str:
    """Canonical ledger confrontation outcome for UI chronicle — mirrors adventureChronicle contract."""
    if flags.get(FLAG_NIB_LEDGER_TRADED_FOR_BELL):
        return "traded_for_bell"
    if flags.get(FLAG_NIB_LEDGER_BARGAIN_GOLD):
        return "gold"
    if flags.get(FLAG_NIB_LEDGER_BARGAIN_DISCOUNT):
        if flags.get(FLAG_NIB_LEDGER_DISCOUNT_CONSUMED) or not flags.get(FLAG_NIB_LEDGER_DISCOUNT_AVAILABLE):
            return "discount_consumed"
        return "discount_available"
    if flags.get(FLAG_NIB_LEDGER_BARGAIN_RESOLVED) and not flags.get(FLAG_NIB_LEDGER_BARGAIN_GOLD):
        return "discount_consumed"
    return "none"


def nib_ledger_bargain_eligible(character: CharacterState) -> bool:
    if character.in_combat or character.location != MARKET:
        return False
    flags = character.quest_flags
    if flags.get("waterway_river_ledger_closed"):
        return False
    if flags.get(FLAG_NIB_LEDGER_BARGAIN_RESOLVED):
        return False
    if flags.get(FLAG_NIB_BELL_DECEPTION_USED) or flags.get(FLAG_NIB_BELL_INTIMIDATION_USED):
        return False
    if not flags.get(BANDIT_SHRINE_EVIDENCE_FLAG):
        return False
    return _carries_ledger(character)


def _mentions_nib(folded: str) -> bool:
    return bool(re.search(r"\bnib\b", folded))


def _ledger_context(folded: str) -> bool:
    if any(
        phrase in folded
        for phrase in (
            "soft ledger hush",
            "soft ledger cut",
            "market fence line",
            "silt crossing hush",
        )
    ):
        return False
    if "ledger" in folded:
        return True
    if any(token in folded for token in ("bandit camp", "shrine goods", "stolen shrine", "fenced")):
        return True
    if any(
        token in folded
        for token in ("banditsk", "ledgeru", "doklad", "zboží ze svatyně", "zbozi ze svatyne", "ukraden")
    ):
        return True
    return False


def _is_confrontation(action: str) -> bool:
    folded = _fold(action)
    if "confront nib with the bandit ledger" in folded:
        return True
    if not _mentions_nib(folded) or not _ledger_context(folded):
        return False
    return bool(
        re.search(
            r"\b(show|confront|present|tell|explain|wave|threaten|ukaz|předlož|predloz|konfrontuj|řekni|rekni)\b",
            folded,
        )
    )


def _is_gold_choice(action: str) -> bool:
    folded = _fold(action)
    if "demand 5 gp compensation from nib for the ledger" in folded:
        return True
    return _mentions_nib(folded) and _ledger_context(folded) and any(
        token in folded
        for token in (
            "5 gp",
            "five gold",
            "compensation",
            "pay me",
            "demand",
            "odszkod",
            "kompenzac",
            "5 zlat",
        )
    )


def _is_discount_choice(action: str) -> bool:
    folded = _fold(action)
    if "negotiate a 5 gp healing potion discount with nib" in folded:
        return True
    if not _mentions_nib(folded) or not _ledger_context(folded):
        return False
    return any(
        token in folded for token in ("discount", "sleva", "slevu", "vyjednej", "negotiat")
    ) and any(token in folded for token in ("potion", "healing", "lektvar"))


def _is_bell_ledger_trade(action: str) -> bool:
    folded = _fold(action)
    return bool(
        _mentions_nib(folded)
        and _ledger_context(folded)
        and any(token in folded for token in ("trade", "swap", "exchange", "give", "hand over", "vyměn", "vymen", "směň", "smen", "předám", "predam"))
        and any(token in folded for token in ("shrine bell", "stolen bell", "zvon"))
    )


def _choice_prompt(action: str, *, offer_bell_trade: bool = False) -> TurnResult:
    options = [
        "Demand exactly 5 gp compensation now, or negotiate a one-time 5 gp discount on your next healing potion.",
    ]
    if offer_bell_trade:
        options.append(
            "If Caldus has not sanctioned the bell yet, you may trade the ledger for it now; "
            "Nib keeps the pages, so Caldus cannot study them to ease the first Bell Chorus save."
        )
    options.append("Say which deal you want; the ledger stays in your pack unless you choose the bell trade.")
    return TurnResult(
        action,
        [
            "Nib goes pale when you spread the Shrine goods ledger on his counter.",
            "He hisses that fence-lines can ruin a trader — then names the available ways to settle it.",
            *options,
        ],
        False,
        costs_adventure_mana=False,
    )


def _caldus_next_step_line(flags: dict[str, bool]) -> str:
    """Player-facing pointer after Nib settles — ledger is never the market's to keep."""
    if flags.get("vault_briefed_bandits"):
        return "Caldus has already studied these pages; the market bargain changes nothing about that."
    if flags.get("bell_quest_complete") and (
        flags.get("vault_hint_given") or flags.get("vault_unlocked")
    ):
        return (
            "The Shrine goods ledger remains yours — take it to Caldus at the Shrine of the Forgotten. "
            "He can read how stolen brass ties into the Vault's Bell Chorus."
        )
    if flags.get("bell_quest_complete"):
        return (
            "Keep the ledger. Once Caldus has named the vault route, show him these pages at the shrine."
        )
    return (
        "Keep the ledger. When the shrine bell is safely returned, Caldus will want these pages."
    )


def _resolved_reminder(character: CharacterState, action: str) -> TurnResult | None:
    flags = character.quest_flags
    if not flags.get(FLAG_NIB_LEDGER_BARGAIN_RESOLVED):
        return None
    if not (_mentions_nib(_fold(action)) and _ledger_context(_fold(action))):
        return None
    if flags.get(FLAG_NIB_LEDGER_TRADED_FOR_BELL):
        msg = "Nib already kept the Shrine goods ledger in exchange for the shrine bell."
    elif flags.get(FLAG_NIB_LEDGER_BARGAIN_GOLD):
        msg = "Nib refuses to reopen the ledger bargain. He already paid you 5 gp for silence."
    elif flags.get(FLAG_NIB_LEDGER_BARGAIN_DISCOUNT):
        if flags.get(FLAG_NIB_LEDGER_DISCOUNT_CONSUMED) or not flags.get(
            FLAG_NIB_LEDGER_DISCOUNT_AVAILABLE
        ):
            msg = (
                "Nib reminds you that he already honored your one-time potion discount — "
                "the ledger bargain is closed."
            )
        else:
            msg = (
                "Nib scowls but reminds you of your agreed potion discount — "
                "buy a healing potion to use the one-time 5 gp markdown."
            )
    elif flags.get(FLAG_NIB_LEDGER_BARGAIN_RESOLVED):
        msg = (
            "Nib reminds you that he already honored your one-time potion discount — "
            "the ledger bargain is closed."
        )
    else:
        msg = "Nib refuses to reopen the ledger bargain."
    return TurnResult(
        action,
        [msg, _caldus_next_step_line(flags)],
        False,
        costs_adventure_mana=False,
    )


def try_nib_ledger_bargain(character: CharacterState, action: str) -> TurnResult | None:
    """Resolve ledger confrontation or explicit bargain choices."""
    folded = _fold(action)
    if not _mentions_nib(folded) and not any(
        phrase in folded
        for phrase in (
            "demand 5 gp compensation from nib",
            "negotiate a 5 gp healing potion discount with nib",
            "confront nib with the bandit ledger",
            "trade the shrine goods ledger to nib for the shrine bell",
        )
    ):
        return None

    reminder = _resolved_reminder(character, action)
    if reminder is not None:
        return reminder

    if _is_bell_ledger_trade(action):
        if not character.quest_flags.get("bell_quest_accepted"):
            return TurnResult(
                action,
                ["Caldus must sanction the bell recovery before Nib will trade the shrine bell."],
                False,
                costs_adventure_mana=False,
            )
        if character.quest_flags.get("bell_acquired") or character.quest_flags.get("bell_found"):
            return TurnResult(
                action,
                ["The shrine bell is already in your hands; keep the ledger for Caldus's Bell Chorus briefing."],
                False,
                costs_adventure_mana=False,
            )
        if not nib_ledger_bargain_eligible(character):
            return TurnResult(
                action,
                ["Nib will not trade after that approach. The ledger can still go to Caldus if you keep it."],
                False,
                costs_adventure_mana=False,
            )
        flags = character.quest_flags
        flags[FLAG_NIB_LEDGER_BARGAIN_RESOLVED] = True
        flags[FLAG_NIB_LEDGER_TRADED_FOR_BELL] = True
        character.inventory = [
            item for item in character.inventory if item.casefold() != LEDGER_ITEM_LABEL.casefold()
        ]
        from app.campaign_facts import record_fact_for_quest_flag

        record_fact_for_quest_flag(character, FLAG_NIB_LEDGER_TRADED_FOR_BELL)
        grant_shrine_bell(character)
        return TurnResult(
            action,
            [
                "Nib keeps the Shrine goods ledger and gives you the shrine bell.",
                "The pages are gone — Caldus cannot study them to ease your first Wisdom save against the Bell Chorus.",
            ],
            True,
            costs_adventure_mana=False,
        )

    if not nib_ledger_bargain_eligible(character):
        if _ledger_context(folded) and _mentions_nib(folded):
            if character.quest_flags.get(FLAG_NIB_BELL_DECEPTION_USED):
                return TurnResult(
                    action,
                    ["Nib spots the lie you used over the shrine bell and refuses another deal. The ledger is still yours to take to Caldus."],
                    False,
                    costs_adventure_mana=False,
                )
            if character.quest_flags.get(FLAG_NIB_BELL_INTIMIDATION_USED):
                return TurnResult(
                    action,
                    ["Nib will not bargain after the threat over the shrine bell. The ledger is still yours to take to Caldus."],
                    False,
                    costs_adventure_mana=False,
                )
            if character.location != MARKET:
                return TurnResult(
                    action,
                    ["Nib trades at the Goblin Market — confront him there with the ledger."],
                    False,
                    costs_adventure_mana=False,
                )
            if not _carries_ledger(character):
                return TurnResult(
                    action,
                    ["You need the Shrine goods ledger in your pack before Nib will bargain."],
                    False,
                    costs_adventure_mana=False,
                )
            if not character.quest_flags.get(BANDIT_SHRINE_EVIDENCE_FLAG):
                return TurnResult(
                    action,
                    ["Nib shrugs — without proof from the bandit camp, the ledger is just paper."],
                    False,
                    costs_adventure_mana=False,
                )
        return None

    if _is_gold_choice(action):
        flags = character.quest_flags
        flags[FLAG_NIB_LEDGER_BARGAIN_RESOLVED] = True
        flags[FLAG_NIB_LEDGER_BARGAIN_GOLD] = True
        flags.pop(FLAG_NIB_LEDGER_BARGAIN_DISCOUNT, None)
        flags.pop(FLAG_NIB_LEDGER_DISCOUNT_AVAILABLE, None)
        flags.pop(FLAG_NIB_LEDGER_DISCOUNT_CONSUMED, None)
        character.gold += NIB_LEDGER_COMPENSATION_GP
        from app.campaign_facts import record_fact_for_quest_flag

        record_fact_for_quest_flag(character, FLAG_NIB_LEDGER_BARGAIN_GOLD)
        return TurnResult(
            action,
            [
                "Nib counts out 5 gp with shaking hands and mutters that you never showed him those pages.",
                f"You receive {NIB_LEDGER_COMPENSATION_GP} gp. The Shrine goods ledger stays in your pack.",
                _caldus_next_step_line(flags),
            ],
            True,
            costs_adventure_mana=False,
        )

    if _is_discount_choice(action):
        flags = character.quest_flags
        flags[FLAG_NIB_LEDGER_BARGAIN_RESOLVED] = True
        flags[FLAG_NIB_LEDGER_BARGAIN_DISCOUNT] = True
        flags[FLAG_NIB_LEDGER_DISCOUNT_AVAILABLE] = True
        flags.pop(FLAG_NIB_LEDGER_BARGAIN_GOLD, None)
        flags.pop(FLAG_NIB_LEDGER_DISCOUNT_CONSUMED, None)
        from app.campaign_facts import record_fact_for_quest_flag

        record_fact_for_quest_flag(character, FLAG_NIB_LEDGER_BARGAIN_DISCOUNT)
        return TurnResult(
            action,
            [
                "Nib agrees to shave 5 gp off your next healing potion — once, and only if you actually buy it.",
                "He does not take the ledger; the pages remain yours.",
                _caldus_next_step_line(flags),
            ],
            True,
            costs_adventure_mana=False,
        )

    if _is_confrontation(action):
        return _choice_prompt(
            action,
            offer_bell_trade=(
                bool(character.quest_flags.get("bell_quest_accepted"))
                and not bool(character.quest_flags.get("bell_acquired") or character.quest_flags.get("bell_found"))
            ),
        )

    if _ledger_context(folded) and _mentions_nib(folded):
        return _choice_prompt(
            action,
            offer_bell_trade=(
                bool(character.quest_flags.get("bell_quest_accepted"))
                and not bool(character.quest_flags.get("bell_acquired") or character.quest_flags.get("bell_found"))
            ),
        )

    return None


def nib_ledger_talk_hint(flags: dict[str, bool], *, carries_ledger: bool = False) -> str:
    if flags.get(FLAG_NIB_LEDGER_BARGAIN_RESOLVED):
        if carries_ledger and not flags.get("vault_briefed_bandits"):
            return " " + _caldus_next_step_line(flags)
        return ""
    if flags.get(BANDIT_SHRINE_EVIDENCE_FLAG):
        return (
            " He watches your pack — if you carry the Shrine goods ledger, confront him before he sells another charm."
        )
    return ""

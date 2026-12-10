"""Playable aftermath of the Bandit Camp wounded-bandit moral choice.

Help → Market fence-board tip → green-hand lore (usable on bandit social / Nib).
Refuse → camp alert + scrap → Market IOU press for hush gold.
Reuses quest_flags + campaign_facts only (no second memory store).
"""
from __future__ import annotations

import re
from typing import TYPE_CHECKING

from .discoveries import grant_green_hand_lore
from .models import CharacterState, TurnResult
from .skill_challenges import FLAG_ALERTED

if TYPE_CHECKING:
    from .service import GameEngine

BANDIT_CAMP = "The Bandit Camp"
MARKET = "The Goblin Market"

FLAG_HELPED = "mc_helped_bandit"
FLAG_REFUSED = "mc_refused_bandit"
FLAG_RUNNER_CACHE_FOUND = "mc_bandit_runner_cache_found"
FLAG_SLIP_PRESSED = "mc_bandit_slip_pressed"
FLAG_REFUSE_SCRAP_TAKEN = "mc_bandit_refuse_scrap_taken"
FLAG_REFUSE_IOU_COLLECTED = "mc_bandit_refuse_iou_collected"

REFUSE_IOU_GP = 3
RUNNER_CACHE_INVESTIGATION_DC = 12
RUNNER_CACHE_TOOLS_DC = 10
SLIP_INTIMIDATION_BONUS_GP = 2

PACKING_SLIP_ITEM = "Runner's packing slip"
BLOODSTAINED_IOU_ITEM = "Bloodstained IOU"


def _fold(action: str) -> str:
    return re.sub(r"\s+", " ", action.casefold()).strip()


def _has_item(character: CharacterState, label: str) -> bool:
    return any(item.casefold() == label.casefold() for item in character.inventory)


def _add_item(character: CharacterState, label: str) -> None:
    if not _has_item(character, label):
        character.inventory.append(label)
        from .equipment import sync_item_instances

        sync_item_instances(character)


def _remove_item(character: CharacterState, label: str) -> None:
    for item in list(character.inventory):
        if item.casefold() == label.casefold():
            character.inventory.remove(item)
            break
    from .equipment import sync_item_instances

    sync_item_instances(character)


def apply_refuse_camp_complication(character: CharacterState) -> None:
    """Dying shout puts the camp on alert — matters if stealth/social still open."""
    character.quest_flags[FLAG_ALERTED] = True


def runner_cache_search_eligible(character: CharacterState) -> bool:
    flags = character.quest_flags
    return (
        character.location == MARKET
        and not character.in_combat
        and bool(flags.get(FLAG_HELPED))
        and not flags.get(FLAG_RUNNER_CACHE_FOUND)
        and not flags.get("chapter_one_complete")
    )


def slip_press_eligible(character: CharacterState) -> bool:
    flags = character.quest_flags
    return (
        character.location == MARKET
        and not character.in_combat
        and bool(flags.get(FLAG_RUNNER_CACHE_FOUND))
        and not flags.get(FLAG_SLIP_PRESSED)
        and not flags.get("chapter_one_complete")
        and (_has_item(character, PACKING_SLIP_ITEM) or bool(flags.get(FLAG_HELPED)))
    )


def refuse_scrap_eligible(character: CharacterState) -> bool:
    flags = character.quest_flags
    return (
        character.location == BANDIT_CAMP
        and not character.in_combat
        and bool(flags.get(FLAG_REFUSED))
        and not flags.get(FLAG_REFUSE_SCRAP_TAKEN)
        and not flags.get("chapter_one_complete")
    )


def refuse_iou_eligible(character: CharacterState) -> bool:
    flags = character.quest_flags
    return (
        character.location == MARKET
        and not character.in_combat
        and bool(flags.get(FLAG_REFUSE_SCRAP_TAKEN))
        and not flags.get(FLAG_REFUSE_IOU_COLLECTED)
        and not flags.get("chapter_one_complete")
    )


def _is_runner_cache_search(folded: str) -> bool:
    if "search the loose fence board behind nib" in folded:
        return True
    if "pick the fence board with thieves" in folded:
        return True
    if "force open the fence board" in folded or "force the fence board" in folded:
        return True
    if "search the loose fence board with guidance" in folded:
        return True
    if "search the runner" in folded and ("fence" in folded or "board" in folded or "cache" in folded):
        return True
    fence = any(token in folded for token in ("fence", "board", "plank", "prkno", "deska", "cache", "skrýš", "skrys"))
    search = any(
        token in folded
        for token in (
            "search",
            "inspect",
            "examine",
            "force",
            "pry",
            "pick",
            "prohledej",
            "prohléd",
            "prohled",
            "hledej",
            "najdi",
            "vypáč",
            "vypac",
        )
    )
    runner = any(
        token in folded
        for token in ("runner", "wounded", "bandit", "mercy", "tip", "posel", "zraněn", "zranen")
    )
    tools = "thieves" in folded or "zloděj" in folded or "zlodej" in folded
    guidance = "guidance" in folded or "vedení" in folded or "vedeni" in folded
    return fence and (search or tools or guidance) and (
        runner or "nib" in folded or "behind" in folded or "za stán" in folded or tools or guidance
    )


def _runner_cache_approach(folded: str, character: CharacterState) -> str:
    """Class/tool-shaped explore approaches for the mercy fence board."""
    from .cellar_passage import carries_thieves_tools, knows_guidance

    if carries_thieves_tools(character) and any(
        token in folded
        for token in (
            "thieves tools",
            "thieves' tools",
            "pick the fence",
            "lockpick",
            "zloděj",
            "zlodej",
        )
    ):
        return "thieves_tools"
    if (character.character_class or "").casefold() == "fighter" and any(
        token in folded
        for token in ("force", "pry", "wrench", "break open", "athletics", "vypáč", "vypac", "páč")
    ):
        return "athletics"
    if knows_guidance(character) and any(
        token in folded for token in ("guidance", "vedení", "vedeni", "boží vedení", "bozi vedeni")
    ):
        return "guidance"
    return "investigation"


def preferred_runner_cache_action(character: CharacterState) -> str:
    from .cellar_passage import carries_thieves_tools, knows_guidance

    if carries_thieves_tools(character):
        return "pick the fence board with thieves' tools"
    if (character.character_class or "").casefold() == "fighter":
        return "force open the fence board behind Nib's stall"
    if knows_guidance(character):
        return "search the loose fence board with Guidance"
    return "search the loose fence board behind Nib's stall"


def _is_slip_press(folded: str) -> bool:
    if "show nib the runner" in folded or "show nib the packing slip" in folded:
        return True
    if "press nib with the packing slip" in folded:
        return True
    if "intimidate nib with the packing slip" in folded:
        return True
    if "bluff nib with the packing slip" in folded:
        return True
    if "persuade nib with the packing slip" in folded:
        return True
    has_slip = any(
        token in folded for token in ("packing slip", "runner's slip", "runner slip", "balíček", "balicek", "lístek", "listek")
    )
    mentions_nib = "nib" in folded
    show = any(
        token in folded
        for token in (
            "show",
            "press",
            "wave",
            "confront",
            "intimidate",
            "bluff",
            "persuade",
            "ukaz",
            "předlož",
            "predloz",
            "strč",
            "strc",
            "zastraš",
            "zastras",
            "přesvědč",
            "presvedc",
        )
    )
    return (has_slip and (mentions_nib or show)) or (mentions_nib and has_slip)


def _slip_press_approach(folded: str, character: CharacterState) -> str:
    """Social approach when pressing the runner slip — class identity clears market heat."""
    klass = (character.character_class or "").casefold()
    if klass == "fighter" and any(
        token in folded for token in ("intimidate", "threaten", "bully", "zastraš", "zastras", "vyhrož", "vyhroz")
    ):
        return "intimidation"
    if klass == "rogue" and any(
        token in folded for token in ("bluff", "lie", "deceive", "klam", "lži", "lzi", "podveď", "podved")
    ):
        return "deception"
    if klass == "cleric" and any(
        token in folded
        for token in ("persuade", "appeal", "sermon", "faith", "přesvědč", "presvedc", "pros", "vír", "vir")
    ):
        return "persuasion"
    return "show"


def preferred_slip_press_action(character: CharacterState) -> str:
    klass = (character.character_class or "").casefold()
    if klass == "fighter":
        return "intimidate Nib with the packing slip"
    if klass == "rogue":
        return "bluff Nib with the packing slip"
    if klass == "cleric":
        return "persuade Nib with the packing slip"
    return "show Nib the packing slip"


def _is_refuse_scrap_search(folded: str) -> bool:
    if "search the refused bandit" in folded or "search the wounded bandit's scrap" in folded:
        return True
    if "search the bloodstained scrap" in folded:
        return True
    scrap = any(
        token in folded
        for token in ("scrap", "iou", "úpis", "upis", "lísteček", "listecek", "body", "tělo", "telo")
    )
    search = any(
        token in folded
        for token in ("search", "inspect", "examine", "take", "loot", "prohledej", "prohléd", "seber", "vezmi")
    )
    refused = any(
        token in folded
        for token in ("refus", "wounded", "bandit", "zraněn", "zranen", "odmít", "odmit", "ignor")
    )
    # Avoid matching bounty/notice inspect.
    if "bounty" in folded or "notice" in folded or "plakát" in folded:
        return False
    return bool(scrap and search) or bool(search and refused and scrap)


def _is_refuse_iou_press(folded: str) -> bool:
    if "press nib with the bloodstained iou" in folded:
        return True
    if "collect the iou from nib" in folded:
        return True
    iou = any(token in folded for token in ("iou", "úpis", "upis", "bloodstained", "zakrvác", "zakrvac"))
    nib = "nib" in folded
    press = any(
        token in folded
        for token in ("press", "collect", "show", "demand", "ukaz", "vymáh", "vymah", "předlož", "predloz")
    )
    return iou and (nib or press)


def try_bandit_moral_aftermath(
    engine: "GameEngine",
    character: CharacterState,
    action: str,
) -> TurnResult | None:
    """Resolve help/refuse aftermath interactions; None if the action is unrelated."""
    if character.in_combat or not action.strip():
        return None
    folded = _fold(action)
    flags = character.quest_flags

    if _is_runner_cache_search(folded):
        if character.location != MARKET:
            return None
        if not flags.get(FLAG_HELPED):
            return TurnResult(
                action,
                [
                    "You see ordinary crates behind Nib's stall — without the wounded runner's tip, "
                    "nothing marks a loose board."
                ],
                False,
                costs_adventure_mana=False,
            )
        if flags.get(FLAG_RUNNER_CACHE_FOUND):
            return TurnResult(
                action,
                ["You already pulled the runner's packing slip from the loose fence board."],
                False,
                costs_adventure_mana=False,
            )
        from .cellar_passage import _has_thieves_tools

        # Same kit as the cellar panel: carrying thieves' tools softens this Investigation.
        tool = _has_thieves_tools(character)
        use_tools = bool(tool)
        cache_dc = RUNNER_CACHE_INVESTIGATION_DC
        tool_note = ""
        if use_tools:
            cache_dc = max(8, RUNNER_CACHE_INVESTIGATION_DC - 2)
            tool_note = f" (thieves' tools — {tool})"
        check, success, lucky = engine.skill_check(character, "Investigation", cache_dc)
        # Fail-forward: the tip always yields the slip; a miss just snags you — unless tools guide the pry.
        flags[FLAG_RUNNER_CACHE_FOUND] = True
        _add_item(character, PACKING_SLIP_ITEM)
        from app.campaign_facts import record_fact_for_quest_flag

        record_fact_for_quest_flag(character, FLAG_RUNNER_CACHE_FOUND)
        snag = ""
        if not success and not use_tools:
            lost = min(1, max(0, character.hp - 1)) if character.hp > 1 else 0
            if lost:
                character.hp -= lost
                snag = f" A nail catches your wrist (−{lost} HP), but the board still gives."
            else:
                snag = " The board sticks; you wrench it free without finding a softer grip."
        elif not success and use_tools:
            snag = " The board sticks, but your picks keep the nails from biting."
        return TurnResult(
            action,
            [
                f"Investigation check: {check.total} vs DC {cache_dc} — "
                f"{'success' if success else 'failure'}.{lucky}{tool_note}{snag}",
                "Behind the loose fence board you find a runner's packing slip marked with a green hand — "
                "proof the stall fences shrine brass.",
                "Show Nib the packing slip while the rumor of your mercy still burns.",
            ],
            True,
            save_facts={
                "skill": {
                    "challenge_id": "bandit_runner_cache",
                    "skill": "Investigation",
                    "dc": cache_dc,
                    "total": check.total,
                    "success": success,
                    "thieves_tools": use_tools,
                }
            },
            costs_adventure_mana=False,
        )

    if _is_slip_press(folded):
        if character.location != MARKET:
            return None
        if not flags.get(FLAG_RUNNER_CACHE_FOUND) and not _has_item(character, PACKING_SLIP_ITEM):
            return None
        if flags.get(FLAG_SLIP_PRESSED):
            return TurnResult(
                action,
                ["Nib already saw the runner's packing slip — the green hand brand is no secret now."],
                False,
                costs_adventure_mana=False,
            )
        if not flags.get(FLAG_HELPED):
            return TurnResult(
                action,
                ["Without the wounded runner's tip, that scrap means nothing to Nib."],
                False,
                costs_adventure_mana=False,
            )
        flags[FLAG_SLIP_PRESSED] = True
        already_knew = bool(flags.get("green_hand_lore"))
        if not already_knew:
            grant_green_hand_lore(character)
        if _has_item(character, PACKING_SLIP_ITEM):
            _remove_item(character, PACKING_SLIP_ITEM)
        from app.campaign_facts import record_fact_for_quest_flag

        record_fact_for_quest_flag(character, FLAG_SLIP_PRESSED)
        brand_line = (
            "Nib goes pale and admits the green hand is his fence mark for stolen shrine brass."
            if not already_knew
            else "Nib flinches — you already knew the green hand, and he knows you can prove it."
        )
        use_line = (
            "You can flash that brand if you still need to bluff a bandit captain — "
            "or keep pressing Nib while the mercy rumor lives."
            if not already_knew
            else "The slip still sours him; healing potions stay expensive while word of your mercy travels."
        )
        return TurnResult(
            action,
            [
                "You slap the runner's packing slip on Nib's counter.",
                brand_line,
                use_line,
            ],
            True,
            costs_adventure_mana=False,
        )

    if _is_refuse_scrap_search(folded):
        if character.location != BANDIT_CAMP:
            return None
        if not flags.get(FLAG_REFUSED):
            return TurnResult(
                action,
                [
                    "No refused scrap waits here — only if you walk past the wounded bandit "
                    "does a bloodstained IOU stay behind."
                ],
                False,
                costs_adventure_mana=False,
            )
        if flags.get(FLAG_REFUSE_SCRAP_TAKEN):
            return TurnResult(
                action,
                ["You already took the bloodstained IOU from the refused bandit's scrap."],
                False,
                costs_adventure_mana=False,
            )
        flags[FLAG_REFUSE_SCRAP_TAKEN] = True
        _add_item(character, BLOODSTAINED_IOU_ITEM)
        from app.campaign_facts import record_fact_for_quest_flag

        record_fact_for_quest_flag(character, FLAG_REFUSE_SCRAP_TAKEN)
        return TurnResult(
            action,
            [
                "Among the refused bandit's rags you find a bloodstained IOU made out to Nib — "
                "a green-hand scribble and a debt unpaid.",
                "Press Nib with the bloodstained IOU at the Goblin Market before the ink means nothing.",
            ],
            True,
            costs_adventure_mana=False,
        )

    if _is_refuse_iou_press(folded):
        if character.location != MARKET:
            return None
        if not flags.get(FLAG_REFUSE_SCRAP_TAKEN) and not _has_item(character, BLOODSTAINED_IOU_ITEM):
            return None
        if flags.get(FLAG_REFUSE_IOU_COLLECTED):
            return TurnResult(
                action,
                ["Nib already paid hush gold for the bloodstained IOU."],
                False,
                costs_adventure_mana=False,
            )
        if not flags.get(FLAG_REFUSED):
            return TurnResult(
                action,
                ["That IOU only bites if you refused the wounded runner who carried it."],
                False,
                costs_adventure_mana=False,
            )
        flags[FLAG_REFUSE_IOU_COLLECTED] = True
        character.gold += REFUSE_IOU_GP
        if _has_item(character, BLOODSTAINED_IOU_ITEM):
            _remove_item(character, BLOODSTAINED_IOU_ITEM)
        from app.campaign_facts import record_fact_for_quest_flag

        record_fact_for_quest_flag(character, FLAG_REFUSE_IOU_COLLECTED)
        return TurnResult(
            action,
            [
                "Nib snatches the bloodstained IOU and counts coins with shaking claws.",
                f"He pays {REFUSE_IOU_GP} gp hush money so the dead runner's debt never reaches Caldus.",
                "Hard justice leaves a colder trail than mercy — but the market still answers it.",
            ],
            True,
            costs_adventure_mana=False,
        )

    return None

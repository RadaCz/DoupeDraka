"""Location-specific skill challenges with persistent consequences (Sprint 23)."""

from __future__ import annotations

import re
from typing import TYPE_CHECKING

from .chapter_one_srd_data import (
    BANDIT_CAMP_SOCIAL_DC,
    BANDIT_CAMP_STEALTH_DC,
    BANDIT_SHRINE_EVIDENCE_FLAG,
    CHAPTER_ONE_BANDIT_CAMP_LOCATION,
    FLAG_BANDIT_CAMP_ALERTED,
    FLAG_BANDIT_CAPTAIN_STASH_LOOTED,
    FLAG_BANDIT_SOCIAL_CHALLENGE_DONE,
    FLAG_BANDIT_STEALTH_CHALLENGE_DONE,
)
from .srd_chapter_one_facts import BANDIT_CAMP_SOCIAL_DC_ALERTED_BONUS
from .economy_balance import BANDIT_CAMP_EVIDENCE_GOLD_GP
from .models import TurnResult

if TYPE_CHECKING:
    from .service import GameEngine

BANDIT_CAMP = CHAPTER_ONE_BANDIT_CAMP_LOCATION
FLAG_EVIDENCE = BANDIT_SHRINE_EVIDENCE_FLAG
FLAG_STEALTH_DONE = FLAG_BANDIT_STEALTH_CHALLENGE_DONE
FLAG_SOCIAL_DONE = FLAG_BANDIT_SOCIAL_CHALLENGE_DONE
FLAG_ALERTED = FLAG_BANDIT_CAMP_ALERTED
FLAG_CAPTAIN_STASH_LOOTED = FLAG_BANDIT_CAPTAIN_STASH_LOOTED
CAPTAIN_STASH_GOLD_GP = 5

CHALLENGE_STEALTH = "bandit_camp_stealth"
CHALLENGE_SOCIAL = "bandit_camp_social"

STEALTH_DC = BANDIT_CAMP_STEALTH_DC
SOCIAL_DC = BANDIT_CAMP_SOCIAL_DC


def _fold(action: str) -> str:
    return re.sub(r"\s+", " ", action.casefold()).strip()


def social_skill_from_intent(action: str) -> str | None:
    """Return the SRD social skill explicitly chosen in player wording."""
    folded = _fold(action)
    if any(token in folded for token in ("intimid", "threaten", "zastraš", "zastras", "scare", "frighten", "vyděs", "vydes", "menac")):
        return "Intimidation"
    if any(token in folded for token in ("bluff", "lie", "deceiv", "decept", "oklam", "obelha", "oblaf", "lhat", "zalh", "lž", "zlh", "pretend", "předstír", "predstir")):
        return "Deception"
    if any(token in folded for token in ("persuad", "persuas", "convinc", "přesvěd", "presved", "domluv", "negotiat", "vyjedn", "reason with", "sweet talk", "sweet-talk")):
        return "Persuasion"
    return None


def _stealth_challenge_action(folded: str) -> bool:
    if folded == "sneak past the bandit sentries":
        return True
    if not any(
        token in folded
        for token in (
            "sneak",
            "slip past",
            "creep",
            "stealth",
            "vyhnout",
            "plíž",
            "pliz",
            "vyhn",
            "avoid",
            "proklouzn",
        )
    ):
        return False
    return any(
        token in folded
        for token in ("sentr", "guard", "patrol", "watcher", "hlídk", "hlidk", "tent", "camp")
    )


def _social_challenge_action(folded: str) -> tuple[str, bool]:
    # Canonical Open Intent normalizations (skill fidelity).
    if folded == "intimidate the bandit captain":
        return "Intimidation", True
    if folded == "persuade the bandit captain":
        return "Persuasion", True
    if folded == "bluff the bandit captain":
        return "Deception", True
    selected_skill = social_skill_from_intent(folded)
    if selected_skill:
        return selected_skill, True
    if not any(
        token in folded
        for token in (
            "bluff",
            "lie",
            "deceiv",
            "oklam",
            "lž",
            "persuad",
            "convinc",
            "intimid",
            "threaten",
            "přesvědč",
            "presvedc",
            "zastraš",
            "zastras",
            "captain",
            "velitel",
        )
    ):
        return "", False
    if any(token in folded for token in ("intimid", "threaten", "zastraš", "zastras")):
        return "Intimidation", True
    if any(token in folded for token in ("bluff", "lie", "deceiv", "oklam", "lž", "zlh")):
        return "Deception", True
    return "Persuasion", True


def preferred_bandit_social_action(character) -> str:
    """Chip text that rolls a social skill the hero is trained for when possible."""
    skills = {str(s) for s in (getattr(character, "skill_proficiencies", None) or [])}
    if "Deception" in skills:
        return "bluff the bandit captain"
    if "Intimidation" in skills:
        return "intimidate the bandit captain"
    if "Persuasion" in skills:
        return "persuade the bandit captain"
    return "bluff the bandit captain"


def preferred_bandit_social_skill(character) -> str:
    skill, _ = _social_challenge_action(_fold(preferred_bandit_social_action(character)))
    return skill or "Deception"


def preferred_nib_bell_social_action(character) -> str:
    """Quest-step action text for the next unspent Nib bell approach (trained skill first)."""
    from app.engine.srd_chapter_one_facts import (
        FLAG_NIB_BELL_DECEPTION_USED,
        FLAG_NIB_BELL_INTIMIDATION_USED,
        FLAG_NIB_BELL_PERSUASION_FAILED,
    )

    flags = character.quest_flags or {}
    skills = {str(s) for s in (getattr(character, "skill_proficiencies", None) or [])}
    if not flags.get(FLAG_NIB_BELL_PERSUASION_FAILED):
        return "ask Nib about the shrine bell"
    remaining: list[str] = []
    if not flags.get(FLAG_NIB_BELL_DECEPTION_USED):
        remaining.append(
            ("ask Nib about the shrine bell; bluff", "Deception" in skills)
        )
    if not flags.get(FLAG_NIB_BELL_INTIMIDATION_USED):
        remaining.append(
            ("ask Nib about the shrine bell; threaten", "Intimidation" in skills)
        )
    for action, trained in remaining:
        if trained:
            return action
    for action, _ in remaining:
        return action
    return "talk to Nib"


def _award_bandit_evidence(character, level_up=None) -> tuple[list[str], dict]:
    character.quest_flags[FLAG_EVIDENCE] = True
    character.gold += BANDIT_CAMP_EVIDENCE_GOLD_GP
    if "Shrine goods ledger" not in character.inventory:
        character.inventory.append("Shrine goods ledger")
    from app.campaign_facts import record_fact_for_quest_flag

    record_fact_for_quest_flag(character, FLAG_EVIDENCE)
    lines = [
        "You secure a ledger tying the bandits to stolen shrine goods "
        f"and claim {BANDIT_CAMP_EVIDENCE_GOLD_GP} gold."
    ]
    # Do not stamp challenge_id here — callers own stealth vs social identity.
    # (Reward facts used to overwrite social success with bandit_camp_stealth.)
    facts = {
        "reward_gold": BANDIT_CAMP_EVIDENCE_GOLD_GP,
        "evidence": "shrine_goods_ledger",
    }
    if level_up is not None:
        from .chapter_one_progression import award_bandit_evidence_story_xp

        xp_events, xp_facts, awarded = award_bandit_evidence_story_xp(character, level_up)
        lines.extend(xp_events)
        if awarded and xp_facts:
            facts["level_up"] = xp_facts
    return lines, facts


ROAD_BANDIT_SPARE_FLAG = "road_bandit_spare_crossbow"
ROAD_BANDIT_SPARE_LABELS = ("light crossbow", "scimitar")


def road_bandit_spare_crossbow(character, defeated_key: str | None = None) -> list[str]:
    """The first road bandit leaves the crossbow and scimitar they already fight with.

    One of each per character. Captains, later bandits, and the Echo shard are untouched.
    """
    if defeated_key != "bandit":
        return []
    if character.quest_flags.get(ROAD_BANDIT_SPARE_FLAG):
        return []
    character.quest_flags[ROAD_BANDIT_SPARE_FLAG] = True
    from .equipment import add_carried_item

    added: list[str] = []
    for label in ROAD_BANDIT_SPARE_LABELS:
        if any(str(item).casefold().strip() == label for item in character.inventory):
            continue
        add_carried_item(character, label)
        added.append(label)
    if added == ["light crossbow", "scimitar"]:
        return [
            "The bandit drops a light crossbow and a scimitar. "
            "Both are spare gear — dismantle them, or keep them."
        ]
    if len(added) == 1:
        return [
            f"The bandit drops a {added[0]}. It is spare gear — dismantle it, or keep it."
        ]
    return []


SHADOW_SPARK_FLAG = "shadow_spark_residue"


def shadow_spark_residue(character, defeated_key: str | None = None) -> list[str]:
    """The first shadow leaves one spark residue. Later shadows add nothing.

    It is not a green shard and it is not the Echo shard. One green shard plus
    this residue can imbue a weapon the player already carries.
    """
    if defeated_key != "shadow":
        return []
    if character.quest_flags.get(SHADOW_SPARK_FLAG):
        return []
    character.quest_flags[SHADOW_SPARK_FLAG] = True
    from .item_crafting import REAGENT_LABEL
    from .equipment import add_carried_item

    if any(str(item).casefold().strip() == REAGENT_LABEL for item in character.inventory):
        return []
    add_carried_item(character, REAGENT_LABEL)
    return [
        "The shadow leaves a pinch of spark residue. "
        "Together with one green shard, it can imbue a weapon you already carry."
    ]


def bandit_captain_defeat_rewards(
    character,
    defeated_key: str | None = None,
) -> list[str]:
    """Award shrine-ledger evidence only when a captain template was defeated at camp.

    Story XP is granted by the combat kill path via ``award_bandit_evidence_story_xp``.
    """
    from .encounters import BANDIT_CAPTAIN_TEMPLATE_KEYS

    if character.location != BANDIT_CAMP:
        return []
    if defeated_key is not None and defeated_key not in BANDIT_CAPTAIN_TEMPLATE_KEYS:
        return []
    if character.quest_flags.get(FLAG_EVIDENCE):
        return []
    lines, _ = _award_bandit_evidence(character)
    lines[0] = (
        "The bandit captain falls. " + lines[0].replace("You secure", "You seize")
    )
    character.quest_flags[FLAG_ALERTED] = True
    return lines


def try_skill_challenge(engine: "GameEngine", character, action: str) -> TurnResult | None:
    if character.in_combat or not action.strip():
        return None
    folded = _fold(action)
  # Only Bandit Camp V1 in this sprint.
    if character.location != BANDIT_CAMP:
        return None

    flags = character.quest_flags
    if flags.get(FLAG_EVIDENCE):
        stash = try_bandit_captain_stash(character, action)
        if stash is not None:
            return stash
        if _stealth_challenge_action(folded) or _social_challenge_action(folded)[1]:
            return TurnResult(
                action,
                ["You already secured proof that bandits fenced stolen shrine goods."],
                False,
                costs_adventure_mana=False,
            )
        return None

    if _stealth_challenge_action(folded):
        if flags.get(FLAG_STEALTH_DONE):
            return TurnResult(
                action,
                ["You already tried slipping past the sentries — try another approach."],
                False,
                costs_adventure_mana=False,
            )
        flags[FLAG_STEALTH_DONE] = True
        mod_note = ""
        stealth_dc = STEALTH_DC
        # Soldier military-rank layout: knowing the tent lanes softens the sneak DC.
        if flags.get("soldier_bandit_layout"):
            stealth_dc = max(8, STEALTH_DC - 2)
            mod_note = " (soldier layout — easier routes between tents)"
        if flags.get(FLAG_ALERTED):
            mod_note += " The camp is on alert — disadvantage on Stealth."
        check, _, lucky = engine.skill_check(character, "Stealth", stealth_dc)
        if flags.get(FLAG_ALERTED):
            # Roll twice and keep lower (disadvantage); outcome follows the kept roll.
            check2, _, lucky2 = engine.skill_check(character, "Stealth", stealth_dc)
            if check2.total < check.total:
                check, lucky = check2, lucky2
            mod_note += " (disadvantage applied)"
        success = check.total >= stealth_dc
        mechanic_suffix = f"{lucky}{mod_note}"
        skill_facts = {
            "challenge_id": CHALLENGE_STEALTH,
            "skill": "Stealth",
            "dc": stealth_dc,
            "total": check.total,
            "success": success,
            "mechanic_suffix": mechanic_suffix,
        }
        if success:
            reward_lines, reward_facts = _award_bandit_evidence(
                character, level_up=engine._level_up
            )
            skill_facts.update(reward_facts)
            skill_facts["challenge_id"] = CHALLENGE_STEALTH
            level_up_facts = reward_facts.get("level_up") or {}
            return TurnResult(
                action,
                [
                    f"Stealth check: {check.total} vs DC {stealth_dc} — success.{lucky}{mod_note}",
                    "You slip between tents and photograph the stolen goods stash in your mind.",
                    *reward_lines,
                ],
                True,
                save_facts={"skill": skill_facts},
                level_up_facts=level_up_facts,
                costs_adventure_mana=False,
            )
        flags[FLAG_ALERTED] = True
        skill_facts["success"] = False
        both_spent = bool(flags.get(FLAG_STEALTH_DONE) and flags.get(FLAG_SOCIAL_DONE))
        next_hint = (
            "Stealth and talk both failed — attack the bandit captain for the shrine goods ledger."
            if both_spent
            else "A sentry shouts — the camp is alerted. Try bluffing the captain or fight your way to answers."
        )
        return TurnResult(
            action,
            [
                f"Stealth check: {check.total} vs DC {stealth_dc} — failure.{lucky}{mod_note}",
                next_hint,
            ],
            True,
            save_facts={"skill": skill_facts},
            costs_adventure_mana=False,
        )

    social_skill, is_social = _social_challenge_action(folded)
    if is_social:
        if flags.get(FLAG_SOCIAL_DONE):
            return TurnResult(
                action,
                ["You already tried talking your way through — try stealth or combat."],
                False,
                costs_adventure_mana=False,
            )
        flags[FLAG_SOCIAL_DONE] = True
        dc = SOCIAL_DC + (BANDIT_CAMP_SOCIAL_DC_ALERTED_BONUS if flags.get(FLAG_ALERTED) else 0)
        # Green-hand brand lore from the shrine fragment makes the fence talk easier once.
        if flags.get("green_hand_lore"):
            dc = max(8, dc - 2)
        check, success, lucky = engine.skill_check(character, social_skill, dc)
        skill_facts = {
            "challenge_id": CHALLENGE_SOCIAL,
            "skill": social_skill,
            "dc": dc,
            "total": check.total,
            "success": success,
        }
        if success:
            reward_lines, reward_facts = _award_bandit_evidence(
                character, level_up=engine._level_up
            )
            skill_facts.update(reward_facts)
            skill_facts["challenge_id"] = CHALLENGE_SOCIAL
            level_up_facts = reward_facts.get("level_up") or {}
            brand_line = (
                "You flash the green hand brand from the shrine fragment — the captain curses and keeps talking."
                if flags.get("green_hand_lore")
                else "The captain boasts about fencing shrine goods to Nib's market — you let him talk."
            )
            return TurnResult(
                action,
                [
                    f"{social_skill} check: {check.total} vs DC {dc} — success.{lucky}",
                    brand_line,
                    *reward_lines,
                ],
                True,
                save_facts={"skill": skill_facts},
                level_up_facts=level_up_facts,
                costs_adventure_mana=False,
            )
        flags[FLAG_ALERTED] = True
        skill_facts["success"] = False
        both_spent = bool(flags.get(FLAG_STEALTH_DONE) and flags.get(FLAG_SOCIAL_DONE))
        next_hint = (
            "Stealth and talk both failed — attack the bandit captain for the shrine goods ledger."
            if both_spent
            else "The bandits don't buy it. Sentries scatter — try stealth from another angle or attack the bandit captain."
        )
        return TurnResult(
            action,
            [
                f"{social_skill} check: {check.total} vs DC {dc} — failure.{lucky}",
                next_hint,
            ],
            True,
            save_facts={"skill": skill_facts},
            costs_adventure_mana=False,
        )

    stash = try_bandit_captain_stash(character, action)
    if stash is not None:
        return stash

    return None


def captain_stash_eligible(character) -> bool:
    flags = character.quest_flags
    return (
        character.location == BANDIT_CAMP
        and not character.in_combat
        and bool(flags.get(FLAG_EVIDENCE))
        and not flags.get(FLAG_CAPTAIN_STASH_LOOTED)
        and not flags.get("chapter_one_complete")
    )


def _is_captain_stash_search(folded: str) -> bool:
    if "search the abandoned captain" in folded or "search the captain's abandoned stash" in folded:
        return True
    if "loot the captain" in folded and ("stash" in folded or "tent" in folded):
        return True
    stash = any(token in folded for token in ("stash", "cache", "skrýš", "skrys", "kořist", "korist"))
    captain = any(token in folded for token in ("captain", "kapitán", "kapitan", "tent", "stan"))
    search = any(
        token in folded
        for token in ("search", "loot", "rifle", "prohledej", "prohled", "seber", "vyplen")
    )
    abandoned = any(
        token in folded for token in ("abandon", "empty", "desert", "opušt", "opust", "prázdn", "prazdn")
    )
    return (stash and search) or (captain and search and (stash or abandoned or "tent" in folded))


def try_bandit_captain_stash(character, action: str) -> TurnResult | None:
    """Leave/return payoff: after the ledger is taken, the emptied camp still hides a stash.

    Gold plus an optional Bell Chorus rhythm scrap — vault prep without a second Caldus trip.
    """
    if character.location != BANDIT_CAMP or character.in_combat:
        return None
    folded = _fold(action)
    if not _is_captain_stash_search(folded):
        return None
    flags = character.quest_flags
    if not flags.get(FLAG_EVIDENCE):
        return TurnResult(
            action,
            [
                "The captain's tent is still watched — take the shrine goods ledger first. "
                "Only an emptied yard leaves that stash unguarded."
            ],
            False,
            costs_adventure_mana=False,
        )
    if flags.get(FLAG_CAPTAIN_STASH_LOOTED):
        return TurnResult(
            action,
            ["You already emptied the captain's abandoned stash — only cold ash remains."],
            False,
            costs_adventure_mana=False,
        )

    from app.campaign_facts import record_fact_for_quest_flag
    from .chapter_one_prep import FLAG_CAMP_CHORUS_TIP, chorus_prep_active

    flags[FLAG_CAPTAIN_STASH_LOOTED] = True
    character.gold += CAPTAIN_STASH_GOLD_GP
    record_fact_for_quest_flag(character, FLAG_CAPTAIN_STASH_LOOTED)
    events = [
        "Returning to the emptied drill-yard, you pry open a false bottom in the captain's cot.",
        f"You take {CAPTAIN_STASH_GOLD_GP} gp from a cloth wrap.",
    ]
    if not chorus_prep_active(flags):
        flags[FLAG_CAMP_CHORUS_TIP] = True
        record_fact_for_quest_flag(character, FLAG_CAMP_CHORUS_TIP)
        events.append(
            "Under the coins: a scrap of sheet-music ticks — a Bell Chorus rhythm the captain stole "
            "from vault runners. Your first Bell Chorus Wisdom save will be easier (DC 11 instead of 13)."
        )
    else:
        events.append(
            "A torn scrap of vault sheet-music is already familiar — you already know that Bell Chorus rhythm."
        )
    return TurnResult(action, events, True, costs_adventure_mana=False)

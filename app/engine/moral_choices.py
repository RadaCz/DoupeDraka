"""
Moral choice system — binary decisions in exploration that set quest flags
and are reflected in narration. Each choice fires at most once per location.
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from typing import TYPE_CHECKING

from .economy_balance import FLAG_MC_BANDIT_OWED
from .equipment import sync_item_instances

if TYPE_CHECKING:
    from .models import CharacterState


@dataclass(frozen=True)
class MoralChoice:
    flag_key: str
    location: str
    prompt: str
    accept_keywords: tuple[str, ...]
    decline_keywords: tuple[str, ...]
    accept_flag: str
    accept_reward_gold: int = 0
    accept_reward_xp: int = 0
    accept_message: str = "You help."
    decline_message: str = "You walk away."
    decline_flag: str = ""


def _find_healing_potion(character: CharacterState) -> str | None:
    return next((item for item in character.inventory if "potion" in item.casefold()), None)


MORAL_CHOICES: tuple[MoralChoice, ...] = (
    MoralChoice(
        flag_key="mc_wounded_bandit_seen",
        location="The Bandit Camp",
        prompt=(
            "A wounded bandit lies against the wall, too hurt to fight. "
            "He begs for a healing potion. "
            "You can help him ('help the bandit' / 'give potion') if you carry a healing potion, "
            "or refuse him ('ignore the wounded bandit' / 'walk past')."
        ),
        accept_keywords=("help", "give", "heal", "pomoc", "dej", "vylec"),
        # Phrase-level declines only — bare "leave"/"walk" used to hijack travel.
        decline_keywords=(
            "ignore the wounded",
            "ignore him",
            "ignore the bandit",
            "walk past",
            "refuse to help",
            "refuse help",
            "leave him",
            "leave the bandit",
            "leave the wounded",
            "nech ho",
            "odej od něj",
            "odmitnout pomoc",
            "odmit pomoc",
        ),
        accept_flag="mc_helped_bandit",
        accept_reward_xp=20,
        accept_message=(
            "You hand over a healing potion. The bandit's eyes widen with surprise. "
            "'I won't forget this,' he whispers, pointing toward Nib's market — "
            "a loose fence board behind the stall hides a runner's packing slip. "
            "You gain 20 XP for the act of mercy."
        ),
        decline_flag="mc_refused_bandit",
        decline_message=(
            "You step past without a word. The bandit cries out once — sentries stir — "
            "and a bloodstained scrap flutters from his hand as his breathing fades."
        ),
    ),
    MoralChoice(
        flag_key="mc_altar_seen",
        location="The Shrine of the Forgotten",
        prompt=(
            "A cracked altar holds an offering bowl with 15 gold pieces — "
            "left by pilgrims, not Caldus. "
            "Take it ('take gold' / 'pocket the coins') "
            "or leave it ('leave the offering' / 'respect the altar')."
        ),
        accept_keywords=("take", "pocket", "grab", "vezmi", "vem", "sebrat"),
        decline_keywords=("leave", "respect", "ignore", "nech", "odejdi", "respektuj"),
        accept_flag="mc_took_altar_gold",
        accept_reward_gold=15,
        accept_message=(
            "You pocket the 15 gold pieces. The shrine feels a shade colder. "
            "You gain 15 gold. Pilgrim-marked coin will draw heat at Nib's stall "
            "until you pay him to wash it."
        ),
        decline_flag="mc_respected_altar",
        decline_message=(
            "You leave the offering untouched. The shrine feels right somehow. "
            "Caldus's trust may buy pilgrim charity at Nib's market stall later."
        ),
    ),
    MoralChoice(
        flag_key="mc_captive_seen",
        location="The Vault of Echoes",
        prompt=(
            "A hooded figure is chained to the vault wall — not a monster, not dead. "
            "Free them ('free the prisoner' / 'break the chains') "
            "or leave them ('leave them' / 'ignore the captive'). "
            "A bare 'leave' or 'walk' does not decide — it asks you to confirm."
        ),
        accept_keywords=("free", "release", "break", "open", "osvoboď", "rozbij", "otevri"),
        # Phrase-level only. Bare leave/walk/ignore used to set mc_abandoned_prisoner
        # before the chained figure was clearly the target. Free text asks first
        # (vault Open Intent confirm_depart). Altar bare "leave" is unchanged.
        decline_keywords=(
            "leave them",
            "leave the prisoner",
            "leave the captive",
            "ignore the captive",
            "ignore the prisoner",
            "ignore them",
            "abandon the prisoner",
            "abandon the captive",
            "walk away from the prisoner",
            "walk away from the captive",
            "nech je",
            "nech ho",
            "nech ji",
            "nech vězně",
            "nech vezne",
            "nechám vězně",
            "necham vezne",
            "odejdi od vězně",
            "odejdi od vezne",
        ),
        accept_flag="mc_freed_prisoner",
        accept_reward_xp=30,
        accept_message=(
            "The chains give way. The figure gasps and pulls back the hood — a young scribe "
            "who was documenting the vault for the city archive. They vanish into the corridor "
            "with a grateful nod. You gain 30 XP."
            " Their gratitude still echoes — when you face the Bell Warden, it cannot use a reaction in round one."
        ),
        decline_flag="mc_abandoned_prisoner",
        decline_message=(
            "You move on. The figure watches you go, saying nothing."
            " Guilt settles into the stone — the next vault falling-stone hazard will be harder "
            "to resist (Dexterity DC +2)."
        ),
    ),
)

_CHOICE_BY_LOCATION: dict[str, MoralChoice] = {
    choice.location: choice for choice in MORAL_CHOICES
}


def get_moral_choice_for_location(location: str) -> MoralChoice | None:
    return _CHOICE_BY_LOCATION.get(location)


def _action_matches_keyword(text: str, keyword: str) -> bool:
    """Avoid substring false positives (e.g. Czech ``vem`` inside ``movement``)."""
    key = keyword.strip().casefold()
    if not key:
        return False
    if " " in key:
        return key in text
    return bool(re.search(rf"(?<!\w){re.escape(key)}(?!\w)", text, re.IGNORECASE))


def _grant_moral_xp(character: CharacterState, amount: int, level_up) -> list[str]:
    """Award moral XP through the shared story XP path so level-ups actually fire."""
    if amount <= 0:
        return []
    if level_up is None:
        character.xp += amount
        return []
    from .chapter_one_progression import apply_xp_with_level_ups

    events, _ = apply_xp_with_level_ups(character, amount, level_up)
    return events


def _vault_captive_line(character: CharacterState, message: str) -> str:
    """Append the worn-weapon line only beside the vault captive. Changes nothing else."""
    if character.location != "The Vault of Echoes":
        return message
    from .equipment import vault_captive_names_worn_craft

    notice = vault_captive_names_worn_craft(character)
    if not notice:
        return message
    return f"{message} {notice}"


VAULT_FORCE_FREE_DC = 13
FLAG_FREED_PRISONER_NOISY = "mc_freed_prisoner_noisy"


def _vault_force_free_tokens(text: str) -> bool:
    """Athletics yank/break — distinct from quiet mercy free."""
    if "force the prisoner's chains" in text or "force the prisoners chains" in text:
        return True
    if "break the chains with athletics" in text:
        return True
    force_verbs = (
        "force",
        "yank",
        "rip",
        "wrench",
        "athletics",
        "vynutit",
        "vyrvat",
        "rozrýt",
    )
    chainish = any(token in text for token in ("chain", "řetěz", "retez", "okov", "prisoner", "captive", "zajate", "vězn", "vezn"))
    if any(token in text for token in force_verbs) and chainish:
        return True
    if any(
        token in text
        for token in (
            "break the chain",
            "break the chains",
            "cut the chain",
            "cut the chains",
            "rozbij řetěz",
            "rozbij retez",
            "přeřízni řetěz",
            "prerizni retez",
        )
    ):
        return True
    return False


def try_moral_choice(
    character: CharacterState,
    action: str,
    level_up=None,
    engine=None,
) -> tuple[bool, str, bool] | None:
    """
    Check if a moral choice is pending for the current location and the action
    resolves it. Returns (accepted, message, state_changed) or None if no choice fired.

    Pass ``level_up`` (GameEngine._level_up) so reward XP can cross level thresholds.
    Pass ``engine`` so vault force-free can roll Athletics (quiet free stays a decision).
    """
    choice = get_moral_choice_for_location(character.location)
    if choice is None:
        return None
    if character.quest_flags.get(choice.flag_key):
        return None

    text = action.strip().casefold()

    if any(_action_matches_keyword(text, kw) for kw in choice.accept_keywords) or (
        choice.location == "The Vault of Echoes" and _vault_force_free_tokens(text)
    ):
        if choice.location == "The Bandit Camp":
            potion = _find_healing_potion(character)
            if potion is None:
                return (
                    False,
                    "You have no healing potion to give the wounded bandit. "
                    "Fetch one from your pack or Nib's stall before you help.",
                    False,
                )
            character.quest_flags[choice.flag_key] = True
            character.quest_flags[choice.accept_flag] = True
            character.quest_flags[FLAG_MC_BANDIT_OWED] = True
            character.inventory.remove(potion)
            sync_item_instances(character)
            xp_events = _grant_moral_xp(character, choice.accept_reward_xp, level_up)
            from app.campaign_facts import record_fact_for_quest_flag

            record_fact_for_quest_flag(character, choice.accept_flag)
            message = choice.accept_message
            if xp_events:
                message = message + " " + " ".join(xp_events)
            return True, message, True
        if choice.location == "The Vault of Echoes" and _vault_force_free_tokens(text) and engine is not None:
            roll, success, detail = engine.skill_check(
                character, "Athletics", VAULT_FORCE_FREE_DC
            )
            if not success:
                return (
                    False,
                    f"Athletics check {roll.total} vs DC {VAULT_FORCE_FREE_DC} — failure.{detail} "
                    "The chains bite into stone — try again with force, or free the prisoner quietly.",
                    True,
                )
            character.quest_flags[choice.flag_key] = True
            character.quest_flags[choice.accept_flag] = True
            character.quest_flags[FLAG_FREED_PRISONER_NOISY] = True
            xp_events = _grant_moral_xp(character, choice.accept_reward_xp, level_up)
            from app.campaign_facts import record_fact_for_quest_flag

            record_fact_for_quest_flag(character, choice.accept_flag)
            message = (
                f"Athletics check {roll.total} vs DC {VAULT_FORCE_FREE_DC} — success.{detail} "
                "You wrench the chains free. The vault rings with the noise — the scribe flees with a nod, "
                "but the Bell Warden will still have its reaction in round one. You gain 30 XP."
            )
            if xp_events:
                message = message + " " + " ".join(xp_events)
            return True, _vault_captive_line(character, message), True
        character.quest_flags[choice.flag_key] = True
        character.quest_flags[choice.accept_flag] = True
        character.gold += choice.accept_reward_gold
        xp_events = _grant_moral_xp(character, choice.accept_reward_xp, level_up)
        from app.campaign_facts import record_fact_for_quest_flag

        record_fact_for_quest_flag(character, choice.accept_flag)
        message = choice.accept_message
        if xp_events:
            message = message + " " + " ".join(xp_events)
        return True, _vault_captive_line(character, message), True

    if any(_action_matches_keyword(text, kw) for kw in choice.decline_keywords):
        character.quest_flags[choice.flag_key] = True
        if choice.decline_flag:
            character.quest_flags[choice.decline_flag] = True
            from app.campaign_facts import record_fact_for_quest_flag

            record_fact_for_quest_flag(character, choice.decline_flag)
        if choice.location == "The Bandit Camp" and choice.decline_flag == "mc_refused_bandit":
            from .bandit_moral_aftermath import apply_refuse_camp_complication

            apply_refuse_camp_complication(character)
        return False, _vault_captive_line(character, choice.decline_message), True

    return None


def moral_choice_prompt(character: CharacterState) -> str | None:
    """
    Returns the prompt for the pending moral choice at the current location,
    or None if there is no pending choice.
    """
    choice = get_moral_choice_for_location(character.location)
    if choice is None:
        return None
    if character.quest_flags.get(choice.flag_key):
        return None
    return choice.prompt
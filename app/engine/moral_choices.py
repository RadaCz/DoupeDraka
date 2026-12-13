"""
Moral choice system — binary decisions in exploration that set quest flags
and are reflected in narration. Each choice fires at most once per location.
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from typing import TYPE_CHECKING

from .chapter_one_srd_data import (
    FLAG_MC_HELPED_BANDIT,
    FLAG_MC_REFUSED_BANDIT,
    MORAL_WOUNDED_BANDIT_SEEN_FLAG,
)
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
        flag_key=MORAL_WOUNDED_BANDIT_SEEN_FLAG,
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
        accept_flag=FLAG_MC_HELPED_BANDIT,
        accept_reward_xp=20,
        accept_message=(
            "You hand over a healing potion. The bandit's eyes widen with surprise. "
            "'I won't forget this,' he whispers, pointing toward Nib's market — "
            "a loose fence board behind the stall hides a runner's packing slip. "
            "You gain 20 XP for the act of mercy."
        ),
        decline_flag=FLAG_MC_REFUSED_BANDIT,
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
VAULT_PICK_FREE_DC = 12
VAULT_MAGE_HAND_FREE_DC = 12
FLAG_FREED_PRISONER_NOISY = "mc_freed_prisoner_noisy"
FLAG_FREED_PRISONER_TOOLS = "mc_freed_prisoner_tools"
FLAG_FREED_PRISONER_MAGE_HAND = "mc_freed_prisoner_mage_hand"


def _vault_chainish(text: str) -> bool:
    return any(
        token in text
        for token in (
            "chain",
            "řetěz",
            "retez",
            "okov",
            "prisoner",
            "captive",
            "zajate",
            "vězn",
            "vezn",
            "scribe",
            "písař",
            "pisar",
        )
    )


def _vault_force_free_tokens(text: str) -> bool:
    """Athletics yank/break — distinct from quiet mercy free."""
    if "force the prisoner's chains" in text or "force the prisoners chains" in text:
        return True
    if "break the chains with athletics" in text:
        return True
    if "force the prisoner's chains with guidance" in text:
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
    if any(token in text for token in force_verbs) and _vault_chainish(text):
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


def _vault_tools_free_tokens(text: str) -> bool:
    """Rogue thieves' tools / lockpick — quiet Sleight of Hand free."""
    if "pick the prisoner's chains with thieves" in text:
        return True
    if "pick the chains with thieves" in text:
        return True
    tools = any(
        token in text
        for token in (
            "thieves' tools",
            "thieves tools",
            "lockpick",
            "lock pick",
            "pick the lock",
            "picklocks",
            "zlodějsk",
            "zlodejsk",
            "paklíč",
            "paklic",
        )
    )
    pick = any(token in text for token in ("pick", "unlock", "odemk", "vypáč", "vypac", "vypáčit", "vypacit"))
    return tools and (_vault_chainish(text) or pick)


def _vault_mage_hand_free_tokens(text: str) -> bool:
    """Wizard Mage Hand — quiet free with spectral locks advantage."""
    if "free the prisoner with mage hand" in text:
        return True
    if "open the chains with mage hand" in text:
        return True
    hand = any(
        token in text
        for token in (
            "mage hand",
            "spectral hand",
            "kouzelnou ruku",
            "kouzelna ruka",
            "kouzelná ruka",
        )
    )
    return hand and _vault_chainish(text)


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

    vault_class_accept = choice.location == "The Vault of Echoes" and (
        _vault_force_free_tokens(text)
        or _vault_tools_free_tokens(text)
        or _vault_mage_hand_free_tokens(text)
    )
    if any(_action_matches_keyword(text, kw) for kw in choice.accept_keywords) or vault_class_accept:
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
        if choice.location == "The Vault of Echoes" and engine is not None:
            from .cellar_passage import carries_thieves_tools, knows_guidance, knows_mage_hand

            # Rogue: thieves' tools → quiet mercy (expertise on Sleight of Hand shows).
            if _vault_tools_free_tokens(text):
                if not carries_thieves_tools(character):
                    return (
                        False,
                        "You need thieves' tools to pick those vault locks — "
                        "force the chains, use Mage Hand if you know it, or free them quietly by hand.",
                        False,
                    )
                # Prefer Sleight of Hand so Rogue Expertise is visible; else Dexterity + tools.
                if "Sleight of Hand" in character.skill_proficiencies:
                    roll, success, detail = engine.skill_check(
                        character, "Sleight of Hand", VAULT_PICK_FREE_DC
                    )
                    check_label = "Sleight of Hand"
                else:
                    roll, success, detail = engine.ability_check(
                        character, "dexterity", VAULT_PICK_FREE_DC
                    )
                    check_label = "Dexterity (thieves' tools)"
                if not success:
                    return (
                        False,
                        f"{check_label} check {roll.total} vs DC {VAULT_PICK_FREE_DC} — failure.{detail} "
                        "The pins hold — try the tools again, force the chains, or free them quietly by hand.",
                        True,
                    )
                character.quest_flags[choice.flag_key] = True
                character.quest_flags[choice.accept_flag] = True
                character.quest_flags[FLAG_FREED_PRISONER_TOOLS] = True
                xp_events = _grant_moral_xp(character, choice.accept_reward_xp, level_up)
                from app.campaign_facts import record_fact_for_quest_flag

                record_fact_for_quest_flag(character, choice.accept_flag)
                expertise_note = ""
                if "Sleight of Hand" in character.expertise_skills:
                    expertise_note = " Expertise on Sleight of Hand steadies the picks."
                message = (
                    f"{check_label} check {roll.total} vs DC {VAULT_PICK_FREE_DC} — success.{detail} "
                    f"Your thieves' tools whisper the locks open.{expertise_note} The scribe flees with a grateful nod — "
                    "quiet mercy still blocks the Bell Warden's reaction in round one. You gain 30 XP."
                )
                if xp_events:
                    message = message + " " + " ".join(xp_events)
                return True, _vault_captive_line(character, message), True

            # Wizard: Mage Hand → quiet mercy with advantage on the lock check.
            if _vault_mage_hand_free_tokens(text):
                if not knows_mage_hand(character):
                    return (
                        False,
                        "You do not know Mage Hand — try thieves' tools, force, or free them quietly by hand.",
                        False,
                    )
                character.quest_flags["mage_hand_ready"] = True
                roll, success, detail = engine.skill_check(
                    character, "Sleight of Hand", VAULT_MAGE_HAND_FREE_DC
                )
                if not success:
                    return (
                        False,
                        f"Sleight of Hand check {roll.total} vs DC {VAULT_MAGE_HAND_FREE_DC} — failure.{detail} "
                        "The spectral fingers slip — try Mage Hand again, force the chains, or free them by hand.",
                        True,
                    )
                character.quest_flags[choice.flag_key] = True
                character.quest_flags[choice.accept_flag] = True
                character.quest_flags[FLAG_FREED_PRISONER_MAGE_HAND] = True
                xp_events = _grant_moral_xp(character, choice.accept_reward_xp, level_up)
                from app.campaign_facts import record_fact_for_quest_flag

                record_fact_for_quest_flag(character, choice.accept_flag)
                message = (
                    f"Sleight of Hand check {roll.total} vs DC {VAULT_MAGE_HAND_FREE_DC} — success.{detail} "
                    "Mage Hand turns the locks without a scrape. The scribe flees — quiet mercy still blocks "
                    "the Bell Warden's reaction in round one. You gain 30 XP."
                )
                if xp_events:
                    message = message + " " + " ".join(xp_events)
                return True, _vault_captive_line(character, message), True

            # Fighter / Cleric Guidance: Athletics force → noisy free (Warden keeps round-one reaction).
            if _vault_force_free_tokens(text):
                guidance_note = ""
                wants_guidance = any(
                    token in text
                    for token in ("guidance", "vedení", "vedeni", "boží vedení", "bozi vedeni")
                )
                if wants_guidance and not knows_guidance(character):
                    return False, "You do not know Guidance — force the chains without the spell or choose another approach.", False
                if wants_guidance:
                    from .concentration import EFFECT_GUIDANCE, start_concentration

                    guidance_roll = engine.roll("1d4", 0).total
                    guidance_note = " ".join(
                        start_concentration(
                            character,
                            spell_name="Guidance",
                            effect=EFFECT_GUIDANCE,
                            bless_roll=guidance_roll,
                        )
                    )
                roll, success, detail = engine.skill_check(
                    character, "Athletics", VAULT_FORCE_FREE_DC
                )
                if not success:
                    fail = (
                        f"Athletics check {roll.total} vs DC {VAULT_FORCE_FREE_DC} — failure.{detail} "
                        "The chains bite into stone — try again with force, pick the locks, or free them quietly."
                    )
                    if guidance_note:
                        fail = f"{guidance_note} {fail}"
                    return False, fail, True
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
                if guidance_note:
                    message = f"{guidance_note} {message}"
                if xp_events:
                    message = message + " " + " ".join(xp_events)
                return True, _vault_captive_line(character, message), True

        # Class-specific vault frees need engine rolls; legacy accept phrases stay quiet without engine.
        if vault_class_accept and engine is None:
            legacy_accept = any(
                _action_matches_keyword(text, kw) for kw in choice.accept_keywords
            )
            if not legacy_accept:
                return None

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
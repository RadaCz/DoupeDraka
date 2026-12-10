"""Chapter One scene suggestions for ScenePackage V1 (three locations)."""

from __future__ import annotations

from dataclasses import dataclass

from app.engine.chapter_one_prep import FLAG_VAULT_BRIEFED_BANDITS, FLAG_WARDEN_BELL_WEAKNESS
from app.engine.combat_effects import VAULT_HAZARD_FLAG
from app.engine.discoveries import clue_flag, location_slug, track_flag
from app.engine.moral_choices import MoralChoice, get_moral_choice_for_location
from app.engine.models import CharacterState

VAULT = "The Vault of Echoes"
CRYPT = "The Forgotten Crypt"
SHRINE = "The Shrine of the Forgotten"

SUPPORTED_LOCATIONS = frozenset({VAULT, CRYPT, SHRINE})


@dataclass(frozen=True)
class UiSuggestion:
    interaction_id: str
    label_key: str
    action: str
    priority: int

    def as_dict(self) -> dict:
        return {
            "interaction_id": self.interaction_id,
            "label_key": self.label_key,
            "action": self.action,
            "priority": self.priority,
        }


def _survey_suggestion(location: str) -> UiSuggestion:
    return UiSuggestion(
        interaction_id="explore.survey",
        label_key="Survey the area",
        action=f"search {location}",
        priority=10,
    )


def _has_echo_shard(character: CharacterState) -> bool:
    return any(item.casefold() == "echo shard" for item in character.inventory)


def _moral_choice_surface_eligible(character: CharacterState, choice: MoralChoice) -> bool:
    """Gate moral UI on flags that correlate with the existing explore flow."""
    flags = character.quest_flags
    if flags.get(choice.flag_key):
        return False
    # After chapter victory, Caldus's report beat owns the shrine — don't bury it under altar chips.
    if choice.location == SHRINE and flags.get("chapter_one_complete"):
        return False
    if choice.location == VAULT:
        # First vault ``search`` triggers falling stones before later explores can append
        # the prisoner prompt (``service._explore`` + ``try_vault_hazard``).
        return bool(flags.get(VAULT_HAZARD_FLAG))
    if choice.location == SHRINE:
        slug = location_slug(SHRINE)
        if flags.get("bell_quest_accepted") or flags.get("bell_quest_complete"):
            return True
        if flags.get(clue_flag(slug)) or flags.get(track_flag(slug)):
            return True
        return False
    if choice.location == "The Bandit Camp":
        # Evidence must not hide an unresolved moral beat — the ledger loop and
        # the wounded-bandit choice are independent player decisions.
        slug = location_slug("The Bandit Camp")
        return bool(
            flags.get(track_flag(slug))
            or flags.get(clue_flag(slug))
            or flags.get("bandit_bounty_read")
            or flags.get("bandit_shrine_evidence")
        )
    return False


def _shrine_bandit_ledger_chip(character: CharacterState) -> UiSuggestion | None:
    flags = character.quest_flags
    if not flags.get("bandit_shrine_evidence") or not flags.get("bell_quest_complete"):
        return None
    if not (flags.get("vault_hint_given") or flags.get("vault_unlocked")):
        return None
    if flags.get(FLAG_VAULT_BRIEFED_BANDITS):
        return None
    return UiSuggestion(
        interaction_id="shrine.present_bandit_ledger",
        label_key="Show the bandit ledger to Caldus",
        action="talk to Caldus about the bandit ledger",
        priority=72,
    )


def _shrine_npc_talk(character: CharacterState) -> UiSuggestion | None:
    """Mirror ``resolveNpcTalkAction`` / quest progression (frontend)."""
    flags = character.quest_flags
    if (flags.get("bell_found") or flags.get("bell_acquired")) and not flags.get("bell_quest_complete"):
        return UiSuggestion(
            interaction_id="shrine.return_bell",
            label_key="Return the shrine bell",
            action="return the shrine bell to Caldus",
            priority=100,
        )
    if not flags.get("bell_quest_accepted") and not flags.get("bell_quest_complete"):
        return UiSuggestion(
            interaction_id="shrine.talk_caldus_bell",
            label_key="Talk to Caldus about the shrine bell",
            action="talk to Caldus about the shrine bell",
            priority=100,
        )
    if (
        flags.get("bell_quest_complete")
        and not flags.get("vault_hint_given")
        and not flags.get("vault_unlocked")
    ):
        return UiSuggestion(
            interaction_id="shrine.talk_caldus_vault",
            label_key="Ask Caldus about the Vault",
            action="talk to Caldus about the vault of echoes",
            priority=100,
        )
    return None


def suggestions_for_vault(character: CharacterState) -> list[UiSuggestion]:
    if character.in_combat:
        return []
    out: list[UiSuggestion] = []
    flags = character.quest_flags
    choice = get_moral_choice_for_location(VAULT)
    if choice and _moral_choice_surface_eligible(character, choice):
        out.append(
            UiSuggestion(
                interaction_id="vault.free_prisoner",
                label_key="Free the prisoner",
                action="free the prisoner",
                priority=90,
            )
        )
        out.append(
            UiSuggestion(
                interaction_id="vault.abandon_prisoner",
                label_key="Leave the prisoner",
                action="leave them",
                priority=85,
            )
        )
    if _has_echo_shard(character) and not flags.get(FLAG_WARDEN_BELL_WEAKNESS):
        out.append(
            UiSuggestion(
                interaction_id="vault.echo_shard_weakness",
                label_key="Use echo shard on the bells",
                action="use echo shard on the bells",
                priority=80,
            )
        )
    out.append(_survey_suggestion(VAULT))
    return out


def suggestions_for_crypt(character: CharacterState) -> list[UiSuggestion]:
    if character.in_combat:
        return []
    flags = character.quest_flags
    if flags.get("crypt_relic_claimed"):
        return [_survey_suggestion(CRYPT)]
    out: list[UiSuggestion] = []
    if not flags.get("crypt_sarcophagus_inspected"):
        out.append(
            UiSuggestion(
                interaction_id="crypt.inspect_sarcophagus",
                label_key="Inspect the sarcophagus",
                action="inspect the cracked sarcophagus",
                priority=80,
            )
        )
    else:
        from app.engine.crypt_relic import preferred_relic_study_action

        out.append(
            UiSuggestion(
                interaction_id="crypt.investigate_relic",
                label_key="Study the echo relic",
                action=preferred_relic_study_action(character),
                priority=80,
            )
        )
    out.append(_survey_suggestion(CRYPT))
    return out


def suggestions_for_shrine(character: CharacterState) -> list[UiSuggestion]:
    if character.in_combat:
        return []
    out: list[UiSuggestion] = []
    talk = _shrine_npc_talk(character)
    if talk:
        out.append(talk)
    ledger = _shrine_bandit_ledger_chip(character)
    if ledger:
        out.append(ledger)
    # Do not compete with the active shrine quest talk chip (accept / return / vault).
    if talk is None:
        out.append(
            UiSuggestion(
                interaction_id="shrine.speak_caldus",
                label_key="Speak with Caldus",
                action="talk to Caldus",
                priority=68,
            )
        )
    flags = character.quest_flags
    choice = get_moral_choice_for_location(SHRINE)
    if choice and _moral_choice_surface_eligible(character, choice):
        out.append(
            UiSuggestion(
                interaction_id="shrine.altar_take",
                label_key="Take the altar offering",
                action="pocket the coins",
                priority=70,
            )
        )
        out.append(
            UiSuggestion(
                interaction_id="shrine.altar_respect",
                label_key="Respect the altar",
                action="respect the altar",
                priority=69,
            )
        )
    clue_key = clue_flag(location_slug(SHRINE))
    if not flags.get(clue_key):
        out.append(
            UiSuggestion(
                interaction_id="shrine.inspect_bowl",
                label_key="Inspect the offering bowl",
                action="inspect the offering bowl",
                priority=60,
            )
        )
    out.append(_survey_suggestion(SHRINE))
    return out


def build_ui_suggestions(character: CharacterState) -> list[UiSuggestion]:
    loc = character.location
    if loc == VAULT:
        raw = suggestions_for_vault(character)
    elif loc == CRYPT:
        raw = suggestions_for_crypt(character)
    elif loc == SHRINE:
        raw = suggestions_for_shrine(character)
    else:
        return []
    return sorted(raw, key=lambda s: -s.priority)
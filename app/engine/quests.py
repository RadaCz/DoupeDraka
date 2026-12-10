"""Structured quest definitions and resolvers (Etapa 4)."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Callable

from .chapter_one_progression import apply_xp_with_level_ups, award_vault_route_reveal_xp
from .economy_balance import QUEST_BELL_RETURN_GOLD_GP, bell_return_gold_gp
from .equipment import caldus_notices_worn_craft, nib_notices_worn_craft
from .models import CharacterState, TurnResult
from .ruleset_v1 import MAX_MVP_LEVEL

LevelUpFn = Callable[[CharacterState], tuple[list[str], dict]]


def _bell_talk_with_worn_craft(character: CharacterState, lines: list[str]) -> list[str]:
    notice = caldus_notices_worn_craft(character)
    if not notice:
        return lines
    return [*lines, notice]


@dataclass(frozen=True)
class QuestStepPublic:
    id: str
    label: str
    hint: str
    location: str | None = None


@dataclass(frozen=True)
class CampaignQuestPublic:
    id: str
    title: str
    category: str
    steps: tuple[QuestStepPublic, ...]


@dataclass(frozen=True)
class SideQuestPublic:
    id: str
    title: str
    hint: str
    location: str
    reward_flag: str


CHAPTER_ONE_STEPS: tuple[QuestStepPublic, ...] = (
    QuestStepPublic(
        "bell_quest_accepted",
        "Recover the stolen shrine bell",
        "At the Shrine of the Forgotten, talk to Caldus about the bell.",
        "The Shrine of the Forgotten",
    ),
    QuestStepPublic(
        "bell_acquired",
        "Obtain the bell from Nib",
        "Travel to the Goblin Market and ask Nib about the shrine bell.",
        "The Goblin Market",
    ),
    QuestStepPublic(
        "bell_quest_complete",
        "Return the bell to Caldus",
        "Return to the shrine and give the bell back to Caldus.",
        "The Shrine of the Forgotten",
    ),
    QuestStepPublic(
        "vault_hint_given",
        "Learn about the Vault of Echoes",
        "Return to the Shrine of the Forgotten and speak with Caldus again. After the bell is returned, he reveals the path to the Vault of Echoes.",
        "The Shrine of the Forgotten",
    ),
    QuestStepPublic(
        "vault_first_descent",
        "Brave the Vault of Echoes",
        "From the shrine, descend into the Vault of Echoes — Caldus warned of danger. Survive the first descent and grow strong enough (at least level 3) before the Bell Warden.",
        "The Vault of Echoes",
    ),
    QuestStepPublic(
        "chapter_one_complete",
        "Defeat the Bell Warden",
        "Enter the Bell Warden's Pit when you are at least level 3, then face the Warden.",
        "The Bell Warden's Pit",
    ),
    QuestStepPublic(
        "caldus_warden_victory_reported",
        "Tell Caldus the Warden fell",
        "Return to the Shrine of the Forgotten and report the Bell Warden's fall — the chapter coda waits there.",
        "The Shrine of the Forgotten",
    ),
)

_CELLAR = "The Whispering Cellar"
_SHRINE = "The Shrine of the Forgotten"


def opening_bell_objective(character: CharacterState) -> dict[str, str]:
    """Player-facing bell objective before Caldus accepts the quest.

    ScenePackage quest_context carries this copy. The cellar survey line is only
    valid while the hero is still in the cellar and has not reached the shrine.
    """
    flags = character.quest_flags or {}
    if (
        flags.get("bell_quest_accepted")
        or flags.get("bell_quest_complete")
        or flags.get("chapter_one_complete")
    ):
        return {}
    location = character.location or ""
    visited = set(character.visited_locations or [])
    if location:
        visited.add(location)
    if _SHRINE in visited:
        return {
            "objective_label": "Ask about the stolen shrine bell",
            "objective_hint": "You reached the shrine. Ask what happened to the bell.",
            "objective_location": _SHRINE,
        }
    if location and location != _CELLAR:
        return {
            "objective_label": "Find out what happened to the shrine bell",
            "objective_hint": "The cellar is behind you. Continue toward the shrine.",
            "objective_location": _SHRINE,
        }
    return {
        "objective_label": "Find out what happened to the shrine bell",
        "objective_hint": "Explore the cellar and follow clues deeper underground.",
    }


CHAPTER_ONE = CampaignQuestPublic(
    id="chapter_one",
    title="The Stolen Bell",
    category="main",
    steps=CHAPTER_ONE_STEPS,
)

SIDE_QUESTS: tuple[SideQuestPublic, ...] = (
    SideQuestPublic(
        id="crypt_echo_relic",
        title="Echo of the Forgotten",
        hint="At the Forgotten Crypt, inspect the sarcophagus, then claim the echo relic with History or Investigation.",
        location="The Forgotten Crypt",
        reward_flag="crypt_relic_claimed",
    ),
)


def quest_catalog() -> dict:
    return {
        "campaigns": [
            {
                "id": CHAPTER_ONE.id,
                "title": CHAPTER_ONE.title,
                "category": CHAPTER_ONE.category,
                "steps": [
                    {"id": s.id, "label": s.label, "hint": s.hint, "location": s.location}
                    for s in CHAPTER_ONE.steps
                ],
            }
        ],
        "side_quests": [
            {
                "id": q.id,
                "title": q.title,
                "hint": q.hint,
                "location": q.location,
                "reward_flag": q.reward_flag,
            }
            for q in SIDE_QUESTS
        ],
    }


def quest_step_is_complete(step_id: str, flags: dict[str, bool]) -> bool:
    """Whether a chapter-one step is done — canonical for API, director, and UI contract tests."""
    if step_id == "caldus_warden_victory_reported":
        return bool(flags.get("caldus_warden_victory_reported"))
    if flags.get("chapter_one_complete"):
        return True
    if step_id == "bell_acquired":
        return bool(flags.get("bell_acquired") or flags.get("bell_found"))
    if step_id == "vault_hint_given":
        return bool(
            flags.get("vault_hint_given")
            or flags.get("vault_unlocked")
            or flags.get("chapter_one_complete")
        )
    if step_id == "vault_first_descent":
        return bool(
            flags.get("vault_first_descent_story_awarded") or flags.get("chapter_one_complete")
        )
    return bool(flags.get(step_id))


def quest_step_is_open(step_id: str, flags: dict[str, bool]) -> bool:
    """Whether this step is the engine's next unresolved chapter-one objective."""
    if step_id == "caldus_warden_victory_reported":
        return bool(
            flags.get("chapter_one_complete") and not flags.get("caldus_warden_victory_reported")
        )
    if flags.get("chapter_one_complete"):
        return False
    if step_id == "bell_acquired":
        return not (flags.get("bell_acquired") or flags.get("bell_found"))
    if step_id == "vault_hint_given":
        return not (flags.get("vault_hint_given") or flags.get("vault_unlocked"))
    if step_id == "vault_first_descent":
        return not flags.get("vault_first_descent_story_awarded")
    return not flags.get(step_id)


def main_quest_step_id(flags: dict[str, bool]) -> str | None:
    for step in CHAPTER_ONE_STEPS:
        if quest_step_is_open(step.id, flags):
            return step.id
    return None


def completed_chapter_one_step_ids(flags: dict[str, bool]) -> list[str]:
    return [step.id for step in CHAPTER_ONE_STEPS if quest_step_is_complete(step.id, flags)]


def resolve_main_quest_step(
    character: CharacterState,
    action: str,
    step: str,
    level_up: LevelUpFn,
) -> TurnResult | None:
    if character.in_combat:
        return TurnResult(action, ["You cannot deal with the quest while a fight is still raging."], False)
    flags = character.quest_flags

    if step == "return_bell" and character.location == "The Shrine of the Forgotten":
        if flags.get("bell_quest_complete"):
            return TurnResult(action, ["Caldus has already received the shrine bell."], False, costs_adventure_mana=False)
        if not (flags.get("bell_found") or flags.get("bell_acquired")):
            return TurnResult(action, ["You do not have the shrine bell to return."], False, costs_adventure_mana=False)
        flags["bell_quest_complete"] = True
        flags["bell_acquired"] = True
        character.inventory = [item for item in character.inventory if item.casefold() != "shrine bell"]
        gold_award = bell_return_gold_gp(flags)
        character.gold += gold_award
        events = [
            f"You return the shrine bell to Caldus and receive {gold_award} gold pieces.",
        ]
        if flags.get("mc_took_altar_gold") and gold_award < QUEST_BELL_RETURN_GOLD_GP:
            events.append(
                "Caldus's smile does not reach his eyes — he noticed the shrine offering is lighter "
                "than it should be."
            )
        xp_events, level_up_facts = apply_xp_with_level_ups(
            character,
            30,
            level_up,
            reason_line="You gain 30 XP for returning the shrine bell.",
        )
        events.extend(xp_events)
        notice = caldus_notices_worn_craft(character)
        if notice:
            events.append(notice)
        return TurnResult(action, events, True, level_up_facts=level_up_facts)

    if step == "accept_caldus" and character.location == "The Shrine of the Forgotten":
        if flags.get("bell_quest_complete"):
            if not flags.get("vault_hint_given"):
                flags["vault_hint_given"] = True
                flags["vault_unlocked"] = True
                events = [
                    "Caldus thanks you and warns that the bell thief fled toward "
                    "The Vault of Echoes beneath the corridor. The Bell Warden still guards the pit.",
                    "He urges you to brave the vault first — you will need experience before the pit.",
                ]
                xp_events, level_up_facts, _ = award_vault_route_reveal_xp(character, level_up)
                events.extend(xp_events)
                notice = caldus_notices_worn_craft(character)
                if notice:
                    events.append(notice)
                return TurnResult(action, events, True, level_up_facts=level_up_facts)
            return TurnResult(action, ["Caldus thanks you again for returning the shrine bell."], False, costs_adventure_mana=False)
        if flags.get("bell_quest_accepted"):
            return TurnResult(
                action,
                _bell_talk_with_worn_craft(
                    character,
                    ["Caldus reminds you that Nib at the market saw the stolen bell."],
                ),
                False,
                costs_adventure_mana=False,
            )
        had_unsanctioned_rumor = bool(flags.get("bell_market_rumor"))
        flags["bell_quest_accepted"] = True
        accept_lines = [
            "You agree to recover the stolen shrine bell. "
            "Caldus says Nib at the Goblin Market may know where it went.",
        ]
        if had_unsanctioned_rumor:
            accept_lines.append(
                "His sanction cools the market heat — Nib's potion surcharge for unsanctioned brass gossip ends."
            )
        return TurnResult(
            action,
            _bell_talk_with_worn_craft(character, accept_lines),
            True,
        )

    if step == "ask_nib" and character.location == "The Goblin Market":
        if flags.get("bell_quest_complete") or flags.get("bell_acquired"):
            return TurnResult(action, ["Nib has nothing more to say about the shrine bell."], False, costs_adventure_mana=False)
        if not flags.get("bell_quest_accepted"):
            return TurnResult(action, ["Nib shrugs. You need a better reason to ask about the shrine bell."], False, costs_adventure_mana=False)
        flags["bell_found"] = True
        flags["bell_acquired"] = True
        if "Shrine bell" not in character.inventory:
            character.inventory.append("Shrine bell")
        handoff = ["Nib admits the theft and hands you the shrine bell."]
        notice = nib_notices_worn_craft(character)
        if notice:
            handoff.append(notice)
        return TurnResult(action, handoff, True)

    return None



"""Director interactions for Green Hand / Moonbroken Landing (post–Chapter One).

Kept out of chapter_one_catalog growth — imported and appended by location.
"""

from __future__ import annotations

from typing import Any

from app.engine.green_hand_arc import (
    FLAG_COURIER_MET,
    FLAG_LANDING_SURVEYED,
    FLAG_QUEST_ACCEPTED,
    FLAG_QUEST_COMPLETE,
    FLAG_SOFT_LEDGER_HEAT,
    FLAG_SOFT_LEDGER_READ,
    FLAG_TOLL_PERSUADE_FAILED,
    LANDING,
    MARKET,
    SHRINE,
    SOFT_LEDGER,
)
from app.engine.models import CharacterState

from .models import interaction_to_dict


def shrine_green_hand_interactions(character: CharacterState) -> list[dict[str, Any]]:
    flags = character.quest_flags
    if character.location != SHRINE or character.in_combat:
        return []
    if not flags.get("caldus_warden_victory_reported"):
        return []
    if flags.get(FLAG_QUEST_ACCEPTED) or flags.get(FLAG_QUEST_COMPLETE):
        return []
    return [
        interaction_to_dict(
            interaction_id="shrine.accept_green_hand_toll",
            label="Ask Caldus about the Green Hand tolls",
            category="talk",
            suggested_action_text="ask Caldus about the green hand tolls",
            preconditions={
                "quest_flags_required": ["caldus_warden_victory_reported"],
                "quest_flags_absent": [FLAG_QUEST_ACCEPTED, FLAG_QUEST_COMPLETE],
                "not_in_combat": True,
            },
            resolution={"type": "engine_intent", "intent_kind": "talk"},
            outcomes_summary=(
                "Caldus names false tolls at the Moonbroken Landing — the next adventure opens."
            ),
        )
    ]


def market_green_hand_interactions(character: CharacterState) -> list[dict[str, Any]]:
    flags = character.quest_flags
    if character.location != MARKET or character.in_combat:
        return []
    out: list[dict[str, Any]] = []
    if (
        flags.get(FLAG_QUEST_ACCEPTED)
        and not flags.get(FLAG_QUEST_COMPLETE)
        and flags.get("caldus_warden_victory_reported")
    ):
        out.append(
            interaction_to_dict(
                interaction_id="market.travel_moonbroken_landing",
                label="Travel to the Moonbroken Landing",
                category="travel",
                suggested_action_text="travel to The Moonbroken Landing",
                preconditions={
                    "not_in_combat": True,
                    "quest_flags_required": [
                        "caldus_warden_victory_reported",
                        FLAG_QUEST_ACCEPTED,
                    ],
                    "quest_flags_absent": [FLAG_QUEST_COMPLETE],
                },
                resolution={"type": "engine_intent", "intent_kind": "travel"},
                outcomes_summary="Follow the Green Hand road past the market to silence false tolls.",
            )
        )
    if flags.get(FLAG_QUEST_COMPLETE) and not flags.get(FLAG_COURIER_MET):
        out.append(
            interaction_to_dict(
                interaction_id="market.green_hand_courier",
                label="Seek the Green Hand courier",
                category="talk",
                suggested_action_text="ask about the green hand courier",
                preconditions={
                    "not_in_combat": True,
                    "quest_flags_required": [FLAG_QUEST_COMPLETE],
                    "quest_flags_absent": [FLAG_COURIER_MET],
                },
                resolution={"type": "engine_intent", "intent_kind": "talk"},
                outcomes_summary=(
                    "Aftermath depends on how you silenced the toll — contact, customer, or heat."
                ),
            )
        )
    if flags.get(FLAG_COURIER_MET) and not character.in_combat:
        out.append(
            interaction_to_dict(
                interaction_id="market.travel_soft_ledger_cut",
                label="Travel to the Soft Ledger Cut",
                category="travel",
                suggested_action_text="travel to The Soft Ledger Cut",
                preconditions={
                    "not_in_combat": True,
                    "quest_flags_required": [FLAG_COURIER_MET],
                },
                resolution={"type": "engine_intent", "intent_kind": "travel"},
                outcomes_summary="Follow the courier tip under the market stalls.",
            )
        )
    return out


def soft_ledger_interactions(
    character: CharacterState, *, survey_ix
) -> list[dict[str, Any]]:
    flags = character.quest_flags
    out: list[dict[str, Any]] = []
    done = flags.get(FLAG_SOFT_LEDGER_READ) or flags.get(FLAG_SOFT_LEDGER_HEAT)
    if flags.get(FLAG_COURIER_MET) and not done and not character.in_combat:
        out.append(
            interaction_to_dict(
                interaction_id="soft_ledger.read",
                label="Read the soft-bound ledger",
                category="inspect",
                suggested_action_text="read the soft ledger",
                preconditions={
                    "not_in_combat": True,
                    "quest_flags_required": [FLAG_COURIER_MET],
                    "quest_flags_absent": [FLAG_SOFT_LEDGER_READ, FLAG_SOFT_LEDGER_HEAT],
                },
                resolution={"type": "engine_intent", "intent_kind": "explore"},
                outcomes_summary="Pages open differently if you persuaded, paid, or fought at the landing.",
            )
        )
    out.append(
        interaction_to_dict(
            interaction_id="soft_ledger.travel_market",
            label="Return to the Goblin Market",
            category="travel",
            suggested_action_text="travel to The Goblin Market",
            preconditions={"not_in_combat": True},
            resolution={"type": "engine_intent", "intent_kind": "travel"},
        )
    )
    out.append(survey_ix(SOFT_LEDGER, exhausted=bool(done)))
    return out


def landing_interactions(
    character: CharacterState, *, survey_ix
) -> list[dict[str, Any]]:
    """Full interaction list for The Moonbroken Landing."""
    flags = character.quest_flags
    out: list[dict[str, Any]] = []
    if not flags.get(FLAG_LANDING_SURVEYED) and not character.in_combat:
        out.append(
            interaction_to_dict(
                interaction_id="landing.survey",
                label="Survey the Moonbroken Landing",
                category="explore",
                suggested_action_text="survey the area",
                preconditions={"not_in_combat": True},
                resolution={"type": "engine_intent", "intent_kind": "explore"},
                outcomes_summary="Find the false toll rope and Rell's booth.",
            )
        )
    if (
        flags.get(FLAG_QUEST_ACCEPTED)
        and not flags.get(FLAG_QUEST_COMPLETE)
        and not character.in_combat
    ):
        if not flags.get(FLAG_TOLL_PERSUADE_FAILED):
            out.append(
                interaction_to_dict(
                    interaction_id="landing.persuade_rell",
                    label="Persuade Rell to drop the false toll",
                    category="talk",
                    suggested_action_text="persuade Rell to drop the toll",
                    preconditions={
                        "not_in_combat": True,
                        "quest_flags_required": [FLAG_QUEST_ACCEPTED],
                        "quest_flags_absent": [
                            FLAG_QUEST_COMPLETE,
                            FLAG_TOLL_PERSUADE_FAILED,
                        ],
                    },
                    resolution={"type": "engine_intent", "intent_kind": "talk"},
                    outcomes_summary=(
                        "Persuasion DC uses Chapter One mc_helped_bandit / abandon residue; "
                        "one attempt only."
                    ),
                )
            )
        out.append(
            interaction_to_dict(
                interaction_id="landing.ask_toll_price",
                label="Ask Rell the toll price",
                category="talk",
                suggested_action_text="ask about the toll price",
                preconditions={
                    "not_in_combat": True,
                    "quest_flags_required": [FLAG_QUEST_ACCEPTED],
                    "quest_flags_absent": [FLAG_QUEST_COMPLETE],
                },
                resolution={"type": "engine_intent", "intent_kind": "talk"},
                outcomes_summary="Learn the gold cost without paying.",
            )
        )
        out.append(
            interaction_to_dict(
                interaction_id="landing.pay_toll",
                label="Pay the Green Hand toll (8 gp)",
                category="talk",
                suggested_action_text="pay the green hand toll",
                preconditions={
                    "not_in_combat": True,
                    "quest_flags_required": [FLAG_QUEST_ACCEPTED],
                    "quest_flags_absent": [FLAG_QUEST_COMPLETE],
                },
                resolution={"type": "engine_intent", "intent_kind": "talk"},
                outcomes_summary="Buy silence with gold — quest completes without a fight.",
            )
        )
        out.append(
            interaction_to_dict(
                interaction_id="landing.cut_toll_rope",
                label="Cut the false toll rope",
                category="combat",
                suggested_action_text="cut the toll rope",
                preconditions={
                    "not_in_combat": True,
                    "quest_flags_required": [FLAG_QUEST_ACCEPTED],
                    "quest_flags_absent": [FLAG_QUEST_COMPLETE],
                },
                resolution={"type": "engine_intent", "intent_kind": "attack"},
                outcomes_summary=(
                    "Engage Rell's hired blade; only defeating that blade ends the toll. "
                    "Flee leaves the quest open."
                ),
            )
        )
    out.append(
        interaction_to_dict(
            interaction_id="landing.travel_market",
            label="Return to the Goblin Market",
            category="travel",
            suggested_action_text="travel to The Goblin Market",
            preconditions={"not_in_combat": True},
            resolution={"type": "engine_intent", "intent_kind": "travel"},
        )
    )
    out.append(survey_ix(LANDING, exhausted=bool(flags.get(FLAG_LANDING_SURVEYED))))
    return out

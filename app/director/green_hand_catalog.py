"""Director interactions for Green Hand / Moonbroken Landing (post–Chapter One).

Kept out of chapter_one_catalog growth — imported and appended by location.
"""

from __future__ import annotations

from typing import Any

from app.engine.green_hand_arc import (
    FLAG_COURIER_MET,
    FLAG_LANDING_SURVEYED,
    FLAG_NORTH_YARD_KNOWN,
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
from app.engine.green_hand_brass_yard import (
    BRASS_YARD,
    FLAG_ADVENTURE_COMPLETE,
    FLAG_ALARM_DISABLED,
    FLAG_VEX_EXPOSED,
    vex_resolved,
)
from app.engine.models import CharacterState

from .models import interaction_to_dict


def shrine_green_hand_interactions(character: CharacterState) -> list[dict[str, Any]]:
    flags = character.quest_flags
    if character.location != SHRINE or character.in_combat:
        return []
    out: list[dict[str, Any]] = []
    if (
        flags.get(FLAG_VEX_EXPOSED)
        and not flags.get(FLAG_ADVENTURE_COMPLETE)
        and not character.in_combat
    ):
        out.append(
            interaction_to_dict(
                interaction_id="shrine.report_brass_manifests",
                label="Show Caldus the brass manifests",
                category="talk",
                suggested_action_text="talk to Caldus about the brass manifests",
                preconditions={
                    "quest_flags_required": [FLAG_VEX_EXPOSED],
                    "quest_flags_absent": [FLAG_ADVENTURE_COMPLETE],
                    "not_in_combat": True,
                },
                resolution={"type": "engine_intent", "intent_kind": "talk"},
                outcomes_summary="Seal the Green Hand adventure with shrine gold and story XP.",
            )
        )
    if not flags.get("caldus_warden_victory_reported"):
        return out
    if flags.get(FLAG_QUEST_ACCEPTED) or flags.get(FLAG_QUEST_COMPLETE):
        return out
    out.append(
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
    )
    return out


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
                outcomes_summary=(
                    "Names The North Brass Yard; persuade/pay/fight grant fence brand, "
                    "customer rates, or heat ambush risk."
                ),
            )
        )
    if flags.get(FLAG_NORTH_YARD_KNOWN) and not flags.get(FLAG_ADVENTURE_COMPLETE):
        out.append(
            interaction_to_dict(
                interaction_id="soft_ledger.travel_brass_yard",
                label="Travel to the North Brass Yard",
                category="travel",
                suggested_action_text="travel to The North Brass Yard",
                preconditions={
                    "not_in_combat": True,
                    "quest_flags_required": [FLAG_NORTH_YARD_KNOWN],
                },
                resolution={"type": "engine_intent", "intent_kind": "travel"},
                outcomes_summary="Confront Vex — end the Green Hand brass racket.",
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


def brass_yard_interactions(
    character: CharacterState, *, survey_ix
) -> list[dict[str, Any]]:
    flags = character.quest_flags
    out: list[dict[str, Any]] = []
    if not flags.get(FLAG_NORTH_YARD_KNOWN) or character.in_combat:
        out.append(survey_ix(BRASS_YARD))
        return out
    if not vex_resolved(flags) and not flags.get(FLAG_ADVENTURE_COMPLETE):
        if not flags.get(FLAG_ALARM_DISABLED):
            out.append(
                interaction_to_dict(
                    interaction_id="brass_yard.disable_alarm",
                    label="Disable chalk alarms (thieves' tools)",
                    category="manipulate",
                    suggested_action_text="disable the chalk alarm with thieves' tools",
                    preconditions={"not_in_combat": True},
                    resolution={"type": "engine_intent", "intent_kind": "explore"},
                    outcomes_summary="Rogue/tools prevent heat ambush reinforcement.",
                )
            )
        out.append(
            interaction_to_dict(
                interaction_id="brass_yard.persuade_vex",
                label="Negotiate with Vex",
                category="talk",
                suggested_action_text="persuade Vex to stop the brass wagons",
                preconditions={"not_in_combat": True},
                resolution={"type": "engine_intent", "intent_kind": "talk"},
                outcomes_summary="DC drops with named fence / safe passage; rises with heat or abandon.",
            )
        )
        out.append(
            interaction_to_dict(
                interaction_id="brass_yard.buy_hush",
                label="Pay Vex hush gold",
                category="talk",
                suggested_action_text="pay Vex hush gold",
                preconditions={"not_in_combat": True},
                resolution={"type": "engine_intent", "intent_kind": "talk"},
                outcomes_summary="Customer rates and altar heat change the gold cost.",
            )
        )
        if not flags.get(FLAG_VEX_EXPOSED):
            out.append(
                interaction_to_dict(
                    interaction_id="brass_yard.investigate",
                    label="Investigate brass manifests",
                    category="inspect",
                    suggested_action_text="investigate the brass manifests",
                    preconditions={"not_in_combat": True},
                    resolution={"type": "engine_intent", "intent_kind": "explore"},
                    outcomes_summary="Copy proof for Caldus — freed prisoner softens the DC.",
                )
            )
        out.append(
            interaction_to_dict(
                interaction_id="brass_yard.fight_vex",
                label="Attack Vex's enforcers",
                category="combat",
                suggested_action_text="attack Vex",
                preconditions={"not_in_combat": True},
                resolution={"type": "engine_intent", "intent_kind": "attack"},
                outcomes_summary="Fight the hobgoblin fence; victory ends the racket with cache gold.",
            )
        )
    if flags.get(FLAG_VEX_EXPOSED) and not flags.get(FLAG_ADVENTURE_COMPLETE):
        out.append(
            interaction_to_dict(
                interaction_id="brass_yard.report_caldus",
                label="Take manifests to Caldus",
                category="travel",
                suggested_action_text="travel to The Shrine of the Forgotten",
                preconditions={"not_in_combat": True},
                resolution={"type": "engine_intent", "intent_kind": "travel"},
                outcomes_summary="Report proof at the shrine to complete the adventure.",
            )
        )
    out.append(
        interaction_to_dict(
            interaction_id="brass_yard.travel_soft_ledger",
            label="Return to the Soft Ledger Cut",
            category="travel",
            suggested_action_text="travel to The Soft Ledger Cut",
            preconditions={"not_in_combat": True},
            resolution={"type": "engine_intent", "intent_kind": "travel"},
        )
    )
    out.append(survey_ix(BRASS_YARD, exhausted=bool(flags.get(FLAG_ADVENTURE_COMPLETE))))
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

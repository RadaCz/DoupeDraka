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
from app.engine.bandit_camp_fallout import (
    CAMP as BANDIT_CAMP,
    FLAG_FALLOUT_COMPLETE,
    FLAG_FALLOUT_DEAL_FAILED,
    FLAG_FALLOUT_KNOWN,
    fallout_resolved,
)
from app.engine.river_brass_scavenge import (
    FLAG_RIVER_COMPLETE,
    FLAG_RIVER_DEAL_FAILED,
    FLAG_RIVER_KNOWN,
    FLAG_RIVER_RECOVERED,
    RIVER,
    river_resolved,
)
from app.engine.broken_moon_wharf import (
    FLAG_SERA_EXPOSED,
    FLAG_WHARF_COMPLETE,
    FLAG_WHARF_KNOWN,
    WHARF,
    sera_resolved,
)
from app.engine.green_hand_brass_yard import (
    BRASS_YARD,
    FLAG_ADVENTURE_COMPLETE,
    FLAG_ALARM_DISABLED,
    FLAG_VEX_EXPOSED,
    FLAG_VEX_PERSUADE_FAILED,
    vex_resolved,
)
from app.engine.models import CharacterState

from app.engine.locations import first_hop_toward

from .models import interaction_to_dict


def _shrine_travel_action(character: CharacterState) -> str | None:
    hop = first_hop_toward(character.location, SHRINE, character.quest_flags)
    return f"travel to {hop}" if hop else None


def _shrine_travel_label(base: str, character: CharacterState) -> str:
    hop = first_hop_toward(character.location, SHRINE, character.quest_flags)
    if not hop or hop == SHRINE:
        return base
    short = hop[4:] if hop.startswith("The ") else hop
    return f"{base} via {short}"


def waterway_ferry_breach_travel_routing(character: CharacterState) -> list[dict[str, Any]]:
    """While the ferry breach arc needs the river, non-river stops still route there."""
    from app.engine.locations import first_hop_toward
    from app.engine.river_brass_scavenge import RIVER
    from app.engine.waterway_silt_breach import (
        breach_needs_river_resolution,
        breach_needs_scout,
        ferry_standing_pending,
        silt_breach_eligible,
    )

    flags = character.quest_flags
    if character.in_combat or character.location == RIVER:
        return []
    if not silt_breach_eligible(flags):
        return []
    if not (
        breach_needs_scout(flags)
        or breach_needs_river_resolution(flags)
        or ferry_standing_pending(flags)
    ):
        return []
    hop = first_hop_toward(character.location, RIVER, flags)
    if not hop:
        return []
    short = hop[4:] if hop.startswith("The ") else hop
    direct = hop == RIVER
    return [
        interaction_to_dict(
            interaction_id="waterway.travel_ferry_breach_route",
            label=(
                "Travel to the Underground River"
                if direct
                else f"Reach the ferry crossing via {short}"
            ),
            category="travel",
            suggested_action_text=f"travel to {hop}",
            preconditions={"not_in_combat": True},
            resolution={"type": "engine_intent", "intent_kind": "travel"},
            outcomes_summary=(
                "Scout or quell the kobold tunnel under the ferry chain."
                if direct
                else f"Travel toward the Underground River — next stop {hop}."
            ),
        )
    ]


def report_brass_manifests_travel(character: CharacterState) -> list[dict[str, Any]]:
    """While brass proof waits for Caldus, every non-shrine stop still routes to him."""
    flags = character.quest_flags
    if character.in_combat or character.location == SHRINE:
        return []
    if not flags.get(FLAG_VEX_EXPOSED) or flags.get(FLAG_ADVENTURE_COMPLETE):
        return []
    shrine_travel = _shrine_travel_action(character)
    if not shrine_travel:
        return []
    return [
        interaction_to_dict(
            interaction_id="brass_yard.report_caldus",
            label=_shrine_travel_label("Take manifests to Caldus", character),
            category="travel",
            suggested_action_text=shrine_travel,
            preconditions={
                "not_in_combat": True,
                "quest_flags_required": [FLAG_VEX_EXPOSED],
                "quest_flags_absent": [FLAG_ADVENTURE_COMPLETE],
            },
            resolution={"type": "engine_intent", "intent_kind": "travel"},
            outcomes_summary="Report proof at the shrine to complete the adventure.",
        )
    ]


CORRIDOR = "The Sunken Corridor"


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
    if (
        flags.get(FLAG_SERA_EXPOSED)
        and not flags.get(FLAG_WHARF_COMPLETE)
        and not character.in_combat
    ):
        out.append(
            interaction_to_dict(
                interaction_id="shrine.report_crate_seals",
                label="Show Caldus the broken-moon crate seals",
                category="talk",
                suggested_action_text="talk to Caldus about the crate seals",
                preconditions={
                    "quest_flags_required": [FLAG_SERA_EXPOSED],
                    "quest_flags_absent": [FLAG_WHARF_COMPLETE],
                    "not_in_combat": True,
                },
                resolution={"type": "engine_intent", "intent_kind": "talk"},
                outcomes_summary="Close the Broken Moon Wharf crate with shrine gold and story XP.",
            )
        )
    if flags.get(FLAG_WHARF_KNOWN) and not flags.get(FLAG_WHARF_COMPLETE) and not character.in_combat:
        out.append(
            interaction_to_dict(
                interaction_id="shrine.travel_broken_moon_wharf",
                label="Travel to the Broken Moon Wharf",
                category="travel",
                suggested_action_text="travel to The Broken Moon Wharf",
                preconditions={
                    "not_in_combat": True,
                    "quest_flags_required": [FLAG_WHARF_KNOWN],
                    "quest_flags_absent": [FLAG_WHARF_COMPLETE],
                },
                resolution={"type": "engine_intent", "intent_kind": "travel"},
                outcomes_summary="Follow Soft Ledger scrap to the last Green Hand pier crate.",
            )
        )
    if (
        flags.get("silt_heart_echo_settled")
        and not flags.get("waterway_river_ledger_closed")
        and flags.get("green_hand_campaign_complete")
        and flags.get("echo_ward_complete")
        and not character.in_combat
    ):
        out.append(
            interaction_to_dict(
                interaction_id="shrine.report_silt_heart_stilled",
                label="Tell Caldus the silt-heart stilled",
                category="talk",
                suggested_action_text="talk to Caldus about the silt-heart stilled",
                preconditions={
                    "quest_flags_required": [
                        "green_hand_campaign_complete",
                        "echo_ward_complete",
                        "silt_heart_echo_settled",
                    ],
                    "quest_flags_absent": ["waterway_river_ledger_closed"],
                    "not_in_combat": True,
                },
                resolution={"type": "engine_intent", "intent_kind": "talk"},
                outcomes_summary=(
                    "Close the river ledger with shrine bounty and story XP — "
                    "then Caldus names the pilgrim watch in the corridor."
                ),
            )
        )
    if (
        flags.get("green_hand_coda_ready")
        and not flags.get("green_hand_campaign_complete")
        and not character.in_combat
    ):
        out.append(
            interaction_to_dict(
                interaction_id="shrine.close_green_hand_war",
                label="Close the Green Hand war with Caldus",
                category="talk",
                suggested_action_text="talk to Caldus about ending the Green Hand brass war",
                preconditions={
                    "quest_flags_required": ["green_hand_coda_ready"],
                    "quest_flags_absent": ["green_hand_campaign_complete"],
                    "not_in_combat": True,
                },
                resolution={"type": "engine_intent", "intent_kind": "talk"},
                outcomes_summary="Lasting quiet/steel standing, bounty, pilgrim draught — then Echo Ward offer.",
            )
        )
    if (
        flags.get("green_hand_campaign_complete")
        and flags.get("echo_ward_quest_offered")
        and not flags.get("echo_ward_quest_accepted")
        and not flags.get("echo_ward_complete")
        and not character.in_combat
    ):
        out.append(
            interaction_to_dict(
                interaction_id="shrine.ask_echo_ward",
                label="Ask Caldus about the Echo Ward",
                category="talk",
                suggested_action_text="talk to Caldus about the Echo Ward",
                preconditions={
                    "quest_flags_required": ["green_hand_campaign_complete", "echo_ward_quest_offered"],
                    "quest_flags_absent": ["echo_ward_quest_accepted"],
                    "not_in_combat": True,
                },
                resolution={"type": "engine_intent", "intent_kind": "talk"},
                outcomes_summary="Opens a magic/crypt conflict — not another brass smuggler beat.",
            )
        )
    if (
        flags.get("echo_ward_quest_accepted")
        and not flags.get("echo_ward_complete")
        and not character.in_combat
    ):
        out.append(
            interaction_to_dict(
                interaction_id="shrine.travel_echo_ward_corridor",
                label="Set out for the Echo Ward (corridor)",
                category="travel",
                suggested_action_text="travel to The Sunken Corridor",
                preconditions={
                    "not_in_combat": True,
                    "quest_flags_required": ["echo_ward_quest_accepted"],
                    "quest_flags_absent": ["echo_ward_complete"],
                },
                resolution={"type": "engine_intent", "intent_kind": "travel"},
                outcomes_summary="Reach the Forgotten Crypt via the Sunken Corridor and Underground River.",
            )
        )
    if (
        flags.get(FLAG_RIVER_RECOVERED)
        and not flags.get(FLAG_RIVER_COMPLETE)
        and not character.in_combat
    ):
        out.append(
            interaction_to_dict(
                interaction_id="shrine.report_river_seals",
                label="Show Caldus the river silt seals",
                category="talk",
                suggested_action_text="talk to Caldus about the river seals",
                preconditions={
                    "quest_flags_required": [FLAG_RIVER_RECOVERED],
                    "quest_flags_absent": [FLAG_RIVER_COMPLETE],
                    "not_in_combat": True,
                },
                resolution={"type": "engine_intent", "intent_kind": "talk"},
                outcomes_summary="Close the river brass ledger with shrine gold and story XP.",
            )
        )
    if flags.get(FLAG_RIVER_KNOWN) and not flags.get(FLAG_RIVER_COMPLETE) and not character.in_combat:
        out.append(
            interaction_to_dict(
                interaction_id="shrine.travel_underground_river",
                label="Travel toward the Underground River",
                category="travel",
                suggested_action_text="travel to The Sunken Corridor",
                preconditions={
                    "not_in_combat": True,
                    "quest_flags_required": [FLAG_RIVER_KNOWN],
                    "quest_flags_absent": [FLAG_RIVER_COMPLETE],
                },
                resolution={"type": "engine_intent", "intent_kind": "travel"},
                outcomes_summary="Reach the silt crate via corridor or crypt routes.",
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
    if flags.get(FLAG_WHARF_KNOWN) and not flags.get(FLAG_WHARF_COMPLETE) and not character.in_combat:
        out.append(
            interaction_to_dict(
                interaction_id="market.travel_broken_moon_wharf",
                label="Travel to the Broken Moon Wharf",
                category="travel",
                suggested_action_text="travel to The Broken Moon Wharf",
                preconditions={
                    "not_in_combat": True,
                    "quest_flags_required": [FLAG_WHARF_KNOWN],
                },
                resolution={"type": "engine_intent", "intent_kind": "travel"},
                outcomes_summary="Reach the last Green Hand pier crate after Vex.",
            )
        )
    if (
        flags.get(FLAG_FALLOUT_KNOWN)
        and not flags.get(FLAG_FALLOUT_COMPLETE)
        and not character.in_combat
    ):
        out.append(
            interaction_to_dict(
                interaction_id="market.travel_bandit_camp_fallout",
                label="Travel to the Bandit Camp fallout",
                category="travel",
                suggested_action_text="travel to The Bandit Camp",
                preconditions={
                    "not_in_combat": True,
                    "quest_flags_required": [FLAG_FALLOUT_KNOWN],
                    "quest_flags_absent": [FLAG_FALLOUT_COMPLETE],
                },
                resolution={"type": "engine_intent", "intent_kind": "travel"},
                outcomes_summary="Settle how the Green Hand pier quiet echoes at the bandit tents.",
            )
        )
    if (
        flags.get(FLAG_RIVER_KNOWN)
        and not flags.get(FLAG_RIVER_COMPLETE)
        and not character.in_combat
    ):
        out.append(
            interaction_to_dict(
                interaction_id="market.travel_shrine_for_river",
                label="Reach the Underground River via the shrine",
                category="travel",
                suggested_action_text="travel to The Shrine of the Forgotten",
                preconditions={
                    "not_in_combat": True,
                    "quest_flags_required": [FLAG_RIVER_KNOWN],
                    "quest_flags_absent": [FLAG_RIVER_COMPLETE],
                },
                resolution={"type": "engine_intent", "intent_kind": "travel"},
                outcomes_summary=(
                    "The river has no market gate — go to the shrine, "
                    "then the Sunken Corridor, then the silt scavengers."
                ),
            )
        )
    return out


def corridor_green_hand_routing_interactions(character: CharacterState) -> list[dict[str, Any]]:
    """Post–camp river brass and Echo Ward — corridor is the hub to the Underground River."""
    flags = character.quest_flags
    if character.location != CORRIDOR or character.in_combat:
        return []
    out: list[dict[str, Any]] = []
    if flags.get(FLAG_RIVER_KNOWN) and not flags.get(FLAG_RIVER_COMPLETE):
        out.append(
            interaction_to_dict(
                interaction_id="corridor.travel_underground_river",
                label="Travel to the Underground River",
                category="travel",
                suggested_action_text="travel to The Underground River",
                preconditions={
                    "not_in_combat": True,
                    "quest_flags_required": [FLAG_RIVER_KNOWN],
                    "quest_flags_absent": [FLAG_RIVER_COMPLETE],
                },
                resolution={"type": "engine_intent", "intent_kind": "travel"},
                outcomes_summary="Meet the brass scavengers in the silt crate.",
            )
        )
    if (
        flags.get("echo_ward_quest_accepted")
        and not flags.get("echo_ward_complete")
        and flags.get(FLAG_RIVER_COMPLETE)
    ):
        out.append(
            interaction_to_dict(
                interaction_id="corridor.travel_river_for_echo_ward",
                label="Take the river route toward the Echo Ward",
                category="travel",
                suggested_action_text="travel to The Underground River",
                preconditions={
                    "not_in_combat": True,
                    "quest_flags_required": ["echo_ward_quest_accepted", FLAG_RIVER_COMPLETE],
                    "quest_flags_absent": ["echo_ward_complete"],
                },
                resolution={"type": "engine_intent", "intent_kind": "travel"},
                outcomes_summary="Cross to the Forgotten Crypt from the river tunnel.",
            )
        )
    if (
        flags.get("waterway_pilgrim_watch_named")
        and not flags.get("waterway_pilgrim_watch_complete")
        and flags.get("waterway_river_ledger_closed")
    ):
        out.append(
            interaction_to_dict(
                interaction_id="corridor.pilgrim_watch_patrol",
                label="Walk the pilgrim watch",
                category="explore",
                suggested_action_text="walk the pilgrim watch in the corridor",
                preconditions={
                    "not_in_combat": True,
                    "quest_flags_required": [
                        "waterway_river_ledger_closed",
                        "waterway_pilgrim_watch_named",
                    ],
                    "quest_flags_absent": ["waterway_pilgrim_watch_complete"],
                },
                resolution={"type": "engine_intent", "intent_kind": "explore"},
                outcomes_summary=(
                    "Survival reads wet chalk and runner gossip — story XP and scrap gold; "
                    "bind-path heroes may still ask Mara about the pier."
                ),
            )
        )
    if (
        flags.get("soft_ledger_pilgrim_door")
        and not flags.get("mara_pilgrim_pier_tip")
    ):
        out.append(
            interaction_to_dict(
                interaction_id="corridor.ask_mara_pilgrim_pier",
                label="Ask Mara about the pilgrim pier",
                category="talk",
                suggested_action_text="ask Mara about the pilgrim pier",
                preconditions={
                    "not_in_combat": True,
                    "quest_flags_required": ["soft_ledger_pilgrim_door"],
                    "quest_flags_absent": ["mara_pilgrim_pier_tip"],
                },
                resolution={"type": "engine_intent", "intent_kind": "talk"},
                outcomes_summary=(
                    "Mara names the low chalk ferry approach — softer Athletics on the river chain."
                ),
            )
        )
    from app.engine.waterway_silt_breach import (
        FLAG_INVENT_SCHEME_DONE,
        waterway_brass_road_closed,
    )

    if waterway_brass_road_closed(flags) and flags.get(FLAG_INVENT_SCHEME_DONE):
        out.append(
            interaction_to_dict(
                interaction_id="corridor.ask_mara_pilgrims_fear",
                label="Ask Mara what pilgrims still fear",
                category="talk",
                suggested_action_text="ask Mara what pilgrims still fear on the shrine road",
                preconditions={
                    "not_in_combat": True,
                    "quest_flags_required": [FLAG_INVENT_SCHEME_DONE],
                },
                resolution={"type": "engine_intent", "intent_kind": "talk"},
                outcomes_summary=(
                    "Mara names empty ferry chains and fence chalk that pretends claws remain — "
                    "Invent your next move still holds on Normal."
                ),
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
        if not flags.get(FLAG_VEX_PERSUADE_FAILED):
            out.append(
                interaction_to_dict(
                    interaction_id="brass_yard.persuade_vex",
                    label="Negotiate with Vex",
                    category="talk",
                    suggested_action_text="persuade Vex to stop the brass wagons",
                    preconditions={
                        "not_in_combat": True,
                        "quest_flags_absent": [FLAG_VEX_PERSUADE_FAILED],
                    },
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


def river_brass_interactions(character: CharacterState, *, survey_ix) -> list[dict[str, Any]]:
    flags = character.quest_flags
    out: list[dict[str, Any]] = []
    if not flags.get(FLAG_RIVER_KNOWN) or character.in_combat:
        return out
    if not river_resolved(flags) and not flags.get(FLAG_RIVER_COMPLETE):
        if not flags.get(FLAG_RIVER_DEAL_FAILED):
            out.append(
                interaction_to_dict(
                    interaction_id="river.bargain_scavengers",
                    label="Bargain with brass scavengers",
                    category="talk",
                    suggested_action_text="negotiate a deal about the river brass",
                    preconditions={
                        "not_in_combat": True,
                        "quest_flags_absent": [FLAG_RIVER_DEAL_FAILED],
                    },
                    resolution={"type": "engine_intent", "intent_kind": "talk"},
                    outcomes_summary="Ferry chain and camp mercy soften Persuasion; steel heat hardens it.",
                )
            )
        out.append(
            interaction_to_dict(
                interaction_id="river.pay_scavengers",
                label="Buy scavengers off",
                category="talk",
                suggested_action_text="pay the scavengers off",
                preconditions={"not_in_combat": True},
                resolution={"type": "engine_intent", "intent_kind": "talk"},
            )
        )
        if not flags.get(FLAG_RIVER_RECOVERED):
            out.append(
                interaction_to_dict(
                    interaction_id="river.recover_seals",
                    label="Recover silt seals for Caldus",
                    category="inspect",
                    suggested_action_text="recover the river seals",
                    preconditions={"not_in_combat": True},
                    resolution={"type": "engine_intent", "intent_kind": "explore"},
                )
            )
        out.append(
            interaction_to_dict(
                interaction_id="river.fight_scavengers",
                label="Attack the scavengers",
                category="combat",
                suggested_action_text="attack the scavengers",
                preconditions={"not_in_combat": True},
                resolution={"type": "engine_intent", "intent_kind": "attack"},
            )
        )
    shrine_travel = _shrine_travel_action(character)
    if (
        flags.get(FLAG_RIVER_RECOVERED)
        and not flags.get(FLAG_RIVER_COMPLETE)
        and shrine_travel
    ):
        out.append(
            interaction_to_dict(
                interaction_id="river.report_caldus",
                label=_shrine_travel_label("Take seals to Caldus", character),
                category="travel",
                suggested_action_text=shrine_travel,
                preconditions={"not_in_combat": True},
                resolution={"type": "engine_intent", "intent_kind": "travel"},
            )
        )
    from app.engine.silt_heart_echo import silt_heart_echo_eligible

    if silt_heart_echo_eligible(flags) and not character.in_combat:
        summary = (
            "Bound warning memory may calm the pulse; silence favors Stealth and muted brass dust; "
            "steel answers what words lose."
        )
        out.append(
            interaction_to_dict(
                interaction_id="river.listen_silt_heart_echo",
                label="Listen to the silt-heart pulse",
                category="listen",
                suggested_action_text="listen to the silt-heart pulse",
                preconditions={
                    "not_in_combat": True,
                    "quest_flags_required": [
                        "echo_ward_complete",
                        "waterway_silt_heart_named",
                        FLAG_RIVER_COMPLETE,
                    ],
                    "quest_flags_absent": ["silt_heart_echo_settled"],
                },
                resolution={"type": "engine_intent", "intent_kind": "explore"},
                outcomes_summary=summary,
            )
        )
        out.append(
            interaction_to_dict(
                interaction_id="river.fight_silt_heart_echo",
                label="Strike the silt-heart surge",
                category="fight",
                suggested_action_text="attack the silt-heart surge",
                preconditions={
                    "not_in_combat": True,
                    "quest_flags_required": [
                        "echo_ward_complete",
                        "waterway_silt_heart_named",
                        FLAG_RIVER_COMPLETE,
                    ],
                    "quest_flags_absent": ["silt_heart_echo_settled"],
                },
                resolution={"type": "engine_intent", "intent_kind": "explore"},
                outcomes_summary="Steel ends the echo-touched remnant; washed brass and story XP when it falls.",
            )
        )
    if flags.get("silt_heart_echo_settled") and not character.in_combat:
        shrine_travel = _shrine_travel_action(character)
        if shrine_travel and not flags.get("waterway_river_ledger_closed"):
            out.append(
                interaction_to_dict(
                    interaction_id="river.travel_shrine_after_pulse",
                    label=_shrine_travel_label("Tell Caldus the silt-heart stilled", character),
                    category="travel",
                    suggested_action_text=shrine_travel,
                    preconditions={
                        "not_in_combat": True,
                        "quest_flags_required": ["silt_heart_echo_settled"],
                        "quest_flags_absent": ["waterway_river_ledger_closed"],
                    },
                    resolution={"type": "engine_intent", "intent_kind": "travel"},
                    outcomes_summary="Caldus already hears the outcome — visit for pilgrim tone and shrine rest.",
                )
            )
        if (
            flags.get("soft_ledger_silt_crossing_hush")
            and not flags.get("soft_ledger_silt_market_hush_collected")
            and not flags.get("waterway_river_ledger_closed")
        ):
            out.append(
                interaction_to_dict(
                    interaction_id="river.travel_market_ledger_hush",
                    label="Travel to the Goblin Market",
                    category="travel",
                    suggested_action_text="travel to The Goblin Market",
                    preconditions={
                        "not_in_combat": True,
                        "quest_flags_required": [
                            "silt_heart_echo_settled",
                            "soft_ledger_silt_crossing_hush",
                        ],
                        "quest_flags_absent": [
                            "soft_ledger_silt_market_hush_collected",
                            "waterway_river_ledger_closed",
                        ],
                    },
                    resolution={"type": "engine_intent", "intent_kind": "travel"},
                    outcomes_summary="Nib's potion counter should honor the Soft Ledger hush you bought at the crossing.",
                )
            )
    if (
        flags.get("echo_ward_quest_accepted")
        and not flags.get("echo_ward_complete")
        and character.location == RIVER
    ):
        out.append(
            interaction_to_dict(
                interaction_id="river.travel_crypt_echo_ward",
                label="Cross to the Forgotten Crypt",
                category="travel",
                suggested_action_text="travel to The Forgotten Crypt",
                preconditions={
                    "not_in_combat": True,
                    "quest_flags_required": ["echo_ward_quest_accepted"],
                    "quest_flags_absent": ["echo_ward_complete"],
                },
                resolution={"type": "engine_intent", "intent_kind": "travel"},
                outcomes_summary="Reach the Echo Ward haunt beyond the river tunnel.",
            )
        )
    from app.engine.waterway_silt_breach import (
        breach_needs_caldus_naming,
        breach_needs_river_resolution,
        breach_needs_scout,
        breach_report_pending,
        ferry_standing_pending,
        silt_breach_eligible,
    )

    if breach_report_pending(flags) and not character.in_combat:
        shrine_travel = _shrine_travel_action(character)
        if shrine_travel:
            out.append(
                interaction_to_dict(
                    interaction_id="river.travel_shrine_breach_report",
                    label=_shrine_travel_label("Tell Caldus the ferry is quiet", character),
                    category="travel",
                    suggested_action_text=shrine_travel,
                    preconditions={
                        "not_in_combat": True,
                        "quest_flags_required": ["waterway_silt_breach_complete"],
                        "quest_flags_absent": ["waterway_silt_breach_reported_caldus"],
                    },
                    resolution={"type": "engine_intent", "intent_kind": "travel"},
                    outcomes_summary="Report how the silt breach slept — Caldus closes the claw rumor in the pilgrim ledger.",
                )
            )
    if ferry_standing_pending(flags) and not character.in_combat:
        out.append(
            interaction_to_dict(
                interaction_id="river.quiet_ferry_watch",
                label="Stand watch at the quiet ferry",
                category="explore",
                suggested_action_text="stand watch at the quiet ferry crossing",
                preconditions={
                    "not_in_combat": True,
                    "quest_flags_required": ["waterway_silt_breach_reported_caldus"],
                    "quest_flags_absent": ["waterway_ferry_quiet_standing_acknowledged"],
                },
                resolution={"type": "engine_intent", "intent_kind": "explore"},
                outcomes_summary="Class-shaped guard beat — rogues read claw grease; Normal free text can go further.",
            )
        )

    if silt_breach_eligible(flags) and not character.in_combat:
        if breach_needs_scout(flags):
            out.append(
                interaction_to_dict(
                    interaction_id="river.scout_silt_breach",
                    label="Scout the ferry silt breach",
                    category="inspect",
                    suggested_action_text="scout the ferry silt breach under the chain",
                    preconditions={
                        "not_in_combat": True,
                        "quest_flags_required": ["waterway_silt_breach_known"],
                        "quest_flags_absent": ["waterway_silt_breach_scouted"],
                    },
                    resolution={"type": "engine_intent", "intent_kind": "explore"},
                    outcomes_summary="Survival or Investigation under the ferry chain; Mara briefing softens the read.",
                )
            )
        if breach_needs_river_resolution(flags):
            out.append(
                interaction_to_dict(
                    interaction_id="river.bargain_silt_breach",
                    label="Bargain with the tunnel kobolds",
                    category="talk",
                    suggested_action_text="negotiate with the kobolds about the silt breach",
                    preconditions={
                        "not_in_combat": True,
                        "quest_flags_required": ["waterway_silt_breach_scouted"],
                        "quest_flags_absent": [
                            "waterway_silt_breach_complete",
                            "waterway_silt_breach_deal_failed",
                        ],
                    },
                    resolution={"type": "engine_intent", "intent_kind": "talk"},
                )
            )
            out.append(
                interaction_to_dict(
                    interaction_id="river.pay_silt_breach",
                    label="Pay off the tunnel kobolds",
                    category="talk",
                    suggested_action_text="pay off the kobolds at the silt breach",
                    preconditions={
                        "not_in_combat": True,
                        "quest_flags_required": ["waterway_silt_breach_scouted"],
                        "quest_flags_absent": ["waterway_silt_breach_complete"],
                    },
                    resolution={"type": "engine_intent", "intent_kind": "talk"},
                )
            )
            out.append(
                interaction_to_dict(
                    interaction_id="river.hush_silt_breach",
                    label="Hush the silt tunnel",
                    category="explore",
                    suggested_action_text="hush the kobold tunnel with stealth",
                    preconditions={
                        "not_in_combat": True,
                        "quest_flags_required": ["waterway_silt_breach_scouted"],
                        "quest_flags_absent": ["waterway_silt_breach_complete"],
                    },
                    resolution={"type": "engine_intent", "intent_kind": "explore"},
                    outcomes_summary="Stealth DC — echo silence and Mara chalk lower the odds; softens ferry heat when it works.",
                )
            )
            out.append(
                interaction_to_dict(
                    interaction_id="river.fight_silt_breach",
                    label="Fight the tunnel kobolds",
                    category="combat",
                    suggested_action_text="attack the kobolds at the silt breach",
                    preconditions={
                        "not_in_combat": True,
                        "quest_flags_required": ["waterway_silt_breach_scouted"],
                        "quest_flags_absent": ["waterway_silt_breach_complete"],
                    },
                    resolution={"type": "engine_intent", "intent_kind": "attack"},
                )
            )
        out.append(
            survey_ix(
                RIVER,
                exhausted=bool(flags.get("waterway_silt_breach_complete") and flags.get(FLAG_RIVER_COMPLETE)),
            )
        )
    else:
        out.append(survey_ix(RIVER, exhausted=bool(flags.get(FLAG_RIVER_COMPLETE))))
    return out


def shrine_silt_breach_interactions(character: CharacterState) -> list[dict[str, Any]]:
    from app.engine.waterway_silt_breach import (
        breach_needs_caldus_naming,
        breach_report_pending,
    )

    flags = character.quest_flags
    if character.location != SHRINE or character.in_combat:
        return []
    out: list[dict[str, Any]] = []
    if breach_report_pending(flags):
        out.append(
            interaction_to_dict(
                interaction_id="shrine.report_silt_breach_quelled",
                label="Tell Caldus the ferry is quiet",
                category="talk",
                suggested_action_text="tell Caldus how you quelled the ferry silt breach",
                preconditions={
                    "not_in_combat": True,
                    "quest_flags_required": ["waterway_silt_breach_complete"],
                    "quest_flags_absent": ["waterway_silt_breach_reported_caldus"],
                },
                resolution={"type": "engine_intent", "intent_kind": "talk"},
                outcomes_summary="Close the claw rumor — then stand one honest watch at the crossing.",
            )
        )
    from app.engine.waterway_silt_breach import (
        brass_invent_scheme_pending,
        preferred_brass_invent_scheme_action,
    )

    if brass_invent_scheme_pending(flags):
        invent_action = preferred_brass_invent_scheme_action(character)
        out.append(
            interaction_to_dict(
                interaction_id="shrine.invent_brass_scheme",
                label="Invent a scheme against the brass smugglers",
                category="talk",
                suggested_action_text=invent_action,
                preconditions={
                    "not_in_combat": True,
                    "quest_flags_required": [
                        "waterway_market_gossip_sealed",
                        "waterway_silt_breach_complete",
                        "waterway_ferry_quiet_standing_acknowledged",
                        "waterway_ferry_rumormonger_stung",
                    ],
                    "quest_flags_absent": ["waterway_brass_invent_scheme_done"],
                },
                resolution={"type": "engine_intent", "intent_kind": "talk"},
                requires_roll=True,
                outcomes_summary=(
                    "Class skill at shrine or market — trace brass chalk runners; "
                    "success pays hush coin and closes the one-shot beat."
                ),
            )
        )
    if not breach_needs_caldus_naming(flags):
        return out
    return out + [
        interaction_to_dict(
            interaction_id="shrine.ask_silt_breach_threat",
            label="Ask Caldus about the ferry threat",
            category="talk",
            suggested_action_text="ask Caldus about the kobold threat under the ferry stones",
            preconditions={
                "not_in_combat": True,
                "quest_flags_required": ["waterway_market_gossip_sealed"],
                "quest_flags_absent": ["waterway_silt_breach_known"],
            },
            resolution={"type": "engine_intent", "intent_kind": "talk"},
            outcomes_summary="Names the silt breach the burned gossip chalk woke under the crossing.",
        ),
    ]


def corridor_silt_breach_interactions(character: CharacterState) -> list[dict[str, Any]]:
    flags = character.quest_flags
    if character.location != CORRIDOR or character.in_combat:
        return []
    if not flags.get("waterway_silt_breach_known") or flags.get("waterway_silt_breach_mara_briefed"):
        return []
    if flags.get("waterway_silt_breach_complete"):
        return []
    return [
        interaction_to_dict(
            interaction_id="corridor.mara_brief_silt_breach",
            label="Ask Mara about the ferry claws",
            category="talk",
            suggested_action_text="ask Mara about the kobold claws on the ferry chain",
            preconditions={
                "not_in_combat": True,
                "quest_flags_required": ["waterway_silt_breach_known"],
                "quest_flags_absent": ["waterway_silt_breach_mara_briefed"],
            },
            resolution={"type": "engine_intent", "intent_kind": "talk"},
            outcomes_summary="Marks the tunnel mouth on your river scout.",
        )
    ]


def bandit_camp_fallout_interactions(character: CharacterState) -> list[dict[str, Any]]:
    flags = character.quest_flags
    if character.location != BANDIT_CAMP or character.in_combat:
        return []
    if not flags.get(FLAG_FALLOUT_KNOWN) or fallout_resolved(flags):
        return []
    deal_rows: list[dict[str, Any]] = []
    if not flags.get(FLAG_FALLOUT_DEAL_FAILED):
        deal_rows.append(
            interaction_to_dict(
                interaction_id="bandit.fallout_deal",
                label="Cut a Green Hand brass deal",
                category="talk",
                suggested_action_text="negotiate a deal about the Green Hand brass",
                preconditions={
                    "not_in_combat": True,
                    "quest_flags_required": [FLAG_FALLOUT_KNOWN],
                    "quest_flags_absent": [FLAG_FALLOUT_COMPLETE, FLAG_FALLOUT_DEAL_FAILED],
                },
                resolution={"type": "engine_intent", "intent_kind": "talk"},
                outcomes_summary="Mercy and quiet pier paths soften Persuasion; steel heat hardens it.",
            )
        )
    return [
        *deal_rows,
        interaction_to_dict(
            interaction_id="bandit.fallout_pay",
            label="Pay camp heat gold",
            category="talk",
            suggested_action_text="pay camp heat gold",
            preconditions={
                "not_in_combat": True,
                "quest_flags_required": [FLAG_FALLOUT_KNOWN],
                "quest_flags_absent": [FLAG_FALLOUT_COMPLETE],
            },
            resolution={"type": "engine_intent", "intent_kind": "talk"},
            outcomes_summary="Mercy lowers the price; pier steel and altar heat raise it.",
        ),
        interaction_to_dict(
            interaction_id="bandit.fallout_fight",
            label="Attack the captain's second",
            category="combat",
            suggested_action_text="attack the captain's second",
            preconditions={
                "not_in_combat": True,
                "quest_flags_required": [FLAG_FALLOUT_KNOWN],
                "quest_flags_absent": [FLAG_FALLOUT_COMPLETE],
            },
            resolution={"type": "engine_intent", "intent_kind": "attack"},
            outcomes_summary="Fight for the camp purse; victory settles the fallout.",
        ),
    ]


def wharf_interactions(character: CharacterState, *, survey_ix) -> list[dict[str, Any]]:
    flags = character.quest_flags
    out: list[dict[str, Any]] = []
    if not flags.get(FLAG_WHARF_KNOWN) or character.in_combat:
        out.append(survey_ix(WHARF))
        return out
    if not sera_resolved(flags) and not flags.get(FLAG_WHARF_COMPLETE):
        out.append(
            interaction_to_dict(
                interaction_id="wharf.persuade_sera",
                label="Negotiate with Sera",
                category="talk",
                suggested_action_text="persuade Sera to release the crate",
                preconditions={"not_in_combat": True},
                resolution={"type": "engine_intent", "intent_kind": "talk"},
                outcomes_summary="DC drops after quiet Vex / mercy; rises after steel heat.",
            )
        )
        out.append(
            interaction_to_dict(
                interaction_id="wharf.buy_hush",
                label="Pay Sera crate hush gold",
                category="talk",
                suggested_action_text="pay Sera crate hush gold",
                preconditions={"not_in_combat": True},
                resolution={"type": "engine_intent", "intent_kind": "talk"},
                outcomes_summary="Customer rates and altar heat change the gold cost.",
            )
        )
        if not flags.get(FLAG_SERA_EXPOSED):
            out.append(
                interaction_to_dict(
                    interaction_id="wharf.investigate",
                    label="Investigate crate seals",
                    category="inspect",
                    suggested_action_text="investigate the crate seals",
                    preconditions={"not_in_combat": True},
                    resolution={"type": "engine_intent", "intent_kind": "explore"},
                    outcomes_summary="Copy seals for Caldus — Vex manifests soften the DC.",
                )
            )
        out.append(
            interaction_to_dict(
                interaction_id="wharf.fight_sera",
                label="Attack Sera's dock toughs",
                category="combat",
                suggested_action_text="attack Sera",
                preconditions={"not_in_combat": True},
                resolution={"type": "engine_intent", "intent_kind": "attack"},
                outcomes_summary="Fight for the pier cache; victory ends the crate with gold.",
            )
        )
    shrine_travel = _shrine_travel_action(character)
    if (
        flags.get(FLAG_SERA_EXPOSED)
        and not flags.get(FLAG_WHARF_COMPLETE)
        and shrine_travel
    ):
        out.append(
            interaction_to_dict(
                interaction_id="wharf.report_caldus",
                label=_shrine_travel_label("Take seals to Caldus", character),
                category="travel",
                suggested_action_text=shrine_travel,
                preconditions={"not_in_combat": True},
                resolution={"type": "engine_intent", "intent_kind": "travel"},
            )
        )
    out.append(
        interaction_to_dict(
            interaction_id="wharf.travel_landing",
            label="Return to the Moonbroken Landing",
            category="travel",
            suggested_action_text="travel to The Moonbroken Landing",
            preconditions={"not_in_combat": True},
            resolution={"type": "engine_intent", "intent_kind": "travel"},
        )
    )
    out.append(
        interaction_to_dict(
            interaction_id="wharf.travel_market",
            label="Return to the Goblin Market",
            category="travel",
            suggested_action_text="travel to The Goblin Market",
            preconditions={"not_in_combat": True},
            resolution={"type": "engine_intent", "intent_kind": "travel"},
        )
    )
    out.append(survey_ix(WHARF, exhausted=bool(flags.get(FLAG_WHARF_COMPLETE))))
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
    if flags.get(FLAG_WHARF_KNOWN) and not flags.get(FLAG_WHARF_COMPLETE) and not character.in_combat:
        out.append(
            interaction_to_dict(
                interaction_id="landing.travel_broken_moon_wharf",
                label="Travel to the Broken Moon Wharf",
                category="travel",
                suggested_action_text="travel to The Broken Moon Wharf",
                preconditions={
                    "not_in_combat": True,
                    "quest_flags_required": [FLAG_WHARF_KNOWN],
                },
                resolution={"type": "engine_intent", "intent_kind": "travel"},
                outcomes_summary="Follow the pier warehouse under the broken-moon mark.",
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


def echo_residue_scene_interactions(character: CharacterState) -> list[dict[str, Any]]:
    """Echo Ward reward items and pilgrim hush — not tied to a single quest beat."""
    if character.in_combat:
        return []
    from app.engine.echo_ward import (
        FLAG_CHARM_SPENT,
        FLAG_PILGRIM_HUSH_USED,
        FLAG_SHRINE_CHARM_BLESSING,
        ITEM_MUTED_DUST,
        ITEM_WARNING_CHARM,
        SHRINE as ECHO_SHRINE,
    )

    flags = character.quest_flags
    inv_folded = {str(item).casefold() for item in (character.inventory or [])}
    out: list[dict[str, Any]] = []

    if (
        character.location == ECHO_SHRINE
        and ITEM_WARNING_CHARM.casefold() in inv_folded
        and not flags.get(FLAG_CHARM_SPENT)
    ):
        out.append(
            interaction_to_dict(
                interaction_id="shrine.present_echo_warning_charm",
                label="Present the Echo warning charm to Caldus",
                category="manipulate",
                suggested_action_text="present the Echo warning charm",
                preconditions={"not_in_combat": True},
                resolution={"type": "engine_intent", "intent_kind": "use_item"},
                outcomes_summary=(
                    "Pilgrim blessing on your next Wisdom save; Caldus teaches the Soft Ledger hush-sign."
                ),
            )
        )

    if (
        character.location == SOFT_LEDGER
        and flags.get(FLAG_SHRINE_CHARM_BLESSING)
        and not flags.get(FLAG_PILGRIM_HUSH_USED)
    ):
        out.append(
            interaction_to_dict(
                interaction_id="soft_ledger.pilgrim_hush",
                label="Give the pilgrim hush-sign at the ledger",
                category="talk",
                suggested_action_text="ask about the pilgrim hush",
                preconditions={
                    "not_in_combat": True,
                    "quest_flags_required": [FLAG_SHRINE_CHARM_BLESSING],
                    "quest_flags_absent": [FLAG_PILGRIM_HUSH_USED],
                },
                resolution={"type": "engine_intent", "intent_kind": "talk"},
                outcomes_summary="Mara knows the side door; Soft Ledger chalk crossing without heat.",
            )
        )

    if ITEM_MUTED_DUST.casefold() in inv_folded:
        out.append(
            interaction_to_dict(
                interaction_id="echo.use_muted_brass_dust",
                label="Use muted brass dust",
                category="manipulate",
                suggested_action_text="use muted brass dust",
                preconditions={"not_in_combat": True},
                resolution={"type": "engine_intent", "intent_kind": "use_item"},
                outcomes_summary="Stealth advantage on your next hide or sneak — one quiet crossing.",
            )
        )

    return out

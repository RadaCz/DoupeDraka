"""Chapter One scene catalog — interactions and facts (read-only)."""

from __future__ import annotations

from typing import Any

from app.engine.chapter_one_prep import (
    ECHO_SHARD_LABEL,
    FLAG_DETECT_MAGIC_CHORUS_TIP,
    FLAG_VAULT_BRIEFED_BANDITS,
    FLAG_VAULT_BRIEFED_BANDITS_SPENT,
    FLAG_WARDEN_BELL_WEAKNESS,
    FLAG_WARDEN_WEAKNESS_SPENT,
    chorus_prep_active,
    echo_shard_vault_weakness_eligible,
    knows_detect_magic,
    scribe_chalk_study_eligible,
    vault_approach_prep_facts,
    vault_pit_risk_summary,
)
from app.engine.combat_effects import VAULT_HAZARD_FLAG
from app.engine.discoveries import (
    FLAG_RIVER_CHAIN_SECURED,
    FLAG_RIVER_CHAIN_SLIPPED,
    FLAG_RIVER_CHAIN_GUIDANCE_RETRY_USED,
    clue_flag,
    location_slug,
    primary_discoveries_exhausted,
    track_flag,
)
from app.engine.waterway_arc import (
    FLAG_STALKER_TRAIL_FOUND,
    river_crossing_complete,
    stalker_challenge_resolved,
)
from app.engine.locations import LOCATIONS, first_hop_toward, travel_allowed, visible_connections
from app.engine.models import CharacterState
from app.engine.moral_choices import get_moral_choice_for_location
from app.engine.srd_chapter_one_facts import (
    FLAG_NIB_BELL_DECEPTION_USED,
    FLAG_NIB_BELL_INTIMIDATION_USED,
    FLAG_NIB_BELL_PERSUASION_FAILED,
    NIB_BELL_SOCIAL_DC,
)
from app.engine.quests import (
    completed_chapter_one_step_ids,
    main_quest_step_id,
    nib_bell_proof,
    opening_bell_objective,
)

from .chapter_one_scenes import (
    CRYPT,
    MARKET as MARKET_SCENE,
    SHRINE,
    VAULT,
    UiSuggestion,
    _moral_choice_surface_eligible,
    build_ui_suggestions,
)
from .models import interaction_to_dict
from .preconditions import filter_interactions

CHAPTER_ONE_LOCATIONS = frozenset(LOCATIONS.keys())
CELLAR = "The Whispering Cellar"
CORRIDOR = "The Sunken Corridor"
MARKET = "The Goblin Market"
LANDING = "The Moonbroken Landing"
SOFT_LEDGER = "The Soft Ledger Cut"
BRASS_YARD = "The North Brass Yard"
WHARF = "The Broken Moon Wharf"
BANDIT_CAMP = "The Bandit Camp"
RIVER = "The Underground River"
PIT = "The Bell Warden's Pit"


def _survey_ix(location: str, priority: int = 10, *, exhausted: bool = False) -> dict[str, Any]:
    label = "Look around again" if exhausted else "Survey the area"
    summary = (
        "Primary discoveries are logged — danger may still lurk, but travel chips lead onward."
        if exhausted
        else "Exploration roll for tracks, clues, hazards, or moral prompts."
    )
    return interaction_to_dict(
        interaction_id="explore.survey",
        label=label,
        category="explore_survey",
        suggested_action_text=f"search {location}",
        preconditions={"not_in_combat": True},
        resolution={"type": "explore_d6", "handler": "GameEngine._explore"},
        outcomes_summary=summary,
    )


def _underleveled_for_warden(character: CharacterState) -> bool:
    """Vault route open, chapter unfinished, hero below the Bell Warden level gate."""
    flags = character.quest_flags
    return (
        not character.in_combat
        and character.level < 3
        and bool(flags.get("vault_unlocked"))
        and not flags.get("chapter_one_complete")
    )


def _inject_missing_travel_exits(out: list[dict[str, Any]], character: CharacterState) -> None:
    """Ensure legal graph exits appear as chips so exhausted surveys are not the only path."""
    if character.in_combat:
        return
    loc = character.location
    if loc not in LOCATIONS:
        return
    existing_actions = {
        str(row.get("suggested_action_text") or "").casefold() for row in out
    }
    for dest in visible_connections(loc, character.quest_flags):
        if not travel_allowed(dest, character.quest_flags):
            continue
        action = f"travel to {dest}"
        if action.casefold() in existing_actions:
            continue
        if any(dest.casefold() in text for text in existing_actions):
            continue
        short = dest[4:] if dest.startswith("The ") else dest
        # Under level 3: do not advertise the climax as a ready fight — scout/prep only.
        if dest == PIT and _underleveled_for_warden(character):
            out.append(
                interaction_to_dict(
                    interaction_id="prep.scout_pit_rim_underleveled",
                    label="Scout the Pit rim (fight at level 3)",
                    category="travel",
                    suggested_action_text=action,
                    preconditions={
                        "not_in_combat": True,
                        "quest_flags_required": ["vault_unlocked"],
                        "quest_flags_absent": ["chapter_one_complete"],
                        "max_level": 2,
                    },
                    resolution={"type": "engine_intent", "intent_kind": "travel"},
                    outcomes_summary=(
                        "You can study the rim and toll carving, but the Warden fight waits until level 3 — "
                        "crypt relic, bandit camp, or vault fights still harden you."
                    ),
                )
            )
            continue
        out.append(
            interaction_to_dict(
                interaction_id=f"travel.to_{location_slug(dest)}",
                label=f"Travel to {short}",
                category="travel",
                suggested_action_text=action,
                preconditions={"not_in_combat": True},
                resolution={"type": "engine_intent", "intent_kind": "travel"},
                outcomes_summary=f"Leave for {dest}.",
            )
        )


def _recovery_interactions(character: CharacterState) -> list[dict[str, Any]]:
    """Surface short/long rest as first-class choices when the hero is hurt."""
    # Match frontend takeAction / shortRestChipAllowed: dead heroes cannot act — never
    # advertise rest chips that click into a silent no-op (Stage C stream hang).
    if character.in_combat or character.hp <= 0 or character.hp >= character.max_hp:
        return []
    from app.engine.class_hit_dice import hit_dice_remaining
    from app.engine.economy_balance import long_rest_allowed, short_rest_allowed

    rows: list[dict[str, Any]] = []
    if short_rest_allowed(character):
        # Rogue at the vault stones choke: class identity is Hit Dice, not Second Wind/Cure.
        rogue_vault_stones = (
            (character.character_class or "").casefold() == "rogue"
            and character.location == VAULT
            and bool(character.quest_flags.get(VAULT_HAZARD_FLAG))
            and hit_dice_remaining(character) > 0
            and not character.quest_flags.get("chapter_one_complete")
        )
        if rogue_vault_stones:
            rows.append(
                interaction_to_dict(
                    interaction_id="vault.rogue_short_rest",
                    label="Bind your wounds (short rest)",
                    category="rest",
                    suggested_action_text="take a short rest",
                    preconditions={
                        "not_in_combat": True,
                        "quest_flags_required": [VAULT_HAZARD_FLAG],
                        "quest_flags_absent": ["chapter_one_complete"],
                    },
                    resolution={"type": "engine_intent", "intent_kind": "rest"},
                    outcomes_summary=(
                        "Rogue Hit Die: spend your short rest to mend falling-stone wounds "
                        "before the captive choice or the Pit."
                    ),
                )
            )
        else:
            rows.append(
                interaction_to_dict(
                    interaction_id="rest.short",
                    label="Take a short rest",
                    category="rest",
                    suggested_action_text="take a short rest",
                    preconditions={"not_in_combat": True},
                    resolution={"type": "engine_intent", "intent_kind": "rest"},
                    outcomes_summary="Recover 1d6+CON HP once; refresh again after a long rest at a safe hub.",
                )
            )
    if long_rest_allowed(character):
        rows.append(
            interaction_to_dict(
                interaction_id="rest.long",
                label="Take a long rest",
                category="rest",
                suggested_action_text="rest",
                preconditions={"not_in_combat": True},
                resolution={"type": "engine_intent", "intent_kind": "rest"},
                outcomes_summary="Full HP and spell slots at the Cellar, shrine, or market.",
            )
        )
    return rows


def _report_warden_coda_travel(character: CharacterState) -> list[dict[str, Any]]:
    """After the Warden falls, every non-shrine location must still point at Caldus."""
    flags = character.quest_flags
    if character.in_combat or character.location == SHRINE:
        return []
    if not flags.get("chapter_one_complete") or flags.get("caldus_warden_victory_reported"):
        return []
    if flags.get("green_hand_campaign_complete") or flags.get("echo_ward_complete"):
        return []
    if flags.get("silt_heart_echo_settled"):
        return []
    hop = first_hop_toward(character.location, SHRINE, flags)
    if not hop:
        return []

    def _short(place: str) -> str:
        return place[4:] if place.startswith("The ") else place

    direct = hop == SHRINE
    return [
        interaction_to_dict(
            interaction_id="coda.return_report_caldus",
            label=(
                "Return to the shrine to tell Caldus the Warden fell"
                if direct
                else f"Return toward the shrine via {_short(hop)}"
            ),
            category="travel",
            suggested_action_text=f"travel to {hop}",
            preconditions={
                "not_in_combat": True,
                "quest_flags_required": ["chapter_one_complete"],
                "quest_flags_absent": ["caldus_warden_victory_reported"],
            },
            resolution={"type": "engine_intent", "intent_kind": "travel"},
            outcomes_summary=(
                "Chapter coda: report the Warden's fall to Caldus at the shrine."
                if direct
                else (
                    f"Travel to {_short(hop)} on the way back to Caldus at the shrine — "
                    "report how the Warden fell."
                )
            ),
        )
    ]


_first_hop_toward = first_hop_toward  # tests + legacy imports


def _level_gate_xp_travel(character: CharacterState) -> list[dict[str, Any]]:
    """Under level 3 with vault open — point at concrete XP paths, not a dead Pit chip."""
    flags = character.quest_flags
    if character.in_combat or character.level >= 3:
        return []
    if not flags.get("vault_unlocked") or flags.get("chapter_one_complete"):
        return []
    rows: list[dict[str, Any]] = []
    loc = character.location

    def _short(place: str) -> str:
        return place[4:] if place.startswith("The ") else place

    if loc != CRYPT and not flags.get("crypt_relic_claimed"):
        hop = first_hop_toward(loc, CRYPT, flags)
        if hop:
            direct = hop == CRYPT
            rows.append(
                interaction_to_dict(
                    interaction_id=(
                        "prep.seek_crypt_relic_power"
                        if direct
                        else "prep.seek_crypt_relic_via_route"
                    ),
                    label=(
                        "Seek the crypt relic to grow stronger"
                        if direct
                        else f"Seek the crypt relic via {_short(hop)}"
                    ),
                    category="travel",
                    suggested_action_text=f"travel to {hop}",
                    preconditions={
                        "not_in_combat": True,
                        "quest_flags_required": ["vault_unlocked"],
                        "quest_flags_absent": ["crypt_relic_claimed", "chapter_one_complete"],
                        "max_level": 2,
                    },
                    resolution={"type": "engine_intent", "intent_kind": "travel"},
                    outcomes_summary=(
                        "Crypt relic XP helps reach level 3 before the Bell Warden."
                        if direct
                        else (
                            f"Travel to {_short(hop)} on the way to the Forgotten Crypt — "
                            "relic XP helps reach level 3 before the Bell Warden."
                        )
                    ),
                )
            )
    if loc != "The Bandit Camp" and not flags.get("bandit_shrine_evidence"):
        hop = first_hop_toward(loc, "The Bandit Camp", flags)
        if hop:
            direct = hop == "The Bandit Camp"
            rows.append(
                interaction_to_dict(
                    interaction_id=(
                        "prep.seek_bandit_camp_power"
                        if direct
                        else "prep.seek_bandit_camp_via_route"
                    ),
                    label=(
                        "Press the Bandit Camp for experience and evidence"
                        if direct
                        else f"Press the Bandit Camp via {_short(hop)}"
                    ),
                    category="travel",
                    suggested_action_text=f"travel to {hop}",
                    preconditions={
                        "not_in_combat": True,
                        "quest_flags_required": ["vault_unlocked"],
                        "quest_flags_absent": ["bandit_shrine_evidence", "chapter_one_complete"],
                        "max_level": 2,
                    },
                    resolution={"type": "engine_intent", "intent_kind": "travel"},
                    outcomes_summary=(
                        "Camp fights and the ledger award XP toward the Warden level gate."
                        if direct
                        else (
                            f"Travel to {_short(hop)} on the way to the Bandit Camp — "
                            "fights and the ledger award XP toward the Warden level gate."
                        )
                    ),
                )
            )
    return rows


def _finalize_location_interactions(
    out: list[dict[str, Any]], character: CharacterState
) -> list[dict[str, Any]]:
    """Inject travel exits and demote survey when primary discoveries are spent."""
    _inject_missing_travel_exits(out, character)
    exhausted = primary_discoveries_exhausted(character)
    recovery = _recovery_interactions(character)
    coda = _report_warden_coda_travel(character)
    from .green_hand_catalog import (
        report_brass_manifests_travel,
        waterway_ferry_breach_travel_routing,
    )

    brass_report = report_brass_manifests_travel(character)
    breach_travel = waterway_ferry_breach_travel_routing(character)
    level_prep = _level_gate_xp_travel(character)
    non_survey = [row for row in out if row.get("interaction_id") != "explore.survey"]
    surveys = [row for row in out if row.get("interaction_id") == "explore.survey"]
    if not surveys:
        surveys = [_survey_ix(character.location, exhausted=exhausted)]
    elif exhausted:
        surveys = [_survey_ix(character.location, priority=1, exhausted=True)]
    elif non_survey:
        surveys = [_survey_ix(character.location, priority=5, exhausted=False)]
    # Recovery, coda, GH brass report route, level-gate XP paths, then travel/talk; survey last.
    return recovery + coda + brass_report + breach_travel + level_prep + non_survey + surveys


def _raw_interactions_for_location(character: CharacterState) -> list[dict[str, Any]]:
    loc = character.location
    flags = character.quest_flags
    out: list[dict[str, Any]] = []

    if loc == SHRINE:
        if not flags.get("bell_quest_accepted") and not flags.get("bell_quest_complete"):
            if flags.get("bell_market_rumor"):
                bell_label = "Ask Caldus to sanction the market brass rumor"
                bell_action = "ask Caldus about the market brass rumor"
                bell_summary = (
                    "Accept the bell recovery — Nib's unsanctioned gossip heat cools with Caldus's trust."
                )
            elif flags.get("disc_clue_vault_of_echoes"):
                bell_label = "Ask Caldus about the vault shrine tag"
                bell_action = "ask Caldus about the vault tag"
                bell_summary = (
                    "Accept the recovery — the vault tag's 'return what was stolen' becomes the shrine charge."
                )
            else:
                bell_label = "Talk to Caldus about the shrine bell"
                bell_action = "talk to Caldus about the shrine bell"
                bell_summary = "Accept the stolen shrine bell recovery quest."
            out.append(
                interaction_to_dict(
                    interaction_id="shrine.talk_caldus_bell",
                    label=bell_label,
                    category="talk",
                    suggested_action_text=bell_action,
                    preconditions={
                        "quest_flags_absent": ["bell_quest_accepted", "bell_quest_complete"],
                        "not_in_combat": True,
                    },
                    resolution={"type": "quest_step", "quest_step": "accept_caldus"},
                    outcomes_summary=bell_summary,
                )
            )
        elif (
            flags.get("bell_quest_accepted")
            and flags.get("disc_clue_vault_of_echoes")
            and not flags.get("bell_acquired")
            and not flags.get("bell_found")
            and not flags.get("bell_quest_complete")
            and not character.in_combat
        ):
            out.append(
                interaction_to_dict(
                    interaction_id="shrine.follow_vault_tag_to_market",
                    label="Follow the vault tag charge to Nib",
                    category="travel",
                    suggested_action_text="travel to The Goblin Market",
                    preconditions={
                        "not_in_combat": True,
                        "quest_flags_required": [
                            "bell_quest_accepted",
                            "disc_clue_vault_of_echoes",
                        ],
                        "quest_flags_absent": [
                            "bell_acquired",
                            "bell_found",
                            "bell_quest_complete",
                            "chapter_one_complete",
                        ],
                    },
                    resolution={"type": "engine_intent", "intent_kind": "travel"},
                    outcomes_summary=(
                        "The vault tag charge is accepted — ask Nib about the shrine bell at the Market."
                    ),
                )
            )
        if (flags.get("bell_found") or flags.get("bell_acquired")) and not flags.get(
            "bell_quest_complete"
        ):
            out.append(
                interaction_to_dict(
                    interaction_id="shrine.return_bell",
                    label="Return the shrine bell",
                    category="quest",
                    suggested_action_text="return the shrine bell to Caldus",
                    preconditions={
                        "quest_flags_any": ["bell_found", "bell_acquired"],
                        "quest_flags_absent": ["bell_quest_complete"],
                        "not_in_combat": True,
                    },
                    resolution={"type": "quest_step", "quest_step": "return_bell"},
                )
            )
        if (
            flags.get("bandit_shrine_evidence")
            and flags.get("bell_quest_complete")
            and (flags.get("vault_hint_given") or flags.get("vault_unlocked"))
            and not flags.get(FLAG_VAULT_BRIEFED_BANDITS)
        ):
            out.append(
                interaction_to_dict(
                    interaction_id="shrine.present_bandit_ledger",
                    label="Show the bandit ledger to Caldus",
                    category="talk",
                    suggested_action_text="talk to Caldus about the bandit ledger",
                    preconditions={
                        "quest_flags_required": ["bandit_shrine_evidence", "bell_quest_complete"],
                        "quest_flags_any": ["vault_hint_given", "vault_unlocked"],
                        "quest_flags_absent": [FLAG_VAULT_BRIEFED_BANDITS],
                        "not_in_combat": True,
                    },
                    resolution={"type": "engine_intent", "intent_kind": "talk"},
                )
            )
        if (
            (flags.get("pit_toll_carving_studied") or flags.get("sage_vault_toll_lore"))
            and not flags.get(FLAG_VAULT_BRIEFED_BANDITS)
            and not flags.get("chapter_one_complete")
            and not character.in_combat
        ):
            out.append(
                interaction_to_dict(
                    interaction_id="shrine.ask_caldus_warden_tolls",
                    label="Ask Caldus about the Warden's tolls",
                    category="talk",
                    suggested_action_text="ask Caldus about the Warden's tolls",
                    preconditions={
                        "not_in_combat": True,
                        "quest_flags_any": ["pit_toll_carving_studied", "sage_vault_toll_lore"],
                        "quest_flags_absent": [FLAG_VAULT_BRIEFED_BANDITS, "chapter_one_complete"],
                    },
                    resolution={"type": "engine_intent", "intent_kind": "talk"},
                    outcomes_summary=(
                        "Caldus teaches the Bell Chorus rhythm from the pit carving — "
                        "first Wisdom save DC 11."
                    ),
                )
            )
        if (
            flags.get("bell_quest_complete")
            and not flags.get("vault_hint_given")
            and not flags.get("vault_unlocked")
        ):
            out.append(
                interaction_to_dict(
                    interaction_id="shrine.talk_caldus_vault",
                    label="Ask Caldus about the Vault",
                    category="talk",
                    suggested_action_text="talk to Caldus about the vault of echoes",
                    preconditions={
                        "quest_flags_required": ["bell_quest_complete"],
                        "quest_flags_absent": ["vault_hint_given", "vault_unlocked"],
                        "not_in_combat": True,
                    },
                    resolution={"type": "quest_step", "quest_step": "accept_caldus"},
                )
            )
        if (
            flags.get("vault_unlocked")
            and not flags.get("chapter_one_complete")
            and not character.in_combat
        ):
            out.append(
                interaction_to_dict(
                    interaction_id="shrine.descend_to_vault",
                    label="Descend into the Vault of Echoes",
                    category="travel",
                    suggested_action_text="travel to The Vault of Echoes",
                    preconditions={
                        "not_in_combat": True,
                        "quest_flags_required": ["vault_unlocked"],
                        "quest_flags_absent": ["chapter_one_complete"],
                    },
                    resolution={"type": "engine_intent", "intent_kind": "travel"},
                    outcomes_summary=(
                        "Caldus opened the sealed descent — enter the Vault of Echoes from the shrine."
                    ),
                )
            )
        from app.engine.waterway_silt_breach import (
            breach_report_pending,
            ferry_rumormonger_pending,
            ferry_standing_pending,
            waterway_brass_road_closed,
        )

        if (
            flags.get("chapter_one_complete")
            and not flags.get("caldus_warden_victory_reported")
            and not breach_report_pending(flags)
            and not ferry_standing_pending(flags)
            and not ferry_rumormonger_pending(flags)
            and not waterway_brass_road_closed(flags)
        ):
            out.append(
                interaction_to_dict(
                    interaction_id="shrine.report_warden_victory",
                    label="Tell Caldus the Warden fell",
                    category="talk",
                    suggested_action_text="talk to Caldus about the Bell Warden",
                    preconditions={
                        "quest_flags_required": ["chapter_one_complete"],
                        "quest_flags_absent": ["caldus_warden_victory_reported"],
                        "not_in_combat": True,
                    },
                    resolution={"type": "engine_intent", "intent_kind": "talk"},
                )
            )
        from .green_hand_catalog import (
            shrine_green_hand_interactions,
            shrine_silt_breach_interactions,
        )

        out.extend(shrine_green_hand_interactions(character))
        out.extend(shrine_silt_breach_interactions(character))
        choice = get_moral_choice_for_location(SHRINE)
        if choice and _moral_choice_surface_eligible(character, choice):
            out.extend(
                [
                    interaction_to_dict(
                        interaction_id="shrine.altar_take",
                        label="Take the altar offering",
                        category="manipulate",
                        suggested_action_text="pocket the coins",
                        preconditions={"moral_choice_pending": choice.flag_key, "not_in_combat": True},
                        resolution={"type": "handler", "handler": "moral_choices.try_moral_choice"},
                    ),
                    interaction_to_dict(
                        interaction_id="shrine.altar_respect",
                        label="Respect the altar",
                        category="manipulate",
                        suggested_action_text="respect the altar",
                        preconditions={"moral_choice_pending": choice.flag_key, "not_in_combat": True},
                        resolution={"type": "handler", "handler": "moral_choices.try_moral_choice"},
                    ),
                ]
            )
        clue_key = clue_flag(location_slug(SHRINE))
        if not flags.get(clue_key):
            out.append(
                interaction_to_dict(
                    interaction_id="shrine.inspect_bowl",
                    label="Inspect the offering bowl",
                    category="inspect",
                    suggested_action_text="inspect the offering bowl",
                    preconditions={"not_in_combat": True},
                    resolution={"type": "handler", "handler": "discoveries.try_focused_inspect"},
                )
            )
        elif not flags.get("green_hand_lore"):
            out.append(
                interaction_to_dict(
                    interaction_id="shrine.ask_green_hand",
                    label="Ask Caldus about the green hand",
                    category="talk",
                    suggested_action_text="ask Caldus about the green hand",
                    preconditions={
                        "quest_flags_required": [clue_key],
                        "quest_flags_absent": ["green_hand_lore"],
                        "not_in_combat": True,
                    },
                    resolution={"type": "engine_intent", "intent_kind": "talk"},
                )
            )
            # One study attempt only — after a smudge, Caldus finishes the clue.
            if not flags.get("green_hand_smudged"):
                from app.engine.discoveries import (
                    preferred_green_hand_study_action,
                    preferred_green_hand_study_skill,
                )

                study_action = preferred_green_hand_study_action(character)
                study_skill = preferred_green_hand_study_skill(character)
                out.append(
                    interaction_to_dict(
                        interaction_id="shrine.study_map_fragment",
                        label="Study the map fragment",
                        category="inspect",
                        suggested_action_text=study_action,
                        preconditions={
                            "quest_flags_required": [clue_key],
                            "quest_flags_absent": ["green_hand_lore", "green_hand_smudged"],
                            "not_in_combat": True,
                        },
                        resolution={
                            "type": "handler",
                            "handler": "discoveries.try_green_hand_map_action",
                        },
                        requires_roll=True,
                        outcomes_summary=(
                            f"{study_skill} DC 13 (Investigation/History/Religion by approach); "
                            "smudge fails forward to Caldus."
                        ),
                    )
                )
        if (
            flags.get("green_hand_lore")
            and not flags.get("green_hand_pressed_on_nib")
            and not flags.get("chapter_one_complete")
            and not character.in_combat
        ):
            out.append(
                interaction_to_dict(
                    interaction_id="shrine.follow_green_hand_to_market",
                    label="Follow the green hand brand to Nib",
                    category="travel",
                    suggested_action_text="travel to The Goblin Market",
                    preconditions={
                        "not_in_combat": True,
                        "quest_flags_required": ["green_hand_lore"],
                        "quest_flags_absent": [
                            "green_hand_pressed_on_nib",
                            "chapter_one_complete",
                        ],
                    },
                    resolution={"type": "engine_intent", "intent_kind": "travel"},
                    outcomes_summary=(
                        "The green hand fence brand points at Nib's stalls — confront him there."
                    ),
                )
            )
        # Altar aftermath still unspent — labeled Market travel replaces generic exit.
        if (
            flags.get("mc_respected_altar")
            and not flags.get("mc_altar_favor_claimed")
            and not flags.get("chapter_one_complete")
            and not character.in_combat
        ):
            out.append(
                interaction_to_dict(
                    interaction_id="shrine.collect_pilgrim_favor",
                    label="Collect pilgrim charity at Nib's stall",
                    category="travel",
                    suggested_action_text="travel to The Goblin Market",
                    preconditions={
                        "not_in_combat": True,
                        "quest_flags_required": ["mc_respected_altar"],
                        "quest_flags_absent": [
                            "mc_altar_favor_claimed",
                            "chapter_one_complete",
                        ],
                    },
                    resolution={"type": "engine_intent", "intent_kind": "travel"},
                    outcomes_summary=(
                        "Caldus's trust for the untouched offering buys pilgrim charity at Nib's market."
                    ),
                )
            )
        elif (
            flags.get("mc_took_altar_gold")
            and not flags.get("mc_altar_coins_washed")
            and not flags.get("chapter_one_complete")
            and not character.in_combat
        ):
            out.append(
                interaction_to_dict(
                    interaction_id="shrine.wash_pilgrim_heat",
                    label="Wash pilgrim-marked coins at Nib's stall",
                    category="travel",
                    suggested_action_text="travel to The Goblin Market",
                    preconditions={
                        "not_in_combat": True,
                        "quest_flags_required": ["mc_took_altar_gold"],
                        "quest_flags_absent": [
                            "mc_altar_coins_washed",
                            "chapter_one_complete",
                        ],
                    },
                    resolution={"type": "engine_intent", "intent_kind": "travel"},
                    outcomes_summary=(
                        "Pay Nib to wash the pilgrim marks before market heat raises potion prices."
                    ),
                )
            )
        elif (
            flags.get("mc_helped_bandit")
            and not flags.get("mc_bandit_runner_cache_found")
            and not flags.get("chapter_one_complete")
            and not character.in_combat
        ):
            out.append(
                interaction_to_dict(
                    interaction_id="shrine.collect_runner_cache",
                    label="Collect the runner's fence tip at Nib's stall",
                    category="travel",
                    suggested_action_text="travel to The Goblin Market",
                    preconditions={
                        "not_in_combat": True,
                        "quest_flags_required": ["mc_helped_bandit"],
                        "quest_flags_absent": [
                            "mc_bandit_runner_cache_found",
                            "chapter_one_complete",
                        ],
                    },
                    resolution={"type": "engine_intent", "intent_kind": "travel"},
                    outcomes_summary=(
                        "The wounded runner tipped a loose fence board behind Nib's stall."
                    ),
                )
            )
        elif (
            flags.get("mc_bandit_runner_cache_found")
            and not flags.get("mc_bandit_slip_pressed")
            and not flags.get("chapter_one_complete")
            and not character.in_combat
        ):
            out.append(
                interaction_to_dict(
                    interaction_id="shrine.press_runner_slip_at_market",
                    label="Press Nib with the runner's packing slip",
                    category="travel",
                    suggested_action_text="travel to The Goblin Market",
                    preconditions={
                        "not_in_combat": True,
                        "quest_flags_required": ["mc_bandit_runner_cache_found"],
                        "quest_flags_absent": [
                            "mc_bandit_slip_pressed",
                            "chapter_one_complete",
                        ],
                    },
                    resolution={"type": "engine_intent", "intent_kind": "travel"},
                    outcomes_summary=(
                        "Show the packing slip at Nib's stall before the green-hand proof cools."
                    ),
                )
            )
        elif (
            flags.get("mc_bandit_refuse_scrap_taken")
            and not flags.get("mc_bandit_refuse_iou_collected")
            and not flags.get("chapter_one_complete")
            and not character.in_combat
        ):
            out.append(
                interaction_to_dict(
                    interaction_id="shrine.press_refuse_iou_at_market",
                    label="Press Nib with the bloodstained IOU",
                    category="travel",
                    suggested_action_text="travel to The Goblin Market",
                    preconditions={
                        "not_in_combat": True,
                        "quest_flags_required": ["mc_bandit_refuse_scrap_taken"],
                        "quest_flags_absent": [
                            "mc_bandit_refuse_iou_collected",
                            "chapter_one_complete",
                        ],
                    },
                    resolution={"type": "engine_intent", "intent_kind": "travel"},
                    outcomes_summary=(
                        "The refused runner's IOU still buys hush gold at Nib's market stall."
                    ),
                )
            )
        # Generic speak must not compete with the active shrine quest talk chip.
        quest_talk_pending = (
            (not flags.get("bell_quest_accepted") and not flags.get("bell_quest_complete"))
            or (
                (flags.get("bell_found") or flags.get("bell_acquired"))
                and not flags.get("bell_quest_complete")
            )
            or (
                flags.get("bell_quest_complete")
                and not flags.get("vault_hint_given")
                and not flags.get("vault_unlocked")
            )
            or (
                flags.get("chapter_one_complete")
                and not flags.get("caldus_warden_victory_reported")
            )
        )
        from app.engine.waterway_silt_coda import waterway_gossip_seal_pending

        if waterway_gossip_seal_pending(flags):
            out.append(
                interaction_to_dict(
                    interaction_id="shrine.seal_waterway_gossip",
                    label="Seal the market gossip with Caldus",
                    category="talk",
                    suggested_action_text="tell Caldus to seal the market gossip with the wet brass chalk",
                    preconditions={
                        "not_in_combat": True,
                        "quest_flags_required": ["waterway_fence_chalk_secured"],
                        "quest_flags_absent": ["waterway_market_gossip_sealed"],
                    },
                    resolution={"type": "engine_intent", "intent_kind": "talk"},
                    outcomes_summary=(
                        "Caldus burns the rumor line in the shrine ledger and pays coffer gold — "
                        "the post-war fence chalk dies here."
                    ),
                )
            )
        if not quest_talk_pending:
            out.append(
                interaction_to_dict(
                    interaction_id="shrine.speak_caldus",
                    label="Speak with Caldus",
                    category="talk",
                    suggested_action_text="talk to Caldus",
                    preconditions={"not_in_combat": True},
                    resolution={"type": "engine_intent", "intent_kind": "talk"},
                )
            )
        out.append(_survey_ix(SHRINE))

    elif loc == VAULT:
        choice = get_moral_choice_for_location(VAULT)
        if choice and _moral_choice_surface_eligible(character, choice):
            from app.engine.cellar_passage import (
                carries_thieves_tools,
                knows_guidance,
                knows_mage_hand,
            )

            out.append(
                interaction_to_dict(
                    interaction_id="vault.free_prisoner",
                    label="Free the prisoner",
                    category="manipulate",
                    suggested_action_text="free the prisoner",
                    preconditions={"moral_choice_pending": choice.flag_key, "not_in_combat": True},
                    resolution={"type": "handler", "handler": "moral_choices.try_moral_choice"},
                    outcomes_summary=(
                        "Quiet mercy: blocks the Bell Warden's reaction in round one of the pit fight."
                    ),
                )
            )
            if carries_thieves_tools(character):
                out.append(
                    interaction_to_dict(
                        interaction_id="vault.free_prisoner_tools",
                        label="Pick the chains with thieves' tools",
                        category="manipulate",
                        suggested_action_text="pick the prisoner's chains with thieves' tools",
                        preconditions={"moral_choice_pending": choice.flag_key, "not_in_combat": True},
                        resolution={"type": "handler", "handler": "moral_choices.try_moral_choice"},
                        requires_roll=True,
                        outcomes_summary=(
                            "Sleight of Hand DC 12 with thieves' tools (Rogue Expertise helps) — "
                            "quiet mercy; Warden loses round-one reaction."
                        ),
                    )
                )
            if knows_mage_hand(character):
                out.append(
                    interaction_to_dict(
                        interaction_id="vault.free_prisoner_mage_hand",
                        label="Free the prisoner with Mage Hand",
                        category="cast",
                        suggested_action_text="free the prisoner with Mage Hand",
                        preconditions={"moral_choice_pending": choice.flag_key, "not_in_combat": True},
                        resolution={"type": "handler", "handler": "moral_choices.try_moral_choice"},
                        requires_roll=True,
                        outcomes_summary=(
                            "Mage Hand grants advantage on Sleight of Hand DC 12 — quiet mercy; "
                            "Warden loses round-one reaction."
                        ),
                    )
                )
            out.append(
                interaction_to_dict(
                    interaction_id="vault.free_prisoner_force",
                    label="Force the prisoner's chains",
                    category="manipulate",
                    suggested_action_text="force the prisoner's chains",
                    preconditions={"moral_choice_pending": choice.flag_key, "not_in_combat": True},
                    resolution={"type": "handler", "handler": "moral_choices.try_moral_choice"},
                    requires_roll=True,
                    outcomes_summary=(
                        "Athletics DC 13: frees the scribe, but the vault noise leaves the "
                        "Bell Warden's round-one reaction intact."
                    ),
                )
            )
            if knows_guidance(character):
                out.append(
                    interaction_to_dict(
                        interaction_id="vault.free_prisoner_force_guidance",
                        label="Force the chains with Guidance",
                        category="cast",
                        suggested_action_text="force the prisoner's chains with Guidance",
                        preconditions={"moral_choice_pending": choice.flag_key, "not_in_combat": True},
                        resolution={"type": "handler", "handler": "moral_choices.try_moral_choice"},
                        requires_roll=True,
                        outcomes_summary=(
                            "Guidance adds 1d4 to Athletics DC 13 — still noisy; Warden keeps round-one reaction."
                        ),
                    )
                )
            out.append(
                interaction_to_dict(
                    interaction_id="vault.abandon_prisoner",
                    label="Leave the prisoner",
                    category="manipulate",
                    suggested_action_text="leave them",
                    preconditions={"moral_choice_pending": choice.flag_key, "not_in_combat": True},
                    resolution={"type": "handler", "handler": "moral_choices.try_moral_choice"},
                    outcomes_summary=(
                        "Optional refusal: the next vault falling-stone Dexterity save is 2 harder (DC +2)."
                    ),
                )
            )
        if echo_shard_vault_weakness_eligible(character):
            out.append(
                interaction_to_dict(
                    interaction_id="vault.echo_shard_weakness",
                    label="Use echo shard on the bells",
                    category="use_item",
                    suggested_action_text="use echo shard on the bells",
                    preconditions={"inventory_any": ["Echo shard"], "not_in_combat": True},
                    resolution={"type": "handler", "handler": "chapter_one_prep.try_echo_shard_vault"},
                    outcomes_summary=(
                        "Optional: consume the Echo shard for advantage on your first attack vs the Bell Warden."
                    ),
                )
            )
        if scribe_chalk_study_eligible(character):
            noisy = bool(flags.get("mc_freed_prisoner_noisy"))
            out.append(
                interaction_to_dict(
                    interaction_id="vault.study_scribe_chalk",
                    label=(
                        "Study the smeared scribe chalk"
                        if noisy
                        else "Study the scribe's chalk notes"
                    ),
                    category="inspect",
                    suggested_action_text=(
                        "study the smeared scribe chalk"
                        if noisy
                        else "study the scribe's chalk notes"
                    ),
                    preconditions={
                        "quest_flags_required": ["mc_freed_prisoner"],
                        "quest_flags_absent": [
                            "vault_scribe_chorus_tip",
                            "vault_scribe_chalk_unreadable",
                            "chapter_one_complete",
                        ],
                        "not_in_combat": True,
                    },
                    resolution={
                        "type": "handler",
                        "handler": "chapter_one_prep.try_study_scribe_chalk",
                    },
                    requires_roll=noisy,
                    outcomes_summary=(
                        "Investigation DC 12: recover the smudged Bell Chorus tip (noisy free)."
                        if noisy
                        else "Learn the Bell Chorus rhythm the freed scribe chalked on the vault wall."
                    ),
                )
            )
        if (
            knows_detect_magic(character)
            and int(character.spell_slots.get(1, 0) or 0) > 0
            and not chorus_prep_active(flags)
            and not flags.get(FLAG_DETECT_MAGIC_CHORUS_TIP)
            and not flags.get("chapter_one_complete")
            and not character.in_combat
        ):
            out.append(
                interaction_to_dict(
                    interaction_id="vault.detect_magic_bells",
                    label="Reveal the vault bells with Detect Magic",
                    category="cast",
                    suggested_action_text="reveal the vault bells with Detect Magic",
                    preconditions={"not_in_combat": True},
                    resolution={
                        "type": "handler",
                        "handler": "chapter_one_prep.try_detect_magic_vault_bells",
                    },
                    outcomes_summary=(
                        "Spend a 1st-level slot: map Bell Chorus rhythm (DC 11 once in the pit)."
                    ),
                )
            )
        vault_clue = clue_flag(location_slug(VAULT))
        if (
            not flags.get(vault_clue)
            and not flags.get("chapter_one_complete")
            and not character.in_combat
        ):
            out.append(
                interaction_to_dict(
                    interaction_id="vault.inspect_shrine_tag",
                    label="Inspect the rusted key ring",
                    category="inspect",
                    suggested_action_text="inspect the rusted key ring",
                    preconditions={
                        "not_in_combat": True,
                        "quest_flags_absent": [vault_clue, "chapter_one_complete"],
                    },
                    resolution={
                        "type": "handler",
                        "handler": "discoveries.try_vault_shrine_tag",
                    },
                    outcomes_summary=(
                        "Log the shrine tag — return what was stolen opens Caldus and bell-return OPTIONS."
                    ),
                )
            )
        elif (
            flags.get(vault_clue)
            and not flags.get("bell_quest_complete")
            and not flags.get("chapter_one_complete")
            and not character.in_combat
        ):
            if flags.get("bell_acquired") or flags.get("bell_found"):
                out.append(
                    interaction_to_dict(
                        interaction_id="vault.return_tag_bell",
                        label="Return the stolen bell with the shrine tag",
                        category="travel",
                        suggested_action_text="travel to The Shrine of the Forgotten",
                        preconditions={
                            "not_in_combat": True,
                            "quest_flags_required": [vault_clue],
                            "quest_flags_any": ["bell_acquired", "bell_found"],
                            "quest_flags_absent": ["bell_quest_complete", "chapter_one_complete"],
                        },
                        resolution={"type": "engine_intent", "intent_kind": "travel"},
                        outcomes_summary=(
                            "The vault tag demands return — take the stolen brass to Caldus now."
                        ),
                    )
                )
            else:
                out.append(
                    interaction_to_dict(
                        interaction_id="vault.take_tag_to_caldus",
                        label="Take the shrine tag charge to Caldus",
                        category="travel",
                        suggested_action_text="travel to The Shrine of the Forgotten",
                        preconditions={
                            "not_in_combat": True,
                            "quest_flags_required": [vault_clue],
                            "quest_flags_absent": ["bell_quest_complete", "chapter_one_complete"],
                        },
                        resolution={"type": "engine_intent", "intent_kind": "travel"},
                        outcomes_summary=(
                            "Ask Caldus about the vault tag — return what was stolen."
                        ),
                    )
                )
        if (
            (character.character_class or "").casefold() == "fighter"
            and flags.get(VAULT_HAZARD_FLAG)
            and bool(getattr(character, "second_wind_available", False))
            and int(character.hp or 0) < int(character.max_hp or 0)
            and not character.in_combat
            and not flags.get("chapter_one_complete")
        ):
            out.append(
                interaction_to_dict(
                    interaction_id="vault.second_wind",
                    label="Catch your breath with Second Wind",
                    category="class",
                    suggested_action_text="second wind",
                    preconditions={
                        "not_in_combat": True,
                        "quest_flags_required": [VAULT_HAZARD_FLAG],
                        "quest_flags_absent": ["chapter_one_complete"],
                    },
                    resolution={"type": "engine_intent", "intent_kind": "class_feature"},
                    outcomes_summary=(
                        "Fighter Second Wind: spend your once-per-rest recovery to heal after falling stones "
                        "before the captive choice or the Pit."
                    ),
                )
            )
        if (
            (character.character_class or "").casefold() == "cleric"
            and flags.get(VAULT_HAZARD_FLAG)
            and int(character.hp or 0) < int(character.max_hp or 0)
            and int((character.spell_slots or {}).get(1, 0) or 0) > 0
            and any(
                (s or "").casefold() == "cure wounds"
                for s in (*(character.known_spells or []), *(character.prepared_spells or []))
            )
            and not character.in_combat
            and not flags.get("chapter_one_complete")
        ):
            out.append(
                interaction_to_dict(
                    interaction_id="vault.cure_wounds",
                    label="Heal yourself with Cure Wounds",
                    category="cast",
                    suggested_action_text="cast Cure Wounds",
                    preconditions={
                        "not_in_combat": True,
                        "quest_flags_required": [VAULT_HAZARD_FLAG],
                        "quest_flags_absent": ["chapter_one_complete"],
                    },
                    resolution={"type": "engine_intent", "intent_kind": "cast"},
                    outcomes_summary=(
                        "Cleric Cure Wounds: spend a 1st-level slot to mend falling-stone wounds "
                        "before the captive choice or the Pit."
                    ),
                )
            )
        if (
            (character.character_class or "").casefold() == "wizard"
            and flags.get(VAULT_HAZARD_FLAG)
            and not bool(getattr(character, "mage_armor_active", False))
            and int((character.spell_slots or {}).get(1, 0) or 0) > 0
            and any(
                (s or "").casefold() == "mage armor"
                for s in (*(character.known_spells or []), *(character.prepared_spells or []))
            )
            and not character.in_combat
            and not flags.get("chapter_one_complete")
        ):
            out.append(
                interaction_to_dict(
                    interaction_id="vault.mage_armor",
                    label="Brace with Mage Armor",
                    category="cast",
                    suggested_action_text="cast Mage Armor",
                    preconditions={
                        "not_in_combat": True,
                        "quest_flags_required": [VAULT_HAZARD_FLAG],
                        "quest_flags_absent": ["chapter_one_complete"],
                    },
                    resolution={"type": "engine_intent", "intent_kind": "cast"},
                    outcomes_summary=(
                        "Wizard Mage Armor: spend a 1st-level slot for 13+DEX AC until long rest — "
                        "harden up after falling stones before the captive choice or the Pit."
                    ),
                )
            )
        out.append(_survey_ix(VAULT))

    elif loc == CRYPT:
        if (
            flags.get("echo_ward_quest_accepted")
            and not flags.get("echo_ward_complete")
            and not character.in_combat
        ):
            if not flags.get("echo_ward_studied") and not flags.get("echo_ward_study_failed"):
                out.append(
                    interaction_to_dict(
                        interaction_id="crypt.study_echo_ward",
                        label="Study the Echo Ward",
                        category="inspect",
                        suggested_action_text="study the Echo Ward",
                        preconditions={"not_in_combat": True},
                        resolution={"type": "engine_intent", "intent_kind": "explore"},
                        outcomes_summary=(
                            "Investigation or Arcana skill check (proficiency softens DC) — one attempt. "
                            "Saying Detect Magic is not a cast."
                        ),
                    )
                )
            from app.engine.echo_ward import echo_detect_magic_eligible

            if echo_detect_magic_eligible(character):
                out.append(
                    interaction_to_dict(
                        interaction_id="crypt.detect_magic_echo_ward",
                        label="Reveal the Echo Ward with Detect Magic",
                        category="cast",
                        suggested_action_text="reveal the Echo Ward with Detect Magic",
                        preconditions={"not_in_combat": True},
                        resolution={"type": "engine_intent", "intent_kind": "cast"},
                        outcomes_summary=(
                            "Must know Detect Magic and spend a 1st-level slot — maps the ward without a skill roll."
                        ),
                    )
                )
            if not flags.get("echo_ward_trap_disarmed"):
                out.append(
                    interaction_to_dict(
                        interaction_id="crypt.disarm_echo_glyph",
                        label="Disarm the Echo Ward glyph trap",
                        category="manipulate",
                        suggested_action_text="disarm the glyph trap",
                        preconditions={"not_in_combat": True},
                        resolution={"type": "engine_intent", "intent_kind": "explore"},
                        outcomes_summary=(
                            "Dexterity trap; thieves' tools or Mage Hand (if known) are safer approaches — "
                            "failure spawns the brass shadow."
                        ),
                    )
                )
                from app.engine.cellar_passage import carries_thieves_tools, knows_mage_hand

                if carries_thieves_tools(character):
                    out.append(
                        interaction_to_dict(
                            interaction_id="crypt.pick_echo_glyph_tools",
                            label="Pick the glyph with thieves' tools",
                            category="manipulate",
                            suggested_action_text="pick the glyph trap with thieves' tools",
                            preconditions={"not_in_combat": True},
                            resolution={"type": "engine_intent", "intent_kind": "explore"},
                            outcomes_summary=(
                                "Requires thieves' tools and training (Rogue or Sleight of Hand) — "
                                "Sleight of Hand check."
                            ),
                        )
                    )
                if knows_mage_hand(character):
                    out.append(
                        interaction_to_dict(
                            interaction_id="crypt.mage_hand_echo_glyph",
                            label="Lift the glyph with Mage Hand",
                            category="cast",
                            suggested_action_text="lift the glyph trap with Mage Hand",
                            preconditions={"not_in_combat": True},
                            resolution={"type": "engine_intent", "intent_kind": "cast"},
                            outcomes_summary=(
                                "Cast Mage Hand (cantrip) — next Dexterity manipulate check has advantage."
                            ),
                        )
                    )
            if flags.get("echo_ward_trap_disarmed") or flags.get("echo_ward_trap_triggered"):
                from app.engine.cellar_passage import knows_guidance

                bind_action = (
                    "bind the Echo Ward with Guidance"
                    if knows_guidance(character)
                    else "bind the Echo Ward"
                )
                silence_action = (
                    "silence the Echo Ward with Guidance"
                    if knows_guidance(character)
                    else "silence the Echo Ward"
                )
                out.append(
                    interaction_to_dict(
                        interaction_id="crypt.bind_echo_ward",
                        label="Bind the echo (keep the warning)",
                        category="talk",
                        suggested_action_text=bind_action,
                        preconditions={"not_in_combat": True},
                        resolution={"type": "engine_intent", "intent_kind": "talk"},
                        outcomes_summary=(
                            "History/Religion — preserve painful memory as pilgrim warning. "
                            "Cast Guidance first (concentration d4) — skill_check consumes it."
                        ),
                    )
                )
                out.append(
                    interaction_to_dict(
                        interaction_id="crypt.silence_echo_ward",
                        label="Silence the echo (erase the memory)",
                        category="talk",
                        suggested_action_text=silence_action,
                        preconditions={"not_in_combat": True},
                        resolution={"type": "engine_intent", "intent_kind": "talk"},
                        outcomes_summary=(
                            "Arcana/Intimidation — erase the brass haunt. "
                            "Cast Guidance first (concentration d4) — skill_check consumes it."
                        ),
                    )
                )
            out.append(
                interaction_to_dict(
                    interaction_id="crypt.fight_echo_ward",
                    label="Attack the brass echo",
                    category="combat",
                    suggested_action_text="attack the Echo Ward",
                    preconditions={"not_in_combat": True},
                    resolution={"type": "engine_intent", "intent_kind": "attack"},
                )
            )
        if (
            flags.get("echo_ward_complete")
            and not flags.get("crypt_relic_claimed")
            and not character.in_combat
        ):
            out.append(
                interaction_to_dict(
                    interaction_id="crypt.revisit_claw_marks_after_echo",
                    label="Study the claw marks on the lid",
                    category="inspect",
                    suggested_action_text="inspect the claw marks on the sarcophagus lid",
                    preconditions={
                        "not_in_combat": True,
                        "quest_flags_required": ["echo_ward_complete"],
                        "quest_flags_absent": ["crypt_relic_claimed"],
                    },
                    resolution={"type": "handler", "handler": "crypt_relic.try_crypt_relic_action"},
                    outcomes_summary=(
                        "The niche is spent — claw marks remain, but no relic hunt restarts after the Echo Ward."
                    ),
                )
            )
            out.append(
                interaction_to_dict(
                    interaction_id="crypt.revisit_sarcophagus_after_echo",
                    label="Inspect the cracked sarcophagus",
                    category="inspect",
                    suggested_action_text="inspect the cracked sarcophagus",
                    preconditions={
                        "not_in_combat": True,
                        "quest_flags_required": ["echo_ward_complete"],
                        "quest_flags_absent": ["crypt_relic_claimed"],
                    },
                    resolution={"type": "handler", "handler": "crypt_relic.try_crypt_relic_action"},
                    outcomes_summary=(
                        "Confirm the empty niche — vault or river routes still pull onward."
                    ),
                )
            )
        if not flags.get("crypt_relic_claimed") and not flags.get("echo_ward_complete"):
            if not flags.get("crypt_sarcophagus_inspected"):
                out.append(
                    interaction_to_dict(
                        interaction_id="crypt.inspect_claw_marks",
                        label="Study the claw marks on the lid",
                        category="inspect",
                        suggested_action_text="inspect the claw marks on the sarcophagus lid",
                        preconditions={"not_in_combat": True},
                        resolution={"type": "handler", "handler": "crypt_relic.try_crypt_relic_action"},
                        outcomes_summary=(
                            "Log the inside claw marks — open the sarcophagus wards and unlock study/claim OPTIONS."
                        ),
                    )
                )
                out.append(
                    interaction_to_dict(
                        interaction_id="crypt.inspect_sarcophagus",
                        label="Inspect the sarcophagus",
                        category="inspect",
                        suggested_action_text="inspect the cracked sarcophagus",
                        preconditions={"not_in_combat": True},
                        resolution={"type": "handler", "handler": "crypt_relic.try_crypt_relic_action"},
                        outcomes_summary=(
                            "Open the cracked lid — claw marks from inside lead to the echo shard wards."
                        ),
                    )
                )
            else:
                from app.engine.crypt_relic import preferred_relic_study_action, preferred_relic_study_skill

                study_action = preferred_relic_study_action(character)
                study_skill = preferred_relic_study_skill(character)
                out.append(
                    interaction_to_dict(
                        interaction_id="crypt.investigate_relic",
                        label="Study the echo relic",
                        category="investigate",
                        suggested_action_text=study_action,
                        preconditions={
                            "quest_flags_required": ["crypt_sarcophagus_inspected"],
                            "not_in_combat": True,
                        },
                        resolution={"type": "handler", "handler": "crypt_relic.try_crypt_relic_action"},
                        requires_roll=True,
                        outcomes_summary=(
                            f"{study_skill} DC 12 (History/Arcana/Religion/Investigation by approach); "
                            "shadow on first failure."
                        ),
                    )
                )
                if knows_detect_magic(character) and not character.in_combat:
                    out.append(
                        interaction_to_dict(
                            interaction_id="crypt.detect_magic_wards",
                            label="Reveal the wards with Detect Magic",
                            category="cast",
                            suggested_action_text="reveal the wards with Detect Magic",
                            preconditions={
                                "quest_flags_required": ["crypt_sarcophagus_inspected"],
                                "quest_flags_absent": ["crypt_relic_claimed"],
                                "not_in_combat": True,
                            },
                            resolution={
                                "type": "handler",
                                "handler": "crypt_relic.try_crypt_relic_action",
                            },
                            outcomes_summary=(
                                "Spend a 1st-level slot: claim the echo shard safely — no shadow spawn."
                            ),
                        )
                    )
        elif (
            flags.get("crypt_relic_claimed")
            and any(i.casefold() == "echo shard" for i in character.inventory)
            and not flags.get(FLAG_WARDEN_BELL_WEAKNESS)
            and not flags.get("chapter_one_complete")
            and not character.in_combat
        ):
            out.append(
                interaction_to_dict(
                    interaction_id="crypt.take_shard_to_vault_bells",
                    label="Take the Echo shard to the Vault bells",
                    category="travel",
                    suggested_action_text="travel to The Vault of Echoes",
                    preconditions={
                        "not_in_combat": True,
                        "quest_flags_required": ["crypt_relic_claimed"],
                        "quest_flags_absent": [FLAG_WARDEN_BELL_WEAKNESS, "chapter_one_complete"],
                        "inventory_any": ["Echo shard"],
                    },
                    resolution={"type": "engine_intent", "intent_kind": "travel"},
                    outcomes_summary=(
                        "Spend the crypt shard on Vault bells for first-strike advantage vs the Warden."
                    ),
                )
            )
        out.append(_survey_ix(CRYPT))

    elif loc == MARKET:
        from app.engine.waterway_silt_coda import (
            silt_market_hush_pending,
            waterway_fence_line_pending,
        )

        if silt_market_hush_pending(flags):
            out.append(
                interaction_to_dict(
                    interaction_id="market.collect_silt_ledger_hush",
                    label="Collect the Soft Ledger hush",
                    category="talk",
                    suggested_action_text="talk to Nib about the Soft Ledger hush",
                    preconditions={
                        "not_in_combat": True,
                        "quest_flags_required": [
                            "silt_heart_echo_settled",
                            "waterway_river_ledger_closed",
                            "soft_ledger_silt_crossing_hush",
                        ],
                        "quest_flags_absent": ["soft_ledger_silt_market_hush_collected"],
                    },
                    resolution={"type": "engine_intent", "intent_kind": "talk"},
                    outcomes_summary=(
                        "Nib names the discounted potion chalk — buy a healing potion or talk the hush through."
                    ),
                )
            )
        if waterway_fence_line_pending(flags):
            out.append(
                interaction_to_dict(
                    interaction_id="market.waterway_fence_line",
                    label="Hear Nib's fence-line gossip",
                    category="talk",
                    suggested_action_text="talk to Nib about the market fence line",
                    preconditions={
                        "not_in_combat": True,
                        "quest_flags_required": [
                            "waterway_pilgrim_watch_complete",
                            "waterway_river_ledger_closed",
                        ],
                        "quest_flags_absent": ["waterway_market_fence_line_heard"],
                    },
                    resolution={"type": "engine_intent", "intent_kind": "talk"},
                    outcomes_summary="Runners and pilgrims still trade rumors behind Nib's boards after the river ledger closed.",
                )
            )
        from app.engine.waterway_silt_coda import (
            preferred_waterway_fence_chalk_action,
            waterway_fence_chalk_pending,
        )

        if waterway_fence_chalk_pending(flags):
            chalk_action = preferred_waterway_fence_chalk_action(character)
            from app.engine.cellar_passage import carries_thieves_tools, knows_guidance

            tools_help = carries_thieves_tools(character)
            fighter_force = (character.character_class or "").casefold() == "fighter" and not tools_help
            cleric_guide = knows_guidance(character) and not tools_help and not fighter_force
            if tools_help:
                chalk_summary = "Investigation DC 10 with thieves' tools — wet brass chalk scrap; miss avoids the nail snag."
            elif fighter_force:
                chalk_summary = "Athletics DC 12 — wet brass chalk scrap; miss can snag a nail (−1 HP)."
            elif cleric_guide:
                chalk_summary = "Guidance then Investigation DC 12 — wet brass chalk scrap."
            else:
                chalk_summary = "Investigation DC 12 — wet brass chalk scrap; miss can snag a nail (−1 HP)."
            out.append(
                interaction_to_dict(
                    interaction_id="market.search_waterway_fence_chalk",
                    label="Search the fence board for wet brass chalk",
                    category="inspect",
                    suggested_action_text=chalk_action,
                    preconditions={
                        "not_in_combat": True,
                        "quest_flags_required": ["waterway_market_fence_line_heard"],
                        "quest_flags_absent": ["waterway_fence_chalk_secured"],
                    },
                    resolution={
                        "type": "handler",
                        "handler": "waterway_silt_coda.try_search_waterway_fence_chalk",
                    },
                    requires_roll=True,
                    outcomes_summary=chalk_summary,
                )
            )
        from app.engine.waterway_silt_breach import (
            ferry_rumormonger_pending,
            preferred_ferry_rumormonger_action,
        )

        if ferry_rumormonger_pending(flags):
            sting_action = preferred_ferry_rumormonger_action(character)
            rogue_l5 = (
                (character.character_class or "").casefold() == "rogue"
                and int(character.level or 1) >= 5
            )
            sting_summary = (
                "Stealth or Deception DC 12 — ferry grease Expertise proves the fake claw chalk; "
                "coin and rumor heat move on success."
                if rogue_l5
                else "Class skill vs the hawker — rogues at fifth rank use the ferry grease read; "
                "success seizes rumor coin at Nib's fence."
            )
            out.append(
                interaction_to_dict(
                    interaction_id="market.sting_ferry_rumormonger",
                    label="Sting the ferry rumormonger",
                    category="talk",
                    suggested_action_text=sting_action,
                    preconditions={
                        "not_in_combat": True,
                        "quest_flags_required": [
                            "waterway_market_gossip_sealed",
                            "waterway_silt_breach_complete",
                            "waterway_ferry_quiet_standing_acknowledged",
                        ],
                        "quest_flags_absent": ["waterway_ferry_rumormonger_stung"],
                    },
                    resolution={"type": "engine_intent", "intent_kind": "talk"},
                    requires_roll=True,
                    outcomes_summary=sting_summary,
                )
            )
        from app.engine.waterway_silt_breach import (
            brass_invent_scheme_pending,
            preferred_brass_invent_scheme_action,
        )

        if brass_invent_scheme_pending(flags):
            invent_action = preferred_brass_invent_scheme_action(character)
            cls = (character.character_class or "").casefold()
            if cls == "rogue":
                invent_summary = (
                    "Stealth or Investigation DC 12–14 — map the runner cache behind Nib's boards; "
                    "success pays hush coin and story XP."
                )
            elif cls == "fighter":
                invent_summary = "Intimidation DC 13 — case the brass chalk trail; fail-forward lets you try again."
            elif cls == "cleric":
                invent_summary = "Insight DC 13 — read grease and gossip at the fence; fail-forward keeps the beat honest."
            elif cls == "wizard":
                invent_summary = "Investigation DC 14 — tie smears to repeat runners; success closes the one-shot invent beat."
            else:
                invent_summary = "Class skill vs DC 15 — trace brass chalk smugglers at Nib's fence."
            out.append(
                interaction_to_dict(
                    interaction_id="market.invent_brass_scheme",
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
                    outcomes_summary=invent_summary,
                )
            )
        if (
            flags.get("bandit_shrine_evidence")
            and not flags.get("nib_ledger_bargain_resolved")
            and not flags.get(FLAG_NIB_BELL_DECEPTION_USED)
            and not flags.get(FLAG_NIB_BELL_INTIMIDATION_USED)
            and not flags.get("waterway_river_ledger_closed")
        ):
            ledger_pre = {
                "quest_flags_required": ["bandit_shrine_evidence"],
                "quest_flags_absent": ["nib_ledger_bargain_resolved"],
                "inventory_any": ["Shrine goods ledger"],
                "not_in_combat": True,
            }
            out.extend(
                [
                    interaction_to_dict(
                        interaction_id="market.confront_ledger",
                        label="Confront Nib with the bandit ledger",
                        category="talk",
                        suggested_action_text="confront Nib with the bandit ledger",
                        preconditions=ledger_pre,
                        resolution={"type": "handler", "handler": "nib_ledger_bargain.try_nib_ledger_bargain"},
                    ),
                    interaction_to_dict(
                        interaction_id="market.ledger_demand_gold",
                        label="Demand 5 gp compensation",
                        category="talk",
                        suggested_action_text="demand 5 gp compensation from Nib for the ledger",
                        preconditions=ledger_pre,
                        resolution={"type": "handler", "handler": "nib_ledger_bargain.try_nib_ledger_bargain"},
                    ),
                    interaction_to_dict(
                        interaction_id="market.ledger_potion_discount",
                        label="Negotiate 5 gp potion discount",
                        category="talk",
                        suggested_action_text="negotiate a 5 gp healing potion discount with Nib",
                        preconditions=ledger_pre,
                        resolution={"type": "handler", "handler": "nib_ledger_bargain.try_nib_ledger_bargain"},
                    ),
                ]
            )
            if (
                flags.get("bell_quest_accepted")
                and not (flags.get("bell_acquired") or flags.get("bell_found"))
            ):
                out.append(
                    interaction_to_dict(
                        interaction_id="market.ledger_trade_bell",
                        label="Trade the bandit ledger for the shrine bell",
                        category="talk",
                        suggested_action_text="trade the Shrine goods ledger to Nib for the shrine bell",
                        preconditions={
                            **ledger_pre,
                            "quest_flags_required": ["bandit_shrine_evidence", "bell_quest_accepted"],
                            "quest_flags_absent": [
                                "nib_ledger_bargain_resolved",
                                "bell_acquired",
                                "bell_found",
                            ],
                        },
                        resolution={"type": "handler", "handler": "nib_ledger_bargain.try_nib_ledger_bargain"},
                        outcomes_summary=(
                            "No roll: Nib gives you the bell, but keeps the ledger Caldus could study for Bell Chorus preparation."
                        ),
                    )
                )
        # Continuity: after (or instead of) Nib, the ledger still belongs at Caldus's shrine.
        if (
            flags.get("bandit_shrine_evidence")
            and not flags.get("vault_briefed_bandits")
            and flags.get("bell_quest_complete")
            and (flags.get("vault_hint_given") or flags.get("vault_unlocked"))
            and any(item.casefold() == "shrine goods ledger" for item in character.inventory)
            and not character.in_combat
        ):
            out.append(
                interaction_to_dict(
                    interaction_id="market.take_ledger_to_shrine",
                    label="Take the ledger to Caldus at the Shrine",
                    category="travel",
                    suggested_action_text="travel to The Shrine of the Forgotten",
                    preconditions={
                        "not_in_combat": True,
                        "quest_flags_required": ["bandit_shrine_evidence", "bell_quest_complete"],
                        "quest_flags_absent": ["vault_briefed_bandits"],
                        "inventory_any": ["Shrine goods ledger"],
                    },
                    resolution={"type": "engine_intent", "intent_kind": "travel"},
                    outcomes_summary="Caldus can study the ledger for Bell Chorus preparation.",
                )
            )
        proof = nib_bell_proof(flags)
        bell_quest_open = (
            flags.get("bell_quest_accepted")
            and not flags.get("bell_acquired")
            and not flags.get("bell_found")
        )
        if bell_quest_open and (not flags.get(FLAG_NIB_BELL_PERSUASION_FAILED) or proof):
            honoring_proof = proof is not None
            absent_flags = ["bell_acquired", "bell_found"]
            if not honoring_proof:
                absent_flags.append(FLAG_NIB_BELL_PERSUASION_FAILED)
            out.append(
                interaction_to_dict(
                    interaction_id="market.ask_nib_bell",
                    label="Ask Nib to honor the proof" if honoring_proof else "Persuade Nib",
                    category="talk",
                    suggested_action_text="ask Nib about the shrine bell",
                    preconditions={
                        "quest_flags_required": ["bell_quest_accepted"],
                        "quest_flags_absent": absent_flags,
                        "not_in_combat": True,
                    },
                    resolution={"type": "quest_step", "quest_step": "ask_nib"},
                    outcomes_summary=(
                        f"No roll: Nib recognizes {proof} and hands over the bell."
                        if honoring_proof
                        else f"Persuasion vs DC {NIB_BELL_SOCIAL_DC}; one attempt. Failure leaves the bell here, but proof and other approaches remain."
                    ),
                )
            )
        if bell_quest_open:
            if not flags.get(FLAG_NIB_BELL_DECEPTION_USED):
                out.append(
                    interaction_to_dict(
                        interaction_id="market.bluff_nib_bell",
                        label="Bluff Nib",
                        category="talk",
                        suggested_action_text="ask Nib about the shrine bell; bluff",
                        preconditions={
                            "quest_flags_required": ["bell_quest_accepted"],
                            "quest_flags_absent": ["bell_acquired", "bell_found", FLAG_NIB_BELL_DECEPTION_USED],
                            "not_in_combat": True,
                        },
                        resolution={"type": "quest_step", "quest_step": "ask_nib"},
                        outcomes_summary=(
                        f"Deception vs DC {NIB_BELL_SOCIAL_DC}; one attempt. A failed bluff costs any later ledger bargain with Nib."
                        ),
                    )
                )
            if not flags.get(FLAG_NIB_BELL_INTIMIDATION_USED):
                out.append(
                    interaction_to_dict(
                        interaction_id="market.intimidate_nib_bell",
                        label="Threaten Nib",
                        category="talk",
                        suggested_action_text="ask Nib about the shrine bell; threaten",
                        preconditions={
                            "quest_flags_required": ["bell_quest_accepted"],
                            "quest_flags_absent": ["bell_acquired", "bell_found", FLAG_NIB_BELL_INTIMIDATION_USED],
                            "not_in_combat": True,
                        },
                        resolution={"type": "quest_step", "quest_step": "ask_nib"},
                        outcomes_summary=(
                        f"Intimidation vs DC {NIB_BELL_SOCIAL_DC}; one attempt. The threat closes any later ledger bargain, even if Nib resists."
                        ),
                    )
                )
        # Bell in hand — living return path must start here, not only after traveling to the shrine.
        if (
            (flags.get("bell_acquired") or flags.get("bell_found"))
            and not flags.get("bell_quest_complete")
            and not character.in_combat
            and any(item.casefold() == "shrine bell" for item in (character.inventory or []))
        ):
            out.append(
                interaction_to_dict(
                    interaction_id="market.return_bell_to_caldus",
                    label="Return the shrine bell to Caldus",
                    category="travel",
                    suggested_action_text="travel to The Shrine of the Forgotten",
                    preconditions={
                        "not_in_combat": True,
                        "quest_flags_any": ["bell_acquired", "bell_found"],
                        "quest_flags_absent": ["bell_quest_complete"],
                        "inventory_any": ["Shrine bell"],
                    },
                    resolution={"type": "engine_intent", "intent_kind": "travel"},
                    outcomes_summary=(
                        "The stolen shrine bell is yours — take it to Caldus at the Shrine of the Forgotten."
                    ),
                )
            )
        if (
            flags.get("bandit_bounty_read")
            and not flags.get("bandit_bounty_pressed_on_nib")
            and not flags.get("chapter_one_complete")
            and not character.in_combat
        ):
            out.append(
                interaction_to_dict(
                    interaction_id="market.press_camp_bounty",
                    label="Confront Nib with the camp bounty",
                    category="talk",
                    suggested_action_text="confront Nib with the camp bounty",
                    preconditions={
                        "quest_flags_required": ["bandit_bounty_read"],
                        "quest_flags_absent": [
                            "bandit_bounty_pressed_on_nib",
                            "chapter_one_complete",
                        ],
                        "not_in_combat": True,
                    },
                    resolution={
                        "type": "handler",
                        "handler": "discoveries.try_press_camp_bounty",
                    },
                    outcomes_summary=(
                        "Use the Bandit Camp bounty notice — Nib admits the shrine-goods fence route."
                    ),
                )
            )
        if (
            flags.get("disc_clue_sunken_corridor")
            and not flags.get("corridor_brass_moon_pressed_on_nib")
            and not flags.get("chapter_one_complete")
            and not character.in_combat
        ):
            out.append(
                interaction_to_dict(
                    interaction_id="market.press_brass_moon_token",
                    label="Confront Nib with the broken-moon token",
                    category="talk",
                    suggested_action_text="confront Nib with the broken-moon brass token",
                    preconditions={
                        "quest_flags_required": ["disc_clue_sunken_corridor"],
                        "quest_flags_absent": [
                            "corridor_brass_moon_pressed_on_nib",
                            "chapter_one_complete",
                        ],
                        "not_in_combat": True,
                    },
                    resolution={
                        "type": "handler",
                        "handler": "discoveries.try_press_brass_moon_token",
                    },
                    outcomes_summary=(
                        "Use the corridor broken-moon brass token — Nib admits the shrine-goods fence route."
                    ),
                )
            )
        if (
            flags.get("green_hand_lore")
            and not flags.get("green_hand_pressed_on_nib")
            and not flags.get("chapter_one_complete")
            and not character.in_combat
        ):
            out.append(
                interaction_to_dict(
                    interaction_id="market.press_green_hand_brand",
                    label="Confront Nib with the green hand brand",
                    category="talk",
                    suggested_action_text="confront Nib with the green hand brand",
                    preconditions={
                        "quest_flags_required": ["green_hand_lore"],
                        "quest_flags_absent": [
                            "green_hand_pressed_on_nib",
                            "chapter_one_complete",
                        ],
                        "not_in_combat": True,
                    },
                    resolution={
                        "type": "handler",
                        "handler": "discoveries.try_press_green_hand_brand",
                    },
                    outcomes_summary=(
                        "Use the shrine green hand fence brand — Nib admits the stolen-brass crate route."
                    ),
                )
            )
        if (
            flags.get("mc_helped_bandit")
            and not flags.get("mc_bandit_runner_cache_found")
            and not flags.get("chapter_one_complete")
            and not character.in_combat
        ):
            from app.engine.bandit_moral_aftermath import preferred_runner_cache_action
            from app.engine.cellar_passage import carries_thieves_tools, knows_guidance

            cache_action = preferred_runner_cache_action(character)
            tools_help = carries_thieves_tools(character)
            fighter_force = (character.character_class or "").casefold() == "fighter" and not tools_help
            cleric_guide = knows_guidance(character) and not tools_help and not fighter_force
            if tools_help:
                label = "Pick the fence board with thieves' tools"
                summary = "Investigation DC 10 with thieves' tools — packing slip; miss avoids the nail snag."
            elif fighter_force:
                label = "Force open the fence board"
                summary = "Athletics DC 12 — packing slip; miss can snag a nail (−1 HP)."
            elif cleric_guide:
                label = "Search the fence board with Guidance"
                summary = "Guidance then Investigation DC 12 — packing slip."
            else:
                label = "Search the loose fence board behind Nib's stall"
                summary = "Investigation DC 12 — packing slip; miss can snag a nail (−1 HP)."
            out.append(
                interaction_to_dict(
                    interaction_id="market.search_runner_cache",
                    label=label,
                    category="inspect",
                    suggested_action_text=cache_action,
                    preconditions={
                        "quest_flags_required": ["mc_helped_bandit"],
                        "quest_flags_absent": ["mc_bandit_runner_cache_found", "chapter_one_complete"],
                        "not_in_combat": True,
                    },
                    resolution={
                        "type": "handler",
                        "handler": "bandit_moral_aftermath.try_bandit_moral_aftermath",
                    },
                    requires_roll=True,
                    outcomes_summary=summary,
                )
            )
        if (
            flags.get("mc_bandit_runner_cache_found")
            and not flags.get("mc_bandit_slip_pressed")
            and not flags.get("chapter_one_complete")
            and not character.in_combat
        ):
            from app.engine.bandit_moral_aftermath import preferred_slip_press_action

            slip_action = preferred_slip_press_action(character)
            klass = (character.character_class or "").casefold()
            if klass == "fighter":
                slip_label = "Intimidate Nib with the packing slip"
                slip_summary = "Admit green hand + cool mercy potion surcharge + 2 gp hush."
            elif klass == "rogue":
                slip_label = "Bluff Nib with the packing slip"
                slip_summary = "Admit green hand + cool mercy potion surcharge."
            elif klass == "cleric":
                slip_label = "Persuade Nib with the packing slip"
                slip_summary = "Admit green hand + cool mercy potion surcharge."
            else:
                slip_label = "Show Nib the runner's packing slip"
                slip_summary = "Admit green hand; class pressure can cool the mercy potion surcharge."
            out.append(
                interaction_to_dict(
                    interaction_id="market.press_runner_slip",
                    label=slip_label,
                    category="talk",
                    suggested_action_text=slip_action,
                    preconditions={
                        "quest_flags_required": ["mc_bandit_runner_cache_found"],
                        "quest_flags_absent": ["mc_bandit_slip_pressed", "chapter_one_complete"],
                        "not_in_combat": True,
                    },
                    resolution={
                        "type": "handler",
                        "handler": "bandit_moral_aftermath.try_bandit_moral_aftermath",
                    },
                    outcomes_summary=slip_summary,
                )
            )
        if (
            flags.get("mc_bandit_refuse_scrap_taken")
            and not flags.get("mc_bandit_refuse_iou_collected")
            and not flags.get("chapter_one_complete")
            and not character.in_combat
        ):
            out.append(
                interaction_to_dict(
                    interaction_id="market.press_refuse_iou",
                    label="Press Nib with the bloodstained IOU",
                    category="talk",
                    suggested_action_text="press Nib with the bloodstained IOU",
                    preconditions={
                        "quest_flags_required": ["mc_bandit_refuse_scrap_taken"],
                        "quest_flags_absent": ["mc_bandit_refuse_iou_collected", "chapter_one_complete"],
                        "not_in_combat": True,
                    },
                    resolution={
                        "type": "handler",
                        "handler": "bandit_moral_aftermath.try_bandit_moral_aftermath",
                    },
                    outcomes_summary="Collect hush gold for the refused runner's debt scrap.",
                )
            )
        if (
            flags.get("mc_respected_altar")
            and not flags.get("mc_altar_favor_claimed")
            and not flags.get("chapter_one_complete")
            and not character.in_combat
        ):
            out.append(
                interaction_to_dict(
                    interaction_id="market.claim_pilgrim_favor",
                    label="Claim the shrine pilgrim favor from Nib",
                    category="talk",
                    suggested_action_text="claim the shrine pilgrim favor",
                    preconditions={
                        "quest_flags_required": ["mc_respected_altar"],
                        "quest_flags_absent": ["mc_altar_favor_claimed", "chapter_one_complete"],
                        "not_in_combat": True,
                    },
                    resolution={
                        "type": "handler",
                        "handler": "altar_moral_aftermath.try_altar_moral_aftermath",
                    },
                    outcomes_summary="Respect at the altar buys pilgrim charity gold at Nib's stall.",
                )
            )
        if (
            flags.get("mc_took_altar_gold")
            and not flags.get("mc_altar_coins_washed")
            and not flags.get("chapter_one_complete")
            and not character.in_combat
        ):
            out.append(
                interaction_to_dict(
                    interaction_id="market.wash_pilgrim_coins",
                    label="Pay Nib to wash the pilgrim-marked coins",
                    category="talk",
                    suggested_action_text="pay Nib to wash the pilgrim coins",
                    preconditions={
                        "quest_flags_required": ["mc_took_altar_gold"],
                        "quest_flags_absent": ["mc_altar_coins_washed", "chapter_one_complete"],
                        "not_in_combat": True,
                    },
                    resolution={
                        "type": "handler",
                        "handler": "altar_moral_aftermath.try_altar_moral_aftermath",
                    },
                    outcomes_summary="Spend gold to clear altar-coin heat (potion surcharge).",
                )
            )
        out.append(
            interaction_to_dict(
                interaction_id="market.speak_nib",
                label="Speak with Nib",
                category="talk",
                suggested_action_text="talk to Nib",
                preconditions={"not_in_combat": True},
                resolution={"type": "engine_intent", "intent_kind": "talk"},
            )
        )
        market_slug = location_slug(MARKET)
        if not flags.get(clue_flag(market_slug)):
            out.append(
                interaction_to_dict(
                    interaction_id="market.inspect_stall",
                    label="Inspect Nib's stall",
                    category="inspect",
                    suggested_action_text="inspect Nib's stall",
                    preconditions={"not_in_combat": True},
                    resolution={"type": "handler", "handler": "discoveries.try_focused_inspect"},
                )
            )
        # Independent of stall inspect — brass/bounty/green-hand presses set rumor without the clue.
        if (
            flags.get("bell_market_rumor")
            and not flags.get("bell_quest_accepted")
            and not flags.get("chapter_one_complete")
            and not character.in_combat
        ):
            out.append(
                interaction_to_dict(
                    interaction_id="market.take_rumor_to_caldus",
                    label="Take the brass rumor to Caldus for sanction",
                    category="travel",
                    suggested_action_text="travel to The Shrine of the Forgotten",
                    preconditions={
                        "not_in_combat": True,
                        "quest_flags_required": ["bell_market_rumor"],
                        "quest_flags_absent": ["bell_quest_accepted", "chapter_one_complete"],
                    },
                    resolution={"type": "engine_intent", "intent_kind": "travel"},
                    outcomes_summary=(
                        "Unsanctioned stall gossip heats Nib's potions — Caldus's trust cools the heat."
                    ),
                )
            )
        from .green_hand_catalog import market_green_hand_interactions

        out.extend(market_green_hand_interactions(character))
        out.append(_survey_ix(loc))

    elif loc == LANDING:
        from .green_hand_catalog import landing_interactions

        out.extend(landing_interactions(character, survey_ix=_survey_ix))

    elif loc == SOFT_LEDGER:
        from .green_hand_catalog import soft_ledger_interactions

        out.extend(soft_ledger_interactions(character, survey_ix=_survey_ix))

    elif loc == BRASS_YARD:
        from .green_hand_catalog import brass_yard_interactions

        out.extend(brass_yard_interactions(character, survey_ix=_survey_ix))

    elif loc == WHARF:
        from .green_hand_catalog import wharf_interactions

        out.extend(wharf_interactions(character, survey_ix=_survey_ix))

    elif loc == "The Bandit Camp":
        from .green_hand_catalog import bandit_camp_fallout_interactions

        out.extend(bandit_camp_fallout_interactions(character))
        if not flags.get("bandit_bounty_read"):
            out.append(
                interaction_to_dict(
                    interaction_id="bandit.read_bounty",
                    label="Read the bounty notice",
                    category="inspect",
                    suggested_action_text="inspect the bounty notice",
                    preconditions={"not_in_combat": True},
                    resolution={"type": "handler", "handler": "discoveries.try_focused_inspect"},
                )
            )
        if not flags.get("bandit_stealth_challenge_done") and not flags.get("bandit_shrine_evidence"):
            out.append(
                interaction_to_dict(
                    interaction_id="bandit.sneak_sentries",
                    label="Sneak past sentries",
                    category="investigate",
                    suggested_action_text="sneak past the bandit sentries",
                    preconditions={"not_in_combat": True},
                    resolution={"type": "handler", "handler": "skill_challenges.try_skill_challenge"},
                    requires_roll=True,
                )
            )
        if not flags.get("bandit_social_challenge_done") and not flags.get("bandit_shrine_evidence"):
            from app.engine.skill_challenges import (
                preferred_bandit_social_action,
                preferred_bandit_social_skill,
            )

            social_action = preferred_bandit_social_action(character)
            social_skill = preferred_bandit_social_skill(character)
            out.append(
                interaction_to_dict(
                    interaction_id="bandit.bluff_captain",
                    label="Talk past the captain",
                    category="talk",
                    suggested_action_text=social_action,
                    preconditions={"not_in_combat": True},
                    resolution={"type": "handler", "handler": "skill_challenges.try_skill_challenge"},
                    requires_roll=True,
                    outcomes_summary=(
                        f"{social_skill} vs the captain (Deception/Intimidation/Persuasion by approach)."
                    ),
                )
            )
        # Captain fight is always a legal ledger approach (fighter steel, or fail-forward after soft paths).
        # Soft chips stay first until both are spent; then combat leads the row.
        if not flags.get("bandit_shrine_evidence") and not character.in_combat:
            soft_spent = bool(
                flags.get("bandit_stealth_challenge_done") and flags.get("bandit_social_challenge_done")
            )
            out.append(
                interaction_to_dict(
                    interaction_id="bandit.attack_captain",
                    label="Attack the bandit captain",
                    category="combat",
                    suggested_action_text="attack the bandit captain",
                    preconditions={"not_in_combat": True},
                    resolution={"type": "engine_intent", "intent_kind": "attack"},
                    outcomes_summary=(
                        "Fight for the shrine goods ledger after stealth and talk failed."
                        if soft_spent
                        else "Force the shrine goods ledger by steel — optional instead of stealth or talk."
                    ),
                )
            )
        choice = get_moral_choice_for_location(loc)
        if choice and _moral_choice_surface_eligible(character, choice):
            out.append(
                interaction_to_dict(
                    interaction_id="bandit.help_wounded",
                    label="Help the wounded bandit",
                    category="manipulate",
                    suggested_action_text="help the bandit",
                    preconditions={"moral_choice_pending": choice.flag_key, "not_in_combat": True},
                    resolution={"type": "handler", "handler": "moral_choices.try_moral_choice"},
                )
            )
            out.append(
                interaction_to_dict(
                    interaction_id="bandit.refuse_wounded",
                    label="Refuse the wounded bandit",
                    category="manipulate",
                    suggested_action_text="ignore the wounded bandit",
                    preconditions={"moral_choice_pending": choice.flag_key, "not_in_combat": True},
                    resolution={"type": "handler", "handler": "moral_choices.try_moral_choice"},
                )
            )
        if (
            flags.get("mc_refused_bandit")
            and not flags.get("mc_bandit_refuse_scrap_taken")
            and not flags.get("chapter_one_complete")
            and not character.in_combat
        ):
            out.append(
                interaction_to_dict(
                    interaction_id="bandit.search_refuse_scrap",
                    label="Search the refused bandit's scrap",
                    category="inspect",
                    suggested_action_text="search the bloodstained scrap",
                    preconditions={
                        "quest_flags_required": ["mc_refused_bandit"],
                        "quest_flags_absent": ["mc_bandit_refuse_scrap_taken", "chapter_one_complete"],
                        "not_in_combat": True,
                    },
                    resolution={
                        "type": "handler",
                        "handler": "bandit_moral_aftermath.try_bandit_moral_aftermath",
                    },
                    outcomes_summary="Take the bloodstained IOU left when you refused the wounded runner.",
                )
            )
        # Labeled Market exits — mercy/refuse leftovers outrank generic ledger return on the same hop.
        if (
            flags.get("mc_helped_bandit")
            and not flags.get("mc_bandit_runner_cache_found")
            and not flags.get("chapter_one_complete")
            and not character.in_combat
        ):
            out.append(
                interaction_to_dict(
                    interaction_id="bandit.collect_runner_cache_at_market",
                    label="Take the runner's tip to Nib's fence board",
                    category="travel",
                    suggested_action_text="travel to The Goblin Market",
                    preconditions={
                        "not_in_combat": True,
                        "quest_flags_required": ["mc_helped_bandit"],
                        "quest_flags_absent": [
                            "mc_bandit_runner_cache_found",
                            "chapter_one_complete",
                        ],
                    },
                    resolution={"type": "engine_intent", "intent_kind": "travel"},
                    outcomes_summary=(
                        "Camp mercy points straight to the loose fence board behind Nib's stall."
                    ),
                )
            )
        elif (
            flags.get("mc_bandit_runner_cache_found")
            and not flags.get("mc_bandit_slip_pressed")
            and not flags.get("chapter_one_complete")
            and not character.in_combat
        ):
            out.append(
                interaction_to_dict(
                    interaction_id="bandit.press_slip_at_market",
                    label="Press Nib with the runner's packing slip",
                    category="travel",
                    suggested_action_text="travel to The Goblin Market",
                    preconditions={
                        "not_in_combat": True,
                        "quest_flags_required": ["mc_bandit_runner_cache_found"],
                        "quest_flags_absent": [
                            "mc_bandit_slip_pressed",
                            "chapter_one_complete",
                        ],
                    },
                    resolution={"type": "engine_intent", "intent_kind": "travel"},
                    outcomes_summary="Show the packing slip at Nib's stall before green-hand proof cools.",
                )
            )
        elif (
            flags.get("mc_bandit_refuse_scrap_taken")
            and not flags.get("mc_bandit_refuse_iou_collected")
            and not flags.get("chapter_one_complete")
            and not character.in_combat
        ):
            out.append(
                interaction_to_dict(
                    interaction_id="bandit.press_iou_at_market",
                    label="Press Nib with the bloodstained IOU",
                    category="travel",
                    suggested_action_text="travel to The Goblin Market",
                    preconditions={
                        "not_in_combat": True,
                        "quest_flags_required": ["mc_bandit_refuse_scrap_taken"],
                        "quest_flags_absent": [
                            "mc_bandit_refuse_iou_collected",
                            "chapter_one_complete",
                        ],
                    },
                    resolution={"type": "engine_intent", "intent_kind": "travel"},
                    outcomes_summary="Hard justice from this camp still buys hush gold at Nib's stall.",
                )
            )
        elif (
            flags.get("bandit_bounty_read")
            and not flags.get("bandit_bounty_pressed_on_nib")
            and not flags.get("chapter_one_complete")
            and not character.in_combat
        ):
            out.append(
                interaction_to_dict(
                    interaction_id="bandit.follow_bounty_to_market",
                    label="Follow the bounty lead to the Goblin Market",
                    category="travel",
                    suggested_action_text="travel to The Goblin Market",
                    preconditions={
                        "not_in_combat": True,
                        "quest_flags_required": ["bandit_bounty_read"],
                        "quest_flags_absent": [
                            "bandit_bounty_pressed_on_nib",
                            "chapter_one_complete",
                        ],
                    },
                    resolution={"type": "engine_intent", "intent_kind": "travel"},
                    outcomes_summary=(
                        "The singed bounty names Nib's market as the shrine-goods fence — confront him there."
                    ),
                )
            )
        elif flags.get("bandit_shrine_evidence") and not character.in_combat:
            from app.engine.skill_challenges import captain_stash_eligible

            if captain_stash_eligible(character):
                out.append(
                    interaction_to_dict(
                        interaction_id="bandit.search_captain_stash",
                        label="Search the abandoned captain's stash",
                        category="inspect",
                        suggested_action_text="search the captain's abandoned stash",
                        preconditions={
                            "not_in_combat": True,
                            "quest_flags_required": ["bandit_shrine_evidence"],
                            "quest_flags_absent": [
                                "bandit_captain_stash_looted",
                                "chapter_one_complete",
                            ],
                        },
                        resolution={
                            "type": "handler",
                            "handler": "skill_challenges.try_bandit_captain_stash",
                        },
                        outcomes_summary=(
                            "Leave/return: 5 gp plus a Bell Chorus scrap if you lack vault prep."
                        ),
                    )
                )
            out.append(
                interaction_to_dict(
                    interaction_id="bandit.return_with_ledger",
                    label="Return to the Goblin Market with the ledger",
                    category="travel",
                    suggested_action_text="travel to The Goblin Market",
                    preconditions={"not_in_combat": True, "quest_flags_required": ["bandit_shrine_evidence"]},
                    resolution={"type": "engine_intent", "intent_kind": "travel"},
                    outcomes_summary="Take the shrine goods ledger to Nib or onward to Caldus.",
                )
            )
        out.append(_survey_ix(loc))

    elif loc == CORRIDOR:
        out.append(
            interaction_to_dict(
                interaction_id="corridor.talk_mara",
                label="Talk to Mara",
                category="talk",
                suggested_action_text="talk to Mara",
                preconditions={"not_in_combat": True},
                resolution={"type": "engine_intent", "intent_kind": "talk"},
            )
        )
        from .green_hand_catalog import (
            corridor_green_hand_routing_interactions,
            corridor_silt_breach_interactions,
        )

        out.extend(corridor_green_hand_routing_interactions(character))
        out.extend(corridor_silt_breach_interactions(character))
        slug = location_slug(CORRIDOR)
        if not flags.get(clue_flag(slug)):
            out.append(
                interaction_to_dict(
                    interaction_id="corridor.inspect_brass_token",
                    label="Study the brass token in the silt",
                    category="inspect",
                    suggested_action_text="inspect the brass token in the silt",
                    preconditions={"not_in_combat": True},
                    resolution={"type": "handler", "handler": "discoveries.try_focused_inspect"},
                    outcomes_summary=(
                        "Log the broken-moon brass token — Mara and Nib recognize the fence mark."
                    ),
                )
            )
        elif (
            flags.get(clue_flag(slug))
            and not flags.get("corridor_brass_moon_pressed_on_nib")
            and not flags.get("chapter_one_complete")
            and not character.in_combat
        ):
            out.append(
                interaction_to_dict(
                    interaction_id="corridor.ask_mara_brass_token",
                    label="Ask Mara about the brass token",
                    category="talk",
                    suggested_action_text="ask Mara about the brass token",
                    preconditions={
                        "not_in_combat": True,
                        "quest_flags_required": ["disc_clue_sunken_corridor"],
                        "quest_flags_absent": [
                            "corridor_brass_moon_pressed_on_nib",
                            "chapter_one_complete",
                        ],
                    },
                    resolution={"type": "engine_intent", "intent_kind": "talk"},
                    outcomes_summary=(
                        "Mara names the broken moon as a Goblin Market fence stamp — press Nib with it."
                    ),
                )
            )
            out.append(
                interaction_to_dict(
                    interaction_id="corridor.follow_brass_token_to_market",
                    label="Follow the broken-moon mark toward the Market",
                    category="travel",
                    suggested_action_text="travel to The Shrine of the Forgotten",
                    preconditions={
                        "not_in_combat": True,
                        "quest_flags_required": ["disc_clue_sunken_corridor"],
                        "quest_flags_absent": [
                            "corridor_brass_moon_pressed_on_nib",
                            "chapter_one_complete",
                        ],
                    },
                    resolution={"type": "engine_intent", "intent_kind": "travel"},
                    outcomes_summary=(
                        "The silt token's broken moon points through the shrine road toward Nib's stalls."
                    ),
                )
            )
        if not flags.get(track_flag(slug)):
            out.append(
                interaction_to_dict(
                    interaction_id="corridor.inspect_tracks",
                    label="Study the wet footprints",
                    category="inspect",
                    suggested_action_text="inspect the wet footprints",
                    preconditions={"not_in_combat": True},
                    resolution={"type": "handler", "handler": "discoveries.try_focused_inspect"},
                )
            )
        elif flags.get(track_flag(slug)) and not flags.get("chapter_one_complete") and not character.in_combat:
            out.append(
                interaction_to_dict(
                    interaction_id="corridor.ask_mara_tracks",
                    label="Ask Mara about the wet footprints",
                    category="talk",
                    suggested_action_text="ask Mara about the wet footprints",
                    preconditions={
                        "not_in_combat": True,
                        "quest_flags_required": ["disc_track_sunken_corridor"],
                        "quest_flags_absent": ["chapter_one_complete"],
                    },
                    resolution={"type": "engine_intent", "intent_kind": "talk"},
                    outcomes_summary=(
                        "Mara answers the trail you logged — shrine doors ahead, waterway danger behind."
                    ),
                )
            )
            out.append(
                interaction_to_dict(
                    interaction_id="corridor.follow_tracks_to_shrine",
                    label="Follow the wet tracks to the shrine",
                    category="travel",
                    suggested_action_text="travel to The Shrine of the Forgotten",
                    preconditions={
                        "not_in_combat": True,
                        "quest_flags_required": ["disc_track_sunken_corridor"],
                        "quest_flags_absent": ["chapter_one_complete"],
                    },
                    resolution={"type": "engine_intent", "intent_kind": "travel"},
                    outcomes_summary="The logged footprints climb under the shrine doors.",
                )
            )
        if (
            flags.get("echo_ward_complete")
            and not flags.get("waterway_silt_heart_named")
            and not character.in_combat
        ):
            out.append(
                interaction_to_dict(
                    interaction_id="corridor.ask_mara_deeper_pulse",
                    label="Ask Mara about the deeper pulse",
                    category="talk",
                    suggested_action_text="ask Mara about the deeper pulse",
                    preconditions={
                        "not_in_combat": True,
                        "quest_flags_required": ["echo_ward_complete"],
                        "quest_flags_absent": ["waterway_silt_heart_named"],
                    },
                    resolution={"type": "engine_intent", "intent_kind": "talk"},
                    outcomes_summary=(
                        "Mara names the silt-heart under the ferry stones and points toward "
                        "the Underground River."
                    ),
                )
            )
        if not flags.get("mara_warned") and not flags.get("heard_waterway_danger"):
            out.append(
                interaction_to_dict(
                    interaction_id="corridor.listen_water",
                    label="Listen at the water",
                    category="listen",
                    suggested_action_text="listen to the water",
                    preconditions={"not_in_combat": True},
                    resolution={"type": "handler", "handler": "discoveries.try_focused_inspect"},
                )
            )
        else:
            if not stalker_challenge_resolved(flags):
                from app.engine.waterway_arc import knows_light

                out.append(
                    interaction_to_dict(
                        interaction_id="corridor.face_stalker",
                        label="Listen for the waterway stalker",
                        category="investigate",
                        suggested_action_text="listen for the waterway stalker",
                        preconditions={
                            "quest_flags_any": ["mara_warned", "heard_waterway_danger"],
                            "not_in_combat": True,
                        },
                        resolution={"type": "handler", "handler": "waterway_arc.try_corridor_stalker"},
                        requires_roll=True,
                        outcomes_summary="DEX save DC 13; failure deals 1d4 and rattles you once.",
                    )
                )
                if knows_light(character):
                    out.append(
                        interaction_to_dict(
                            interaction_id="corridor.face_stalker_light",
                            label="Reveal the stalker with Light",
                            category="investigate",
                            suggested_action_text="reveal the waterway stalker with Light",
                            preconditions={
                                "quest_flags_any": ["mara_warned", "heard_waterway_danger"],
                                "not_in_combat": True,
                            },
                            resolution={"type": "handler", "handler": "waterway_arc.try_corridor_stalker"},
                            requires_roll=True,
                            outcomes_summary=(
                                "Light grants Perception advantage DC 13 — mark the shrine trail; "
                                "failure rattles without spray damage."
                            ),
                        )
                    )
            elif flags.get(FLAG_STALKER_TRAIL_FOUND):
                out.append(
                    interaction_to_dict(
                        interaction_id="corridor.follow_stalker_trail",
                        label="Follow the stalker's trail toward the shrine",
                        category="travel",
                        suggested_action_text="travel to The Shrine of the Forgotten",
                        preconditions={
                            "quest_flags_required": [FLAG_STALKER_TRAIL_FOUND],
                            "not_in_combat": True,
                        },
                        resolution={"type": "engine_intent", "intent_kind": "travel"},
                        outcomes_summary="The wet trail leads to the shrine doors.",
                    )
                )
            if not river_crossing_complete(flags):
                out.append(
                    interaction_to_dict(
                        interaction_id="corridor.follow_waterway",
                        label="Follow the waterway to the Underground River",
                        category="travel",
                        suggested_action_text="travel to The Underground River",
                        preconditions={
                            "quest_flags_any": ["mara_warned", "heard_waterway_danger"],
                            "not_in_combat": True,
                        },
                        resolution={"type": "engine_intent", "intent_kind": "travel"},
                        outcomes_summary="Follow Mara's warning downstream to the broken ferry.",
                    )
                )
        # Unspent altar aftermath — Mara points back to the shrine road toward Nib.
        if (
            flags.get("mc_respected_altar")
            and not flags.get("mc_altar_favor_claimed")
            and not flags.get("chapter_one_complete")
            and not character.in_combat
        ):
            out.append(
                interaction_to_dict(
                    interaction_id="corridor.return_for_pilgrim_favor",
                    label="Return toward the shrine for pilgrim charity at Nib's",
                    category="travel",
                    suggested_action_text="travel to The Shrine of the Forgotten",
                    preconditions={
                        "not_in_combat": True,
                        "quest_flags_required": ["mc_respected_altar"],
                        "quest_flags_absent": [
                            "mc_altar_favor_claimed",
                            "chapter_one_complete",
                        ],
                    },
                    resolution={"type": "engine_intent", "intent_kind": "travel"},
                    outcomes_summary=(
                        "The shrine road still leads to Nib's pilgrim charity for the untouched offering."
                    ),
                )
            )
        elif (
            flags.get("mc_took_altar_gold")
            and not flags.get("mc_altar_coins_washed")
            and not flags.get("chapter_one_complete")
            and not character.in_combat
        ):
            out.append(
                interaction_to_dict(
                    interaction_id="corridor.return_to_wash_coins",
                    label="Return toward the shrine to wash pilgrim-marked coins",
                    category="travel",
                    suggested_action_text="travel to The Shrine of the Forgotten",
                    preconditions={
                        "not_in_combat": True,
                        "quest_flags_required": ["mc_took_altar_gold"],
                        "quest_flags_absent": [
                            "mc_altar_coins_washed",
                            "chapter_one_complete",
                        ],
                    },
                    resolution={"type": "engine_intent", "intent_kind": "travel"},
                    outcomes_summary=(
                        "The shrine road still leads to Nib — wash the pilgrim marks before market heat bites."
                    ),
                )
            )
        elif (
            flags.get("mc_helped_bandit")
            and not flags.get("mc_bandit_runner_cache_found")
            and not flags.get("chapter_one_complete")
            and not character.in_combat
        ):
            out.append(
                interaction_to_dict(
                    interaction_id="corridor.return_for_runner_cache",
                    label="Return toward the shrine for the runner's fence tip at Nib's",
                    category="travel",
                    suggested_action_text="travel to The Shrine of the Forgotten",
                    preconditions={
                        "not_in_combat": True,
                        "quest_flags_required": ["mc_helped_bandit"],
                        "quest_flags_absent": [
                            "mc_bandit_runner_cache_found",
                            "chapter_one_complete",
                        ],
                    },
                    resolution={"type": "engine_intent", "intent_kind": "travel"},
                    outcomes_summary=(
                        "Camp mercy still points to a loose fence board behind Nib's stall."
                    ),
                )
            )
        elif (
            flags.get("mc_bandit_runner_cache_found")
            and not flags.get("mc_bandit_slip_pressed")
            and not flags.get("chapter_one_complete")
            and not character.in_combat
        ):
            out.append(
                interaction_to_dict(
                    interaction_id="corridor.return_to_press_slip",
                    label="Return toward the shrine to press Nib with the packing slip",
                    category="travel",
                    suggested_action_text="travel to The Shrine of the Forgotten",
                    preconditions={
                        "not_in_combat": True,
                        "quest_flags_required": ["mc_bandit_runner_cache_found"],
                        "quest_flags_absent": [
                            "mc_bandit_slip_pressed",
                            "chapter_one_complete",
                        ],
                    },
                    resolution={"type": "engine_intent", "intent_kind": "travel"},
                    outcomes_summary=(
                        "The runner's packing slip still waits to force Nib's green-hand admission."
                    ),
                )
            )
        elif (
            flags.get("mc_bandit_refuse_scrap_taken")
            and not flags.get("mc_bandit_refuse_iou_collected")
            and not flags.get("chapter_one_complete")
            and not character.in_combat
        ):
            out.append(
                interaction_to_dict(
                    interaction_id="corridor.return_to_press_iou",
                    label="Return toward the shrine to press Nib with the bloodstained IOU",
                    category="travel",
                    suggested_action_text="travel to The Shrine of the Forgotten",
                    preconditions={
                        "not_in_combat": True,
                        "quest_flags_required": ["mc_bandit_refuse_scrap_taken"],
                        "quest_flags_absent": [
                            "mc_bandit_refuse_iou_collected",
                            "chapter_one_complete",
                        ],
                    },
                    resolution={"type": "engine_intent", "intent_kind": "travel"},
                    outcomes_summary=(
                        "Hard justice still trails toward Nib — the IOU buys hush gold at his stall."
                    ),
                )
            )
        # Captive fate changes corridor options: chalk trail vs answering chains back to the Vault.
        if (
            flags.get("mc_freed_prisoner")
            and flags.get("vault_unlocked")
            and not flags.get("chapter_one_complete")
            and not character.in_combat
        ):
            out.append(
                interaction_to_dict(
                    interaction_id="corridor.follow_scribe_chalk",
                    label="Follow the scribe's chalk trail toward the Vault",
                    category="travel",
                    suggested_action_text="travel to The Vault of Echoes",
                    preconditions={
                        "not_in_combat": True,
                        "quest_flags_required": ["mc_freed_prisoner", "vault_unlocked"],
                        "quest_flags_absent": ["chapter_one_complete"],
                    },
                    resolution={"type": "engine_intent", "intent_kind": "travel"},
                    outcomes_summary="The freed scribe's chalk marks lead back toward the Vault and the Pit.",
                )
            )
        # Living-NPC Market payoffs: vault captive fate + Mara's secured ferry.
        from app.engine.economy_balance import (
            vault_abandon_heat_active,
            vault_scribe_mercy_active,
            waterway_safe_route_active,
        )

        if (
            vault_scribe_mercy_active(flags)
            and not character.in_combat
        ):
            out.append(
                interaction_to_dict(
                    interaction_id="corridor.seek_scribe_mercy_prices",
                    label="Seek Nib's softer potions after the quiet vault free",
                    category="travel",
                    suggested_action_text="travel to The Goblin Market",
                    preconditions={
                        "not_in_combat": True,
                        "quest_flags_required": ["mc_freed_prisoner"],
                        "quest_flags_absent": [
                            "mc_freed_prisoner_noisy",
                            "chapter_one_complete",
                        ],
                    },
                    resolution={"type": "engine_intent", "intent_kind": "travel"},
                    outcomes_summary=(
                        "Word of the quiet free softens Nib's healing potions until the chapter ends."
                    ),
                )
            )
        elif (
            vault_abandon_heat_active(flags)
            and not character.in_combat
        ):
            out.append(
                interaction_to_dict(
                    interaction_id="corridor.face_abandon_market_heat",
                    label="Face Nib's abandon heat at the Market",
                    category="travel",
                    suggested_action_text="travel to The Goblin Market",
                    preconditions={
                        "not_in_combat": True,
                        "quest_flags_required": ["mc_abandoned_prisoner"],
                        "quest_flags_absent": ["chapter_one_complete"],
                    },
                    resolution={"type": "engine_intent", "intent_kind": "travel"},
                    outcomes_summary=(
                        "Answering vault chains heat Nib's stall — healing potions cost more."
                    ),
                )
            )
        elif (
            waterway_safe_route_active(flags)
            and not character.in_combat
        ):
            out.append(
                interaction_to_dict(
                    interaction_id="corridor.seek_safer_waterway_prices",
                    label="Seek Nib's softer potions after Mara's ferry held",
                    category="travel",
                    suggested_action_text="travel to The Goblin Market",
                    preconditions={
                        "not_in_combat": True,
                        "quest_flags_required": ["river_chain_secured"],
                        "quest_flags_absent": ["chapter_one_complete"],
                    },
                    resolution={"type": "engine_intent", "intent_kind": "travel"},
                    outcomes_summary=(
                        "Mara's secured ferry softens Nib's healing potions until the chapter ends."
                    ),
                )
            )
        if (
            flags.get("mc_abandoned_prisoner")
            and flags.get("vault_unlocked")
            and not flags.get("chapter_one_complete")
            and not character.in_combat
        ):
            if not flags.get("corridor_answering_echo_studied"):
                out.append(
                    interaction_to_dict(
                        interaction_id="corridor.inspect_answering_echo",
                        label="Study the answering chain scrapes",
                        category="inspect",
                        suggested_action_text="inspect the answering chain scrapes",
                        preconditions={
                            "not_in_combat": True,
                            "quest_flags_required": ["mc_abandoned_prisoner", "vault_unlocked"],
                            "quest_flags_absent": [
                                "corridor_answering_echo_studied",
                                "chapter_one_complete",
                            ],
                        },
                        resolution={
                            "type": "handler",
                            "handler": "discoveries.try_corridor_answering_echo",
                        },
                        outcomes_summary=(
                            "Log the abandoned prisoner's answering scrapes — Mara, Nib heat, and Vault return open."
                        ),
                    )
                )
            else:
                out.append(
                    interaction_to_dict(
                        interaction_id="corridor.ask_mara_answering_chains",
                        label="Ask Mara about the answering chains",
                        category="talk",
                        suggested_action_text="ask Mara about the answering chains",
                        preconditions={
                            "not_in_combat": True,
                            "quest_flags_required": [
                                "mc_abandoned_prisoner",
                                "corridor_answering_echo_studied",
                            ],
                            "quest_flags_absent": ["chapter_one_complete"],
                        },
                        resolution={"type": "engine_intent", "intent_kind": "talk"},
                        outcomes_summary=(
                            "Mara answers the scrapes you logged — Vault guilt and Nib abandon heat."
                        ),
                    )
                )
            out.append(
                interaction_to_dict(
                    interaction_id="corridor.return_answering_chains",
                    label="Return toward the answering vault chains",
                    category="travel",
                    suggested_action_text="travel to The Vault of Echoes",
                    preconditions={
                        "not_in_combat": True,
                        "quest_flags_required": ["mc_abandoned_prisoner", "vault_unlocked"],
                        "quest_flags_absent": ["chapter_one_complete"],
                    },
                    resolution={"type": "engine_intent", "intent_kind": "travel"},
                    outcomes_summary="Chain scrapes pull you back toward the Vault before the Pit.",
                )
            )
        # Prep tips still unspent — Mara points them back into the Vault (captive chips win).
        _captive_travel = {
            ix.get("interaction_id")
            for ix in out
            if ix.get("interaction_id")
            in ("corridor.follow_scribe_chalk", "corridor.return_answering_chains")
        }
        if (
            flags.get(FLAG_VAULT_BRIEFED_BANDITS)
            and not flags.get(FLAG_VAULT_BRIEFED_BANDITS_SPENT)
            and flags.get("vault_unlocked")
            and not flags.get("chapter_one_complete")
            and not character.in_combat
            and not _captive_travel
        ):
            out.append(
                interaction_to_dict(
                    interaction_id="corridor.press_vault_chorus_tip",
                    label="Press into the Vault while Caldus's Chorus tip holds",
                    category="travel",
                    suggested_action_text="travel to The Vault of Echoes",
                    preconditions={
                        "not_in_combat": True,
                        "quest_flags_required": [
                            FLAG_VAULT_BRIEFED_BANDITS,
                            "vault_unlocked",
                        ],
                        "quest_flags_absent": [
                            FLAG_VAULT_BRIEFED_BANDITS_SPENT,
                            "chapter_one_complete",
                        ],
                    },
                    resolution={"type": "engine_intent", "intent_kind": "travel"},
                    outcomes_summary="Spend the easier first Bell Chorus Wisdom save before it goes cold.",
                )
            )
        if (
            flags.get(FLAG_WARDEN_BELL_WEAKNESS)
            and not flags.get(FLAG_WARDEN_WEAKNESS_SPENT)
            and flags.get("vault_unlocked")
            and not flags.get("chapter_one_complete")
            and not character.in_combat
            and not _captive_travel
        ):
            out.append(
                interaction_to_dict(
                    interaction_id="corridor.press_vault_echo_flaw",
                    label="Press into the Vault while the Echo bell flaw holds",
                    category="travel",
                    suggested_action_text="travel to The Vault of Echoes",
                    preconditions={
                        "not_in_combat": True,
                        "quest_flags_required": [
                            FLAG_WARDEN_BELL_WEAKNESS,
                            "vault_unlocked",
                        ],
                        "quest_flags_absent": [
                            FLAG_WARDEN_WEAKNESS_SPENT,
                            "chapter_one_complete",
                        ],
                    },
                    resolution={"type": "engine_intent", "intent_kind": "travel"},
                    outcomes_summary="Spend first-strike advantage from the Echo shard before it cools.",
                )
            )
        out.append(_survey_ix(loc))

    elif loc == RIVER:
        from .green_hand_catalog import river_brass_interactions

        out.extend(river_brass_interactions(character, survey_ix=_survey_ix))
        river_slug = location_slug(RIVER)
        clue_key = clue_flag(river_slug)
        if not flags.get(clue_key):
            out.append(
                interaction_to_dict(
                    interaction_id="river.inspect_chain",
                    label="Inspect the broken ferry chain",
                    category="inspect",
                    suggested_action_text="inspect the broken ferry chain",
                    preconditions={"not_in_combat": True},
                    resolution={"type": "handler", "handler": "discoveries.try_focused_inspect"},
                )
            )
        elif not river_crossing_complete(flags):
            from app.engine.cellar_passage import knows_guidance
            from app.engine.concentration import EFFECT_GUIDANCE

            if not flags.get(FLAG_RIVER_CHAIN_SLIPPED):
                if knows_guidance(character) and character.concentration_effect != EFFECT_GUIDANCE:
                    secure_summary = (
                        "An unassisted miss costs no HP; one retry with Guidance remains. "
                        "A guided miss spends Athletics."
                    )
                elif knows_guidance(character):
                    secure_summary = (
                        "A miss with active Guidance costs no HP; this Athletics attempt is spent."
                    )
                else:
                    secure_summary = (
                        "A miss loosens the knot without HP loss; this Athletics attempt is spent."
                    )
                out.append(
                    interaction_to_dict(
                        interaction_id="river.secure_chain",
                        label="Secure the ferry chain",
                        category="investigate",
                        suggested_action_text="secure the ferry chain",
                        preconditions={
                            "quest_flags_required": [clue_key],
                            "not_in_combat": True,
                        },
                        resolution={"type": "handler", "handler": "discoveries.try_river_chain_secure"},
                        requires_roll=True,
                        outcomes_summary=secure_summary,
                    )
                )
            if knows_guidance(character) and not flags.get(FLAG_RIVER_CHAIN_GUIDANCE_RETRY_USED):
                guided_summary = (
                    "One retry with Guidance remains (+1d4; concentration). A miss spends Athletics."
                    if flags.get(FLAG_RIVER_CHAIN_SLIPPED)
                    else "Guidance adds 1d4 and uses concentration. A miss spends Athletics."
                )
                out.append(
                    interaction_to_dict(
                        interaction_id="river.secure_chain_guidance",
                        label="Secure the ferry chain with Guidance",
                        category="investigate",
                        suggested_action_text="secure the ferry chain with Guidance",
                        preconditions={
                            "quest_flags_required": [clue_key],
                            "not_in_combat": True,
                        },
                        resolution={"type": "handler", "handler": "discoveries.try_river_chain_secure"},
                        requires_roll=True,
                        outcomes_summary=guided_summary,
                    )
                )
            out.append(
                interaction_to_dict(
                    interaction_id="river.balance_chain",
                    label="Carefully balance along the chain",
                    category="investigate",
                    suggested_action_text="carefully balance along the ferry chain",
                    preconditions={
                        "quest_flags_required": [clue_key],
                        "not_in_combat": True,
                    },
                    resolution={"type": "handler", "handler": "waterway_arc.try_river_acrobatics_cross"},
                    requires_roll=True,
                    outcomes_summary=(
                        "Acrobatics check crosses without securing the chain; a slip deals 1d6 damage. "
                        "You can try again or choose another way."
                    ),
                )
            )
            if knows_guidance(character):
                out.append(
                    interaction_to_dict(
                        interaction_id="river.balance_chain_guidance",
                        label="Balance the ferry chain with Guidance",
                        category="investigate",
                        suggested_action_text="carefully balance along the ferry chain with Guidance",
                        preconditions={
                            "quest_flags_required": [clue_key],
                            "not_in_combat": True,
                        },
                        resolution={"type": "handler", "handler": "waterway_arc.try_river_acrobatics_cross"},
                        requires_roll=True,
                        outcomes_summary=(
                            "Guidance adds 1d4 to Acrobatics and requires concentration; "
                            "a slip still deals 1d6 damage."
                        ),
                    )
                )
            if any(item.casefold() == ECHO_SHARD_LABEL.casefold() for item in character.inventory):
                out.append(
                    interaction_to_dict(
                        interaction_id="river.use_echo_shard",
                        label="Part the water with the Echo shard",
                        category="investigate",
                        suggested_action_text="use the Echo shard to part the water",
                        preconditions={
                            "quest_flags_required": [clue_key],
                            "not_in_combat": True,
                        },
                        resolution={"type": "handler", "handler": "waterway_arc.try_river_echo_shard"},
                        outcomes_summary=(
                            "No check is needed; the Echo shard is consumed to open the crossing."
                        ),
                    )
                )
        else:
            out.append(
                interaction_to_dict(
                    interaction_id="river.travel_crypt",
                    label="Take the river crossing toward the Forgotten Crypt",
                    category="travel",
                    suggested_action_text="travel to The Forgotten Crypt",
                    preconditions={"not_in_combat": True},
                    resolution={"type": "engine_intent", "intent_kind": "travel"},
                    outcomes_summary="A successful approach makes the crypt route usable.",
                )
            )
        out.append(_survey_ix(loc))

    elif loc == CELLAR:
        cellar_slug = location_slug(CELLAR)
        clue_key = clue_flag(cellar_slug)
        track_key = track_flag(cellar_slug)
        if not flags.get("cellar_panel_opened"):
            from app.engine.cellar_passage import (
                cellar_panel_attempt_flag,
                carries_thieves_tools,
                knows_guidance,
                knows_mage_hand,
            )

            # First actionable beat: class-shaped opens are live (scene already names the sealed panel).
            panel_pre = {"not_in_combat": True}
            panel_chips = []
            if not flags.get(cellar_panel_attempt_flag("cellar_panel_force")):
                panel_chips.append(interaction_to_dict(
                    interaction_id="cellar.panel_force",
                    label="Force the stone panel",
                    category="manipulate",
                    suggested_action_text="force open the stone panel",
                    preconditions=dict(panel_pre),
                    resolution={
                        "type": "handler",
                        "handler": "cellar_passage.try_cellar_panel_action",
                    },
                    requires_roll=True,
                    outcomes_summary=(
                        "Athletics DC 14. A miss spends this approach; forcing it may attract a threat on your next explore."
                    ),
                ))
            if not flags.get(cellar_panel_attempt_flag("cellar_panel_dex")):
                panel_chips.append(interaction_to_dict(
                    interaction_id="cellar.panel_dex",
                    label="Work the panel mechanism",
                    category="manipulate",
                    suggested_action_text="work the panel mechanism",
                    preconditions=dict(panel_pre),
                    resolution={
                        "type": "handler",
                        "handler": "cellar_passage.try_cellar_panel_action",
                    },
                    requires_roll=True,
                    outcomes_summary="Dexterity DC 12. A miss spends this approach; success opens the panel quietly.",
                ))
            if knows_mage_hand(character) and not flags.get(
                cellar_panel_attempt_flag("cellar_panel_mage_hand")
            ):
                panel_chips.append(
                    interaction_to_dict(
                        interaction_id="cellar.panel_mage_hand",
                        label="Open the panel with Mage Hand",
                        category="manipulate",
                        suggested_action_text="open the panel with Mage Hand",
                        preconditions=dict(panel_pre),
                        resolution={
                            "type": "handler",
                            "handler": "cellar_passage.try_cellar_panel_action",
                        },
                        requires_roll=True,
                        outcomes_summary=(
                            "Mage Hand grants advantage on Dexterity DC 12. A miss spends this approach; success is quiet."
                        ),
                    )
                )
            if knows_guidance(character) and not flags.get(
                cellar_panel_attempt_flag("cellar_panel_guidance")
            ):
                panel_chips.append(
                    interaction_to_dict(
                        interaction_id="cellar.panel_guidance",
                        label="Open the panel with Guidance",
                        category="manipulate",
                        suggested_action_text="open the panel with Guidance",
                        preconditions=dict(panel_pre),
                        resolution={
                            "type": "handler",
                            "handler": "cellar_passage.try_cellar_panel_action",
                        },
                        requires_roll=True,
                        outcomes_summary=(
                            "Guidance adds 1d4 to Dexterity DC 12. A miss spends this approach; success is quiet."
                        ),
                    )
                )
            if carries_thieves_tools(character) and not flags.get(
                cellar_panel_attempt_flag("cellar_panel_thieves_tools")
            ):
                panel_chips.append(
                    interaction_to_dict(
                        interaction_id="cellar.panel_thieves_tools",
                        label="Pick the panel with thieves' tools",
                        category="manipulate",
                        suggested_action_text="pick the panel with thieves' tools",
                        preconditions=dict(panel_pre),
                        resolution={
                            "type": "handler",
                            "handler": "cellar_passage.try_cellar_panel_action",
                        },
                        requires_roll=True,
                        outcomes_summary=(
                            "Sleight of Hand DC 12 with thieves' tools. A miss spends this approach; success is quiet."
                        ),
                    )
                )
            klass = (character.character_class or "").casefold()
            preferred = {
                "fighter": ("cellar.panel_force", "cellar.panel_dex"),
                "rogue": ("cellar.panel_thieves_tools", "cellar.panel_dex", "cellar.panel_force"),
                "wizard": ("cellar.panel_mage_hand", "cellar.panel_dex", "cellar.panel_force"),
                "cleric": ("cellar.panel_guidance", "cellar.panel_dex", "cellar.panel_force"),
            }.get(klass, ("cellar.panel_dex", "cellar.panel_force"))
            order = {iid: idx for idx, iid in enumerate(preferred)}
            panel_chips.sort(
                key=lambda row: order.get(str(row.get("interaction_id")), 50)
            )
            out.extend(panel_chips)
            if not flags.get("cellar_panel_marked") and not flags.get(clue_key):
                out.append(
                    interaction_to_dict(
                        interaction_id="cellar.inspect_panel",
                        label="Inspect the stone panel",
                        category="inspect",
                        suggested_action_text="inspect the stone panel",
                        preconditions={"not_in_combat": True},
                        resolution={"type": "handler", "handler": "discoveries.try_focused_inspect"},
                        outcomes_summary="Optional study — class approaches already work on the sealed panel.",
                    )
                )
            if flags.get(track_key):
                out.append(
                    interaction_to_dict(
                        interaction_id="cellar.panel_recall",
                        label="Use the tracks to open the panel",
                        category="investigate",
                        suggested_action_text="use the tracks to open the panel",
                        preconditions={
                            "quest_flags_required": [track_key],
                            "not_in_combat": True,
                        },
                        resolution={
                            "type": "handler",
                            "handler": "cellar_passage.try_cellar_panel_action",
                        },
                        outcomes_summary="Recall how the tracks line up — no roll required.",
                    )
                )
        else:
            out.append(
                interaction_to_dict(
                    interaction_id="cellar.passage_to_corridor",
                    label="Take the hidden passage to the corridor",
                    category="travel",
                    suggested_action_text="travel to The Sunken Corridor",
                    preconditions={
                        "quest_flags_required": ["cellar_panel_opened"],
                        "not_in_combat": True,
                    },
                    resolution={"type": "engine_intent", "intent_kind": "travel"},
                )
            )
        out.append(_survey_ix(loc))

    elif loc == PIT:
        if flags.get("vault_unlocked") and not flags.get("chapter_one_complete") and not character.in_combat:
            if not flags.get("pit_toll_carving_studied"):
                out.append(
                    interaction_to_dict(
                        interaction_id="pit.inspect_toll_carving",
                        label="Study the toll carving on the wall",
                        category="inspect",
                        suggested_action_text="inspect the toll carving on the wall",
                        preconditions={
                            "not_in_combat": True,
                            "quest_flags_required": ["vault_unlocked"],
                            "quest_flags_absent": [
                                "pit_toll_carving_studied",
                                "chapter_one_complete",
                            ],
                        },
                        resolution={
                            "type": "handler",
                            "handler": "discoveries.try_pit_toll_carving",
                        },
                        outcomes_summary=(
                            "Log the Warden's toll carving — learn the Bell Chorus Wisdom warning "
                            "and see what prep still waits."
                        ),
                    )
                )
            elif flags.get("pit_toll_carving_studied") and flags.get("sage_vault_toll_lore"):
                # Zero-prep first-timers still need OPTIONS — not only when risk summary names leftovers.
                if not flags.get(FLAG_VAULT_BRIEFED_BANDITS):
                    out.append(
                        interaction_to_dict(
                            interaction_id="pit.ask_caldus_after_toll",
                            label="Ask Caldus about the Warden's tolls",
                            category="travel",
                            suggested_action_text="travel to The Shrine of the Forgotten",
                            preconditions={
                                "not_in_combat": True,
                                "quest_flags_required": [
                                    "pit_toll_carving_studied",
                                    "sage_vault_toll_lore",
                                ],
                                "quest_flags_absent": [
                                    FLAG_VAULT_BRIEFED_BANDITS,
                                    "chapter_one_complete",
                                ],
                            },
                            resolution={"type": "engine_intent", "intent_kind": "travel"},
                            outcomes_summary=(
                                "Take the pit carving lore to Caldus — he teaches the Bell Chorus rhythm "
                                "(first Wisdom save DC 11)."
                            ),
                        )
                    )
                if (
                    "Still optional" in vault_pit_risk_summary(character)
                    or not chorus_prep_active(flags)
                ):
                    out.append(
                        interaction_to_dict(
                            interaction_id="pit.return_vault_after_toll_lore",
                            label="Return to the Vault for unfinished prep",
                            category="travel",
                            suggested_action_text="travel to The Vault of Echoes",
                            preconditions={
                                "not_in_combat": True,
                                "quest_flags_required": [
                                    "pit_toll_carving_studied",
                                    "sage_vault_toll_lore",
                                ],
                                "quest_flags_absent": ["chapter_one_complete"],
                            },
                            resolution={"type": "engine_intent", "intent_kind": "travel"},
                            outcomes_summary=(
                                "Toll lore warns of the Chorus — finish Echo, Detect Magic, chalk, "
                                "or Caldus coaching first."
                            ),
                        )
                    )
            if not flags.get("pit_rim_captive_echo_studied"):
                if flags.get("mc_freed_prisoner"):
                    out.append(
                        interaction_to_dict(
                            interaction_id="pit.inspect_scribe_chalk_rim",
                            label="Study the chalk scrapes on the rim",
                            category="inspect",
                            suggested_action_text="inspect the chalk scrapes on the pit rim",
                            preconditions={
                                "not_in_combat": True,
                                "quest_flags_required": ["mc_freed_prisoner", "vault_unlocked"],
                                "quest_flags_absent": [
                                    "pit_rim_captive_echo_studied",
                                    "chapter_one_complete",
                                ],
                            },
                            resolution={
                                "type": "handler",
                                "handler": "discoveries.try_pit_rim_captive_echo",
                            },
                            outcomes_summary=(
                                "Log the freed scribe's rim trail — last prep reminder before the Warden."
                            ),
                        )
                    )
                elif flags.get("mc_abandoned_prisoner"):
                    out.append(
                        interaction_to_dict(
                            interaction_id="pit.inspect_answering_chains",
                            label="Study the answering chains",
                            category="inspect",
                            suggested_action_text="inspect the answering chains from the vault",
                            preconditions={
                                "not_in_combat": True,
                                "quest_flags_required": ["mc_abandoned_prisoner", "vault_unlocked"],
                                "quest_flags_absent": [
                                    "pit_rim_captive_echo_studied",
                                    "chapter_one_complete",
                                ],
                            },
                            resolution={
                                "type": "handler",
                                "handler": "discoveries.try_pit_rim_captive_echo",
                            },
                            outcomes_summary=(
                                "Log the abandoned prisoner's answering toll — guilt cost before the fight."
                            ),
                        )
                    )
            elif (
                flags.get("pit_rim_captive_echo_studied")
                and flags.get("mc_freed_prisoner")
                and not flags.get("vault_scribe_chorus_tip")
                and not flags.get("vault_scribe_chalk_unreadable")
            ):
                out.append(
                    interaction_to_dict(
                        interaction_id="pit.return_vault_chalk_prep",
                        label="Return to the Vault for unread chalk",
                        category="travel",
                        suggested_action_text="travel to The Vault of Echoes",
                        preconditions={
                            "not_in_combat": True,
                            "quest_flags_required": [
                                "pit_rim_captive_echo_studied",
                                "mc_freed_prisoner",
                            ],
                            "quest_flags_absent": [
                                "vault_scribe_chorus_tip",
                                "vault_scribe_chalk_unreadable",
                                "chapter_one_complete",
                            ],
                        },
                        resolution={"type": "engine_intent", "intent_kind": "travel"},
                        outcomes_summary=(
                            "Rim chalk reminds you — scribe notes in the Vault may still soften the Pit."
                        ),
                    )
                )
            out.append(
                interaction_to_dict(
                    interaction_id="pit.attack_warden",
                    label="Face the Bell Warden",
                    category="combat",
                    suggested_action_text="attack the Bell Warden",
                    preconditions={
                        "quest_flags_required": ["vault_unlocked"],
                        "quest_flags_absent": ["chapter_one_complete"],
                        "min_level": 3,
                        "not_in_combat": True,
                    },
                    resolution={"type": "engine_intent", "intent_kind": "attack"},
                    outcomes_summary=vault_pit_risk_summary(character),
                )
            )
        if not flags.get("chapter_one_complete"):
            out.append(_survey_ix(loc, priority=5))

    else:
        out.append(_survey_ix(loc))

    from .green_hand_catalog import echo_residue_scene_interactions

    out.extend(echo_residue_scene_interactions(character))
    return _finalize_location_interactions(out, character)


def build_available_interactions(character: CharacterState) -> list[dict[str, Any]]:
    return filter_interactions(character, _raw_interactions_for_location(character))


def build_description_facts(character: CharacterState) -> list[str]:
    from app.engine.location_atmosphere import location_arrival_atmosphere

    loc = LOCATIONS.get(character.location)
    if not loc:
        return []
    # Lead with state-aware atmosphere so the scene never claims a dead captain still drills.
    facts = [location_arrival_atmosphere(character)]
    flags = character.quest_flags
    if character.location == VAULT and flags.get(VAULT_HAZARD_FLAG):
        facts.append("Falling stones have already shaken this stretch of the vault.")
        if (
            (character.character_class or "").casefold() == "fighter"
            and bool(getattr(character, "second_wind_available", False))
            and int(character.hp or 0) < int(character.max_hp or 0)
            and not character.in_combat
            and not flags.get("chapter_one_complete")
        ):
            facts.append(
                "You still have Second Wind — catch your breath here before the chains or the Pit."
            )
        if (
            (character.character_class or "").casefold() == "cleric"
            and int(character.hp or 0) < int(character.max_hp or 0)
            and int((character.spell_slots or {}).get(1, 0) or 0) > 0
            and any(
                (s or "").casefold() == "cure wounds"
                for s in (*(character.known_spells or []), *(character.prepared_spells or []))
            )
            and not character.in_combat
            and not flags.get("chapter_one_complete")
        ):
            facts.append(
                "Cure Wounds is prepared — mend the falling-stone wounds before the chains or the Pit."
            )
        if (
            (character.character_class or "").casefold() == "wizard"
            and not bool(getattr(character, "mage_armor_active", False))
            and int((character.spell_slots or {}).get(1, 0) or 0) > 0
            and any(
                (s or "").casefold() == "mage armor"
                for s in (*(character.known_spells or []), *(character.prepared_spells or []))
            )
            and not character.in_combat
            and not flags.get("chapter_one_complete")
        ):
            facts.append(
                "Mage Armor can still harden your defenses before the chains or the Pit."
            )
        if (
            (character.character_class or "").casefold() == "rogue"
            and int(character.hp or 0) < int(character.max_hp or 0)
            and not character.in_combat
            and not flags.get("chapter_one_complete")
        ):
            from app.engine.class_hit_dice import hit_dice_remaining
            from app.engine.economy_balance import short_rest_allowed

            if short_rest_allowed(character) and hit_dice_remaining(character) > 0:
                facts.append(
                    "A short rest still lets you spend a Hit Die here before the chains or the Pit."
                )
    if character.location == CELLAR:
        slug = location_slug(CELLAR)
        if flags.get("cellar_panel_opened"):
            facts.append("A stone panel stands open along the cellar wall.")
        elif flags.get("cellar_panel_marked") or flags.get(clue_flag(slug)):
            facts.append("Scratches ring a heavy stone panel set into the wall.")
        else:
            facts.append(
                "A heavy stone panel sits sealed in the wall — cold draft and faint scratches mark the crack."
            )
        # Opening identity: class shapes how the sealed panel reads before the shrine quest opens.
        if not flags.get("bell_quest_accepted") and not flags.get("chapter_one_complete"):
            klass = (character.character_class or "").casefold()
            if klass == "fighter":
                facts.append(
                    "As a Fighter, force stuck panels and meet threats with steel — "
                    "Strength and your blade matter here."
                )
            elif klass == "rogue":
                facts.append(
                    "As a Rogue, try stealth, careful searches, and thieves' tools — "
                    "Dexterity opens what force would break."
                )
            elif klass == "cleric":
                facts.append(
                    "As a Cleric, Guidance and sacred insight steady hard checks — "
                    "Wisdom and your faith shape this cellar."
                )
            elif klass == "wizard":
                facts.append(
                    "As a Wizard, Mage Hand and cantrips reach what hands cannot — "
                    "Intelligence and prepared spells matter here."
                )
    elif character.location == CORRIDOR:
        if flags.get("chapter_one_complete"):
            # Lead with the post-chapter consequence — collapsed Play only surfaces the first extra fact.
            if flags.get("caldus_warden_victory_reported"):
                facts.append(
                    "Mara already heard the shrine bells quiet — she knows Caldus was told the Warden fell."
                )
            else:
                facts.append(
                    "Mara feels the Vault's silence — she expects you to tell Caldus how the Warden fell."
                )
            if flags.get("mc_freed_prisoner"):
                facts.append(
                    "She heard a freed Vault scribe fled these tunnels — mercy that still ripples here."
                )
            elif flags.get("mc_abandoned_prisoner"):
                if flags.get("corridor_answering_echo_studied"):
                    facts.append(
                        "She heard you study the answering scrapes — ask her, return to the Vault, "
                        "or face Nib's abandon heat while those chains still answer."
                    )
                else:
                    facts.append(
                        "She heard chains still hang in the Vault — the corridor remembers abandoned prisoners."
                    )
            else:
                facts.append("Mara keeps a lantern moving along the flooded stones.")
            # Bandit moral path is independent of captive fate (matches Nib/Caldus stacking).
            if flags.get("mc_helped_bandit"):
                if flags.get("mc_bandit_slip_pressed"):
                    facts.append(
                        "Mara heard camp mercy and the green-hand slip pressed on Nib — both still echo here."
                    )
                else:
                    facts.append(
                        "Mara heard you spared a wounded bandit — mercy that still cools the market."
                    )
            elif flags.get("mc_refused_bandit"):
                if flags.get("mc_bandit_refuse_iou_collected"):
                    facts.append(
                        "Mara heard Nib paid hush gold for the bloodstained IOU after hard justice at camp."
                    )
                else:
                    facts.append(
                        "Mara heard you refused a wounded bandit — hard justice still trails toward Nib."
                    )
            if flags.get(FLAG_WARDEN_BELL_WEAKNESS):
                facts.append(
                    "Mara still hears how Vault bells answered your Echo shard — that spent insight edged the first Warden strike."
                )
        else:
            facts.append("Mara keeps a lantern moving along the flooded stones.")
            # Mid-chapter moral memory — same axes as coda, before chapter_one_complete.
            if (
                flags.get(FLAG_VAULT_BRIEFED_BANDITS)
                and not flags.get(FLAG_VAULT_BRIEFED_BANDITS_SPENT)
            ):
                facts.append(
                    "Mara caught Caldus's Bell Chorus tip on you — press the Vault while that "
                    "easier first Wisdom save still holds."
                )
            if flags.get("mc_freed_prisoner"):
                facts.append(
                    "Mara saw a freed vault scribe dash past with chalk on their sleeves — "
                    "marks still lead back toward the Vault."
                )
            elif flags.get("mc_abandoned_prisoner"):
                if flags.get("corridor_answering_echo_studied"):
                    facts.append(
                        "You already studied the answering scrapes — ask Mara, return to the Vault, "
                        "or face Nib's abandon heat while those chains still answer."
                    )
                else:
                    facts.append(
                        "Mara hears answering chain scrapes from the Vault when bells stir — "
                        "study those scrapes before the Pit if guilt will not wait."
                    )
            if flags.get("mc_helped_bandit"):
                if flags.get("mc_bandit_slip_pressed"):
                    facts.append(
                        "Mara heard camp mercy and the green-hand slip pressed on Nib — both still echo here."
                    )
                elif flags.get("mc_bandit_runner_cache_found"):
                    facts.append(
                        "Mara heard you lifted a packing slip from Nib's fence — press it on him via the "
                        "shrine road before that proof cools."
                    )
                else:
                    facts.append(
                        "Mara heard you spared a wounded bandit — the shrine road still leads to his "
                        "fence-board tip behind Nib's stall."
                    )
            elif flags.get("mc_refused_bandit"):
                if flags.get("mc_bandit_refuse_iou_collected"):
                    facts.append(
                        "Mara heard Nib paid hush gold for the bloodstained IOU after hard justice at camp."
                    )
                elif flags.get("mc_bandit_refuse_scrap_taken"):
                    facts.append(
                        "Mara heard you carry a bloodstained IOU — the shrine road still leads to Nib's "
                        "hush gold."
                    )
                else:
                    facts.append(
                        "Mara heard you refused a wounded bandit — hard justice still trails toward Nib."
                    )
            if flags.get(FLAG_WARDEN_BELL_WEAKNESS) and not flags.get(FLAG_WARDEN_WEAKNESS_SPENT):
                facts.append(
                    "Mara can feel an Echo bell flaw still on you — press the Vault before that "
                    "first-strike advantage cools."
                )
            elif flags.get(FLAG_WARDEN_BELL_WEAKNESS):
                facts.append(
                    "Mara can feel a spent Echo tone on you — Vault bells already answered that shard before the Pit."
                )
            if (
                flags.get("mc_respected_altar")
                and not flags.get("mc_altar_favor_claimed")
            ):
                facts.append(
                    "Mara heard Caldus trusts the untouched offering — pilgrim charity still waits at Nib's "
                    "if you take the shrine road."
                )
            elif (
                flags.get("mc_took_altar_gold")
                and not flags.get("mc_altar_coins_washed")
            ):
                facts.append(
                    "Mara smells pilgrim-marked coin on you — wash it at Nib's via the shrine road before "
                    "market heat rises."
                )
        if flags.get(track_flag(location_slug(CORRIDOR))):
            facts.append(
                "Wet footprints you already studied still climb toward the shrine doors — "
                "ask Mara about them, or follow the trail under the light."
            )
        if (
            flags.get("disc_clue_sunken_corridor")
            and not flags.get("corridor_brass_moon_pressed_on_nib")
            and not flags.get("chapter_one_complete")
        ):
            facts.append(
                "The broken-moon brass token you logged still points at Nib's fence stalls — "
                "ask Mara about the stamp, or follow the mark to the Goblin Market."
            )
        elif flags.get("corridor_brass_moon_pressed_on_nib") and not flags.get("chapter_one_complete"):
            facts.append(
                "Nib already flinched at the broken-moon brass token you pressed on his counter."
            )
        if flags.get(FLAG_STALKER_TRAIL_FOUND):
            facts.append("You marked the flooded stalker's trail racing toward the shrine.")
        elif flags.get("corridor_stalker_spooked") or flags.get("_corridor_stalker_spook_consumed"):
            facts.append("The flooded stalker already rattled you once in this corridor.")
        if river_crossing_complete(flags):
            facts.append(
                "Mara knows the Underground River crossing is open — the waterway warning is answered."
            )
        elif flags.get("mara_warned") or flags.get("heard_waterway_danger"):
            facts.append(
                "Something dangerous follows the waterway toward the Underground River."
            )
            if flags.get(FLAG_RIVER_CHAIN_SLIPPED) or flags.get("river_acrobatics_slipped"):
                facts.append("The ferry already fought you once — Mara is waiting for news.")
    elif character.location == SHRINE:
        if flags.get("bell_quest_complete"):
            facts.append("Caldus tends the shrine with guarded relief after the bell's return.")
        elif flags.get("bell_quest_accepted"):
            facts.append("Caldus watches the road toward the Goblin Market.")
        if (
            (flags.get(track_flag(location_slug(CORRIDOR))) or flags.get("shrine_trail_noted"))
            and not flags.get("chapter_one_complete")
        ):
            facts.append(
                "Damp footprints from the Sunken Corridor still mark your arrival — Caldus noticed the trail."
            )
        if (
            flags.get("vault_unlocked")
            and not flags.get("chapter_one_complete")
            and not flags.get(FLAG_VAULT_BRIEFED_BANDITS)
        ):
            facts.append(
                "The Vault of Echoes stands open — descend from the shrine "
                "(or through the Sunken Corridor) before the Bell Warden's Pit."
            )
        if flags.get("mc_respected_altar"):
            if flags.get("caldus_warden_victory_reported"):
                facts.append(
                    "Caldus thanked you again for leaving the altar offering untouched through the chapter's end."
                )
            elif flags.get("chapter_one_complete"):
                facts.append(
                    "Your respect for the altar still steadies the shrine as Caldus waits for your Warden report."
                )
            elif flags.get("mc_altar_favor_claimed"):
                facts.append(
                    "Caldus knows Nib already paid pilgrim charity for the offering you left untouched."
                )
            else:
                facts.append(
                    "Leaving the pilgrims' offering untouched earns Caldus's trust — "
                    "claim pilgrim charity at Nib's market stall."
                )
        elif flags.get("mc_took_altar_gold"):
            if flags.get("caldus_warden_victory_reported"):
                facts.append(
                    "Caldus still feels the colder offering bowl even after hearing the Warden fell."
                )
            elif flags.get("chapter_one_complete"):
                facts.append(
                    "The lighter altar still troubles Caldus while he waits to hear how the Warden fell."
                )
            elif flags.get("mc_altar_coins_washed"):
                facts.append(
                    "Caldus still feels the lighter altar, though Nib washed the pilgrim marks from your coin."
                )
            else:
                facts.append(
                    "Pilgrim-marked coin from the cracked altar will draw heat at Nib's stall until washed."
                )
        if flags.get("mc_helped_bandit"):
            if flags.get("caldus_warden_victory_reported"):
                facts.append(
                    "Caldus weighed your mercy toward the wounded bandit when you told him the Warden fell."
                )
            elif flags.get("chapter_one_complete"):
                facts.append(
                    "Caldus still waits to weigh your bandit-camp mercy against the Warden's fall."
                )
            else:
                facts.append(
                    "Caldus has heard that you spared a wounded bandit — mercy that will sour Nib's prices at the market."
                )
            if flags.get("mc_bandit_slip_pressed") and not flags.get("chapter_one_complete"):
                facts.append(
                    "Caldus nods at the green hand proof you wrung from Nib with the runner's packing slip."
                )
            elif flags.get("mc_bandit_runner_cache_found") and not flags.get("chapter_one_complete"):
                facts.append(
                    "Caldus expects you to press Nib with the runner's packing slip before the rumor cools."
                )
        elif flags.get("mc_refused_bandit"):
            if flags.get("caldus_warden_victory_reported"):
                if flags.get("mc_bandit_refuse_iou_collected"):
                    facts.append(
                        "Caldus weighed Nib's hush gold for the IOU after you refused the wounded runner — "
                        "hard justice with a paper trail."
                    )
                else:
                    facts.append(
                        "Caldus weighed your hard justice toward the wounded bandit when you reported the Warden's fall."
                    )
            elif flags.get("chapter_one_complete"):
                facts.append(
                    "Caldus still waits to weigh your bandit-camp hard justice against the Warden's fall."
                )
            else:
                facts.append(
                    "Caldus has heard you refused a wounded bandit — hard justice that still left a debt trail to Nib."
                )
            if flags.get("mc_bandit_refuse_iou_collected") and not flags.get(
                "caldus_warden_victory_reported"
            ):
                facts.append(
                    "Word reached him that Nib paid hush gold for a bloodstained IOU from that refusal."
                )
        if flags.get("mc_freed_prisoner") and flags.get("caldus_warden_victory_reported"):
            facts.append(
                "Caldus praised freeing the Vault scribe — mercy that blunted the Warden's first reaction."
            )
        elif flags.get("mc_abandoned_prisoner") and flags.get("caldus_warden_victory_reported"):
            facts.append(
                "Caldus noted you left the Vault prisoner chained — guilt that still stains that stone."
            )
        elif (
            flags.get("mc_abandoned_prisoner")
            and flags.get("corridor_answering_echo_studied")
            and not flags.get("chapter_one_complete")
        ):
            facts.append(
                "Caldus already heard you studied the answering scrapes — "
                "return to the Vault or face Nib's abandon heat before the Pit."
            )
        if (
            flags.get("disc_clue_vault_of_echoes")
            and not flags.get("bell_quest_complete")
            and not flags.get("chapter_one_complete")
        ):
            if flags.get("bell_acquired") or flags.get("bell_found"):
                facts.append(
                    "Caldus awaits the stolen brass you carry — the vault shrine tag already charged return."
                )
            elif flags.get("bell_quest_accepted"):
                facts.append(
                    "The vault tag charge is accepted — follow it to Nib at the Goblin Market for the stolen bell."
                )
            else:
                facts.append(
                    "Caldus heard you studied the vault shrine tag — ask him about it to accept "
                    "'return what was stolen' as the shrine charge."
                )
        if (
            flags.get("crypt_relic_claimed")
            and any(i.casefold() == "echo shard" for i in character.inventory)
            and not flags.get(FLAG_WARDEN_BELL_WEAKNESS)
            and not flags.get("chapter_one_complete")
        ):
            facts.append(
                "Caldus senses the crypt Echo shard you claimed — take it to the Vault bells before the Pit."
            )
        if flags.get(FLAG_WARDEN_BELL_WEAKNESS) and flags.get("caldus_warden_victory_reported"):
            facts.append(
                "Caldus heard the Vault bells answer your Echo shard — that spent insight edged the first Warden strike."
            )
        elif flags.get(FLAG_WARDEN_BELL_WEAKNESS) and not flags.get("chapter_one_complete"):
            facts.append(
                "Caldus can sense you already mapped a Vault-bell flaw with an Echo shard — use it on the first strike."
            )
        if flags.get(FLAG_VAULT_BRIEFED_BANDITS):
            facts.append(
                "Caldus keeps the bandit ledger nearby — he has already coached you on resisting the Bell Chorus."
            )
            if not flags.get("chapter_one_complete"):
                facts.append(
                    "The Vault still offers optional Echo-shard and captive choices before the Bell Warden's Pit."
                )
        if flags.get("chapter_one_complete") and not flags.get("caldus_warden_victory_reported"):
            facts.append("Caldus waits to hear how the Bell Warden fell — and what still stirs below.")
        elif flags.get("caldus_warden_victory_reported"):
            if flags.get("green_hand_quest_complete"):
                facts.append(
                    "Caldus already heard your news — and that you silenced the Green Hand's false tolls."
                )
            elif flags.get("green_hand_quest_accepted"):
                facts.append(
                    "Caldus already heard your news — the Moonbroken Landing still waits beyond the market."
                )
            else:
                facts.append(
                    "Caldus already heard your news — ask him about the Green Hand tolls at the Moonbroken Landing."
                )
        if (
            flags.get("bell_market_rumor")
            and not flags.get("bell_quest_accepted")
            and not flags.get("chapter_one_complete")
        ):
            facts.append(
                "Market brass gossip reached you without shrine trust — ask Caldus to sanction the recovery "
                "before Nib's potion heat cools."
            )
        if (
            flags.get("disc_clue_sunken_corridor")
            and not flags.get("corridor_brass_moon_pressed_on_nib")
            and not flags.get("chapter_one_complete")
        ):
            facts.append(
                "Caldus notices the broken-moon brass token from the corridor silt — "
                "a Goblin Market fence stamp; press Nib with it or ask him to sanction the hunt."
            )
        elif flags.get("corridor_brass_moon_pressed_on_nib") and not flags.get("chapter_one_complete"):
            facts.append(
                "Caldus heard you pressed Nib with the broken-moon brass token — the fence admission stuck."
            )
        if (
            (flags.get("pit_toll_carving_studied") or flags.get("sage_vault_toll_lore"))
            and not flags.get("chapter_one_complete")
        ):
            if flags.get(FLAG_VAULT_BRIEFED_BANDITS) and not flags.get(
                FLAG_VAULT_BRIEFED_BANDITS_SPENT
            ):
                facts.append(
                    "Caldus already taught you the Bell Chorus rhythm from the Warden's toll lore — "
                    "first Wisdom save DC 11."
                )
            elif not flags.get(FLAG_VAULT_BRIEFED_BANDITS):
                facts.append(
                    "Caldus knows you learned the Warden's toll lore — ask him about the Warden's tolls "
                    "to learn the Bell Chorus rhythm before you strike."
                )
            else:
                facts.append(
                    "Caldus knows you learned the Warden's toll lore — the Bell Chorus already tested that tip."
                )
        if (
            (flags.get("crypt_sarcophagus_inspected") or flags.get("disc_clue_forgotten_crypt"))
            and not flags.get("crypt_relic_claimed")
            and not flags.get("chapter_one_complete")
        ):
            facts.append(
                "Caldus heard you found claw marks under the crypt sarcophagus lid — "
                "finish the wards and bring any Echo shard to the Vault bells."
            )
        if (
            flags.get("bandit_shrine_evidence")
            and flags.get("bell_quest_complete")
            and (flags.get("vault_hint_given") or flags.get("vault_unlocked"))
            and not flags.get(FLAG_VAULT_BRIEFED_BANDITS)
            and not flags.get("chapter_one_complete")
            and any(item.casefold() == "shrine goods ledger" for item in (character.inventory or []))
        ):
            facts.append(
                "The Shrine goods ledger still waits for Caldus — show it to him for Bell Chorus preparation."
            )
        if flags.get("echo_ward_complete"):
            inv_folded = {str(item).casefold() for item in (character.inventory or [])}
            if flags.get("echo_ward_bound"):
                if flags.get("echo_charm_shrine_blessing"):
                    if not flags.get("soft_ledger_pilgrim_door"):
                        facts.append(
                            "Caldus sealed your Echo warning charm into a pilgrim blessing — "
                            "on Play, carry the hush-sign to the Soft Ledger when brass rumors run hot."
                        )
                    elif not flags.get("mara_pilgrim_pier_tip"):
                        facts.append(
                            "Your shrine blessing still rides the Soft Ledger hush-mark — "
                            "ask Mara in the Sunken Corridor about the pilgrim pier ferry tip."
                        )
                elif "echo warning charm" in inv_folded:
                    facts.append(
                        "On Play, present the Echo warning charm to Caldus — "
                        "binding left pilgrims a warning hum he can still shape into mercy."
                    )
                else:
                    facts.append(
                        "Talk to Caldus about the Echo Ward you bound — "
                        "the returned bell still carries the warning mercy spared."
                    )
            elif flags.get("echo_ward_silenced"):
                if flags.get("muted_brass_dust_spent") or flags.get("muted_brass_stealth_ready"):
                    facts.append(
                        "Caldus tends the shrine in a hollow quiet — "
                        "you erased the crypt warning and already spent muted brass dust downstream."
                    )
                elif "muted brass dust" in inv_folded:
                    facts.append(
                        "The shrine feels emptier after you silenced the Echo Ward — "
                        "talk to Caldus, then use muted brass dust before the next Stealth beat that cannot echo."
                    )
                else:
                    facts.append(
                        "Caldus mourns the warning you silenced in the crypt — "
                        "the haunt is gone, and he will not pretend the cost was nothing."
                    )
            elif flags.get("echo_ward_fought"):
                if flags.get("muted_brass_dust_spent") or flags.get("muted_brass_stealth_ready"):
                    facts.append(
                        "Caldus traces steel's nick on the returned bell — "
                        "you ended the Echo Ward in combat and already spent muted brass dust on a quiet crossing."
                    )
                elif "muted brass dust" in inv_folded:
                    facts.append(
                        "Caldus heard steel ended the Echo Ward — talk to him at the altar, "
                        "then spend muted brass dust before the next watchful door."
                    )
                else:
                    facts.append(
                        "Caldus rubs a gouge on the returned bell — "
                        "the haunt fell to steel, and pilgrims lost the warning bind would have preserved."
                    )
        slug = location_slug(SHRINE)
        if flags.get("green_hand_lore"):
            if flags.get("green_hand_pressed_on_nib") and not flags.get("chapter_one_complete"):
                facts.append(
                    "You know the green hand brand — and Nib already admitted it brands crates bound for his stalls."
                )
            elif not flags.get("green_hand_pressed_on_nib") and not flags.get("chapter_one_complete"):
                facts.append(
                    "You know the green hand brand: Goblin Market fence mark for stolen shrine brass — "
                    "take it to Nib before the mark cools."
                )
            else:
                facts.append(
                    "You know the green hand brand: Goblin Market fence mark for stolen shrine brass."
                )
        elif flags.get(clue_flag(slug)):
            if flags.get("green_hand_smudged"):
                facts.append(
                    "Your map fragment's green hand is smudged — Caldus can still finish naming the brand."
                )
            else:
                facts.append(
                    "A map fragment marked with a green hand waits to be read — ask Caldus, or study it."
                )
    elif character.location == MARKET:
        if flags.get("bell_market_rumor") and not (
            flags.get("bell_acquired") or flags.get("bell_quest_complete")
        ):
            if not flags.get("bell_quest_accepted"):
                from app.engine.economy_balance import (
                    MARKET_BRASS_RUMOR_SURCHARGE_GP,
                    healing_potion_price_gp,
                )

                price = healing_potion_price_gp(flags)
                facts.append(
                    f"Unsanctioned stall gossip heats Nib's potions to {price} gp "
                    f"(+{MARKET_BRASS_RUMOR_SURCHARGE_GP} gp) — take the brass rumor to Caldus for sanction."
                )
            else:
                facts.append("Gossip still circles the stolen shrine brass.")
        if (
            flags.get("bell_quest_accepted")
            and not flags.get("bell_acquired")
            and not flags.get("bell_found")
            and not flags.get("bell_quest_complete")
        ):
            failed = flags.get(FLAG_NIB_BELL_PERSUASION_FAILED)
            remaining = []
            if not failed:
                remaining.append("reason")
            if not flags.get(FLAG_NIB_BELL_DECEPTION_USED):
                remaining.append("bluff")
            if not flags.get(FLAG_NIB_BELL_INTIMIDATION_USED):
                remaining.append("threaten")
            approaches = ", ".join(remaining) if remaining else "show proof"
            facts.append(
                f"Choose how to approach Nib: {approaches}. A failed approach is spent; "
                "a bluff or threat ends any later ledger bargain."
            )
            if (
                flags.get("bandit_shrine_evidence")
                and not flags.get("nib_ledger_bargain_resolved")
                and any(item.casefold() == "shrine goods ledger" for item in (character.inventory or []))
            ):
                facts.append(
                    "Trade the Shrine goods ledger for the bell to skip a roll; Caldus then cannot study it to prepare for the Bell Chorus."
                )
        elif (
            (flags.get("bell_acquired") or flags.get("bell_found"))
            and not flags.get("bell_quest_complete")
            and any(item.casefold() == "shrine bell" for item in (character.inventory or []))
        ):
            facts.append(
                "The shrine bell is in your pack — return it to Caldus at the Shrine of the Forgotten."
            )
        if (
            flags.get("mc_respected_altar")
            and not flags.get("mc_altar_favor_claimed")
            and not flags.get("chapter_one_complete")
        ):
            facts.append(
                "Caldus's trust for leaving the altar offering can buy pilgrim charity at Nib's stall — claim it."
            )
        elif flags.get("mc_altar_favor_claimed") and not flags.get("chapter_one_complete"):
            facts.append("Nib already paid pilgrim charity for the shrine offering you left untouched.")
        if (
            flags.get("mc_took_altar_gold")
            and not flags.get("mc_altar_coins_washed")
            and not flags.get("chapter_one_complete")
        ):
            facts.append(
                "Pilgrim-marked coins from the cracked altar draw eyes here — pay Nib to wash them or potions cost more."
            )
        elif flags.get("mc_altar_coins_washed") and not flags.get("chapter_one_complete"):
            facts.append("Nib already washed the pilgrim marks from your altar coins; the surcharge is gone.")
        if (
            flags.get("bandit_bounty_pressed_on_nib")
            and not flags.get("chapter_one_complete")
        ):
            facts.append(
                "Nib already admitted the Bandit Camp bounty names his stalls as a shrine-goods fence."
            )
        elif (
            flags.get("bandit_bounty_read")
            and not flags.get("bandit_bounty_pressed_on_nib")
            and not flags.get("chapter_one_complete")
        ):
            facts.append(
                "A singed Bandit Camp bounty still points at Nib — confront him with it before the notice cools."
            )
        if (
            flags.get("corridor_brass_moon_pressed_on_nib")
            and not flags.get("chapter_one_complete")
        ):
            facts.append(
                "Nib already admitted the broken-moon brass token marks his shrine-goods fence route."
            )
        elif (
            flags.get("disc_clue_sunken_corridor")
            and not flags.get("corridor_brass_moon_pressed_on_nib")
            and not flags.get("chapter_one_complete")
        ):
            facts.append(
                "A broken-moon brass token from the corridor silt still points at Nib — "
                "confront him with it before the stamp cools."
            )
        if (
            flags.get("green_hand_pressed_on_nib")
            and not flags.get("chapter_one_complete")
        ):
            facts.append(
                "Nib already admitted the green hand brands crates of stolen shrine brass bound for his stalls."
            )
        elif (
            flags.get("green_hand_lore")
            and not flags.get("green_hand_pressed_on_nib")
            and not flags.get("chapter_one_complete")
        ):
            facts.append(
                "The green hand fence brand still points at Nib — confront him with it before the mark cools."
            )
        if flags.get("mc_helped_bandit") and not flags.get("chapter_one_complete"):
            facts.append(
                "Word of your mercy at the bandit camp reached Nib — healing potions cost more while that rumor lives."
            )
            if flags.get("mc_bandit_slip_pressed"):
                facts.append(
                    "Nib already admitted the green hand after you showed the runner's packing slip."
                )
            elif flags.get("mc_bandit_runner_cache_found"):
                facts.append(
                    "A runner's packing slip from the loose fence board still waits to be shown to Nib."
                )
            else:
                facts.append(
                    "The wounded runner's tip marks a loose fence board behind Nib's stall — search it before the trail cools."
                )
        elif flags.get("mc_refused_bandit") and not flags.get("chapter_one_complete"):
            if flags.get("mc_bandit_refuse_iou_collected"):
                facts.append(
                    "Nib already paid hush gold for the bloodstained IOU from the bandit you refused."
                )
            elif flags.get("mc_bandit_refuse_scrap_taken"):
                facts.append(
                    "A bloodstained IOU from the refused bandit still burns a hole toward Nib's stall."
                )
            else:
                facts.append(
                    "Hard justice at the bandit camp left a colder market — a scrap may still name Nib."
                )
        from app.engine.economy_balance import (
            VAULT_ABANDON_HEAT_SURCHARGE_GP,
            VAULT_SCRIBE_MERCY_DISCOUNT_GP,
            vault_abandon_heat_active,
            vault_scribe_mercy_active,
        )

        if vault_scribe_mercy_active(flags):
            facts.append(
                f"Word of the quiet vault free softens Nib — healing potions are "
                f"{VAULT_SCRIBE_MERCY_DISCOUNT_GP} gp cheaper until the chapter ends."
            )
        elif flags.get("mc_freed_prisoner_noisy") and not flags.get("chapter_one_complete"):
            facts.append(
                "Nib heard the vault ring when you yanked the scribe free — that noisy free buys no mercy price."
            )
        elif vault_abandon_heat_active(flags):
            if flags.get("corridor_answering_echo_studied"):
                facts.append(
                    f"You logged the answering scrapes — Nib still heats potions by "
                    f"{VAULT_ABANDON_HEAT_SURCHARGE_GP} gp while those chains answer."
                )
            else:
                facts.append(
                    f"Answering vault chains heat Nib's stall — healing potions cost "
                    f"{VAULT_ABANDON_HEAT_SURCHARGE_GP} gp more while those scrapes travel."
                )
        from app.engine.economy_balance import (
            WATERWAY_SAFE_ROUTE_DISCOUNT_GP,
            waterway_safe_route_active,
        )

        if waterway_safe_route_active(flags):
            facts.append(
                f"Mara's secured ferry softens Nib — healing potions are "
                f"{WATERWAY_SAFE_ROUTE_DISCOUNT_GP} gp cheaper while that safer route holds."
            )
        if flags.get("nib_ledger_bargain_gold"):
            facts.append("Nib already paid you for silence about the bandit ledger — the stall feels colder toward you.")
        elif flags.get("nib_ledger_bargain_discount"):
            if flags.get("nib_ledger_discount_consumed") or not flags.get("nib_ledger_discount_available"):
                facts.append(
                    "Nib already honored your one-time potion discount after the ledger confrontation."
                )
            else:
                facts.append("Nib owes you a one-time markdown on a healing potion after the ledger confrontation.")
        elif flags.get("nib_ledger_bargain_resolved") and not flags.get("nib_ledger_bargain_gold"):
            facts.append("Nib already honored your one-time potion discount after the ledger confrontation.")
        elif flags.get("bandit_shrine_evidence"):
            facts.append("You carry proof that shrine goods moved through this market.")
        if (
            flags.get("bandit_shrine_evidence")
            and not flags.get("vault_briefed_bandits")
            and any(item.casefold() == "shrine goods ledger" for item in character.inventory)
        ):
            facts.append(
                "The Shrine goods ledger still waits for Caldus at the Shrine of the Forgotten."
            )
        if flags.get("chapter_one_complete"):
            if flags.get("caldus_warden_victory_reported"):
                if flags.get("green_hand_quest_complete"):
                    facts.append(
                        "Nib already heard that Caldus knows the Warden fell — "
                        "and that the Moonbroken Landing toll went quiet."
                    )
                else:
                    facts.append(
                        "Nib already heard that Caldus knows the Bell Warden fell — "
                        "false Green Hand tolls still ring past his stalls at the Moonbroken Landing."
                    )
            else:
                facts.append(
                    "Nib keeps glancing toward the shrine — Caldus still waits to hear how the Bell Warden fell."
                )
            # Stack independent moral axes (prisoner ≠ bandit) — same contract as Nib talk coda.
            if flags.get("mc_freed_prisoner"):
                facts.append(
                    "Market gossip says a freed vault scribe fled past Nib's stalls — he hates witnesses."
                )
            elif flags.get("mc_abandoned_prisoner"):
                facts.append(
                    "Nib shrugs at vault-chain rumors: abandoned prisoners are not his brass."
                )
            if flags.get("mc_helped_bandit"):
                if flags.get("mc_bandit_slip_pressed"):
                    facts.append(
                        "Nib still remembers the green-hand proof after camp mercy, "
                        "though potion surcharges ended with the chapter."
                    )
                else:
                    facts.append(
                        "Nib still remembers the camp mercy rumor, though potion surcharges ended with the chapter."
                    )
            elif flags.get("mc_refused_bandit"):
                if flags.get("mc_bandit_refuse_iou_collected"):
                    facts.append(
                        "Nib still flinches at the hush gold he paid for the bloodstained IOU — "
                        "the chapter ending did not buy him peace."
                    )
                else:
                    facts.append(
                        "Hard justice from the bandit camp still cools Nib's greeting after the Warden fell."
                    )
        elif flags.get("caldus_warden_victory_reported"):
            facts.append(
                "Caldus already heard your news — ask him about the Green Hand tolls at the Moonbroken Landing."
            )
    elif character.location == BANDIT_CAMP:
        if flags.get("chapter_one_complete"):
            if flags.get("mc_helped_bandit"):
                facts.append(
                    "The wounded bandit you helped is long gone — camp mercy still echoes here after the Warden fell."
                )
                if flags.get("mc_bandit_slip_pressed"):
                    facts.append(
                        "The green-hand packing slip already forced Nib's admission; this yard has nothing left to give."
                    )
                elif flags.get("mc_bandit_runner_cache_found"):
                    facts.append(
                        "You already pulled the runner's packing slip from Nib's fence board — the tip from this camp is spent."
                    )
            elif flags.get("mc_refused_bandit"):
                facts.append(
                    "Hard justice left this corner empty — the refused runner's trail cooled when the chapter ended."
                )
                if flags.get("mc_bandit_refuse_iou_collected"):
                    facts.append(
                        "Nib already paid hush gold for the bloodstained IOU you took from this camp."
                    )
                elif flags.get("mc_bandit_refuse_scrap_taken"):
                    facts.append(
                        "You already lifted the bloodstained IOU; only ash marks where the scrap lay."
                    )
            if flags.get("bandit_shrine_evidence"):
                facts.append(
                    "The shrine goods ledger left this yard for the market and Caldus — the Warden's silence closes the trail."
                )
            if flags.get("caldus_warden_victory_reported"):
                facts.append(
                    "Word of the Bell Warden's fall reached even these abandoned cookfires."
                )
            else:
                facts.append(
                    "Caldus at the shrine still waits to hear how the Bell Warden fell."
                )
        else:
            if flags.get("mc_helped_bandit"):
                facts.append(
                    "The wounded bandit you helped is gone — he tipped you to a loose fence board behind Nib's stall."
                )
            elif flags.get("mc_refused_bandit"):
                if flags.get("mc_bandit_refuse_scrap_taken"):
                    facts.append(
                        "The corner where you refused the wounded bandit is empty — you already took the bloodstained IOU."
                    )
                else:
                    facts.append(
                        "The wounded bandit you refused left a bloodstained scrap here — search it before the camp clears it away."
                    )
                if flags.get("bandit_camp_alerted"):
                    facts.append("His dying shout put the camp on alert.")
            if flags.get("bandit_shrine_evidence"):
                facts.append("A return path to the Goblin Market is open if you mean to press Nib — or Caldus — with the ledger.")
                if not flags.get("bandit_captain_stash_looted") and not flags.get("chapter_one_complete"):
                    facts.append(
                        "The emptied yard still hides the captain's abandoned stash — search it before you leave for good."
                    )
                elif flags.get("bandit_captain_chorus_tip") and not flags.get(
                    "bandit_captain_chorus_tip_spent"
                ):
                    facts.append(
                        "You already took the captain's Chorus scrap — it still softens the first pit Wisdom save."
                    )
            elif flags.get("bandit_camp_alerted"):
                facts.append("Soft approaches here are harder while the camp stays on alert.")
    elif character.location == RIVER:
        if flags.get("mara_warned") or flags.get("heard_waterway_danger"):
            if river_crossing_complete(flags):
                facts.append(
                    "Mara's waterway warning brought you here — the crossing itself is already open."
                )
            else:
                facts.append(
                    "Mara's warning still hangs in the damp air: something tracks this flooded path."
                )
        if flags.get(FLAG_RIVER_CHAIN_SECURED):
            facts.append("The ferry chain is lashed to the stone despite the current.")
        elif flags.get("river_shard_parted"):
            facts.append("An Echo shard's silence still lingers over the parted current.")
        elif flags.get("river_acrobatics_crossed"):
            facts.append("You already balanced across these slick ferry links.")
        elif flags.get(FLAG_RIVER_CHAIN_SLIPPED) or flags.get("river_acrobatics_slipped"):
            facts.append("The wet chain fought you once — another approach may still work.")
        elif flags.get(clue_flag(location_slug(RIVER))):
            facts.append("A broken ferry chain drags in the black water.")
    elif character.location == PIT:
        if flags.get("chapter_one_complete"):
            facts.append("The Bell Warden's silence marks the end of this chapter.")
        else:
            facts.append("Shackled bells rattle on rusted chains across the pit.")
            if _underleveled_for_warden(character):
                facts.append(
                    "The Warden stirs, but you are not ready to face it (need level 3). "
                    "Study the rim or leave for the crypt relic, bandit camp, or vault fights."
                )
            if flags.get("pit_toll_carving_studied") or flags.get("sage_vault_toll_lore"):
                facts.append(
                    "The wall carving still warns: the Warden keeps tolls even in death — "
                    "brace a Wisdom save when the Bell Chorus rings at half strength."
                )
            elif not flags.get("chapter_one_complete") and character.level >= 3:
                facts.append(
                    "A weathered carving on the pit wall waits to be read — "
                    "it may name the Warden's toll before you strike."
                )
            elif not flags.get("chapter_one_complete") and character.level < 3:
                facts.append(
                    "A weathered carving on the pit wall waits to be read — "
                    "it may name the Warden's toll before you are strong enough to strike."
                )
            # Captive fate must be readable here — before combat, not only at chapter end.
            if flags.get("mc_freed_prisoner"):
                facts.append(
                    "Chalk scrapes and a snapped manacle link mark where the freed vault scribe "
                    "fled the rim — the Warden's bells still hunt a voice that is already gone."
                )
            elif flags.get("mc_abandoned_prisoner"):
                facts.append(
                    "An answering chain scrape answers each toll from the vault behind you — "
                    "the prisoner you left still hears every bell."
                )
            facts.extend(vault_approach_prep_facts(character))
    elif character.location == VAULT:
        if flags.get("mc_freed_prisoner"):
            if flags.get("mc_freed_prisoner_noisy"):
                facts.append(
                    "Broken chains hang where you wrenched the captive free — the vault still rings from that noise."
                )
            elif flags.get("mc_freed_prisoner_tools"):
                facts.append(
                    "Broken chains hang where your thieves' tools whispered the locks open — quiet craft."
                )
            elif flags.get("mc_freed_prisoner_mage_hand"):
                facts.append(
                    "Broken chains hang where Mage Hand turned the locks — no scrape left in the stone."
                )
            else:
                facts.append("Broken chains hang where the captive was freed.")
            if not flags.get("chapter_one_complete"):
                facts.append(
                    "Fresh chalk arrows spiral toward the pit mouth — the freed scribe fled that way."
                )
            if flags.get("mc_freed_prisoner_noisy") and not flags.get("chapter_one_complete"):
                facts.append(
                    "That noisy free left the Bell Warden's round-one reaction intact — press the pit carefully."
                )
            elif (
                (
                    flags.get("mc_freed_prisoner_tools")
                    or flags.get("mc_freed_prisoner_mage_hand")
                )
                and not flags.get("chapter_one_complete")
            ):
                facts.append(
                    "Quiet class craft still blocks the Bell Warden's reaction in round one — Face the Pit when ready."
                )
        elif flags.get("mc_abandoned_prisoner"):
            facts.append("A hooded prisoner remains chained to the vault wall.")
            if not flags.get("chapter_one_complete"):
                if flags.get("corridor_answering_echo_studied"):
                    facts.append(
                        "Your corridor study of the answering scrapes still holds — "
                        "the chained figure flinches when the pit bells stir."
                    )
                else:
                    facts.append(
                        "When the pit bells stir, the chained figure flinches — they still hear the Warden."
                    )
        vault_clue = clue_flag(location_slug(VAULT))
        if flags.get(vault_clue) and not flags.get("chapter_one_complete"):
            if flags.get("bell_acquired") or flags.get("bell_found"):
                if not flags.get("bell_quest_complete"):
                    facts.append(
                        "The vault shrine tag still reads 'return what was stolen' — "
                        "you already carry the brass; take it to Caldus."
                    )
                else:
                    facts.append(
                        "The vault shrine tag still hangs on the rusted ring — you already returned what was stolen."
                    )
            else:
                facts.append(
                    "You logged the vault shrine tag — take that charge to Caldus: return what was stolen."
                )
        elif not flags.get("chapter_one_complete"):
            facts.append(
                "A rusted key ring near the bells holds a shrine tag — inspect it before the Pit costs more."
            )
        facts.extend(vault_approach_prep_facts(character))
        if (
            flags.get("vault_unlocked")
            and flags.get("vault_first_descent_story_awarded")
            and character.level >= 3
            and not flags.get("chapter_one_complete")
        ):
            facts.append(
                "You are strong enough — the Bell Warden's Pit waits through the sealed descent."
            )
        elif _underleveled_for_warden(character):
            facts.append(
                "The Bell Warden's Pit lies below, but you need more experience (level 3) before that fight — "
                "crypt relic, bandit camp, or vault fights still harden you."
            )
    elif character.location == CRYPT:
        if flags.get("crypt_relic_claimed"):
            if (
                any(i.casefold() == "echo shard" for i in character.inventory)
                and not flags.get(FLAG_WARDEN_BELL_WEAKNESS)
                and not flags.get("chapter_one_complete")
            ):
                facts.append(
                    "The niche is empty — take the Echo shard to the Vault bells before the Pit, "
                    "or spend it on the river if the crossing still blocks you."
                )
            # The leading arrival fact already describes the claimed niche and actual inventory.
        elif flags.get("echo_ward_complete") and not flags.get("crypt_relic_claimed"):
            from app.engine.crypt_relic import echo_ward_crypt_aftermath_description

            facts.append(
                echo_ward_crypt_aftermath_description(
                    silenced=bool(flags.get("echo_ward_silenced"))
                )
            )
            facts.append(
                "The vault stairs and the river crossing still offer routes back into the underways."
            )
        elif flags.get("crypt_sarcophagus_inspected"):
            if flags.get("crypt_echo_shadow_spawned"):
                facts.append(
                    "Wards on the open niche already lashed once and raised a shadow — the echo shard still waits."
                )
            else:
                facts.append(
                    "Claw marks scar the open lid from the inside — an echo shard glows behind brittle wards; "
                    "study them before taking it."
                )
        elif flags.get(clue_flag(location_slug(CRYPT))):
            facts.append(
                "Claw marks scar the sarcophagus lid from the inside — inspect it to open the echo shard wards."
            )
        else:
            facts.append(
                "A nameless sarcophagus waits in the niche — claw marks may scar its lid from the inside."
            )
    from app.engine.combat_continuity import post_combat_description_fact

    post_combat = post_combat_description_fact(character)
    if post_combat:
        facts.append(post_combat)
    return facts


def build_scene_objects(character: CharacterState) -> list[dict[str, Any]]:
    """Always-present place furniture for Chapter One — not plate+verbs alone.

    Objects appear before the player guesses the inspect verb. States track discovery
    so reload and Scene Context agree with engine flags.
    """
    flags = character.quest_flags
    loc = character.location
    objects: list[dict[str, Any]] = []
    if loc == CELLAR:
        if flags.get("cellar_panel_opened"):
            panel_state = "open"
        elif flags.get("cellar_panel_marked") or flags.get(clue_flag(location_slug(CELLAR))):
            panel_state = "marked"
        else:
            panel_state = "sealed"
        objects.append(
            {
                "object_id": "cellar_stone_panel",
                "label": "Stone panel",
                "inspectable": not flags.get("cellar_panel_opened"),
                "state": panel_state,
            }
        )
    elif loc == SHRINE:
        slug = location_slug(SHRINE)
        if flags.get("mc_took_altar_gold"):
            bowl_state = "empty"
        elif flags.get("mc_respected_altar"):
            bowl_state = "respected"
        elif flags.get(clue_flag(slug)):
            bowl_state = "studied"
        else:
            bowl_state = "full"
        objects.append(
            {
                "object_id": "shrine_offering_bowl",
                "label": "Offering bowl",
                "inspectable": not flags.get(clue_flag(slug)),
                "state": bowl_state,
            }
        )
    elif loc == MARKET:
        stall_state = "closed" if flags.get("chapter_one_complete") else "open"
        objects.append(
            {
                "object_id": "market_nib_stall",
                "label": "Nib's stall",
                "inspectable": True,
                "state": stall_state,
            }
        )
        from app.engine.waterway_silt_coda import waterway_fence_chalk_pending

        if waterway_fence_chalk_pending(flags) or (
            flags.get("mc_helped_bandit")
            and not flags.get("mc_bandit_runner_cache_found")
            and not flags.get("chapter_one_complete")
        ):
            objects.append(
                {
                    "object_id": "market_fence_board",
                    "label": "Loose fence board behind the stall",
                    "inspectable": True,
                    "state": "chalk" if waterway_fence_chalk_pending(flags) else "loose",
                }
            )
    elif loc == BANDIT_CAMP:
        if not flags.get("bandit_bounty_read"):
            objects.append(
                {
                    "object_id": "bandit_bounty_notice",
                    "label": "Bounty notice",
                    "inspectable": True,
                    "state": "pinned",
                }
            )
        if (
            not flags.get("mc_helped_bandit")
            and not flags.get("mc_refused_bandit")
            and not flags.get("chapter_one_complete")
        ):
            objects.append(
                {
                    "object_id": "bandit_wounded_runner",
                    "label": "Wounded bandit runner",
                    # Moral chips own the verbs — object is place furniture, not a fake Inspect→help.
                    "inspectable": False,
                    "state": "bleeding",
                }
            )
        if flags.get("bandit_shrine_evidence"):
            objects.append(
                {
                    "object_id": "bandit_captain_stash",
                    "label": "Captain's abandoned stash",
                    "inspectable": not flags.get("bandit_captain_stash_looted"),
                    "state": "looted" if flags.get("bandit_captain_stash_looted") else "hidden",
                }
            )
    elif loc == CORRIDOR:
        brass_logged = bool(flags.get("disc_clue_sunken_corridor"))
        objects.append(
            {
                "object_id": "corridor_broken_moon_brass_token",
                "label": "Brass token stamped with a broken moon",
                "inspectable": not brass_logged,
                "state": "logged" if brass_logged else "silt",
            }
        )
        if flags.get("mc_freed_prisoner") and flags.get("vault_unlocked") and not flags.get(
            "chapter_one_complete"
        ):
            objects.append(
                {
                    "object_id": "corridor_scribe_chalk_marks",
                    "label": "Chalk marks toward the Vault",
                    "inspectable": True,
                    "state": "open",
                }
            )
        elif flags.get("mc_abandoned_prisoner") and flags.get("vault_unlocked") and not flags.get(
            "chapter_one_complete"
        ):
            echo_studied = bool(flags.get("corridor_answering_echo_studied"))
            objects.append(
                {
                    "object_id": "corridor_answering_chain_echo",
                    "label": "Answering chain scrapes from the Vault",
                    "inspectable": not echo_studied,
                    "state": "studied" if echo_studied else "ominous",
                }
            )
        else:
            track_state = "logged" if flags.get(track_flag(location_slug(CORRIDOR))) else "fresh"
            objects.append(
                {
                    "object_id": "corridor_wet_tracks",
                    "label": "Wet tracks through the flooded corridor",
                    "inspectable": track_state == "fresh",
                    "state": track_state,
                }
            )
    elif loc == RIVER:
        # Always visible once the player reaches the river — inspect logs the chain clue.
        if river_crossing_complete(flags) or flags.get("river_chain_secured"):
            chain_state = "secured"
        elif flags.get(clue_flag(location_slug(RIVER))) or flags.get("river_chain_slipped"):
            chain_state = "broken"
        else:
            chain_state = "broken"
        objects.append(
            {
                "object_id": "river_ferry_chain",
                "label": "Broken ferry chain",
                "inspectable": not river_crossing_complete(flags),
                "state": chain_state,
            }
        )
    elif loc == VAULT:
        choice = get_moral_choice_for_location(VAULT)
        if (
            flags.get(VAULT_HAZARD_FLAG)
            and choice
            and not flags.get(choice.flag_key)
            and not flags.get("mc_freed_prisoner")
            and not flags.get("mc_abandoned_prisoner")
        ):
            objects.append(
                {
                    "object_id": "vault_captive",
                    "label": "Chained prisoner",
                    "inspectable": True,
                    "state": "chained",
                }
            )
        elif flags.get("mc_freed_prisoner") and not flags.get("chapter_one_complete"):
            if flags.get("vault_scribe_chorus_tip") or flags.get("vault_scribe_chalk_unreadable"):
                chalk_state = (
                    "studied"
                    if flags.get("vault_scribe_chorus_tip")
                    else "ruined"
                )
            else:
                chalk_state = "smeared" if flags.get("mc_freed_prisoner_noisy") else "open"
            objects.append(
                {
                    "object_id": "vault_scribe_chalk_trail",
                    "label": "Chalk trail toward the pit",
                    "inspectable": chalk_state in ("open", "smeared"),
                    "state": chalk_state,
                }
            )
        elif flags.get("mc_abandoned_prisoner") and not flags.get("chapter_one_complete"):
            objects.append(
                {
                    "object_id": "vault_captive",
                    "label": "Chained prisoner",
                    "inspectable": False,
                    "state": "chained",
                }
            )
        # Always-present shrine-tag key ring — inspect opens Caldus / return-bell OPTIONS.
        if not flags.get("chapter_one_complete"):
            tag_studied = bool(flags.get(clue_flag(location_slug(VAULT))))
            objects.append(
                {
                    "object_id": "vault_shrine_tag_keyring",
                    "label": "Rusted key ring with a shrine tag",
                    "inspectable": not tag_studied,
                    "state": "studied" if tag_studied else "ominous",
                }
            )
    elif loc == CRYPT:
        if flags.get("crypt_relic_claimed"):
            sarcophagus_state = "claimed"
        elif flags.get("echo_ward_complete") and not flags.get("crypt_relic_claimed"):
            sarcophagus_state = "spent"
        elif flags.get("crypt_sarcophagus_inspected"):
            sarcophagus_state = "warded"
        elif flags.get(clue_flag(location_slug(CRYPT))):
            sarcophagus_state = "claw-scarred"
        else:
            sarcophagus_state = "sealed"
        objects.append(
            {
                "object_id": "crypt_sarcophagus",
                "label": "Cracked sarcophagus with claw-scarred lid",
                "inspectable": not flags.get("crypt_relic_claimed"),
                "state": sarcophagus_state,
            }
        )
    elif loc == PIT and flags.get("vault_unlocked") and not flags.get("chapter_one_complete"):
        toll_studied = bool(flags.get("pit_toll_carving_studied"))
        objects.append(
            {
                "object_id": "pit_warden_toll_carving",
                "label": "Wall carving: Warden keeps tolls",
                "inspectable": not toll_studied,
                "state": "studied" if toll_studied else "carved",
            }
        )
        rim_studied = bool(flags.get("pit_rim_captive_echo_studied"))
        if flags.get("mc_freed_prisoner"):
            objects.append(
                {
                    "object_id": "pit_scribe_chalk_rim",
                    "label": "Chalk scrapes on the pit rim",
                    "inspectable": not rim_studied,
                    "state": "studied" if rim_studied else "open",
                }
            )
        elif flags.get("mc_abandoned_prisoner"):
            objects.append(
                {
                    "object_id": "pit_answering_chains",
                    "label": "Answering chains from the vault",
                    "inspectable": not rim_studied,
                    "state": "studied" if rim_studied else "chained",
                }
            )
        objects.append(
            {
                "object_id": "pit_bell_warden",
                "label": "Bell Warden",
                "inspectable": False,
                "state": "hostile",
            }
        )
    return objects


def build_scene_risks(character: CharacterState) -> list[dict[str, Any]]:
    flags = character.quest_flags
    loc = character.location
    risks: list[dict[str, Any]] = []
    from app.engine.combat_continuity import post_combat_risk

    breath = post_combat_risk(character)
    if breath:
        risks.append(breath)
    if loc == CELLAR:
        slug = location_slug(CELLAR)
        if not flags.get("cellar_panel_opened"):
            if flags.get("cellar_panel_marked") or flags.get(clue_flag(slug)):
                tracks_known = bool(flags.get(track_flag(slug)))
                approach_stakes = (
                    "One try per approach. A miss spends this approach; noise may draw a threat. "
                    "The tracks show a way in without a roll."
                    if tracks_known
                    else "One try per approach. A miss spends this approach; noise may draw a threat. "
                    "Survey to find a way in without a roll."
                )
                risks.append(
                    {
                        "risk_id": "cellar_panel_force_noise",
                        "summary": approach_stakes,
                    }
                )
            else:
                # First glance: sealed furniture is a problem, not empty atmosphere.
                risks.append(
                    {
                        "risk_id": "cellar_panel_sealed_draft",
                        "summary": (
                            "One try per approach. A miss spends this approach; noise may draw a threat. "
                            "Survey to find a way in without a roll."
                        ),
                    }
                )
    elif loc == RIVER and flags.get(clue_flag(location_slug(RIVER))) and not river_crossing_complete(
        flags
    ):
        from app.engine.cellar_passage import knows_guidance
        from app.engine.concentration import EFFECT_GUIDANCE

        has_echo_shard = any(
            str(item).casefold() == ECHO_SHARD_LABEL.casefold()
            for item in character.inventory
        )
        echo_cost = " Echo shard: consumed if used." if has_echo_shard else ""
        if flags.get(FLAG_RIVER_CHAIN_SLIPPED):
            guidance_remains = (
                knows_guidance(character)
                and not flags.get(FLAG_RIVER_CHAIN_GUIDANCE_RETRY_USED)
            )
            summary = (
                "Chain loose; one Guidance retry remains. Balance slip costs 1d6 HP."
                if guidance_remains
                else "Chain loose; Athletics spent. Balance slip costs 1d6 HP."
            ) + echo_cost
        elif knows_guidance(character) and character.concentration_effect == EFFECT_GUIDANCE:
            summary = (
                "Athletics miss with active Guidance costs no HP; this approach is spent. "
                "Balance slip costs 1d6 HP."
            ) + echo_cost
        elif knows_guidance(character):
            summary = (
                "Athletics miss costs no HP; if unassisted, one retry with Guidance remains. "
                "Balance slip costs 1d6 HP."
            ) + echo_cost
        else:
            summary = (
                "Athletics miss costs no HP; this approach is spent. Balance slip costs 1d6 HP."
            ) + echo_cost
        risks.append(
            {
                "risk_id": "river_chain_slip",
                "summary": summary,
            }
        )
    elif loc == CORRIDOR and (
        flags.get("mara_warned") or flags.get("heard_waterway_danger")
    ) and not stalker_challenge_resolved(flags):
        risks.append(
            {
                "risk_id": "corridor_stalker",
                "summary": "Listening for the stalker triggers a DEX save DC 13 (1d4 on failure).",
            }
        )
    elif loc == PIT and flags.get("vault_unlocked") and not flags.get("chapter_one_complete"):
        risks.append(
            {
                "risk_id": "pit_bell_warden_fight",
                "summary": vault_pit_risk_summary(character),
            }
        )
    elif loc == VAULT and flags.get("vault_unlocked") and not flags.get("chapter_one_complete"):
        prep = vault_approach_prep_facts(character)
        if prep:
            risks.append(
                {
                    "risk_id": "vault_warden_prep",
                    "summary": " ".join(prep),
                }
            )
    if loc == MARKET and (
        flags.get("mc_took_altar_gold")
        and not flags.get("mc_altar_coins_washed")
        and not flags.get("chapter_one_complete")
    ):
        from app.engine.economy_balance import ALTAR_COIN_HEAT_SURCHARGE_GP, ALTAR_COIN_WASH_COST_GP

        risks.append(
            {
                "risk_id": "market_pilgrim_coin_heat",
                "summary": (
                    f"Pilgrim-marked altar coin adds {ALTAR_COIN_HEAT_SURCHARGE_GP} gp to healing potions "
                    f"until you pay Nib {ALTAR_COIN_WASH_COST_GP} gp to wash them."
                ),
            }
        )
    if loc == MARKET and not flags.get("chapter_one_complete"):
        from app.engine.economy_balance import (
            VAULT_ABANDON_HEAT_SURCHARGE_GP,
            VAULT_SCRIBE_MERCY_DISCOUNT_GP,
            vault_abandon_heat_active,
            vault_scribe_mercy_active,
        )

        if vault_scribe_mercy_active(flags):
            risks.append(
                {
                    "risk_id": "market_scribe_mercy_price",
                    "summary": (
                        f"Quiet vault free softens Nib — healing potions are "
                        f"{VAULT_SCRIBE_MERCY_DISCOUNT_GP} gp cheaper while that mercy holds."
                    ),
                }
            )
        elif vault_abandon_heat_active(flags):
            risks.append(
                {
                    "risk_id": "market_abandon_heat",
                    "summary": (
                        f"Answering vault chains heat Nib's stall — healing potions cost "
                        f"{VAULT_ABANDON_HEAT_SURCHARGE_GP} gp more."
                    ),
                }
            )
        from app.engine.economy_balance import (
            WATERWAY_SAFE_ROUTE_DISCOUNT_GP,
            waterway_safe_route_active,
        )

        if waterway_safe_route_active(flags):
            risks.append(
                {
                    "risk_id": "market_waterway_safe_route",
                    "summary": (
                        f"Mara's secured ferry softens Nib — healing potions are "
                        f"{WATERWAY_SAFE_ROUTE_DISCOUNT_GP} gp cheaper while that route holds."
                    ),
                }
            )
    return risks


def _caldus_talk_action_hint(character: CharacterState) -> str:
    """Scene Context Talk must match the living Caldus chip, not a stale bell default."""
    flags = character.quest_flags
    from app.engine.waterway_silt_breach import (
        breach_needs_caldus_naming,
        breach_report_pending,
    )

    if breach_report_pending(flags):
        return "tell Caldus how you quelled the ferry silt breach"
    if breach_needs_caldus_naming(flags):
        return "ask Caldus about the kobold threat under the ferry stones"
    if flags.get("chapter_one_complete") and not flags.get("caldus_warden_victory_reported"):
        return "talk to Caldus about the Bell Warden"
    if (
        flags.get("caldus_warden_victory_reported")
        and not flags.get("green_hand_quest_accepted")
        and not flags.get("green_hand_quest_complete")
    ):
        return "ask Caldus about the green hand tolls"
    if (flags.get("bell_found") or flags.get("bell_acquired")) and not flags.get(
        "bell_quest_complete"
    ):
        return "return the shrine bell to Caldus"
    if (
        (flags.get("pit_toll_carving_studied") or flags.get("sage_vault_toll_lore"))
        and not flags.get(FLAG_VAULT_BRIEFED_BANDITS)
        and not flags.get("chapter_one_complete")
    ):
        return "ask Caldus about the Warden's tolls"
    if (
        flags.get("bandit_shrine_evidence")
        and flags.get("bell_quest_complete")
        and (flags.get("vault_hint_given") or flags.get("vault_unlocked"))
        and not flags.get(FLAG_VAULT_BRIEFED_BANDITS)
    ):
        return "talk to Caldus about the bandit ledger"
    if not flags.get("bell_quest_accepted") and not flags.get("bell_quest_complete"):
        if flags.get("bell_market_rumor"):
            return "ask Caldus about the market brass rumor"
        if flags.get("disc_clue_vault_of_echoes"):
            return "ask Caldus about the vault tag"
        # Bowl logged / smudged — finish naming the brand before generic bell accept.
        # Otherwise Talk steers past shrine.ask_green_hand and Market confront never opens.
        shrine_clue = clue_flag(location_slug(SHRINE))
        if flags.get(shrine_clue) and not flags.get("green_hand_lore"):
            return "ask Caldus about the green hand"
        return "talk to Caldus about the shrine bell"
    if (
        flags.get("bell_quest_complete")
        and not flags.get("vault_hint_given")
        and not flags.get("vault_unlocked")
    ):
        return "talk to Caldus about the vault of echoes"
    shrine_clue = clue_flag(location_slug(SHRINE))
    if flags.get(shrine_clue) and not flags.get("green_hand_lore"):
        return "ask Caldus about the green hand"
    return "talk to Caldus"


_CALDUS_PRIORITY_SHRINE_TALK: dict[str, tuple[str, str]] = {
    "return the shrine bell to Caldus": ("shrine.return_bell", "Return the shrine bell"),
    "talk to Caldus about the shrine bell": (
        "shrine.talk_caldus_bell",
        "Talk to Caldus about the shrine bell",
    ),
    "talk to Caldus about the vault of echoes": (
        "shrine.talk_caldus_vault",
        "Ask Caldus about the Vault",
    ),
    "ask Caldus about the green hand tolls": (
        "shrine.accept_green_hand_toll",
        "Ask Caldus about the Green Hand tolls",
    ),
}


def caldus_priority_talk_suggestion(character: CharacterState) -> UiSuggestion | None:
    """Quest-progress shrine talk chip aligned with ``talk_action_hint`` (no parallel flag tree)."""
    hint = _caldus_talk_action_hint(character)
    row = _CALDUS_PRIORITY_SHRINE_TALK.get(hint)
    if row is None:
        return None
    interaction_id, label_key = row
    return UiSuggestion(
        interaction_id=interaction_id,
        label_key=label_key,
        action=hint,
        priority=100,
    )


def _nib_talk_action_hint(character: CharacterState) -> str:
    """Scene Context Talk follows the hottest Market confront / bell chip."""
    flags = character.quest_flags
    if (
        flags.get("bell_quest_accepted")
        and not flags.get("bell_acquired")
        and not flags.get("bell_found")
    ):
        from app.engine.nib_ledger_bargain import nib_ledger_bargain_eligible
        from app.engine.skill_challenges import preferred_nib_bell_social_action

        if nib_ledger_bargain_eligible(character):
            return "trade the Shrine goods ledger to Nib for the shrine bell"
        if nib_bell_proof(flags):
            return "ask Nib about the shrine bell"
        return preferred_nib_bell_social_action(character)
    if (
        flags.get("bandit_shrine_evidence")
        and not flags.get("nib_ledger_bargain_resolved")
        and not flags.get("chapter_one_complete")
        and any(item.casefold() == "shrine goods ledger" for item in (character.inventory or []))
    ):
        return "confront Nib with the bandit ledger"
    if (
        flags.get("bandit_bounty_read")
        and not flags.get("bandit_bounty_pressed_on_nib")
        and not flags.get("chapter_one_complete")
    ):
        return "confront Nib with the camp bounty"
    if (
        flags.get("disc_clue_sunken_corridor")
        and not flags.get("corridor_brass_moon_pressed_on_nib")
        and not flags.get("chapter_one_complete")
    ):
        return "confront Nib with the broken-moon brass token"
    if (
        flags.get("green_hand_lore")
        and not flags.get("green_hand_pressed_on_nib")
        and not flags.get("chapter_one_complete")
    ):
        return "confront Nib with the green hand brand"
    if flags.get("bell_market_rumor") and not flags.get("bell_quest_accepted"):
        return "talk to Nib"
    return "talk to Nib"


def _mara_talk_action_hint(character: CharacterState) -> str:
    """Scene Context Talk prefers brass / tracks / river living OPTIONS over bare hello."""
    flags = character.quest_flags
    if flags.get("echo_ward_complete") and not flags.get("waterway_silt_heart_named"):
        return "ask Mara about the deeper pulse"
    if (
        flags.get("waterway_silt_heart_named")
        and flags.get("river_brass_scavenge_known")
        and not flags.get("river_brass_scavenge_complete")
    ):
        return "ask Mara about the silt-heart"
    if (
        flags.get("disc_clue_sunken_corridor")
        and not flags.get("corridor_brass_moon_pressed_on_nib")
        and not flags.get("chapter_one_complete")
    ):
        return "ask Mara about the brass token"
    # Ask-chip only appears after disc_track; shrine_trail alone still needs the inspect first.
    if (
        flags.get(track_flag(location_slug(CORRIDOR)))
        and not flags.get("chapter_one_complete")
    ):
        return "ask Mara about the wet footprints"
    if flags.get("soft_ledger_pilgrim_door") and not flags.get("mara_pilgrim_pier_tip"):
        return "ask Mara about the pilgrim pier"
    if (
        river_crossing_complete(flags)
        or flags.get(FLAG_RIVER_CHAIN_SLIPPED)
        or flags.get("river_acrobatics_slipped")
        or stalker_challenge_resolved(flags)
    ):
        return "talk to Mara about the river crossing"
    return "talk to Mara"


def build_npcs_present(character: CharacterState) -> list[dict[str, Any]]:
    loc = character.location
    npcs: list[dict[str, Any]] = []
    if loc == SHRINE:
        npcs.append(
            {
                "npc_id": "caldus",
                "display_name": "Caldus",
                "role": "caretaker",
                "talk_available": True,
                "talk_action_hint": _caldus_talk_action_hint(character),
            }
        )
    elif loc == "The Goblin Market":
        npcs.append(
            {
                "npc_id": "nib",
                "display_name": "Nib",
                "role": "trader",
                "talk_available": True,
                "talk_action_hint": _nib_talk_action_hint(character),
            }
        )
    elif loc == CORRIDOR:
        npcs.append(
            {
                "npc_id": "mara",
                "display_name": "Mara",
                "role": "scavenger",
                "talk_available": True,
                "talk_action_hint": _mara_talk_action_hint(character),
            }
        )
    return npcs


def build_quest_context(character: CharacterState) -> dict[str, Any]:
    flags = character.quest_flags
    context: dict[str, Any] = {
        "main_quest_step_id": main_quest_step_id(flags),
        "completed_step_ids": completed_chapter_one_step_ids(flags),
        "active_side_quests": ["crypt_relic"] if not flags.get("crypt_relic_claimed") else [],
        "completed_flags": [
            k
            for k, v in flags.items()
            if v and k.startswith(("bell_", "vault_", "mc_", "chapter_"))
        ],
    }
    from app.engine.quests import chapter_one_objective_overlay

    context.update(opening_bell_objective(character))
    overlay = chapter_one_objective_overlay(character)
    if overlay:
        context.update(overlay)
    from app.engine.chapter_one_prep import caldus_ledger_prep_eligible
    from app.engine.nib_ledger_bargain import nib_ledger_bargain_outcome

    context["nib_ledger_bargain_outcome"] = nib_ledger_bargain_outcome(flags)
    context["caldus_ledger_prep_eligible"] = caldus_ledger_prep_eligible(flags)
    from app.engine.locations import chapter_one_travel_gates

    context["chapter_one_travel_gates"] = chapter_one_travel_gates(flags)
    return context


def build_ui_suggestions_all(character: CharacterState) -> list[UiSuggestion]:
    from app.director.ui_suggestion_pay import with_pay_affordance
    """Merge specialized Vault/Crypt/Shrine chips with catalog travel + demoted survey.

    Specialized chapter_one_scenes chips keep their authored priorities. Catalog
    interactions (including DM-4.3 travel exits) fill gaps. Survey is never the
    sole highest chip when forward actions exist.
    """
    interactions = build_available_interactions(character)
    suggestions: list[UiSuggestion] = []
    seen_suggestion_keys: set[str] = set()
    seen_ids: set[str] = set()

    def _suggestion_dedupe_key(iid: str, action: str, label: str) -> str:
        action_key = action.casefold()
        if "." in iid:
            return f"{action_key}\0{label.casefold()}"
        return action_key

    if character.location in {VAULT, CRYPT, SHRINE, MARKET_SCENE}:
        for chip in build_ui_suggestions(character):
            if chip.interaction_id == "explore.survey":
                continue
            suggestions.append(chip)
            seen_ids.add(chip.interaction_id)
            seen_suggestion_keys.add(
                _suggestion_dedupe_key(chip.interaction_id, chip.action, chip.label_key)
            )

    priority = 55
    # Level-gate prep before generic graph travel: crypt/bandit prep chips share
    # "travel to …" with shrine.descend_to_vault / travel.to_* — prep sorts first;
    # distinct labels (e.g. refuse IOU press) still become ui_suggestions.
    ordered_interactions = sorted(
        interactions,
        key=lambda row: (
            0 if str(row.get("interaction_id") or "").startswith("prep.") else 1,
            0,
        ),
    )
    for row in ordered_interactions:
        action = row.get("suggested_action_text")
        iid = str(row.get("interaction_id") or "")
        if not action or iid == "explore.survey":
            continue
        label = str(row.get("label") or "")
        dedupe_key = _suggestion_dedupe_key(iid, action, label)
        if iid in seen_ids or dedupe_key in seen_suggestion_keys:
            continue
        # After soft paths are spent, captain fight outranks moral chips. Before that, keep
        # sneak/talk ahead so steel is a real choice without burying class-friendly approaches.
        soft_spent = bool(
            character.quest_flags.get("bandit_stealth_challenge_done")
            and character.quest_flags.get("bandit_social_challenge_done")
        )
        row_priority = 95 if iid == "bandit.attack_captain" and soft_spent else priority
        suggestions.append(
            UiSuggestion(
                interaction_id=iid,
                label_key=row["label"],
                action=action,
                priority=row_priority,
            )
        )
        seen_ids.add(iid)
        seen_suggestion_keys.add(dedupe_key)
        if not (iid == "bandit.attack_captain" and soft_spent):
            priority -= 5

    survey = next((r for r in interactions if r.get("interaction_id") == "explore.survey"), None)
    if survey and survey.get("suggested_action_text"):
        exhausted = primary_discoveries_exhausted(character)
        has_forward = bool(suggestions)
        suggestions.append(
            UiSuggestion(
                interaction_id="explore.survey",
                label_key=survey.get("label") or "Survey the area",
                action=survey["suggested_action_text"],
                priority=1 if (exhausted and has_forward) else (5 if has_forward else 10),
            )
        )
    return sorted(
        [with_pay_affordance(character, s) for s in suggestions],
        key=lambda s: -s.priority,
    )

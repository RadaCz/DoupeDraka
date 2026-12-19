"""Forgotten Crypt echo relic — inspect, skill challenge, one-time rewards (Sprint AE-2)."""

from __future__ import annotations

import re
from typing import TYPE_CHECKING, Callable

from .economy_balance import CRYPT_RELIC_GOLD_GP
from .models import CharacterState, MonsterState, TurnResult
from .chapter_one_progression import apply_xp_with_level_ups

if TYPE_CHECKING:
    from .service import GameEngine

CRYPT_LOCATION = "The Forgotten Crypt"
FLAG_SARCOPHAGUS_INSPECTED = "crypt_sarcophagus_inspected"
FLAG_SHADOW_SPAWNED = "crypt_echo_shadow_spawned"
FLAG_CLAIMED = "crypt_relic_claimed"
CRYPT_SKILL_DC = 12
SHADOW_KEY = "shadow"


def _fold(action: str) -> str:
    return re.sub(r"\s+", " ", action.casefold()).strip()


def _is_crypt_location(character: CharacterState) -> bool:
    return character.location == CRYPT_LOCATION


def _is_inspect_step(folded: str) -> bool:
    """True when the player targets the sarcophagus / claw-scarred lid — not bare survey explore."""
    furniture = any(
        token in folded
        for token in (
            "sarcophagus",
            "coffin",
            "relic",
            "niche",
            "claw",
            "marks",
            "lid",
            "cracked",
            "drápy",
            "drapy",
            "víko",
            "viko",
            "rakev",
            "rakvi",
            "sarkof",
        )
    )
    if not furniture:
        return False
    return any(
        token in folded
        for token in (
            "inspect",
            "examine",
            "search",
            "explore",
            "study",
            "look",
            "open",
            "prozkoumej",
            "prohléd",
            "prohled",
            "studuj",
            "otevř",
            "otevr",
            "claw",
            "marks",
            "lid",
            "sarcophagus",
            "coffin",
            "relic",
        )
    )


def _is_skill_step(folded: str) -> bool:
    return any(
        token in folded
        for token in (
            "investigation",
            "investigate",
            "history",
            "recall",
            "decipher",
            "study",
            "analyze",
            "claim",
            "secure",
            "disarm",
            "ritual",
            "magic",
            "ward",
            "arcana",
            "arcane",
            "religion",
            "burial",
            "sacred",
            "zanalyz",
            "prozkoumej relik",
            "ziskat relik",
        )
    )


def _skill_for_action(folded: str) -> str:
    if any(token in folded for token in ("history", "recall", "decipher")):
        return "History"
    if any(token in folded for token in ("arcana", "arcane")):
        return "Arcana"
    if any(token in folded for token in ("religion", "ritual", "burial", "sacred")):
        return "Religion"
    return "Investigation"


def preferred_relic_study_action(character: CharacterState) -> str:
    """Chip/action text that rolls a skill the hero is actually trained for when possible."""
    skills = {str(s) for s in (character.skill_proficiencies or [])}
    if "Investigation" in skills:
        return "investigate the relic"
    if "History" in skills:
        return "recall the relic's history"
    if "Arcana" in skills:
        return "study the relic's arcane wards"
    if "Religion" in skills:
        return "study the relic's burial ritual"
    return "investigate the relic"


def preferred_relic_study_skill(character: CharacterState) -> str:
    return _skill_for_action(_fold(preferred_relic_study_action(character)))


def echo_ward_crypt_aftermath_description(*, silenced: bool) -> str:
    if silenced:
        return (
            "You work the cracked lid anyway. Claw marks still scar the stone from the inside, "
            "but the niche behind them is empty — the Echo Ward's brass is gone, and nothing here "
            "still hums like a relic to claim."
        )
    return (
        "The cracked sarcophagus opens on a spent niche. The Echo Ward conflict is over — "
        "only bone dust and cold stone answer; no shard waits here anymore."
    )


def claimed_crypt_relic_description(character: CharacterState) -> str:
    """Describe the claimed niche from current inventory, not from its historical reward flag."""
    if any(item.casefold() == "echo shard" for item in character.inventory):
        return "Collapsed biers frame an empty niche. The echo shard is already in your pack — only dust answers from the cracked sarcophagus."
    return "Collapsed biers frame an empty niche. You claimed the Echo shard earlier, but it is no longer in your pack."


def _grant_crypt_relic(
    character: CharacterState,
    action: str,
    level_up: Callable,
) -> TurnResult:
    flags = character.quest_flags
    flags[FLAG_CLAIMED] = True
    character.gold += CRYPT_RELIC_GOLD_GP
    xp_events, level_up_facts = apply_xp_with_level_ups(
        character,
        10,
        level_up,
        reason_line="You gain 10 XP for uncovering the relic.",
    )
    if "Echo shard" not in character.inventory:
        character.inventory.append("Echo shard")
    from app.campaign_facts import record_fact_for_quest_flag

    record_fact_for_quest_flag(character, FLAG_CLAIMED)
    return TurnResult(
        action,
        [
            f"You safely claim the echo shard and {CRYPT_RELIC_GOLD_GP} gold from the forgotten burial.",
            (
                "The Bell Warden has already fallen. The Echo shard can still help if the river crossing blocks you."
                if flags.get("chapter_one_complete")
                else "Take the Echo shard to the Vault bells before the Pit — or spend it on the river if the crossing still blocks you."
            ),
            *xp_events,
        ],
        True,
        level_up_facts=level_up_facts,
        costs_adventure_mana=False,
    )


def try_crypt_relic_action(
    engine: "GameEngine",
    character: CharacterState,
    action: str,
    level_up: Callable,
) -> tuple[TurnResult, MonsterState | None] | None:
    """Handle inspect, skill challenge, and relic payout at the Forgotten Crypt."""
    if not _is_crypt_location(character) or character.in_combat:
        return None

    flags = character.quest_flags
    folded = _fold(action)
    # Live Echo Ward owns Detect Magic / ward-haunt verbs until resolved — do not steal
    # ``cast Detect Magic`` via the relic skill-step token ``magic``.
    if (
        flags.get("echo_ward_quest_accepted")
        and not flags.get("echo_ward_complete")
        and not (flags.get("echo_ward_bound") or flags.get("echo_ward_silenced"))
    ):
        relic_furniture = any(
            token in folded
            for token in (
                "sarcophagus",
                "coffin",
                "relic",
                "shard",
                "claw",
                "niche",
                "sarkof",
                "rakev",
            )
        )
        if not relic_furniture and (
            "detect magic" in folded
            or re.search(r"\b(echo\s*ward|glyph|haunt)\b", folded)
        ):
            return None

    if flags.get(FLAG_CLAIMED):
        if _is_inspect_step(folded) or _is_skill_step(folded):
            return (
                TurnResult(
                    action,
                    [claimed_crypt_relic_description(character)],
                    False,
                    costs_adventure_mana=False,
                ),
                None,
            )
        return None

    if flags.get("echo_ward_complete") and not flags.get(FLAG_CLAIMED):
        relic_touch = _is_inspect_step(folded) or _is_skill_step(folded) or any(
            token in folded
            for token in ("echo shard", "relic", "ward", "niche", "sarcophagus", "claw", "shard")
        )
        if relic_touch:
            if not flags.get(FLAG_SARCOPHAGUS_INSPECTED):
                flags[FLAG_SARCOPHAGUS_INSPECTED] = True
                from app.campaign_facts import record_fact_for_quest_flag
                from app.engine.discoveries import clue_flag, location_slug

                clue_key = clue_flag(location_slug(CRYPT_LOCATION))
                if not flags.get(clue_key):
                    flags[clue_key] = True
                    record_fact_for_quest_flag(character, clue_key)
                record_fact_for_quest_flag(character, FLAG_SARCOPHAGUS_INSPECTED)
            return (
                TurnResult(
                    action,
                    [
                        echo_ward_crypt_aftermath_description(
                            silenced=bool(flags.get("echo_ward_silenced"))
                        ),
                        "The vault route or the river crossing can still pull you onward.",
                    ],
                    True,
                    costs_adventure_mana=False,
                ),
                None,
            )

    clawish = any(
        token in folded for token in ("claw", "marks", "lid", "drápy", "drapy", "víko", "viko")
    )
    # "Study the claw marks" must open the lid before skill-study of the relic wards.
    lid_inspect = _is_inspect_step(folded) and (
        not _is_skill_step(folded) or (clawish and not flags.get(FLAG_SARCOPHAGUS_INSPECTED))
    )
    if lid_inspect:
        if flags.get(FLAG_SARCOPHAGUS_INSPECTED):
            return (
                TurnResult(
                    action,
                    [
                        "The cracked sarcophagus still hums with old magic. "
                        "Study its wards with History or Investigation before taking the echo shard.",
                    ],
                    False,
                    costs_adventure_mana=False,
                ),
                None,
            )
        flags[FLAG_SARCOPHAGUS_INSPECTED] = True
        from app.campaign_facts import record_fact_for_quest_flag
        from app.engine.discoveries import clue_flag, location_slug

        # Claw marks on the lid are the same furniture as the survey clue.
        clue_key = clue_flag(location_slug(CRYPT_LOCATION))
        if not flags.get(clue_key):
            flags[clue_key] = True
            record_fact_for_quest_flag(character, clue_key)
        record_fact_for_quest_flag(character, FLAG_SARCOPHAGUS_INSPECTED)
        lines = [
            (
                "New discovery: A nameless sarcophagus lid bears claw marks from the inside. "
                "An echo shard glows behind brittle warding magic — you cannot simply grab it."
                if clawish
                else "New discovery: An echo shard glows behind a cracked sarcophagus, "
                "sealed by brittle warding magic — you cannot simply grab it."
            ),
            "Study the relic (History, Investigation, Arcana, Religion, or Detect Magic) to claim it safely.",
        ]
        return (
            TurnResult(
                action,
                lines,
                True,
                costs_adventure_mana=False,
            ),
            None,
        )

    if _is_skill_step(folded) or (
        _is_inspect_step(folded) and flags.get(FLAG_SARCOPHAGUS_INSPECTED)
    ):
        if not flags.get(FLAG_SARCOPHAGUS_INSPECTED):
            return (
                TurnResult(
                    action,
                    ["Inspect the cracked sarcophagus first — the relic is warded."],
                    False,
                    costs_adventure_mana=False,
                ),
                None,
            )

        wants_detect = any(
            token in folded
            for token in (
                "detect magic",
                "reveal the wards with",
                "reveal the relic with",
                "sense magic on the ward",
                "sense magic on the relic",
            )
        )
        if wants_detect:
            from .spells import ensure_spellcasting

            ensure_spellcasting(character)
            return engine._cast_spell(character, "cast Detect Magic", None)

        skill = _skill_for_action(folded)
        check, success, lucky = engine.skill_check(character, skill, CRYPT_SKILL_DC)
        skill_facts = {
            "skill": skill,
            "dc": CRYPT_SKILL_DC,
            "total": check.total,
            "success": success,
            "challenge_id": "crypt_echo_relic",
        }
        if success:
            grant = _grant_crypt_relic(character, action, level_up)
            grant.events.insert(0, f"{skill} check: {check.total} vs DC {CRYPT_SKILL_DC} — success.{lucky}")
            grant.save_facts = {"skill": skill_facts}
            return grant, None
        events = [
            f"{skill} check: {check.total} vs DC {CRYPT_SKILL_DC} — failure.{lucky}",
            "The warding magic lashes out — a shadow rises from the niche!",
        ]
        if not flags.get(FLAG_SHADOW_SPAWNED):
            from .story_beat_common import begin_story_combat

            monster, spawn_events = begin_story_combat(
                character,
                template=SHADOW_KEY,
                engaged_flag=FLAG_SHADOW_SPAWNED,
                lead="The warding magic lashes out — a shadow rises from the niche!",
                engine=engine,
            )
            # skill failure line already in events; begin_story_combat also carries lead.
            events = [
                f"{skill} check: {check.total} vs DC {CRYPT_SKILL_DC} — failure.{lucky}",
                *spawn_events,
            ]
            return (
                TurnResult(
                    action,
                    events,
                    True,
                    save_facts={"skill": skill_facts},
                    costs_adventure_mana=False,
                ),
                monster,
            )
        return (
            TurnResult(
                action,
                [
                    f"{skill} check: {check.total} vs DC {CRYPT_SKILL_DC} — failure.{lucky}",
                    "The wards still resist you. Try the skill challenge again after catching your breath.",
                ],
                True,
                save_facts={"skill": skill_facts},
                costs_adventure_mana=False,
            ),
            None,
        )

    return None


def _note_crypt_shadow_fled(character: CharacterState) -> list[str]:
    if not character.quest_flags.get(FLAG_SHADOW_SPAWNED):
        return []
    return [
        "The crypt shadow melts into the niche. "
        "The warding still blocks the echo shard — study it again when you are ready."
    ]


def _note_crypt_shadow_defeated(character: CharacterState) -> list[str]:
    if not character.quest_flags.get(FLAG_SHADOW_SPAWNED):
        return []
    return [
        "The warding shadow scatters. Return to the Forgotten Crypt and try the relic study again."
    ]


def _note_crypt_shadow_victory(character: CharacterState, _level_up: Callable) -> list[str]:
    if character.location != CRYPT_LOCATION or not character.quest_flags.get(FLAG_SHADOW_SPAWNED):
        return []
    return ["The crypt shadow is gone. The relic wards still need your skill before the shard is yours."]


def _register_crypt_shadow_story_combat_hook() -> None:
    from .story_beat_common import StoryCombatHook, register_story_combat_hook

    register_story_combat_hook(
        StoryCombatHook(
            engaged_flag=FLAG_SHADOW_SPAWNED,
            location=CRYPT_LOCATION,
            monster_key=SHADOW_KEY,
            on_flee=_note_crypt_shadow_fled,
            on_player_defeat=_note_crypt_shadow_defeated,
            on_victory=_note_crypt_shadow_victory,
        )
    )


_register_crypt_shadow_story_combat_hook()
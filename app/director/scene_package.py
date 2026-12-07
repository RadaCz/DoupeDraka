"""Build read-only ScenePackage from authoritative character state."""

from __future__ import annotations

import copy

from app.campaign_facts import fact_recall_line
from app.campaign_memory import structured_campaign_recall
from app.engine.locations import LOCATIONS
from app.engine.models import CharacterState

from .chapter_one_catalog import (
    CHAPTER_ONE_LOCATIONS,
    build_available_interactions,
    build_description_facts,
    build_npcs_present,
    build_quest_context,
    build_scene_objects,
    build_scene_risks,
    build_ui_suggestions_all,
)

SCENE_PACKAGE_SCHEMA_VERSION = 1
SCENE_PACKAGE_CONTENT_VERSION = "chapter_one_v1"


def _campaign_recall_for_scene(character: CharacterState, location: str) -> list[dict]:
    """Structured facts plus player-facing summary lines for Scene Context UI."""
    rows: list[dict] = []
    for row in structured_campaign_recall(character, location=location):
        enriched = dict(row)
        summary = fact_recall_line(row).strip()
        if summary:
            enriched["summary"] = summary
        rows.append(enriched)
    return rows


def _character_capabilities(character: CharacterState) -> dict:
    """Engine-authored capability snapshot for DM/Open Intent honesty — read-only."""
    from app.engine.class_features import public_class_feature_summary
    from app.engine.feature_resources import feature_resource_catalog
    from app.engine.race_features import race_feature_facts

    return {
        "class_features": public_class_feature_summary(character),
        "race_features": race_feature_facts(character),
        "exhaustible_feature_resources": feature_resource_catalog(),
        "skill_proficiencies": list(character.skill_proficiencies or []),
        "expertise_skills": list(character.expertise_skills or []),
        "prepared_spells": list(character.prepared_spells or []),
        "known_spells": list(character.known_spells or []),
        "level": int(character.level or 1),
        "character_class": character.character_class,
        "race": character.race,
        "in_combat": bool(character.in_combat),
    }


def build_scene_package(character: CharacterState) -> dict | None:
    """
    Pure, deterministic presentation model. Does not mutate ``character``.
    Returns ``None`` outside Chapter One locations.
    """
    location = character.location
    if location not in CHAPTER_ONE_LOCATIONS:
        return None

    loc_def = LOCATIONS.get(location)
    if loc_def is None:
        return None

    suggestions = build_ui_suggestions_all(character)
    scene_id = f"{location.casefold().replace(' ', '_')}.default"
    interactions = build_available_interactions(character)
    return {
        "schema_version": SCENE_PACKAGE_SCHEMA_VERSION,
        "content_version": SCENE_PACKAGE_CONTENT_VERSION,
        "scene_id": scene_id,
        "location_id": location,
        "variant": "default",
        "description_facts": build_description_facts(character),
        "campaign_recall": _campaign_recall_for_scene(character, location),
        "npcs_present": build_npcs_present(character),
        "objects": build_scene_objects(character),
        "interactions": interactions,
        "clues": [],
        "quest_context": build_quest_context(character),
        "risks": build_scene_risks(character),
        "ui_suggestions": [s.as_dict() for s in suggestions],
        # Authoritative capability mirror — DM must not invent unavailable verbs.
        "capabilities": _character_capabilities(character),
    }


def build_scene_package_snapshot(character: CharacterState) -> dict | None:
    clone = copy.deepcopy(character)
    return build_scene_package(clone)
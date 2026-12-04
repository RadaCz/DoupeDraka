"""Build read-only ScenePackage V1 from authoritative character state."""

from __future__ import annotations

import copy

from app.engine.models import CharacterState

from .chapter_one_scenes import SUPPORTED_LOCATIONS, build_ui_suggestions

SCENE_PACKAGE_SCHEMA_VERSION = 1
SCENE_PACKAGE_CONTENT_VERSION = "chapter_one_slice_v1"


def build_scene_package(character: CharacterState) -> dict | None:
    """
    Pure, deterministic presentation model. Does not mutate ``character``.
    Returns ``None`` outside the three-location vertical slice.
    """
    location = character.location
    if location not in SUPPORTED_LOCATIONS:
        return None

    suggestions = build_ui_suggestions(character)
    scene_id = f"{location.casefold().replace(' ', '_')}.default"
    return {
        "schema_version": SCENE_PACKAGE_SCHEMA_VERSION,
        "content_version": SCENE_PACKAGE_CONTENT_VERSION,
        "scene_id": scene_id,
        "location_id": location,
        "ui_suggestions": [s.as_dict() for s in suggestions],
    }


def build_scene_package_snapshot(character: CharacterState) -> dict | None:
    """Build from a copy so callers cannot observe accidental mutation."""
    clone = copy.deepcopy(character)
    return build_scene_package(clone)
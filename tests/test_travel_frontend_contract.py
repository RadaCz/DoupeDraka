"""Chapter-one map travel must consume quest_context travel gates (not parallel flag trees)."""

from __future__ import annotations

from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
CHAPTER_MAP = REPO / "frontend" / "src" / "chapterOneMap.ts"
WORLD_MAP = REPO / "frontend" / "src" / "map" / "worldMap.ts"


def test_chapter_one_map_reads_travel_gates_from_quest_progress():
    text = CHAPTER_MAP.read_text(encoding="utf-8")
    assert "chapterOneTravelGate" in text
    assert "travelGateFromPackage" in text


def test_world_map_passes_character_into_travel_allowed():
    text = WORLD_MAP.read_text(encoding="utf-8")
    assert "travelAllowedDestination(destination, quests, character)" in text
    assert "mapLockReason(destination, quests, character)" in text
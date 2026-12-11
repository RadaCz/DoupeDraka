"""Bilingual player-facing engine messages and language helpers."""

from __future__ import annotations

import re

from .models import CharacterState

NARRATION_LANGUAGES = ("en", "cs")

_UNRESOLVED_QUEST_EN = "That quest step cannot be resolved here."
_UNRESOLVED_QUEST_CS = "Tento úkol tady právě teď nejde dokončit."
_UNKNOWN_COMMAND_EN = (
    "The game does not understand that command yet. "
    "Try travel, explore, attack, an NPC chip, or a suggested action."
)
_UNKNOWN_COMMAND_CS = (
    "Tenhle příkaz hra zatím nezná. "
    "Zkus cestování, průzkum, útok, čip u NPC nebo navrhovanou akci."
)
_UNRESOLVED_ACTION_EN = "That action cannot be resolved here. Try a clearer command or a UI chip."
_UNRESOLVED_ACTION_CS = "Tuto akci tady nelze vyhodnotit. Zkus jasnější příkaz nebo čip v rozhraní."


def player_lang(character: CharacterState) -> str:
    lang = getattr(character, "narration_language", None) or "en"
    return "cs" if lang == "cs" else "en"


def mentions_token(text: str, tokens: tuple[str, ...]) -> bool:
    return any(re.search(rf"\b{re.escape(token)}\b", text) for token in tokens)


def unknown_command_message(character: CharacterState) -> str:
    return _UNKNOWN_COMMAND_CS if player_lang(character) == "cs" else _UNKNOWN_COMMAND_EN


def unresolved_action_message(character: CharacterState) -> str:
    return _UNRESOLVED_ACTION_CS if player_lang(character) == "cs" else _UNRESOLVED_ACTION_EN


def unresolved_quest_message(character: CharacterState) -> str:
    return _UNRESOLVED_QUEST_CS if player_lang(character) == "cs" else _UNRESOLVED_QUEST_EN
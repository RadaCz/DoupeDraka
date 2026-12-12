"""Campaign settings validation for GameEngine."""

from __future__ import annotations

from .models import DIFFICULTIES, HUMORS, TONES, CharacterState
from .service_player_text import NARRATION_LANGUAGES


class CampaignSettingsSurface:
    """Validate and apply difficulty/tone/humor/language flags."""

    @staticmethod
    def apply_settings(
        character: CharacterState,
        difficulty: str | None = None,
        tone: str | None = None,
        humor: str | None = None,
        verbose: bool | None = None,
        language: str | None = None,
        hardcore_mode: bool | None = None,
        run_seed: int | None = None,
    ) -> CharacterState:
        """Validate campaign settings. Unknown values raise so the API can answer 422."""
        for value, allowed, label in (
            (difficulty, DIFFICULTIES, "difficulty"),
            (tone, TONES, "tone"),
            (humor, HUMORS, "humor"),
            (language, NARRATION_LANGUAGES, "language"),
        ):
            if value is not None and value not in allowed:
                raise ValueError(f"Unknown {label}: {value}. Expected one of {', '.join(allowed)}.")
        if difficulty is not None:
            character.difficulty = difficulty
        if tone is not None:
            character.tone = tone
        if humor is not None:
            character.humor = humor
        if verbose is not None:
            character.verbose = bool(verbose)
        if language is not None:
            character.narration_language = language
        if hardcore_mode is not None:
            character.hardcore_mode = bool(hardcore_mode)
        if run_seed is not None:
            character.run_seed = int(run_seed)
        return character
"""Shared class-feature resource restore contracts.

Existing CharacterState still stores per-feature booleans (second_wind_available,
channel_divinity_available, …). New exhaustible short-rest features should register
here first — rest resolvers must not grow another class-specific branch.

Next step (not required for Cleric Vertical Finish): migrate booleans into a
``feature_resources`` map on CharacterState while keeping legacy field mirrors.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

from .models import CharacterState

RestPolicy = Literal["short", "long"]


@dataclass(frozen=True)
class ExhaustibleFeatureResource:
    """One spendable class feature restored by rest."""

    feature_id: str
    state_field: str
    classes: frozenset[str]
    min_level: int
    rest: RestPolicy
    restore_note: str


# Short-rest resources also return on a long rest (SRD).
SHORT_REST_EXHAUSTIBLE_FEATURES: tuple[ExhaustibleFeatureResource, ...] = (
    ExhaustibleFeatureResource(
        feature_id="second_wind",
        state_field="second_wind_available",
        classes=frozenset({"fighter"}),
        min_level=1,
        rest="short",
        restore_note="Second Wind is available again.",
    ),
    ExhaustibleFeatureResource(
        feature_id="action_surge",
        state_field="action_surge_available",
        classes=frozenset({"fighter"}),
        min_level=2,
        rest="short",
        restore_note="Action Surge is available again.",
    ),
    ExhaustibleFeatureResource(
        feature_id="channel_divinity",
        state_field="channel_divinity_available",
        classes=frozenset({"cleric"}),
        min_level=2,
        rest="short",
        restore_note="Channel Divinity is available again.",
    ),
)


def restore_short_rest_exhaustible_features(character: CharacterState) -> list[str]:
    """Restore spent short-rest class resources. Safe no-op when already available."""
    notes: list[str] = []
    klass = (character.character_class or "").casefold()
    level = int(character.level or 1)
    for spec in SHORT_REST_EXHAUSTIBLE_FEATURES:
        if klass not in spec.classes or level < spec.min_level:
            continue
        if bool(getattr(character, spec.state_field, False)):
            continue
        setattr(character, spec.state_field, True)
        notes.append(spec.restore_note)
    return notes


def feature_resource_catalog() -> list[dict]:
    """Reference view for API/docs — not a second rules authority."""
    return [
        {
            "feature_id": spec.feature_id,
            "state_field": spec.state_field,
            "classes": sorted(spec.classes),
            "min_level": spec.min_level,
            "rest": spec.rest,
        }
        for spec in SHORT_REST_EXHAUSTIBLE_FEATURES
    ]

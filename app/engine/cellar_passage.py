"""Whispering Cellar stone panel — multi-path puzzle (DM-2A)."""

from __future__ import annotations

import re
from typing import TYPE_CHECKING, Callable

from .chapter_one_progression import apply_xp_with_level_ups
from .discoveries import clue_flag, location_slug, track_flag
from .models import CharacterState, TurnResult

if TYPE_CHECKING:
    from .service import GameEngine

CELLAR_LOCATION = "The Whispering Cellar"
FLAG_OPENED = "cellar_panel_opened"
FLAG_NOISE = "cellar_panel_noise_alert"
FLAG_LORE_XP = "cellar_panel_lore_awarded"

STR_DC = 14
DEX_DC = 12
LORE_XP = 15


def _fold(action: str) -> str:
    return re.sub(r"\s+", " ", action.casefold()).strip()


def _slug() -> str:
    return location_slug(CELLAR_LOCATION)


def panel_known(flags: dict) -> bool:
    slug = _slug()
    return bool(
        flags.get("cellar_panel_marked")
        or flags.get(clue_flag(slug))
        or flags.get(track_flag(slug))
    )


def _panel_tokens(folded: str) -> bool:
    return any(
        token in folded
        for token in (
            "panel",
            "stone",
            "desku",
            "kamenn",
            "passage",
            "průchod",
            "pruchod",
            "scratches",
            "škrab",
            "skrab",
        )
    )


def _force_tokens(folded: str) -> bool:
    if "force open the stone panel" in folded:
        return True
    if not _panel_tokens(folded):
        return False
    return any(
        token in folded
        for token in (
            "force",
            "push",
            "pry",
            "break",
            "wedge",
            "shoulder",
            "síl",
            "sil",
            "tlač",
            "tlac",
            "vyrvat",
            "rozlomit",
            "vynutit",
        )
    )


def _dex_tokens(folded: str, *, panel_ready: bool = False) -> bool:
    if "work the panel mechanism" in folded:
        return True
    if panel_ready and any(
        token in folded for token in ("mechanism", "pin", "pojist", "release", "uvoln")
    ):
        return True
    if not _panel_tokens(folded):
        return False
    return any(
        token in folded
        for token in (
            "mechanism",
            "pin",
            "pojist",
            "careful",
            "delicate",
            "jemn",
            "mechan",
            "release",
            "uvoln",
            "manipul",
        )
    )


def _recall_tokens(folded: str) -> bool:
    if "use the tracks to open the panel" in folded:
        return True
    return any(
        token in folded
        for token in (
            "track",
            "stopy",
            "recall",
            "remember",
            "vzpom",
            "study the tracks",
            "work out how the panel",
        )
    ) and any(token in folded for token in ("panel", "open", "passage", "desku", "otevř", "otevr"))


def _detect_approach(folded: str, flags: dict) -> str | None:
    slug = _slug()
    has_track = bool(flags.get(track_flag(slug)))
    ready = panel_known(flags)
    dex = _dex_tokens(folded, panel_ready=ready)
    force = _force_tokens(folded)
    if has_track and _recall_tokens(folded):
        return "recall"
    if dex and not force:
        return "dex"
    if force and not dex:
        return "force"
    if dex and force:
        return None
    if _recall_tokens(folded) and has_track:
        return "recall"
    return None


def _open_panel(
    character: CharacterState,
    action: str,
    level_up: Callable,
    *,
    quiet: bool,
    noisy: bool,
) -> TurnResult:
    flags = character.quest_flags
    if flags.get(FLAG_OPENED):
        return TurnResult(
            action,
            [
                "The stone panel stays open along the cellar wall — "
                "you already uncovered the hidden passage."
            ],
            False,
            costs_adventure_mana=False,
        )
    flags[FLAG_OPENED] = True
    if noisy:
        flags[FLAG_NOISE] = True
    lines: list[str] = []
    if quiet:
        lines.append("The stone panel slides aside without a sound, revealing a narrow crawl toward the corridor.")
    else:
        lines.append(
            "The panel grinds open with a shudder — dust and noise roll through the Whispering Cellar."
        )
    state_changed = True
    level_up_facts: list[str] = []
    if not flags.get(FLAG_LORE_XP):
        flags[FLAG_LORE_XP] = True
        xp_lines, level_up_facts = apply_xp_with_level_ups(
            character,
            LORE_XP,
            level_up,
            reason_line=f"You gain {LORE_XP} XP for uncovering the cellar's hidden passage.",
        )
        lines.extend(xp_lines)
    return TurnResult(
        action,
        lines,
        state_changed,
        level_up_facts=level_up_facts,
        costs_adventure_mana=False,
    )


def try_cellar_panel_action(
    engine: "GameEngine",
    character: CharacterState,
    action: str,
    level_up: Callable,
) -> TurnResult | None:
    if character.location != CELLAR_LOCATION or character.in_combat or not action.strip():
        return None

    flags = character.quest_flags
    folded = _fold(action)
    from .intent import keyword_family_refused

    if keyword_family_refused(folded, "panel"):
        return None

    if flags.get(FLAG_OPENED):
        if _panel_tokens(folded) or _force_tokens(folded) or _dex_tokens(folded, panel_ready=True):
            return TurnResult(
                action,
                ["The hidden passage behind the panel is already open."],
                False,
                costs_adventure_mana=False,
            )
        return None

    approach = _detect_approach(folded, flags)
    if approach is None:
        if _recall_tokens(folded) and not flags.get(track_flag(_slug())):
            return TurnResult(
                action,
                ["You need to study the cellar tracks before you can line up the hidden panel."],
                False,
                costs_adventure_mana=False,
            )
        if (_force_tokens(folded) or _dex_tokens(folded, panel_ready=panel_known(flags))) and not panel_known(
            flags
        ):
            return TurnResult(
                action,
                ["You notice scratches on the wall, but have not found the stone panel yet — inspect it first."],
                False,
                costs_adventure_mana=False,
            )
        return None

    if approach == "recall":
        slug = _slug()
        if not flags.get(track_flag(slug)):
            return TurnResult(
                action,
                ["You need to study the cellar tracks before you can line up the hidden panel."],
                False,
                costs_adventure_mana=False,
            )
        return _open_panel(character, action, level_up, quiet=True, noisy=False)

    if not panel_known(flags):
        return TurnResult(
            action,
            ["Inspect the scratched stone panel before trying to open it."],
            False,
            costs_adventure_mana=False,
        )

    if approach == "force":
        check, success, lucky = engine.skill_check(character, "Athletics", STR_DC, stonework=True)
        skill_facts = {
            "skill": "Athletics",
            "dc": STR_DC,
            "total": check.total,
            "success": success,
            "challenge_id": "cellar_panel_force",
        }
        if success:
            result = _open_panel(character, action, level_up, quiet=False, noisy=True)
            result.events.insert(
                0,
                f"Athletics check: {check.total} vs DC {STR_DC} — success.{lucky}",
            )
            result.save_facts = {"skill": skill_facts}
            return result
        return TurnResult(
            action,
            [
                f"Athletics check: {check.total} vs DC {STR_DC} — failure.{lucky}",
                "The panel does not budge; the stone is still sealed. Try another approach.",
            ],
            True,
            save_facts={"skill": skill_facts},
            costs_adventure_mana=False,
        )

    check, success, lucky = engine.skill_check(character, "Dexterity", DEX_DC)
    skill_facts = {
        "skill": "Dexterity",
        "dc": DEX_DC,
        "total": check.total,
        "success": success,
        "challenge_id": "cellar_panel_dex",
    }
    if success:
        result = _open_panel(character, action, level_up, quiet=True, noisy=False)
        result.events.insert(
            0,
            f"Dexterity check: {check.total} vs DC {DEX_DC} — success.{lucky}",
        )
        result.save_facts = {"skill": skill_facts}
        return result
    return TurnResult(
        action,
        [
            f"Dexterity check: {check.total} vs DC {DEX_DC} — failure.{lucky}",
            "The pins slip back into place — the panel remains closed.",
        ],
        True,
        save_facts={"skill": skill_facts},
        costs_adventure_mana=False,
    )


def consume_cellar_noise_before_explore_roll(character: CharacterState) -> str | None:
    """Consume noise flag on next cellar explore; returns a journal prelude if set."""
    if character.location != CELLAR_LOCATION:
        return None
    flags = character.quest_flags
    if not flags.get(FLAG_NOISE):
        return None
    flags[FLAG_NOISE] = False
    return (
        "The grinding noise from forcing the panel still hangs in the air — "
        "something stirs in response to your next step."
    )
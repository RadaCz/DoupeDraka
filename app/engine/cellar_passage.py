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

_PANEL_APPROACH_ATTEMPT_FLAGS = {
    "cellar_panel_force": "cellar_panel_force_spent",
    "cellar_panel_dex": "cellar_panel_dex_spent",
    "cellar_panel_pry": "cellar_panel_pry_spent",
    "cellar_panel_mage_hand": "cellar_panel_mage_hand_spent",
    "cellar_panel_guidance": "cellar_panel_guidance_spent",
    "cellar_panel_thieves_tools": "cellar_panel_thieves_tools_spent",
}

STR_DC = 14
DEX_DC = 12
LORE_XP = 15


def cellar_panel_attempt_flag(challenge_id: str) -> str | None:
    """Persistent flag for a failed cellar-panel approach; old saves default to available."""
    return _PANEL_APPROACH_ATTEMPT_FLAGS.get(challenge_id)


def _spent_approach_result(action: str, *, track_known: bool) -> TurnResult:
    follow_up = (
        "Use the cellar tracks to open the panel without another roll."
        if track_known
        else "Survey the cellar to learn how the tracks open the panel without a roll."
    )
    return TurnResult(
        action,
        [f"That approach is spent. {follow_up}"],
        False,
        costs_adventure_mana=False,
    )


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


_PRY_TOOLS = (
    "dagger",
    "blade",
    "dýka",
    "dyka",
    "knife",
    "thieves' tools",
    "thieves’ tools",
    "thieves tools",
    "crowbar",
    "páčidlo",
    "pacidlo",
)


def _has_pry_tool(character: CharacterState) -> str | None:
    for item in character.inventory:
        folded = item.casefold()
        for tool in _PRY_TOOLS:
            if tool in folded:
                return item
    return None


def _has_thieves_tools(character: CharacterState) -> str | None:
    for item in character.inventory:
        folded = item.casefold()
        if "thieves" in folded and "tool" in folded:
            return item
        if "zloděj" in folded or "zlodej" in folded:
            if any(token in folded for token in ("nářad", "narad", "náčin", "nacin", "tool")):
                return item
    return None


def carries_thieves_tools(character: CharacterState) -> bool:
    return _has_thieves_tools(character) is not None


def _pry_tokens(folded: str) -> bool:
    return any(
        token in folded
        for token in (
            "pry",
            "vypáč",
            "vypac",
            "páč",
            "wedge",
            "dagger",
            "dýk",
            "dyk",
            "knife",
            "blade",
            "crowbar",
            "páčidl",
            "pacidl",
        )
    )


def _force_tokens(folded: str) -> bool:
    if "force open the stone panel" in folded:
        return True
    if not _panel_tokens(folded):
        return False
    # Tool-assisted pry is handled as dex, not brute force.
    if _pry_tokens(folded) and not any(
        token in folded for token in ("force", "push", "shoulder", "tlač", "tlac", "vahou", "vynutit")
    ):
        return False
    return any(
        token in folded
        for token in (
            "force",
            "push",
            "break",
            "shoulder",
            "síl",
            "sil",
            "tlač",
            "tlac",
            "vahou",
            "vyrvat",
            "rozlomit",
            "vynutit",
            "zatlač",
            "zatlac",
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


def knows_mage_hand(character: CharacterState) -> bool:
    spells = {str(s).casefold() for s in (character.known_spells or [])}
    spells.update(str(s).casefold() for s in (character.prepared_spells or []))
    return "mage hand" in spells


def knows_guidance(character: CharacterState) -> bool:
    spells = {str(s).casefold() for s in (character.known_spells or [])}
    spells.update(str(s).casefold() for s in (character.prepared_spells or []))
    return "guidance" in spells


def _mage_hand_tokens(folded: str) -> bool:
    if "open the panel with mage hand" in folded:
        return True
    if "mage hand" in folded and _panel_tokens(folded):
        return True
    return any(
        token in folded
        for token in (
            "spectral hand",
            "kouzelnou ruku",
            "kouzelna ruka",
            "kouzelná ruka",
        )
    ) and _panel_tokens(folded)


def _guidance_tokens(folded: str) -> bool:
    if "open the panel with guidance" in folded:
        return True
    if "guidance" in folded and _panel_tokens(folded):
        return True
    return any(
        token in folded
        for token in (
            "vedení",
            "vedeni",
            "boží vedení",
            "bozi vedeni",
        )
    ) and _panel_tokens(folded)


def _thieves_tools_tokens(folded: str) -> bool:
    if "pick the panel with thieves' tools" in folded:
        return True
    if "pick the panel with thieves tools" in folded:
        return True
    if ("thieves" in folded and "tool" in folded) and _panel_tokens(folded):
        return True
    if any(token in folded for token in ("lockpick", "lock pick", "pick the lock", "picklocks")) and (
        _panel_tokens(folded) or "panel" in folded or "desku" in folded
    ):
        return True
    return any(
        token in folded
        for token in (
            "zlodějské nářadí",
            "zlodejske naradi",
            "paklíč",
            "paklic",
        )
    ) and _panel_tokens(folded)


def _detect_approach(
    folded: str,
    flags: dict,
    character: CharacterState | None = None,
) -> str | None:
    slug = _slug()
    has_track = bool(flags.get(track_flag(slug)))
    ready = panel_known(flags)
    if character is not None and knows_mage_hand(character) and _mage_hand_tokens(folded):
        return "mage_hand"
    if character is not None and knows_guidance(character) and _guidance_tokens(folded):
        return "guidance"
    if character is not None and _has_thieves_tools(character) and _thieves_tools_tokens(folded):
        return "thieves_tools"
    pry = _pry_tokens(folded)
    dex = _dex_tokens(folded, panel_ready=ready) or (pry and ready)
    force = _force_tokens(folded)
    if has_track and _recall_tokens(folded):
        return "recall"
    if pry and not force:
        return "pry"
    if dex and not force:
        return "dex"
    if force and not dex and not pry:
        return "force"
    if dex and force:
        return None
    if _recall_tokens(folded) and has_track:
        return "recall"
    return None


def try_cellar_find_support(character: CharacterState, action: str) -> TurnResult | None:
    """Honest search for a brace — never invents a new inventory item."""
    if character.location != CELLAR_LOCATION or character.in_combat:
        return None
    tool = _has_pry_tool(character)
    if tool and "crowbar" in tool.casefold():
        return TurnResult(
            action,
            [
                f"You already carry a {tool}. It could brace or lever the stone panel — "
                "try forcing the panel or working its mechanism with that tool.",
            ],
            False,
            costs_adventure_mana=False,
        )
    if tool:
        return TurnResult(
            action,
            [
                f"Nothing in the cellar makes a better brace than what you already carry ({tool}). "
                "You could carefully pry the panel with it, or push with raw strength.",
            ],
            False,
            costs_adventure_mana=False,
        )
    return TurnResult(
        action,
        [
            "You search the cellar for a brace or lever. Loose rubble and damp timber "
            "crumble in your hands — nothing here will hold the stone panel. "
            "You would need a real tool from your pack, or another approach.",
        ],
        False,
        costs_adventure_mana=False,
    )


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

    if "search for a prop" in folded or "search for a brace" in folded or (
        any(t in folded for t in ("brace", "support", "prop", "podep", "najdu")) and _panel_tokens(folded)
    ):
        return try_cellar_find_support(character, action)

    approach = _detect_approach(folded, flags, character)
    if approach is None:
        if _recall_tokens(folded) and not flags.get(track_flag(_slug())):
            return TurnResult(
                action,
                ["You need to study the cellar tracks before you can line up the hidden panel."],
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

    challenge_id_by_approach = {
        "force": "cellar_panel_force",
        "dex": "cellar_panel_dex",
        "pry": "cellar_panel_pry",
        "mage_hand": "cellar_panel_mage_hand",
        "guidance": "cellar_panel_guidance",
        "thieves_tools": "cellar_panel_thieves_tools",
    }
    challenge_id = challenge_id_by_approach.get(approach)
    attempt_flag = cellar_panel_attempt_flag(challenge_id) if challenge_id else None
    if attempt_flag and flags.get(attempt_flag):
        return _spent_approach_result(
            action,
            track_known=bool(flags.get(track_flag(_slug()))),
        )

    # Scene already names the sealed panel — acting on it marks the discovery (no blind inspect gate).
    if not panel_known(flags):
        flags["cellar_panel_marked"] = True

    guidance_prelude: list[str] = []
    panel_skill = "Dexterity"
    if approach == "mage_hand":
        if not knows_mage_hand(character):
            return TurnResult(
                action,
                ["You do not know Mage Hand — try force, the mechanism pins, or another approach."],
                False,
                costs_adventure_mana=False,
            )
        # Arm the existing Mage Hand advantage contract, then use the quiet Dexterity path.
        character.quest_flags["mage_hand_ready"] = True
        approach = "dex"
        challenge_id = "cellar_panel_mage_hand"
    elif approach == "guidance":
        if not knows_guidance(character):
            return TurnResult(
                action,
                ["You do not know Guidance — try force, the mechanism pins, or another approach."],
                False,
                costs_adventure_mana=False,
            )
        from .concentration import EFFECT_GUIDANCE, start_concentration

        # Cast Guidance first so the existing skill_check path spends the d4 on this open.
        guidance_roll = engine.roll("1d4", 0).total
        guidance_prelude = start_concentration(
            character,
            spell_name="Guidance",
            effect=EFFECT_GUIDANCE,
            bless_roll=guidance_roll,
        )
        approach = "dex"
        challenge_id = "cellar_panel_guidance"
    elif approach == "thieves_tools":
        tool = _has_thieves_tools(character)
        if not tool:
            return TurnResult(
                action,
                [
                    "You need thieves' tools in your pack to pick this panel — "
                    "try force, the mechanism pins, or another approach."
                ],
                False,
                costs_adventure_mana=False,
            )
        approach = "dex"
        panel_skill = "Sleight of Hand"
        challenge_id = "cellar_panel_thieves_tools"
        action = f"{action} (using {tool})"
        guidance_prelude.append(f"You work the stone pins with {tool}.")
    else:
        challenge_id = "cellar_panel_pry" if approach == "pry" else "cellar_panel_dex"

    if approach == "pry":
        tool = _has_pry_tool(character)
        if not tool:
            return TurnResult(
                action,
                [
                    "You have no suitable prying tool — no dagger, thieves' tools, or crowbar in your pack. "
                    "Try raw strength, the hidden pins, or find another approach.",
                ],
                False,
                costs_adventure_mana=False,
            )
        # Fall through to dexterity check with the tool noted in events.
        approach = "dex"
        action = f"{action} (using {tool})"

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
        if attempt_flag:
            flags[attempt_flag] = True
        return TurnResult(
            action,
            [
                f"Athletics check: {check.total} vs DC {STR_DC} — failure.{lucky}",
                "The panel does not budge; the stone remains sealed. That approach is spent.",
            ],
            True,
            save_facts={"skill": skill_facts},
            costs_adventure_mana=False,
        )

    check, success, lucky = engine.skill_check(character, panel_skill, DEX_DC)
    skill_facts = {
        "skill": panel_skill,
        "dc": DEX_DC,
        "total": check.total,
        "success": success,
        "challenge_id": challenge_id,
    }
    check_line = f"{panel_skill} check: {check.total} vs DC {DEX_DC}"
    if success:
        result = _open_panel(character, action, level_up, quiet=True, noisy=False)
        result.events[:0] = [
            *guidance_prelude,
            f"{check_line} — success.{lucky}",
        ]
        result.save_facts = {"skill": skill_facts}
        return result
    if attempt_flag:
        flags[attempt_flag] = True
    return TurnResult(
        action,
        [
            *guidance_prelude,
            f"{check_line} — failure.{lucky}",
            "The pins slip back into place — the panel remains closed. That approach is spent.",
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

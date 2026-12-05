"""One-time exploration discoveries persisted in quest_flags."""

from __future__ import annotations

import re
from typing import TYPE_CHECKING, Literal

from .locations import LOCATIONS
from .models import CharacterState, TurnResult

if TYPE_CHECKING:
    from .service import GameEngine

FLAG_RIVER_CHAIN_SECURED = "river_chain_secured"
FLAG_RIVER_CHAIN_SLIPPED = "river_chain_slipped"
RIVER_CHAIN_ATHLETICS_DC = 13

# Object nouns required when the player uses generic “search/hledej” wording.
_LOCATION_OBJECT_CUES: dict[str, tuple[str, ...]] = {
    "The Shrine of the Forgotten": ("bowl", "mísa", "misa", "altar", "oltář", "oltar"),
    "The Whispering Cellar": ("panel", "stone", "desku", "kamenn", "scratches", "škrab", "skrab"),
    "The Sunken Corridor": ("track", "footprint", "stop", "stopy", "stoup", "water", "vodu"),
    "The Goblin Market": ("stall", "stánek", "stanek", "nib"),
    "The Bandit Camp": ("bounty", "notice", "poster", "plakát", "plakat"),
    "The Underground River": ("chain", "ferry", "řetěz", "retez", "převoz", "prevoz"),
}


def _fold_action(action: str) -> str:
    return re.sub(r"\s+", " ", action.casefold())


def _focused_inspect_allowed(character: CharacterState, folded: str) -> bool:
    direct_verbs = (
        "inspect",
        "listen",
        "examine",
        "prohléd",
        "prohlédn",
        "prozkoumej",
        "poslouch",
        "naslouchej",
    )
    if any(token in folded for token in direct_verbs):
        return True
    if any(token in folded for token in ("search", "hledej", "prohledej")):
        cues = _LOCATION_OBJECT_CUES.get(character.location, ())
        return any(cue in folded for cue in cues)
    return False


def location_slug(location_name: str) -> str:
    trimmed = re.sub(r"^the\s+", "", location_name.casefold()).strip()
    return re.sub(r"[^a-z0-9]+", "_", trimmed).strip("_")


def track_flag(slug: str) -> str:
    return f"disc_track_{slug}"


def clue_flag(slug: str) -> str:
    return f"disc_clue_{slug}"


def next_primary_discovery_kind(
    character: CharacterState,
) -> Literal["track", "clue"] | None:
    """Next authored track/clue for this location, in fixed order."""
    location = LOCATIONS.get(character.location)
    if location is None:
        return None
    slug = location_slug(character.location)
    flags = character.quest_flags
    if not flags.get(track_flag(slug)):
        return "track"
    if not flags.get(clue_flag(slug)):
        return "clue"
    return None


def try_grant_primary_discovery_on_explore(
    character: CharacterState,
) -> tuple[str, bool] | None:
    """Deterministic discovery for generic explore — not gated on D6."""
    kind = next_primary_discovery_kind(character)
    if kind is None:
        return None
    return exploration_discovery_message(character, kind=kind)


def location_exploration_atmosphere(character: CharacterState) -> str:
    """Short beat when all primary discoveries for this location are already logged."""
    location = LOCATIONS.get(character.location)
    if location is None:
        return "You explore the area but find no immediate threat."
    slug = location_slug(character.location)
    flags = character.quest_flags
    if not flags.get(track_flag(slug)):
        return f"You sweep {character.location} again; fresh tracks still wait to be logged."
    if not flags.get(clue_flag(slug)):
        return f"You sweep {character.location} again; a hidden clue still waits to be found."
    return (
        f"You take another careful look around {character.location}. "
        "Nothing new stands out beyond what you already logged."
    )


def exploration_discovery_message(
    character: CharacterState,
    *,
    kind: str,
) -> tuple[str, bool]:
    """Return journal line and whether a new persistent flag was set (kind: track|clue)."""
    location = LOCATIONS.get(character.location)
    if location is None:
        return "You find nothing new here.", False
    slug = location_slug(character.location)
    flags = character.quest_flags
    key = track_flag(slug) if kind == "track" else clue_flag(slug)
    text = location.track_discovery if kind == "track" else location.clue_discovery
    if flags.get(key):
        label = "tracks" if kind == "track" else "clue"
        return f"You already logged these {label} here; nothing new stands out.", False
    flags[key] = True
    if kind == "clue" and character.location == "The Goblin Market":
        flags["bell_market_rumor"] = True
    if kind == "clue" and character.location == "The Whispering Cellar":
        flags["cellar_panel_marked"] = True
    if kind == "track" and character.location == "The Sunken Corridor":
        flags["shrine_trail_noted"] = True
    return f"New discovery: {text}", True


def try_focused_inspect(character: CharacterState, action: str) -> TurnResult | None:
    """Targeted inspect/listen that can surface clues without a fresh explore roll."""
    if character.in_combat:
        return None
    folded = _fold_action(action)
    if not _focused_inspect_allowed(character, folded):
        return None

    flags = character.quest_flags
    loc = character.location

    if loc == "The Shrine of the Forgotten" and "bowl" in folded:
        slug = location_slug(loc)
        key = clue_flag(slug)
        if flags.get(key):
            return TurnResult(
                action,
                ["The offering bowl is empty now; you already took the map fragment."],
                False,
                costs_adventure_mana=False,
            )
        flags[key] = True
        return TurnResult(
            action,
            [
                "New discovery: An offering bowl hides a map fragment marked with a green hand.",
                "Caldus might know what the green hand symbol means.",
            ],
            True,
            costs_adventure_mana=False,
        )

    if loc == "The Sunken Corridor" and ("listen" in folded or "water" in folded or "mara" in folded):
        # Defer to waterway_arc.try_corridor_stalker for the explicit stalker challenge phrasing.
        stalker_cue = any(
            token in folded
            for token in (
                "stalker",
                "disturbance",
                "waterway stalker",
                "flooded stalker",
                "something follows",
                "pronásledovatel",
                "pronasledovatel",
            )
        )
        if stalker_cue:
            return None
        if flags.get("mara_warned") or flags.get("heard_waterway_danger"):
            from .waterway_arc import river_crossing_complete

            if river_crossing_complete(flags):
                line = (
                    "The waterway still murmurs, but the crossing below is already open to you."
                )
            elif flags.get(FLAG_RIVER_CHAIN_SLIPPED):
                line = (
                    "The current still tugs downstream toward the Underground River. "
                    "The ferry chain slipped once; it still needs a secure knot."
                )
            else:
                line = (
                    "The waterway still murmurs; Mara has already warned you what follows it. "
                    "Listen for the stalker here, or follow the current to the Underground River."
                )
            return TurnResult(action, [line], False, costs_adventure_mana=False)
        flags["mara_warned"] = True
        flags["heard_waterway_danger"] = True
        from app.campaign_facts import record_fact_for_quest_flag

        record_fact_for_quest_flag(character, "mara_warned")
        return TurnResult(
            action,
            [
                "New discovery: Something heavy sloshes against the stones downstream.",
                "Mara's warning rings true — danger follows the waterway toward the Underground River.",
            ],
            True,
            costs_adventure_mana=False,
        )

    if loc == "The Bandit Camp" and ("bounty" in folded or "notice" in folded or "poster" in folded):
        if flags.get("bandit_bounty_read"):
            return TurnResult(
                action,
                ["The bounty notice is singed — you already memorized the reward for stolen shrine goods."],
                False,
                costs_adventure_mana=False,
            )
        flags["bandit_bounty_read"] = True
        return TurnResult(
            action,
            [
                "New discovery: A singed bounty notice offers gold for proof that bandits fenced shrine goods to the Goblin Market.",
                "Try sneaking past sentries, bluffing the captain, or fighting your way to evidence.",
            ],
            True,
            costs_adventure_mana=False,
        )

    if loc == "The Whispering Cellar" and any(
        token in folded for token in ("panel", "stone", "desku", "kamenn", "scratches", "škrab", "skrab")
    ):
        if flags.get("cellar_panel_opened"):
            return TurnResult(
                action,
                [
                    "The stone panel stands open — a narrow passage leads toward the sunken corridor.",
                ],
                False,
                costs_adventure_mana=False,
            )
        if flags.get("cellar_panel_marked"):
            return TurnResult(
                action,
                [
                    "Scratches ring a heavy stone panel set into the wall. "
                    "You could force it, work its hidden pins, or recall how the cellar tracks line up.",
                ],
                False,
                costs_adventure_mana=False,
            )
        flags["cellar_panel_marked"] = True
        return TurnResult(
            action,
            [
                "New discovery: Scratches around a stone panel mark the cellar's hidden passage.",
                "Try forcing the panel, working its mechanism, or studying the tracks you logged here.",
            ],
            True,
            costs_adventure_mana=False,
        )

    if loc == "The Sunken Corridor" and any(
        token in folded for token in ("track", "footprint", "stop", "stopy", "stoup")
    ):
        slug = location_slug(loc)
        key = track_flag(slug)
        if flags.get(key):
            return TurnResult(
                action,
                [
                    "Wet footprints still lead toward the pale light beneath the shrine doors.",
                ],
                False,
                costs_adventure_mana=False,
            )
        flags[key] = True
        flags["shrine_trail_noted"] = True
        location = LOCATIONS[loc]
        return TurnResult(
            action,
            [
                f"New discovery: {location.track_discovery}",
                "Mara's lantern catches the same trail toward the shrine.",
            ],
            True,
            costs_adventure_mana=False,
        )

    if loc == "The Underground River" and any(
        token in folded for token in ("chain", "ferry", "řetěz", "retez", "převoz", "prevoz")
    ):
        slug = location_slug(loc)
        key = clue_flag(slug)
        if not flags.get(key):
            flags[key] = True
            location = LOCATIONS[loc]
            return TurnResult(
                action,
                [
                    f"New discovery: {location.clue_discovery}",
                    "You could secure the chain's far end or study where it was dragged into the dark.",
                ],
                True,
                costs_adventure_mana=False,
            )
        from .waterway_arc import river_crossing_complete

        if river_crossing_complete(flags):
            if flags.get(FLAG_RIVER_CHAIN_SECURED):
                line = "The ferry chain is lashed tight to the stones — the current tugs but cannot pull it free."
            elif flags.get("river_shard_parted"):
                line = "The water still remembers the Echo shard's silence — the crypt side stays reachable."
            else:
                line = "You already crossed these links — the crypt side remains open to you."
            return TurnResult(action, [line], False, costs_adventure_mana=False)
        return TurnResult(
            action,
            [
                "The broken chain vanishes into the black water. "
                "You could secure the far end (Athletics), carefully balance along it (Acrobatics), "
                "or — if you carry an Echo shard — resonate it to part the current.",
            ],
            False,
            costs_adventure_mana=False,
        )

    if loc == "The Goblin Market" and ("stall" in folded or "nib" in folded):
        discovery, is_new = exploration_discovery_message(character, kind="clue")
        lines = [discovery]
        if is_new:
            lines.append("Speak with Caldus at the shrine before pressing Nib about theft.")
        return TurnResult(
            action,
            lines,
            is_new,
            costs_adventure_mana=False,
        )

    return None


def try_river_chain_secure(
    engine: GameEngine,
    character: CharacterState,
    action: str,
) -> TurnResult | None:
    """Athletics check to lash the broken ferry chain — no surprise combat on failure."""
    if character.in_combat or character.location != "The Underground River":
        return None
    folded = _fold_action(action)
    securing = any(
        token in folded
        for token in (
            "secure",
            "lash",
            "tie",
            "far end",
            "druh",
            "konec",
            "zajist",
            "připev",
            "pripev",
        )
    )
    if not securing:
        return None
    flags = character.quest_flags
    slug = location_slug("The Underground River")
    if not flags.get(clue_flag(slug)):
        return None
    from .waterway_arc import river_crossing_complete

    if flags.get(FLAG_RIVER_CHAIN_SECURED):
        return TurnResult(
            action,
            ["The ferry chain is already secured to the stone."],
            False,
            costs_adventure_mana=False,
        )
    if river_crossing_complete(flags):
        return TurnResult(
            action,
            ["The crossing is already open; lashing the ferry again will not change it."],
            False,
            costs_adventure_mana=False,
        )
    from app.campaign_facts import record_fact_for_quest_flag

    roll, success, _detail = engine.skill_check(character, "Athletics", RIVER_CHAIN_ATHLETICS_DC)
    if success:
        flags[FLAG_RIVER_CHAIN_SECURED] = True
        record_fact_for_quest_flag(character, FLAG_RIVER_CHAIN_SECURED)
        return TurnResult(
            action,
            [
                f"Athletics check {roll.total} vs DC {RIVER_CHAIN_ATHLETICS_DC} — success.",
                "You lash the chain to a cracked pillar. The current still whispers, but the ferry line holds.",
                "The secured crossing opens a safer path toward the Forgotten Crypt — Mara will want to hear this.",
            ],
            True,
            costs_adventure_mana=False,
        )
    first_slip = not flags.get(FLAG_RIVER_CHAIN_SLIPPED)
    if first_slip:
        flags[FLAG_RIVER_CHAIN_SLIPPED] = True
        record_fact_for_quest_flag(character, FLAG_RIVER_CHAIN_SLIPPED)
    return TurnResult(
        action,
        [
            f"Athletics check {roll.total} vs DC {RIVER_CHAIN_ATHLETICS_DC} — failure.",
            "Your knot slips in the wet dark. You pull back soaked and shaken — the chain is still loose in the current.",
            "You can try again, or return to Mara with the unfinished work.",
        ],
        first_slip,
        costs_adventure_mana=False,
    )

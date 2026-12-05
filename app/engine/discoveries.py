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


def primary_discoveries_exhausted(character: CharacterState) -> bool:
    """True when this location's authored track and clue are both logged."""
    return next_primary_discovery_kind(character) is None and character.location in LOCATIONS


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
    return exhausted_revisit_guidance(character)


def exhausted_revisit_guidance(character: CharacterState) -> str:
    """Authored next-step when primary discoveries are spent — not a fake new clue."""
    loc = character.location
    flags = character.quest_flags
    base = (
        f"You take another careful look around {loc}. "
        "Nothing new stands out beyond what you already logged."
    )
    hint = ""
    if loc == "The Whispering Cellar":
        if flags.get("cellar_panel_opened"):
            hint = " The open panel still leads to the Sunken Corridor — press onward."
        elif flags.get("cellar_panel_marked"):
            hint = " The stone panel still waits to be forced, worked, or opened by the tracks."
        else:
            hint = " Inspect the stone panel or travel to the Sunken Corridor when ready."
    elif loc == "The Sunken Corridor":
        if not (flags.get("mara_warned") or flags.get("heard_waterway_danger")):
            hint = " Mara still waits with a lantern — talk to her before the waterway claims another traveler."
        else:
            from .waterway_arc import river_crossing_complete, stalker_challenge_resolved

            if not stalker_challenge_resolved(flags):
                hint = " Listen for the waterway stalker, or follow the current to the Underground River."
            elif not river_crossing_complete(flags):
                hint = " Follow the waterway to the Underground River, or take the shrine trail ahead."
            else:
                hint = " The waterway work is done — the shrine, vault route, or river crossing await."
    elif loc == "The Shrine of the Forgotten":
        if not flags.get("bell_quest_accepted") and not flags.get("bell_quest_complete"):
            hint = " Caldus still needs someone to recover the stolen shrine bell."
        elif flags.get("bell_acquired") and not flags.get("bell_quest_complete"):
            hint = " Return the shrine bell to Caldus to settle the quest."
        elif flags.get("bell_quest_complete") and not flags.get("vault_unlocked"):
            hint = " Speak with Caldus again — he can reveal the vault route."
        elif flags.get("vault_unlocked"):
            hint = " The vault route is open — travel toward the Vault of Echoes when ready."
        else:
            hint = " The Goblin Market lies ahead if you still need the bell from Nib."
    elif loc == "The Goblin Market":
        if flags.get("bell_quest_accepted") and not (
            flags.get("bell_acquired") or flags.get("bell_found")
        ):
            hint = " Ask Nib about the shrine bell, or trade at his stall."
        elif flags.get("bandit_shrine_evidence") and not flags.get("vault_briefed_bandits"):
            carries_ledger = any(
                "shrine goods ledger" in item.casefold() for item in character.inventory
            )
            caldus_ready = flags.get("bell_quest_complete") and (
                flags.get("vault_hint_given") or flags.get("vault_unlocked")
            )
            if flags.get("nib_ledger_bargain_resolved") and carries_ledger and caldus_ready:
                hint = (
                    " Nib's bargain is settled — take the Shrine goods ledger to Caldus "
                    "at the Shrine of the Forgotten."
                )
            elif flags.get("nib_ledger_bargain_resolved") and carries_ledger:
                hint = (
                    " Keep the ledger ready for Caldus once the shrine bell and vault path are settled."
                )
            elif carries_ledger and not flags.get("nib_ledger_bargain_resolved"):
                hint = (
                    " Confront Nib with the Shrine goods ledger here, or carry it to Caldus "
                    "at the shrine when he will hear vault lore."
                )
            else:
                hint = " You already hold bandit evidence — Nib or Caldus may care, or press on."
        elif flags.get("bandit_shrine_evidence"):
            hint = " The market already knows you carried bandit proof; press on when ready."
        else:
            hint = " The Bandit Camp trails from this market if you want more proof."
    elif loc == "The Bandit Camp":
        if not flags.get("bandit_shrine_evidence"):
            hint = " The bounty, stealth, bluff, or a fight can still yield shrine-theft evidence."
        else:
            hint = " You have what you came for — return to the Goblin Market with the ledger."
    elif loc == "The Vault of Echoes":
        from .chapter_one_prep import FLAG_WARDEN_BELL_WEAKNESS, vault_approach_prep_facts

        prep_bits = vault_approach_prep_facts(character)
        if not flags.get("vault_first_descent_story_awarded"):
            hint = " Survive the vault's first descent, then press toward the Bell Warden's Pit."
        elif any("Optional:" in line for line in prep_bits) or (
            any(item.casefold() == "echo shard" for item in character.inventory)
            and not flags.get(FLAG_WARDEN_BELL_WEAKNESS)
        ):
            hint = (
                " Optional prep still waits here — Echo shard on the bells, or the chained captive — "
                "before you descend to the Bell Warden's Pit (level 3+)."
            )
        else:
            hint = " The Bell Warden's Pit waits below when you are at least level 3."
    elif loc == "The Bell Warden's Pit":
        if not flags.get("chapter_one_complete"):
            from .chapter_one_prep import vault_pit_risk_summary

            hint = " " + vault_pit_risk_summary(character)
        else:
            hint = " The chapter's toll is paid; the vault corridor remains open behind you."
    elif loc == "The Forgotten Crypt":
        if not flags.get("crypt_relic_claimed"):
            hint = " The sarcophagus still waits for a careful investigation."
        else:
            hint = " The relic is claimed — the vault or river routes can take you onward."
    elif loc == "The Underground River":
        from .waterway_arc import river_crossing_complete

        if not flags.get(clue_flag(location_slug(loc))):
            hint = " Inspect the broken ferry chain before you trust the crossing."
        elif not river_crossing_complete(flags):
            hint = (
                " Secure the chain (Athletics), balance it (Acrobatics), "
                "or spend an Echo shard if you carry one."
            )
        else:
            hint = " The crossing is open — the Forgotten Crypt or corridor await."
    return base + hint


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
    from .intent import keyword_family_refused

    if keyword_family_refused(folded, "secure"):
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

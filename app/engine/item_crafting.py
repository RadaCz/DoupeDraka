"""Green-shard craft (layer 3) and imbue (layer 5).

Inventory changes go through equipment add/remove only. The story Echo shard
is never a shard, a reagent, or an enchantment target.
"""

from __future__ import annotations

import random
import re

from .chapter_one_prep import ECHO_SHARD_LABEL
from .equipment import (
    GREEN_SHARD_LABEL,
    add_carried_item,
    item_kind,
    remove_carried_item,
    sync_item_instances,
)
from .models import CharacterState

# Provisional first-slice reagent. Which enemy drops it is still open.
REAGENT_LABEL = "spark residue"

# Signed mundane pool: existing catalog gear, no Echo/quest rows, no Shortsword +1,
# no potions or ammunition. design/equipment-five-layer.md is the record.
GREEN_CRAFT_LOOT: tuple[str, ...] = (
    "shortsword",
    "longsword",
    "rapier",
    "mace",
    "dagger",
    "longbow",
    "shortbow",
    "light crossbow",
    "heavy crossbow",
    "javelin",
    "spear",
    "handaxe",
    "quarterstaff",
    "leather armor",
    "studded leather",
    "scale mail",
    "chain mail",
    "shield",
)

_MAGIC_WEAPON = {
    "spell": "magic weapon",
    "attack_bonus": 1,
    "damage_dice": "",
    "damage_type": "",
}
_FIRE_BOLT = {
    "spell": "fire bolt",
    "attack_bonus": 0,
    "damage_dice": "1d4",
    "damage_type": "fire",
}

_ECHO_NAME = re.compile(r"\becho shard\b|\bútržek echa\b|\butrzek echa\b", re.IGNORECASE)


def _fold(text: str) -> str:
    return re.sub(r"\s+", " ", text.casefold()).strip()


def _lang(character: CharacterState) -> str:
    return "cs" if getattr(character, "narration_language", None) == "cs" else "en"


def _count(character: CharacterState, label: str) -> int:
    needle = label.casefold().strip()
    return sum(1 for item in character.inventory if str(item).casefold().strip() == needle)


def _spell_payload(folded: str) -> dict | str | None:
    magic = bool(
        re.search(r"\bmagic weapon\b|\bmagick[aá] zbra[nň]\b|\bmagicka zbran\b|\+1\b", folded)
    )
    fire = bool(re.search(r"\bfire bolt\b|\bfirebolt\b|\bohniv|\bohe[nň]\b|\bfire\b", folded))
    if magic and fire:
        return "both"
    if magic:
        return dict(_MAGIC_WEAPON)
    if fire:
        return dict(_FIRE_BOLT)
    return None


def _crafted_names(character: CharacterState) -> list[str]:
    names: list[str] = []
    seen: set[str] = set()
    for entry in character.item_instances:
        if not entry.get("crafted_from_green"):
            continue
        name = str(entry.get("name") or "").strip()
        key = name.casefold()
        if not name or key in seen or key == ECHO_SHARD_LABEL.casefold():
            continue
        if item_kind(name) == "shard":
            continue
        seen.add(key)
        names.append(name)
    return names


def _named_crafted(character: CharacterState, folded: str) -> list[str]:
    return [name for name in _crafted_names(character) if name.casefold() in folded]


def _crafted_entry(character: CharacterState, label: str) -> dict | None:
    key = label.casefold().strip()
    found = None
    for entry in character.item_instances:
        if str(entry.get("name", "")).casefold().strip() != key:
            continue
        if entry.get("crafted_from_green"):
            found = entry
    return found


def _mark_crafted(character: CharacterState, label: str) -> None:
    key = label.casefold().strip()
    for entry in reversed(character.item_instances):
        if str(entry.get("name", "")).casefold().strip() != key:
            continue
        if entry.get("crafted_from_green"):
            continue
        entry["crafted_from_green"] = True
        return


def craft_green_shards(
    character: CharacterState,
    rng: random.Random,
    *,
    in_combat: bool,
) -> tuple[bool, str]:
    """Fuse five Green shard rows into one signed-loot item. No-op when short."""
    lang = _lang(character)
    if in_combat or character.in_combat:
        return False, (
            "V boji zelené střepy neskládáš."
            if lang == "cs"
            else "You cannot fuse shards during a fight."
        )
    if _count(character, GREEN_SHARD_LABEL) < 5:
        return False, (
            "Na složení potřebuješ pět zelených střepů."
            if lang == "cs"
            else "You need five green shards to fuse them."
        )
    label = rng.choice(GREEN_CRAFT_LOOT)
    for _ in range(5):
        if not remove_carried_item(character, GREEN_SHARD_LABEL):
            return False, (
                "Zelené střepy se nespojily."
                if lang == "cs"
                else "The green shards do not fuse."
            )
    add_carried_item(character, label)
    _mark_crafted(character, label)
    sync_item_instances(character)
    return True, (
        f"Pět zelených střepů se složí v {label}."
        if lang == "cs"
        else f"Five green shards fuse into {label}."
    )


def imbue_crafted_gear(
    character: CharacterState,
    action: str,
    *,
    in_combat: bool,
) -> tuple[bool, str]:
    """Pay one green shard or one spark residue, then flag crafted gear.

    Rejects leave inventory, gold, and the Echo shard untouched.
    """
    lang = _lang(character)
    folded = _fold(action)
    if in_combat or character.in_combat:
        return False, (
            "V boji předmět neočaruješ."
            if lang == "cs"
            else "You cannot imbue gear during a fight."
        )
    payload = _spell_payload(folded)
    if payload == "both":
        return False, (
            "Řekni jedno kouzlo — magická zbraň, nebo ohnivý šleh."
            if lang == "cs"
            else "Name one spell — magic weapon, or fire bolt."
        )
    if not isinstance(payload, dict):
        return False, (
            "Řekni kouzlo: magická zbraň, nebo ohnivý šleh."
            if lang == "cs"
            else "Name a spell to imbue: magic weapon, or fire bolt."
        )
    named = _named_crafted(character, folded)
    if _ECHO_NAME.search(folded) and not named:
        return False, (
            "Útržek echa očarovat nejde."
            if lang == "cs"
            else "The Echo shard cannot be enchanted."
        )
    if len(named) == 1:
        target = named[0]
    elif len(named) > 1:
        return False, (
            "Řekni, který zelený kus chceš očarovat."
            if lang == "cs"
            else "Say which green-crafted item you want to imbue."
        )
    else:
        crafted = _crafted_names(character)
        if len(crafted) != 1:
            return False, (
                "Očarovat jde jen výbavu složenou ze zelených střepů."
                if lang == "cs"
                else "You can only imbue gear fused from green shards."
            )
        target = crafted[0]
    if target.casefold() == ECHO_SHARD_LABEL.casefold():
        return False, (
            "Útržek echa očarovat nejde."
            if lang == "cs"
            else "The Echo shard cannot be enchanted."
        )
    entry = _crafted_entry(character, target)
    if entry is None:
        return False, (
            "Očarovat jde jen výbavu složenou ze zelených střepů."
            if lang == "cs"
            else "You can only imbue gear fused from green shards."
        )
    existing = entry.get("enchantment")
    if isinstance(existing, dict) and existing.get("spell"):
        return False, (
            "Ten kus už kouzlo nese."
            if lang == "cs"
            else "That item already holds an enchantment."
        )
    has_shard = _count(character, GREEN_SHARD_LABEL) >= 1
    has_reagent = _count(character, REAGENT_LABEL) >= 1
    if not has_shard and not has_reagent:
        return False, (
            "Na očarování potřebuješ zelený střep nebo jiskřivý zbytek."
            if lang == "cs"
            else "You need a green shard or spark residue to imbue that."
        )
    paid = (
        remove_carried_item(character, GREEN_SHARD_LABEL)
        if has_shard
        else remove_carried_item(character, REAGENT_LABEL)
    )
    if not paid:
        return False, (
            "Očarování se nepovedlo."
            if lang == "cs"
            else "The enchantment does not take."
        )
    entry = _crafted_entry(character, target)
    if entry is None:
        return False, (
            "Očarování se nepovedlo."
            if lang == "cs"
            else "The enchantment does not take."
        )
    entry["enchantment"] = {
        "spell": str(payload["spell"]),
        "attack_bonus": int(payload["attack_bonus"]),
        "damage_dice": str(payload["damage_dice"]),
        "damage_type": str(payload["damage_type"]),
    }
    sync_item_instances(character)
    spell = payload["spell"]
    return True, (
        f"Kouzlo {spell} se vpije do {target}."
        if lang == "cs"
        else f"You imbue {target} with {spell}."
    )

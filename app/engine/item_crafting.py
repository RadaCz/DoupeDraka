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
    WHITE_SHARD_LABEL,
    add_carried_item,
    item_kind,
    remove_carried_item,
    sync_item_instances,
)
from .models import CharacterState

# The first defeated shadow leaves one of these. It is not a green shard.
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
    "damage_bonus": 1,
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
_DISMANTLE_VERB = re.compile(
    r"\b(?:dismantle|break down|rozeber\w*|rozeb\w*|rozlo[zž]\w*)\b",
    re.IGNORECASE,
)
_DISMANTLE = re.compile(
    r"\b(?:dismantle|break down|rozeber\w*|rozeb\w*|rozlo[zž]\w*)\b(?:\s+(?:the|a|my|ten|tu))?\s+(.+)$",
    re.IGNORECASE,
)
_WHITE_SHARD = re.compile(
    r"\bwhite\s+shards?\b|\bb[ií]l\w*\s+st[rř]ep\w*",
    re.IGNORECASE,
)
_SPARE_KINDS = frozenset({"weapon", "armor", "shield"})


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


def _named_mundane_weapon(character: CharacterState, folded: str) -> str | list[str] | None:
    """A carried weapon named in the phrase that was not fused from green shards."""
    hits: list[str] = []
    for item in character.inventory:
        label = str(item).strip()
        key = label.casefold()
        if not key or key not in folded:
            continue
        if item_kind(label) != "weapon":
            continue
        if key == ECHO_SHARD_LABEL.casefold():
            continue
        if _crafted_entry(character, label) is not None:
            continue
        if label not in hits:
            hits.append(label)
    if len(hits) > 1:
        return hits
    if len(hits) == 1:
        return hits[0]
    return None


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


def _is_equipped(character: CharacterState, label: str) -> bool:
    key = label.casefold().strip()
    for entry in character.item_instances:
        if str(entry.get("name", "")).casefold().strip() != key:
            continue
        if entry.get("equipped_slot") in {"weapon", "armor", "shield"} or entry.get("equipped"):
            return True
    return False


def _weapon_rows(character: CharacterState) -> int:
    return sum(1 for item in character.inventory if item_kind(str(item)) == "weapon")


def dismantle_spare_gear(
    character: CharacterState,
    action: str,
    *,
    in_combat: bool,
) -> tuple[bool, str]:
    """Turn one unequipped, non-quest weapon or armor into a white shard.

    The Echo shard is not gear and is never removed. Equipped pieces and the
    last weapon stay in the pack.
    """
    lang = _lang(character)
    if in_combat or character.in_combat:
        return False, (
            "V boji výbavu nerozebíráš."
            if lang == "cs"
            else "You cannot dismantle gear during a fight."
        )
    match = _DISMANTLE.search(action.strip())
    if not match:
        return False, (
            "Řekni, kterou volnou výbavu chceš rozebrat."
            if lang == "cs"
            else "Name the spare gear you want to dismantle."
        )
    if _ECHO_NAME.search(action):
        return False, (
            "Útržek echa není střep a rozebrat ho nejde."
            if lang == "cs"
            else "The Echo shard is not a crafting shard and cannot be dismantled."
        )
    from .equipment import resolve_inventory_label

    label = resolve_inventory_label(character.inventory, match.group(1).strip(" ."))
    if label is None:
        return False, (
            "Tohle v batohu nemáš."
            if lang == "cs"
            else "You are not carrying that."
        )
    if label.casefold().strip() == ECHO_SHARD_LABEL.casefold():
        return False, (
            "Útržek echa není střep a rozebrat ho nejde."
            if lang == "cs"
            else "The Echo shard is not a crafting shard and cannot be dismantled."
        )
    kind = item_kind(label)
    if kind not in _SPARE_KINDS:
        return False, (
            "Rozebrat jde jen volnou zbraň, zbroj, nebo štít."
            if lang == "cs"
            else "You can only dismantle a spare weapon, armor, or shield."
        )
    if _is_equipped(character, label):
        return False, (
            "Tohle máš na sobě. Odlož to, než to rozebereš."
            if lang == "cs"
            else "You are still wearing that. Stow it before you dismantle it."
        )
    if kind == "weapon" and _weapon_rows(character) <= 1:
        return False, (
            "Poslední zbraň nerozebeš."
            if lang == "cs"
            else "You will not dismantle your only weapon."
        )
    if not remove_carried_item(character, label):
        return False, (
            "Tohle se nepodařilo rozebrat."
            if lang == "cs"
            else "That piece does not come apart."
        )
    add_carried_item(character, WHITE_SHARD_LABEL)
    return True, (
        f"Rozebíráš {label} na bílý střep."
        if lang == "cs"
        else f"You dismantle the {label} into a white shard."
    )


def craft_white_shards(
    character: CharacterState,
    *,
    in_combat: bool,
) -> tuple[bool, str]:
    """Fuse five White shard rows into one Green shard. No roll, no Echo change."""
    lang = _lang(character)
    if in_combat or character.in_combat:
        return False, (
            "V boji bílé střepy neskládáš."
            if lang == "cs"
            else "You cannot fuse shards during a fight."
        )
    if _count(character, WHITE_SHARD_LABEL) < 5:
        return False, (
            "Na zelený střep potřebuješ pět bílých."
            if lang == "cs"
            else "You need five white shards to fuse them."
        )
    for _ in range(5):
        if not remove_carried_item(character, WHITE_SHARD_LABEL):
            return False, (
                "Bílé střepy se nespojily."
                if lang == "cs"
                else "The white shards do not fuse."
            )
    add_carried_item(character, GREEN_SHARD_LABEL)
    return True, (
        "Pět bílých střepů se složí v jeden zelený."
        if lang == "cs"
        else "Five white shards fuse into one green shard."
    )


def mentions_white_shards(action: str) -> bool:
    return _WHITE_SHARD.search(action) is not None


def mentions_dismantle(action: str) -> bool:
    return _DISMANTLE_VERB.search(action) is not None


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


def _imbue_carried_weapon(
    character: CharacterState,
    target: str,
    payload: dict,
    *,
    lang: str,
) -> tuple[bool, str]:
    """One green shard and one spark residue imbue a weapon the player already carries.

    Green-crafted gear keeps its own cost. This path does not spend the Echo shard.
    """
    if _count(character, GREEN_SHARD_LABEL) < 1 or _count(character, REAGENT_LABEL) < 1:
        return False, (
            "Na zbraň, kterou už neseš, potřebuješ zelený střep a jiskřivý zbytek."
            if lang == "cs"
            else "A weapon you already carry needs one green shard and one spark residue."
        )
    entry = next(
        (
            row for row in character.item_instances
            if str(row.get("name", "")).casefold().strip() == target.casefold()
            and not row.get("crafted_from_green")
        ),
        None,
    )
    if entry is None:
        return False, (
            "Tu zbraň u sebe nemáš."
            if lang == "cs"
            else "You are not carrying that weapon."
        )
    existing = entry.get("enchantment")
    if isinstance(existing, dict) and existing.get("spell"):
        return False, (
            "Ten kus už kouzlo nese."
            if lang == "cs"
            else "That item already holds an enchantment."
        )
    if not remove_carried_item(character, GREEN_SHARD_LABEL):
        return False, (
            "Očarování se nepovedlo."
            if lang == "cs"
            else "The enchantment does not take."
        )
    if not remove_carried_item(character, REAGENT_LABEL):
        return False, (
            "Očarování se nepovedlo."
            if lang == "cs"
            else "The enchantment does not take."
        )
    entry = next(
        (
            row for row in character.item_instances
            if str(row.get("name", "")).casefold().strip() == target.casefold()
        ),
        None,
    )
    if entry is None:
        return False, (
            "Očarování se nepovedlo."
            if lang == "cs"
            else "The enchantment does not take."
        )
    entry["enchantment"] = {
        "spell": str(payload["spell"]),
        "attack_bonus": int(payload["attack_bonus"]),
        "damage_bonus": int(payload.get("damage_bonus") or 0),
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
    mundane = None if named else _named_mundane_weapon(character, folded)
    if isinstance(mundane, list):
        return False, (
            "Řekni, kterou zbraň chceš očarovat."
            if lang == "cs"
            else "Say which weapon you want to imbue."
        )
    if isinstance(mundane, str):
        return _imbue_carried_weapon(character, mundane, payload, lang=lang)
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
        "damage_bonus": int(payload.get("damage_bonus") or 0),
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

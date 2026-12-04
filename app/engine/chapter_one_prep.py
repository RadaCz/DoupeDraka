"""Chapter-one preparation flags: echo shard, vault prisoner (Sprint AE-2)."""

from __future__ import annotations

import re

from .equipment import sync_item_instances
from .models import CharacterState, TurnResult

VAULT_LOCATION = "The Vault of Echoes"
FLAG_WARDEN_BELL_WEAKNESS = "warden_bell_weakness"
FLAG_WARDEN_WEAKNESS_SPENT = "warden_bell_weakness_spent"
FLAG_VAULT_BRIEFED_BANDITS = "vault_briefed_bandits"
FLAG_VAULT_BRIEFED_BANDITS_SPENT = "vault_briefed_bandits_spent"
COMBAT_FLAG_BELL_WARDEN_WEAKNESS_ADVANTAGE = "bell_warden_weakness_advantage"
ECHO_SHARD_LABEL = "Echo shard"
PRISONER_FREED_FLAG = "mc_freed_prisoner"
PRISONER_ABANDONED_FLAG = "mc_abandoned_prisoner"
VAULT_HAZARD_ABANDON_DC_BONUS = 2


def _fold(action: str) -> str:
    return re.sub(r"\s+", " ", action.casefold()).strip()


def _has_echo_shard(character: CharacterState) -> bool:
    return any(item.casefold() == ECHO_SHARD_LABEL.casefold() for item in character.inventory)


def try_echo_shard_vault(character: CharacterState, action: str) -> TurnResult | None:
    """Use echo shard in the Vault to reveal Bell Warden bell weakness (one time)."""
    if character.location != VAULT_LOCATION or character.in_combat:
        return None
    folded = _fold(action)
    if not any(
        token in folded
        for token in (
            "echo shard",
            "use echo",
            "resonate",
            "shard",
            "warden",
            "bell weakness",
            "ozvěn",
            "střep",
        )
    ):
        return None
    if not any(verb in folded for verb in ("use", "hold", "resonate", "study", "použij", "vyslechn")):
        return None

    flags = character.quest_flags
    if flags.get(FLAG_WARDEN_BELL_WEAKNESS):
        return TurnResult(
            action,
            ["The shard's echo already mapped the Warden's bells — the insight lingers in your mind."],
            False,
            costs_adventure_mana=False,
        )
    if not _has_echo_shard(character):
        return TurnResult(
            action,
            ["You need an echo shard in your pack to listen to the vault's bells."],
            False,
            costs_adventure_mana=False,
        )
    for item in list(character.inventory):
        if item.casefold() == ECHO_SHARD_LABEL.casefold():
            character.inventory.remove(item)
            break
    sync_item_instances(character)
    flags[FLAG_WARDEN_BELL_WEAKNESS] = True
    return TurnResult(
        action,
        [
            "You press the echo shard to a rusted bell-chain. The shard crumbles to dust but "
            "the tone reveals a hairline flaw — your first strike against the Bell Warden will have advantage.",
            "The echo shard is consumed.",
        ],
        True,
        costs_adventure_mana=False,
    )


def vault_hazard_dc_bonus(quest_flags: dict) -> int:
    if quest_flags.get(PRISONER_ABANDONED_FLAG):
        return VAULT_HAZARD_ABANDON_DC_BONUS
    return 0


def prisoner_freed_blocks_enemy_reaction(character: CharacterState) -> str | None:
    """Narration when the Bell Warden's reaction is suppressed (round 1)."""
    if not character.combatant:
        return None
    if character.combatant.get("template_key") != "bell_warden":
        return None
    if not character.quest_flags.get(PRISONER_FREED_FLAG):
        return None
    if character.combat_round >= 2:
        return None
    return (
        "The scribe you freed still echoes through the vault — "
        "the Bell Warden cannot marshal a reaction this round."
    )


def apply_bell_warden_weakness_advantage(character: CharacterState, monster_key: str) -> bool:
    flags = character.quest_flags
    if monster_key != "bell_warden":
        return False
    if not flags.get(FLAG_WARDEN_BELL_WEAKNESS) or flags.get(FLAG_WARDEN_WEAKNESS_SPENT):
        return False
    character.combat_flags[COMBAT_FLAG_BELL_WARDEN_WEAKNESS_ADVANTAGE] = True
    return True


def consume_bell_warden_weakness(character: CharacterState, monster_key: str) -> None:
    flags = character.quest_flags
    if monster_key != "bell_warden":
        return
    if flags.get(FLAG_WARDEN_BELL_WEAKNESS) and not flags.get(FLAG_WARDEN_WEAKNESS_SPENT):
        flags[FLAG_WARDEN_WEAKNESS_SPENT] = True
        character.combat_flags.pop(COMBAT_FLAG_BELL_WARDEN_WEAKNESS_ADVANTAGE, None)
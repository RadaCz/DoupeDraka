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
# Loud Athletics free — still mercy XP, but the Warden keeps round-one reaction.
PRISONER_FREED_NOISY_FLAG = "mc_freed_prisoner_noisy"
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
    # Word boundaries so "fuse" does not count as "use" and eat the Echo shard.
    if not any(re.search(rf"\b{re.escape(verb)}\b", folded) for verb in ("use", "hold", "resonate", "study", "použij", "vyslechn")):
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
    from app.campaign_facts import record_fact_for_quest_flag

    record_fact_for_quest_flag(character, FLAG_WARDEN_BELL_WEAKNESS)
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
    # Chains yanked by force still freed the scribe, but the vault heard — no soft open.
    if character.quest_flags.get(PRISONER_FREED_NOISY_FLAG):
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


def vault_approach_prep_facts(character: CharacterState) -> list[str]:
    """Read-only status lines so Vault/Pit prep feels intentional without forcing every option."""
    flags = character.quest_flags
    lines: list[str] = []

    if flags.get(FLAG_VAULT_BRIEFED_BANDITS_SPENT):
        lines.append(
            "Caldus's Bell Chorus coaching is spent — the first Wisdom save already used the easier DC."
        )
    elif flags.get(FLAG_VAULT_BRIEFED_BANDITS):
        lines.append(
            "Caldus's ledger briefing still holds: the first Bell Chorus Wisdom save will be DC 11 instead of 13."
        )
    elif flags.get("bandit_shrine_evidence") and flags.get("bell_quest_complete") and (
        flags.get("vault_hint_given") or flags.get("vault_unlocked")
    ):
        if any("shrine goods ledger" in item.casefold() for item in character.inventory):
            lines.append(
                "Optional: show Caldus the Shrine goods ledger at the shrine for easier Bell Chorus resistance."
            )

    if flags.get(FLAG_WARDEN_WEAKNESS_SPENT):
        lines.append("The Echo shard's bell flaw was already spent on your first strike.")
    elif flags.get(FLAG_WARDEN_BELL_WEAKNESS):
        lines.append(
            "Echo-shard insight ready: your first attack against the Bell Warden will have advantage."
        )
    elif _has_echo_shard(character):
        lines.append(
            "Optional: use the Echo shard on the vault bells once — it is consumed, but the first Warden strike gains advantage."
        )

    if flags.get(PRISONER_FREED_FLAG):
        if flags.get(PRISONER_FREED_NOISY_FLAG):
            lines.append(
                "You wrenched the scribe free — they fled, but the vault noise means the Bell Warden "
                "still has its reaction in round one."
            )
        else:
            lines.append(
                "The freed scribe's escape still unsettles the bells — the Bell Warden cannot use a reaction in round one."
            )
    elif flags.get(PRISONER_ABANDONED_FLAG):
        from .combat_effects import VAULT_GUILT_HAZARD_FLAG

        if flags.get(VAULT_GUILT_HAZARD_FLAG):
            lines.append(
                "The abandoned prisoner's fear already answered once — the guilt tremor has struck."
            )
        else:
            lines.append(
                "The abandoned prisoner's fear still hardens this vault — "
                "the next falling-stone Dexterity save is 2 harder (DC +2)."
            )
    elif character.location == VAULT_LOCATION:
        # Pending moral only once the captive is in play; avoid spoiling before hazard.
        from .combat_effects import VAULT_HAZARD_FLAG
        from .moral_choices import get_moral_choice_for_location

        choice = get_moral_choice_for_location(VAULT_LOCATION)
        if choice and not flags.get(choice.flag_key) and flags.get(VAULT_HAZARD_FLAG):
            lines.append(
                "Optional: free or leave the chained captive — mercy can blunt the Warden's first reaction; abandonment worsens vault hazards."
            )

    return lines


def vault_pit_risk_summary(character: CharacterState) -> str:
    """One-line Pit risk that names ready prep without inventing new combat math."""
    flags = character.quest_flags
    ready: list[str] = []
    open_opts: list[str] = []
    if flags.get(FLAG_VAULT_BRIEFED_BANDITS) and not flags.get(FLAG_VAULT_BRIEFED_BANDITS_SPENT):
        ready.append("Bell Chorus DC 11 once")
    elif (
        flags.get("bandit_shrine_evidence")
        and flags.get("bell_quest_complete")
        and (flags.get("vault_hint_given") or flags.get("vault_unlocked"))
        and any("shrine goods ledger" in item.casefold() for item in character.inventory)
        and not flags.get(FLAG_VAULT_BRIEFED_BANDITS)
    ):
        open_opts.append("Caldus ledger briefing")
    if flags.get(FLAG_WARDEN_BELL_WEAKNESS) and not flags.get(FLAG_WARDEN_WEAKNESS_SPENT):
        ready.append("first-strike advantage")
    elif _has_echo_shard(character) and not flags.get(FLAG_WARDEN_BELL_WEAKNESS):
        open_opts.append("Echo shard on vault bells")
    if flags.get(PRISONER_FREED_FLAG):
        if flags.get(PRISONER_FREED_NOISY_FLAG):
            ready.append("scribe freed (noisy — Warden keeps round-1 reaction)")
        else:
            ready.append("no Warden reaction in round 1")
    elif flags.get(PRISONER_ABANDONED_FLAG):
        ready.append("vault hazards DC +2")
    parts: list[str] = ["Level 3+ boss fight."]
    if ready:
        parts.append("Ready: " + "; ".join(ready) + ".")
    if open_opts:
        parts.append("Still optional before you strike: " + "; ".join(open_opts) + ".")
    if not ready and not open_opts:
        parts.append("No special preparation recorded — you can still fight.")
    return " ".join(parts)
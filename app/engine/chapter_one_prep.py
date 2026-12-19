"""Chapter-one preparation flags: echo shard, vault prisoner (Sprint AE-2)."""

from __future__ import annotations

import re
from typing import TYPE_CHECKING

from .srd_chapter_one_facts import BANDIT_SHRINE_EVIDENCE_FLAG
from .equipment import sync_item_instances
from .models import CharacterState, TurnResult

if TYPE_CHECKING:
    from .service import GameEngine

VAULT_LOCATION = "The Vault of Echoes"
FLAG_WARDEN_BELL_WEAKNESS = "warden_bell_weakness"
FLAG_WARDEN_WEAKNESS_SPENT = "warden_bell_weakness_spent"
FLAG_VAULT_BRIEFED_BANDITS = "vault_briefed_bandits"
FLAG_VAULT_BRIEFED_BANDITS_SPENT = "vault_briefed_bandits_spent"
# Freed scribe leaves chalk notes — studying them teaches Chorus rhythm (same DC path as Caldus).
FLAG_SCRIBE_CHORUS_TIP = "vault_scribe_chorus_tip"
FLAG_SCRIBE_CHORUS_TIP_SPENT = "vault_scribe_chorus_tip_spent"
FLAG_SCRIBE_CHALK_UNREADABLE = "vault_scribe_chalk_unreadable"
FLAG_DETECT_MAGIC_CHORUS_TIP = "vault_detect_magic_chorus_tip"
FLAG_DETECT_MAGIC_CHORUS_TIP_SPENT = "vault_detect_magic_chorus_tip_spent"
FLAG_CAMP_CHORUS_TIP = "bandit_captain_chorus_tip"
FLAG_CAMP_CHORUS_TIP_SPENT = "bandit_captain_chorus_tip_spent"
SCRIBE_CHALK_NOISY_DC = 12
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


def knows_detect_magic(character: CharacterState) -> bool:
    """True when Detect Magic is legally castable now (prepared vs known by class)."""
    from .spells import spell_is_castable

    return spell_is_castable(character, "Detect Magic")


def spend_level_one_spell_slot(character: CharacterState) -> tuple[bool, str]:
    """Spend one 1st-level slot for exploration Detect Magic. Returns (ok, line)."""
    slots = character.spell_slots or {}
    if int(slots.get(1, 0) or 0) <= 0:
        return False, "You need a 1st-level spell slot to weave Detect Magic here."
    remaining = int(slots.get(1, 0)) - 1
    if remaining <= 0:
        character.spell_slots = {int(k): int(v) for k, v in slots.items() if int(k) != 1}
    else:
        character.spell_slots = {**{int(k): int(v) for k, v in slots.items()}, 1: remaining}
    return True, f"Spell slot level 1 spent; remaining slots: {character.spell_slots}."


def echo_shard_vault_weakness_eligible(character: CharacterState) -> bool:
    """Whether the vault echo-shard weakness chip belongs on the play surface."""
    if character.in_combat or character.location != VAULT_LOCATION:
        return False
    flags = character.quest_flags or {}
    return _has_echo_shard(character) and not flags.get(FLAG_WARDEN_BELL_WEAKNESS)


def caldus_ledger_prep_eligible(flags: dict[str, bool]) -> bool:
    """Whether Caldus can still brief Bell Chorus from the bandit ledger pages."""
    if flags.get("chapter_one_complete") or flags.get("echo_ward_complete"):
        return False
    return bool(
        flags.get(BANDIT_SHRINE_EVIDENCE_FLAG)
        and flags.get("bell_quest_complete")
        and (flags.get("vault_hint_given") or flags.get("vault_unlocked"))
    )


def chorus_prep_active(flags: dict) -> bool:
    """Caldus briefing, scribe chalk, or Detect Magic softens the first Bell Chorus."""
    return bool(chorus_prep_sources(flags))


def chorus_prep_sources(flags: dict) -> list[str]:
    sources: list[str] = []
    if flags.get(FLAG_VAULT_BRIEFED_BANDITS) and not flags.get(FLAG_VAULT_BRIEFED_BANDITS_SPENT):
        sources.append("caldus")
    if flags.get(FLAG_SCRIBE_CHORUS_TIP) and not flags.get(FLAG_SCRIBE_CHORUS_TIP_SPENT):
        sources.append("scribe")
    if flags.get(FLAG_DETECT_MAGIC_CHORUS_TIP) and not flags.get(
        FLAG_DETECT_MAGIC_CHORUS_TIP_SPENT
    ):
        sources.append("detect_magic")
    if flags.get(FLAG_CAMP_CHORUS_TIP) and not flags.get(FLAG_CAMP_CHORUS_TIP_SPENT):
        sources.append("camp")
    return sources


def spend_chorus_prep(flags: dict) -> list[str]:
    """Mark every active Chorus tip spent when the Bell Chorus fires once."""
    spent: list[str] = []
    if flags.get(FLAG_VAULT_BRIEFED_BANDITS) and not flags.get(FLAG_VAULT_BRIEFED_BANDITS_SPENT):
        flags[FLAG_VAULT_BRIEFED_BANDITS_SPENT] = True
        spent.append("caldus")
    if flags.get(FLAG_SCRIBE_CHORUS_TIP) and not flags.get(FLAG_SCRIBE_CHORUS_TIP_SPENT):
        flags[FLAG_SCRIBE_CHORUS_TIP_SPENT] = True
        spent.append("scribe")
    if flags.get(FLAG_DETECT_MAGIC_CHORUS_TIP) and not flags.get(
        FLAG_DETECT_MAGIC_CHORUS_TIP_SPENT
    ):
        flags[FLAG_DETECT_MAGIC_CHORUS_TIP_SPENT] = True
        spent.append("detect_magic")
    if flags.get(FLAG_CAMP_CHORUS_TIP) and not flags.get(FLAG_CAMP_CHORUS_TIP_SPENT):
        flags[FLAG_CAMP_CHORUS_TIP_SPENT] = True
        spent.append("camp")
    return spent


def scribe_chalk_study_eligible(character: CharacterState) -> bool:
    if character.in_combat or character.location != VAULT_LOCATION:
        return False
    flags = character.quest_flags
    if not flags.get(PRISONER_FREED_FLAG):
        return False
    if flags.get(FLAG_SCRIBE_CHORUS_TIP) or flags.get(FLAG_SCRIBE_CHALK_UNREADABLE):
        return False
    if flags.get("chapter_one_complete"):
        return False
    return True


def try_study_scribe_chalk(
    engine: "GameEngine",
    character: CharacterState,
    action: str,
) -> TurnResult | None:
    """Study chalk the freed scribe left — living NPC knowledge that softens Bell Chorus.

    Quiet mercy leaves clear notes. Noisy force-free smudges them: Investigation vs DC 12
    recovers the rhythm once; failure loses the tip for this chapter.
    """
    if character.location != VAULT_LOCATION or character.in_combat:
        return None
    folded = _fold(action)
    studying = any(
        token in folded
        for token in (
            "study the scribe",
            "read the chalk",
            "study the chalk",
            "study the smeared",
            "smeared scribe chalk",
            "scribe chalk",
            "scribe's chalk",
            "scribes chalk",
            "chalk notes",
            "chalk trail",
            "follow the chalk",
            "inspect the chalk",
            "chalk marks",
            "křída",
            "krida",
            "kříd",
            "pisar",
            "písař",
        )
    )
    if not studying:
        return None

    flags = character.quest_flags
    if flags.get("chapter_one_complete"):
        return TurnResult(
            action,
            ["The Bell Warden has fallen. Its bells are silent; no further battle preparation is needed."],
            False,
            costs_adventure_mana=False,
        )
    if not flags.get(PRISONER_FREED_FLAG):
        return TurnResult(
            action,
            [
                "No chalk trail waits here — only a freed scribe leaves readable notes on these stones."
            ],
            False,
            costs_adventure_mana=False,
        )
    if flags.get(FLAG_SCRIBE_CHORUS_TIP):
        return TurnResult(
            action,
            [
                "The scribe's chalk tip has already been spent."
                if flags.get(FLAG_SCRIBE_CHORUS_TIP_SPENT) else
                "You already learned the Bell Chorus rhythm from the scribe's chalk — "
                "it will steady your first Wisdom save in the pit."
            ],
            False,
            costs_adventure_mana=False,
        )
    if flags.get(FLAG_SCRIBE_CHALK_UNREADABLE):
        return TurnResult(
            action,
            [
                "The chalk is ruined beyond reading — the noisy free smeared the scribe's rhythm notes."
            ],
            False,
            costs_adventure_mana=False,
        )

    from app.campaign_facts import record_fact_for_quest_flag

    noisy = bool(flags.get(PRISONER_FREED_NOISY_FLAG))
    if noisy:
        roll, success, detail = engine.skill_check(
            character, "Investigation", SCRIBE_CHALK_NOISY_DC
        )
        skill_facts = {
            "skill": "Investigation",
            "dc": SCRIBE_CHALK_NOISY_DC,
            "total": roll.total,
            "success": success,
            "challenge_id": "vault_scribe_chalk_noisy",
        }
        if not success:
            flags[FLAG_SCRIBE_CHALK_UNREADABLE] = True
            record_fact_for_quest_flag(character, FLAG_SCRIBE_CHALK_UNREADABLE)
            return TurnResult(
                action,
                [
                    f"Investigation check {roll.total} vs DC {SCRIBE_CHALK_NOISY_DC} — failure.{detail}",
                    "Water and chain-crash smeared the scribe's chalk into grey streaks. "
                    "Whatever Bell Chorus tip they meant to leave is lost for this chapter.",
                ],
                True,
                save_facts={"skill": skill_facts},
                costs_adventure_mana=False,
            )
        flags[FLAG_SCRIBE_CHORUS_TIP] = True
        record_fact_for_quest_flag(character, FLAG_SCRIBE_CHORUS_TIP)
        return TurnResult(
            action,
            [
                f"Investigation check {roll.total} vs DC {SCRIBE_CHALK_NOISY_DC} — success.{detail}",
                "Under the smear you recover staggered tick-marks — the scribe's Bell Chorus rhythm.",
                "Your first Bell Chorus Wisdom save in the pit will be easier (DC 11 instead of 13).",
            ],
            True,
            save_facts={"skill": skill_facts},
            costs_adventure_mana=False,
        )

    flags[FLAG_SCRIBE_CHORUS_TIP] = True
    record_fact_for_quest_flag(character, FLAG_SCRIBE_CHORUS_TIP)
    return TurnResult(
        action,
        [
            "Clear chalk ticks climb the vault wall — the freed scribe mapped the Bell Chorus rhythm "
            "before they fled.",
            "Your first Bell Chorus Wisdom save in the pit will be easier (DC 11 instead of 13).",
            "Mercy left knowledge in the stone, not only a quieter opening strike.",
        ],
        True,
        costs_adventure_mana=False,
    )


def try_detect_magic_vault_bells(character: CharacterState, action: str) -> TurnResult | None:
    """Wizard/Cleric Detect Magic reads Bell Chorus rhythm from the vault bells (costs a slot)."""
    if character.location != VAULT_LOCATION or character.in_combat:
        return None
    folded = _fold(action)
    wants = any(
        token in folded
        for token in (
            "detect magic",
            "reveal the vault bells",
            "reveal the bells with",
            "read the bells with",
            "sense magic on the bells",
            "odhal kouzlo",
            "zjisti magii",
        )
    )
    if not wants:
        return None
    if not knows_detect_magic(character):
        return TurnResult(
            action,
            ["You do not know Detect Magic — the vault bells stay mute to you."],
            False,
            costs_adventure_mana=False,
        )
    flags = character.quest_flags
    if flags.get("chapter_one_complete"):
        return TurnResult(
            action,
            ["The Bell Warden has fallen. Its bells are silent; no further battle preparation is needed."],
            False,
            costs_adventure_mana=False,
        )
    if chorus_prep_active(flags) or flags.get(FLAG_DETECT_MAGIC_CHORUS_TIP):
        return TurnResult(
            action,
            [
                "You already know the Bell Chorus rhythm — Detect Magic will not teach it twice."
            ],
            False,
            costs_adventure_mana=False,
        )
    ok, slot_line = spend_level_one_spell_slot(character)
    if not ok:
        return TurnResult(action, [slot_line], False, costs_adventure_mana=False)

    flags[FLAG_DETECT_MAGIC_CHORUS_TIP] = True
    from app.campaign_facts import record_fact_for_quest_flag

    record_fact_for_quest_flag(character, FLAG_DETECT_MAGIC_CHORUS_TIP)
    return TurnResult(
        action,
        [
            "Detect Magic: aura lines crawl across the hanging bells — a staggered pulse you can brace for.",
            "Your first Bell Chorus Wisdom save in the pit will be easier (DC 11 instead of 13).",
            slot_line,
        ],
        True,
        costs_adventure_mana=False,
    )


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
    if flags.get("chapter_one_complete"):
        return TurnResult(
            action,
            ["The Bell Warden has fallen. Its bells are silent; no further battle preparation is needed."],
            False,
            costs_adventure_mana=False,
        )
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
    if flags.get("chapter_one_complete"):
        return ["The Bell Warden has fallen. The silent bells mark your victory."]
    lines: list[str] = []

    if not chorus_prep_active(flags) and flags.get(FLAG_VAULT_BRIEFED_BANDITS_SPENT) and flags.get(FLAG_SCRIBE_CHORUS_TIP_SPENT):
        lines.append(
            "Bell Chorus coaching is spent — the first Wisdom save already used the easier DC."
        )
    elif chorus_prep_active(flags):
        sources = chorus_prep_sources(flags)
        if len(sources) > 1:
            lines.append(
                "Bell Chorus preparation holds from more than one source: the first Wisdom save "
                "will be DC 11 instead of 13."
            )
        elif "scribe" in sources:
            lines.append(
                "The freed scribe's chalk still holds: the first Bell Chorus Wisdom save "
                "will be DC 11 instead of 13."
            )
        elif "detect_magic" in sources:
            lines.append(
                "Detect Magic still maps the vault bells: the first Bell Chorus Wisdom save "
                "will be DC 11 instead of 13."
            )
        elif "camp" in sources:
            lines.append(
                "The captain's Chorus scrap still holds: the first Bell Chorus Wisdom save "
                "will be DC 11 instead of 13."
            )
        else:
            lines.append(
                "Caldus's ledger briefing still holds: the first Bell Chorus Wisdom save will be DC 11 instead of 13."
            )
    else:
        if flags.get(FLAG_VAULT_BRIEFED_BANDITS_SPENT):
            lines.append(
                "Caldus's Bell Chorus coaching is spent — the first Wisdom save already used the easier DC."
            )
        if flags.get(FLAG_SCRIBE_CHORUS_TIP_SPENT):
            lines.append(
                "The scribe's chalk tip is spent — the first Wisdom save already used the easier DC."
            )
        if flags.get(FLAG_SCRIBE_CHALK_UNREADABLE):
            lines.append(
                "The noisy free ruined the scribe's chalk — no Bell Chorus tip remains on these stones."
            )
        elif (
            flags.get(PRISONER_FREED_FLAG)
            and not flags.get(FLAG_SCRIBE_CHORUS_TIP)
            and not flags.get("chapter_one_complete")
        ):
            if flags.get(PRISONER_FREED_NOISY_FLAG):
                lines.append(
                    "Optional: study the smeared scribe chalk (Investigation) — recover their "
                    "Bell Chorus rhythm before the pit."
                )
            else:
                lines.append(
                    "Optional: study the scribe's chalk notes — mercy left a Bell Chorus rhythm tip."
                )
        if (
            not flags.get(FLAG_VAULT_BRIEFED_BANDITS)
            and flags.get(BANDIT_SHRINE_EVIDENCE_FLAG)
            and flags.get("bell_quest_complete")
            and (flags.get("vault_hint_given") or flags.get("vault_unlocked"))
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
    if flags.get("chapter_one_complete"):
        return "The Bell Warden has fallen. The pit is quiet."
    ready: list[str] = []
    open_opts: list[str] = []
    spent: list[str] = []
    if any(flags.get(key) for key in (FLAG_VAULT_BRIEFED_BANDITS_SPENT, FLAG_SCRIBE_CHORUS_TIP_SPENT, FLAG_DETECT_MAGIC_CHORUS_TIP_SPENT, FLAG_CAMP_CHORUS_TIP_SPENT)):
        spent.append("earlier Bell Chorus preparation")
    if flags.get(FLAG_WARDEN_WEAKNESS_SPENT):
        spent.append("Echo shard first-strike advantage")
    if chorus_prep_active(flags):
        ready.append("Bell Chorus DC 11 once")
    else:
        if (
            flags.get(BANDIT_SHRINE_EVIDENCE_FLAG)
            and flags.get("bell_quest_complete")
            and (flags.get("vault_hint_given") or flags.get("vault_unlocked"))
            and any("shrine goods ledger" in item.casefold() for item in character.inventory)
            and not flags.get(FLAG_VAULT_BRIEFED_BANDITS)
        ):
            open_opts.append("Caldus ledger briefing")
        if (
            flags.get(PRISONER_FREED_FLAG)
            and not flags.get(FLAG_SCRIBE_CHORUS_TIP)
            and not flags.get(FLAG_SCRIBE_CHALK_UNREADABLE)
            and not flags.get("chapter_one_complete")
        ):
            open_opts.append("study scribe chalk for Chorus tip")
        if (
            knows_detect_magic(character)
            and int(character.spell_slots.get(1, 0) or 0) > 0
            and not flags.get(FLAG_DETECT_MAGIC_CHORUS_TIP)
            and not flags.get("chapter_one_complete")
        ):
            open_opts.append("Detect Magic on vault bells")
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
        from .combat_effects import VAULT_GUILT_HAZARD_FLAG

        if flags.get(VAULT_GUILT_HAZARD_FLAG):
            spent.append("abandonment guilt tremor")
        else:
            ready.append("vault hazards DC +2")
    parts: list[str] = ["Level 3+ boss fight."]
    if ready:
        parts.append("Ready: " + "; ".join(ready) + ".")
    if open_opts:
        parts.append("Still optional before you strike: " + "; ".join(open_opts) + ".")
    if spent:
        parts.append("Already resolved: " + "; ".join(spent) + ".")
    if not ready and not open_opts:
        parts.append("No active preparation remains — you can still fight." if spent else "No special preparation recorded — you can still fight.")
    return " ".join(parts)
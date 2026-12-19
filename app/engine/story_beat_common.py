"""Shared story-beat helpers — pay inquire vs consent, one-shot skills, combat engage.

Extend these instead of copying Green Hand / Wharf / Camp / River patterns.
Not a parallel engine: thin helpers over existing TurnResult, skill_check, encounters.
"""

from __future__ import annotations

import re
from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from .encounters import build_monster
from .models import CharacterState, TurnResult


def fold_action(action: str) -> str:
    return " ".join((action or "").casefold().split())


def is_price_inquiry(folded: str, *, subjects: tuple[str, ...] = ()) -> bool:
    """True for how-much / cena questions — never treat as payment consent."""
    if re.search(
        r"\b(how\s+much|what\s+(?:does|is)\s+(?:the\s+)?(?:price|cost)|"
        r"price\s+(?:of|for)|cost\s+of|kolik|cena)\b",
        folded,
    ):
        return True
    if subjects and re.search(
        rf"\b({'|'.join(re.escape(s) for s in subjects)})\b", folded
    ) and re.search(r"\b(price|cost|gold|gp|zl|hush)\b", folded):
        # Ferry silt breach: "hush the kobold tunnel with stealth" is a skill attempt, not a gold quote.
        if re.search(
            r"\b(stealth|sneak|hide|quiet|mute|tiše|tise|plíž|pliz)\b",
            folded,
        ) and re.search(r"\bhush\b", folded):
            return False
        if not re.search(r"\b(pay|bribe|buy\s+off|zapla[tť])\b", folded):
            return True
    return False


def is_persuasion_inquiry(folded: str, *, subjects: tuple[str, ...] = ()) -> bool:
    """True when the player asks whether/how persuasion might work — not a Persuasion attempt."""
    if not re.search(
        r"\b(persuade|convince|negotiate|reason with|přesvědč|presvedc)\b",
        folded,
    ):
        return False
    if re.search(
        r"\b(can|could|would|should|is it|are you able|whether|if i (?:can|could)|"
        r"how (?:do|can|would|should)|what (?:would|does|will)|"
        r"ask (?:if|whether)|mohu|m[uů]žu|jde\s+to|zept)\b",
        folded,
    ):
        return True
    if subjects and re.search(
        rf"\b({'|'.join(re.escape(s) for s in subjects)})\b", folded
    ):
        if re.search(r"\b(what|how|why)\b", folded) and not re.search(
            r"\b(persuade|convince)\s+(?:"
            + "|".join(re.escape(s) for s in subjects)
            + r")\s+(?:to|aby)\b",
            folded,
        ):
            return True
    return False


def is_investigation_inquiry(folded: str, *, subjects: tuple[str, ...] = ()) -> bool:
    """True when the player asks whether/how investigation might work — not an Investigation attempt."""
    if not re.search(
        r"\b(investigate|inspect|search|study|examine|prohledej|prozkoumej)\b",
        folded,
    ):
        return False
    if re.search(
        r"\b(can|could|would|should|is it|are you able|whether|if i (?:can|could)|"
        r"how (?:do|can|would|should)|what (?:would|does|will|happens)|"
        r"ask (?:if|whether)|mohu|m[uů]žu|jde\s+to|zept)\b",
        folded,
    ):
        return True
    if subjects and re.search(
        rf"\b({'|'.join(re.escape(s) for s in subjects)})\b", folded
    ):
        if re.search(r"\b(what|how|why)\b", folded) and not re.search(
            r"\b(investigate|inspect|search|study|examine|prohledej|prozkoumej)\s+(?:"
            + "|".join(re.escape(s) for s in subjects)
            + r")\b",
            folded,
        ):
            return True
    return False


def is_disarm_inquiry(folded: str, *, subjects: tuple[str, ...] = ()) -> bool:
    """True when the player asks whether/how disarming might work — not a disarm attempt."""
    if not re.search(
        r"\b(disarm|disable|sabotage|zneškod|zneskod)\b",
        folded,
    ):
        return False
    if re.search(
        r"\b(can|could|would|should|is it|are you able|whether|if i (?:can|could)|"
        r"how (?:do|can|would|should)|what (?:would|does|will)|"
        r"ask (?:if|whether)|mohu|m[uů]žu|jde\s+to|zept)\b",
        folded,
    ):
        return True
    if subjects and re.search(
        rf"\b({'|'.join(re.escape(s) for s in subjects)})\b", folded
    ):
        if re.search(r"\b(what|how|why)\b", folded) and not re.search(
            r"\b(disarm|disable)\s+(?:the\s+)?(?:"
            + "|".join(re.escape(s) for s in subjects)
            + r")\b",
            folded,
        ):
            return True
    return False


def is_bind_inquiry(folded: str, *, subjects: tuple[str, ...] = ()) -> bool:
    """True when the player asks whether/how binding might work — not a bind attempt."""
    if not re.search(r"\b(bind|preserve|keep|ward\s+the\s+echo|history)\b", folded):
        return False
    if re.search(
        r"\b(can|could|would|should|is it|are you able|whether|if i (?:can|could)|"
        r"how (?:do|can|would|should)|what (?:would|does|will)|"
        r"ask (?:if|whether)|mohu|m[uů]žu|jde\s+to|zept)\b",
        folded,
    ):
        return True
    if subjects and re.search(
        rf"\b({'|'.join(re.escape(s) for s in subjects)})\b", folded
    ):
        if re.search(r"\b(what|how|why)\b", folded) and not re.search(
            r"\b(bind|preserve|keep|ward\s+the\s+echo)\s+(?:the\s+)?(?:"
            + "|".join(re.escape(s) for s in subjects)
            + r")\b",
            folded,
        ):
            return True
    return False


def is_fight_inquiry(folded: str, *, subjects: tuple[str, ...] = ()) -> bool:
    """True when the player asks whether/how fighting might work — not a combat engage."""
    if not re.search(
        r"\b(attack|fight|strike|challenge|assault|zaútoč|zautoc|bojuj)\b",
        folded,
    ):
        return False
    if re.search(
        r"\b(can|could|would|should|is it|are you able|whether|if i (?:can|could)|"
        r"how (?:do|can|would|should)|what (?:would|does|will)|"
        r"ask (?:if|whether)|mohu|m[uů]žu|jde\s+to|zept)\b",
        folded,
    ):
        return True
    if subjects and re.search(
        rf"\b({'|'.join(re.escape(s) for s in subjects)})\b", folded
    ):
        if re.search(r"\b(what|how|why)\b", folded) and not re.search(
            r"\b(attack|fight|strike|challenge)\s+(?:the\s+)?(?:"
            + "|".join(re.escape(s) for s in subjects)
            + r")\b",
            folded,
        ):
            return True
    return False


def is_silence_inquiry(folded: str, *, subjects: tuple[str, ...] = ()) -> bool:
    """True when the player asks whether/how silencing might work — not a silence attempt."""
    if not re.search(r"\b(silence|erase|destroy|banish|end\s+the\s+echo)\b", folded):
        return False
    if re.search(
        r"\b(can|could|would|should|is it|are you able|whether|if i (?:can|could)|"
        r"how (?:do|can|would|should)|what (?:would|does|will)|"
        r"ask (?:if|whether)|mohu|m[uů]žu|jde\s+to|zept)\b",
        folded,
    ):
        return True
    if subjects and re.search(
        rf"\b({'|'.join(re.escape(s) for s in subjects)})\b", folded
    ):
        if re.search(r"\b(what|how|why)\b", folded) and not re.search(
            r"\b(silence|erase|destroy|banish|end\s+the\s+echo)\s+(?:the\s+)?(?:"
            + "|".join(re.escape(s) for s in subjects)
            + r")\b",
            folded,
        ):
            return True
    return False


def is_situation_inquiry(folded: str, *, subjects: tuple[str, ...] = ()) -> bool:
    """True for ask/look/what-about questions — never treat as a skill or trap attempt.

    Attempt verbs (study, disarm, cast, attack, pay, …) clear the inquiry so free text
    that both asks and commits still resolves as an attempt.
    """
    if re.search(
        r"\b(study|investigate|examine|inspect|disarm|disable|sabotage|cast|attack|fight|"
        r"bind|silence|pay|bribe|pick|prozkoum|zneškod|zneskod|zaútoč|zautoc)\b",
        folded,
    ):
        return False
    if re.search(
        r"\b(how\s+(?:does|do|can|should)|what\s+(?:is|are|about)|tell\s+me\s+about|"
        r"ask\s+about|look\s+at|look\s+around|describe|co\s+(?:je|to)|jak\s+(?:to|funguje)|"
        r"zept\w*|podív|podiv)\b",
        folded,
    ):
        if not subjects:
            return True
        return bool(
            re.search(rf"\b({'|'.join(re.escape(s) for s in subjects)})\b", folded)
        )
    return False


def is_pay_consent(
    folded: str,
    *,
    subjects: tuple[str, ...] = (),
    require_subject: bool = False,
) -> bool:
    """Explicit pay/bribe consent — not price questions or refusals."""
    if is_price_inquiry(folded, subjects=subjects):
        return False
    if re.search(r"\b(do\s+not|don't|dont|refuse|won't|wont|nechci|nezapla)\b", folded):
        return False
    if not re.search(r"\b(pay|bribe|buy\s+(?:off|hush)|hush\s+gold|zapla[tť])\b", folded):
        return False
    if require_subject and subjects:
        return bool(
            re.search(rf"\b({'|'.join(re.escape(s) for s in subjects)})\b", folded)
        )
    return True


def quote_or_pay_gold(
    character: CharacterState,
    action: str,
    *,
    cost: int,
    quote_line: str,
    paid_events: list[str],
    subjects: tuple[str, ...] = (),
) -> TurnResult | None:
    """Price inquiry → quote (no gold spent). Pay consent → spend + paid_events.

    Returns None if the action is neither inquiry nor pay for this beat.
    """
    folded = fold_action(action)
    payish = bool(re.search(r"\b(pay|bribe|buy\s+(?:off|hush)|hush\s+gold|zapla[tť])\b", folded))
    inquire = is_price_inquiry(folded, subjects=subjects)
    if not payish and not inquire:
        return None
    if inquire or (payish and is_price_inquiry(folded, subjects=subjects)):
        return TurnResult(action, [quote_line], False, costs_adventure_mana=False)
    if not is_pay_consent(folded, subjects=subjects, require_subject=False):
        return None
    gold = int(getattr(character, "gold", 0) or 0)
    if gold < cost:
        return TurnResult(
            action,
            [f"You need {cost} gp — you have {gold} gp."],
            False,
            costs_adventure_mana=False,
        )
    character.gold = gold - cost
    return TurnResult(action, list(paid_events), True, costs_adventure_mana=False)


def one_shot_skill_check(
    engine: Any,
    character: CharacterState,
    action: str,
    *,
    skill: str,
    dc: int,
    challenge_id: str,
    fail_flag: str,
    already_failed_lines: list[str],
    failure_lines: list[str],
    success_lines: list[str],
) -> TurnResult:
    """One attempt only — fail_flag blocks retries (same contract as Green Hand toll persuade)."""
    flags = character.quest_flags
    if flags.get(fail_flag):
        return TurnResult(
            action, already_failed_lines, False, costs_adventure_mana=False
        )
    check, success, lucky = engine.skill_check(character, skill, dc)
    skill_facts = {
        "skill": skill,
        "dc": dc,
        "total": check.total,
        "success": success,
        "challenge_id": challenge_id,
    }
    if not success:
        flags[fail_flag] = True
        lines = [
            f"{skill} check: {check.total} vs DC {dc} — failure.{lucky}",
            *failure_lines,
        ]
        return TurnResult(
            action, lines, True, save_facts={"skill": skill_facts}, costs_adventure_mana=False
        )
    lines = [
        f"{skill} check: {check.total} vs DC {dc} — success.{lucky}",
        *success_lines,
    ]
    return TurnResult(
        action, lines, True, save_facts={"skill": skill_facts}, costs_adventure_mana=False
    )


def begin_story_combat(
    character: CharacterState,
    *,
    template: str,
    engaged_flag: str,
    lead: str,
    engine: Any,
) -> tuple[Any, list[str]]:
    """Spawn a story foe through the authoritative combat open (DEX initiative + lifecycle).

    ``engine`` is required — no player-first bypass that skips initiative.
    """
    if engine is None:
        raise TypeError("begin_story_combat requires engine for initiative-backed combat open")
    monster = build_monster(character.difficulty, template)
    character.exploration_cooldown = 1
    character.quest_flags[engaged_flag] = True
    events = [
        lead,
        f"An enemy appears: {monster.name} ({monster.hp} HP).",
    ]
    open_lines = engine._player_combat.open_combat_encounter(character, monster)
    events.extend(open_lines)
    if character.in_combat and character.combat_turn == "player" and monster.hp > 0:
        events.append("Choose your next action.")
    return monster, events


_STORY_COMBAT_ENGAGED_PAIRS: tuple[tuple[str, str], ...] = (
    ("silt_heart_echo_fight_engaged", "silt_heart_echo_settled"),
    ("waterway_silt_breach_fight_engaged", "waterway_silt_breach_complete"),
)


def reconcile_story_combat_on_load(character: CharacterState) -> bool:
    """Reload safety for one-shot story fights: melee reach + ghost in_combat cleanup."""
    from .combat_positioning import MELEE_REACH_FT

    flags = character.quest_flags
    changed = False
    for engaged, done in _STORY_COMBAT_ENGAGED_PAIRS:
        if flags.get(done) or not flags.get(engaged):
            continue
        if not character.in_combat:
            continue
        if not character.combatant:
            character.in_combat = False
            flags.pop(engaged, None)
            changed = True
            break
        if max(0, int(character.combat_distance_ft or 0)) > MELEE_REACH_FT:
            character.combat_distance_ft = MELEE_REACH_FT
            changed = True
        break
    return changed


@dataclass(frozen=True)
class StoryCombatHook:
    engaged_flag: str
    location: str
    monster_key: str
    on_flee: Callable[[CharacterState], list[str]]
    on_player_defeat: Callable[[CharacterState], list[str]]
    on_victory: Callable[[CharacterState, Any], list[str]]


_STORY_COMBAT_HOOKS: list[StoryCombatHook] = []


def register_story_combat_hook(hook: StoryCombatHook) -> None:
    """Idempotent by engaged_flag — modules call once at import."""
    if any(h.engaged_flag == hook.engaged_flag for h in _STORY_COMBAT_HOOKS):
        return
    _STORY_COMBAT_HOOKS.append(hook)


def note_all_story_fight_fled(character: CharacterState) -> list[str]:
    out: list[str] = []
    for hook in _STORY_COMBAT_HOOKS:
        if not character.quest_flags.get(hook.engaged_flag):
            continue
        out.extend(hook.on_flee(character))
    return out


def note_all_story_fight_defeated(character: CharacterState) -> list[str]:
    out: list[str] = []
    for hook in _STORY_COMBAT_HOOKS:
        if not character.quest_flags.get(hook.engaged_flag):
            continue
        out.extend(hook.on_player_defeat(character))
    return out


def note_all_story_fight_victory(
    character: CharacterState, defeated_key: str | None, level_up: Any
) -> list[str]:
    out: list[str] = []
    for hook in _STORY_COMBAT_HOOKS:
        if character.location != hook.location:
            continue
        if not character.quest_flags.get(hook.engaged_flag):
            continue
        if defeated_key != hook.monster_key:
            continue
        out.extend(hook.on_victory(character, level_up))
    return out

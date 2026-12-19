"""Green Hand / Moonbroken Landing — first post–Chapter One adventure beat.

Reuses existing travel, skill checks, combat spawn, quest flags, and campaign facts.
Chapter One moral residue changes DCs and copy; no parallel engine.
"""

from __future__ import annotations

import re
from typing import TYPE_CHECKING

from .models import CharacterState, TurnResult
from .srd_chapter_one_facts import FLAG_MC_HELPED_BANDIT

if TYPE_CHECKING:
    from .service import GameEngine

LANDING = "The Moonbroken Landing"
MARKET = "The Goblin Market"
SHRINE = "The Shrine of the Forgotten"
SOFT_LEDGER = "The Soft Ledger Cut"

FLAG_QUEST_ACCEPTED = "green_hand_quest_accepted"
FLAG_QUEST_COMPLETE = "green_hand_quest_complete"
FLAG_LANDING_SURVEYED = "moonbroken_landing_surveyed"
FLAG_TOLL_PERSUADED = "green_hand_toll_persuaded"
FLAG_TOLL_PAID = "green_hand_toll_paid"
# Victory over Rell's hired blade only — never set on fight start.
FLAG_TOLL_FOUGHT = "green_hand_toll_fought"
# Active encounter marker for the hired blade (cleared on flee/defeat without win).
FLAG_TOLL_FIGHT_ENGAGED = "green_hand_toll_fight_engaged"
FLAG_TOLL_FLED = "green_hand_toll_fled"
FLAG_TOLL_PERSUADE_FAILED = "green_hand_toll_persuade_failed"
FLAG_TOLL_BRIBE_OFFERED = "green_hand_toll_bribe_seen"
# Aftermath contact at the market (path-dependent).
FLAG_COURIER_MET = "green_hand_courier_met"
FLAG_SOFT_LEDGER_READ = "soft_ledger_cut_read"
FLAG_SOFT_LEDGER_HEAT = "soft_ledger_cut_heat"
# Soft Ledger → North Brass Yard intel (mechanical, not narrator-only).
FLAG_NORTH_YARD_KNOWN = "green_hand_north_yard_known"
FLAG_NAMED_FENCE = "green_hand_named_fence"
FLAG_CUSTOMER_RATE = "green_hand_customer_rate"
FLAG_SAFE_PASSAGE = "green_hand_safe_passage"
FLAG_PARTIAL_INTEL = "green_hand_partial_intel"

TOLL_GOLD_GP = 8
PERSUASION_DC_BASE = 14
PERSUASION_DC_MERCY = 11  # helped bandit at camp (FLAG_MC_HELPED_BANDIT)
PERSUASION_DC_HARD = 16  # abandoned vault prisoner
TOLL_BLADE_TEMPLATE = "bandit"


def green_hand_quest_active(flags: dict) -> bool:
    return bool(flags.get(FLAG_QUEST_ACCEPTED) and not flags.get(FLAG_QUEST_COMPLETE))


def green_hand_toll_cleared(flags: dict) -> bool:
    """True only when a resolution path finished — not merely that a fight started."""
    return bool(
        flags.get(FLAG_TOLL_PERSUADED)
        or flags.get(FLAG_TOLL_PAID)
        or flags.get(FLAG_TOLL_FOUGHT)
    )


def persuasion_dc(flags: dict) -> int:
    if flags.get(FLAG_MC_HELPED_BANDIT):
        return PERSUASION_DC_MERCY
    if flags.get("mc_abandoned_prisoner"):
        return PERSUASION_DC_HARD
    return PERSUASION_DC_BASE


def persuasion_dc_hint(flags: dict) -> str:
    """Short player-facing note for toll Persuasion inquire lines."""
    notes: list[str] = []
    if flags.get(FLAG_MC_HELPED_BANDIT):
        notes.append("camp mercy softens Rell")
    if flags.get("mc_abandoned_prisoner"):
        notes.append("abandoned prisoner hardens him")
    if not notes:
        return ""
    return " (" + "; ".join(notes) + ")."


def landing_travel_unlocked(flags: dict) -> bool:
    """Landing opens after the Chapter One coda report to Caldus."""
    return bool(flags.get("caldus_warden_victory_reported"))


def _folded(action: str) -> str:
    return re.sub(r"\s+", " ", (action or "").casefold()).strip()


def _is_price_inquiry(folded: str) -> bool:
    return bool(
        re.search(
            r"\b(how\s+much|what\s+(?:does|is)\s+(?:the\s+)?(?:toll|price|cost)|"
            r"price\s+(?:of|for)|cost\s+of|kolik|cena|ask\s+(?:about\s+)?(?:the\s+)?(?:toll\s+)?price)\b",
            folded,
        )
        or (
            re.search(r"\b(toll|mýt|myto)\b", folded)
            and re.search(r"\b(price|cost|gold|gp|zl)\b", folded)
            and not re.search(r"\b(pay|bribe|buy\s+off|zapla[tť])\b", folded)
        )
    )


def _is_pay_toll_consent(folded: str) -> bool:
    """True only for explicit payment consent — not bare 'gold' or price questions."""
    if _is_price_inquiry(folded):
        return False
    if re.search(r"\b(do\s+not|don't|dont|refuse|won't|wont|nechci|nezapla)\b", folded):
        return False
    # Explicit consent: pay/bribe tied to the toll — not bare "gold".
    if re.search(r"\b(pay|bribe|buy\s+off|zapla[tť])\b", folded) and re.search(
        r"\b(toll|rell|collector|green\s*hand|8\s*gp|mýt|myto)\b", folded
    ):
        return True
    return False


def try_accept_green_hand_quest(
    character: CharacterState, action: str
) -> TurnResult | None:
    """Caldus at the shrine names the Green Hand toll after the Warden report."""
    flags = character.quest_flags
    if character.location != SHRINE or character.in_combat:
        return None
    if not flags.get("caldus_warden_victory_reported"):
        return None
    if flags.get(FLAG_QUEST_ACCEPTED) or flags.get(FLAG_QUEST_COMPLETE):
        return None
    folded = _folded(action)
    if not re.search(
        r"\b(green\s*hand|moonbroken|false\s*toll|toll\s*road|landing)\b",
        folded,
    ):
        if not (
            "caldus" in folded
            and re.search(r"\b(ask|talk|speak|what\s+next|another|quest)\b", folded)
        ):
            return None
        if not re.search(
            r"\b(stir|green|hand|moon|toll|next|continue|landing)\b", folded
        ):
            return None

    flags[FLAG_QUEST_ACCEPTED] = True
    events = [
        "Caldus lowers his voice: the Green Hand's fence road still rings false tolls "
        "at the Moonbroken Landing beyond the Goblin Market.",
        "He asks you to end that racket — persuade the collector, pay him off, or break his hold — "
        "before pilgrims mistake those bells for the shrine's again.",
        "Quest accepted: silence the false tolls at the Moonbroken Landing.",
    ]
    if flags.get("green_hand_lore") or flags.get(FLAG_MC_HELPED_BANDIT):
        events.append(
            "He adds that your earlier path through the underworld already brushes the Green Hand's brand — "
            "use what you learned."
        )
    return TurnResult(action, events, True, costs_adventure_mana=False)


def try_survey_moonbroken_landing(
    character: CharacterState, action: str
) -> TurnResult | None:
    if character.location != LANDING or character.in_combat:
        return None
    folded = _folded(action)
    if not re.search(
        r"\b(survey|look\s+around|inspect|search|examine|prohlédni|prozkoumej)\b",
        folded,
    ):
        return None
    flags = character.quest_flags
    if flags.get(FLAG_LANDING_SURVEYED):
        return TurnResult(
            action,
            [
                "You already mapped the landing: a crooked pier, green-hand chalk, "
                "and a toll rope strung with cracked shrine bells."
            ],
            False,
            costs_adventure_mana=False,
        )
    flags[FLAG_LANDING_SURVEYED] = True
    events = [
        "Broken moon tokens glitter in the silt. A rope of cracked bells bars the pier — "
        "a false toll, ringing for the Green Hand, not the shrine.",
        "A fence named Rell watches from a shuttered booth, weighing whether you are buyer or blade.",
    ]
    if flags.get(FLAG_TOLL_FLED):
        events.append(
            "The toll rope is still strung — Rell remembers you fled his hired blade."
        )
    if flags.get("mc_took_altar_gold") and not flags.get("mc_altar_coins_washed"):
        events.append(
            "Rell's eyes flick to your purse — pilgrim-marked heat still clings to altar gold."
        )
    return TurnResult(action, events, True, costs_adventure_mana=False)


def try_persuade_green_hand_toll(
    engine: GameEngine, character: CharacterState, action: str
) -> TurnResult | None:
    if character.location != LANDING or character.in_combat:
        return None
    if not green_hand_quest_active(character.quest_flags):
        return None
    if green_hand_toll_cleared(character.quest_flags):
        return None
    if character.quest_flags.get(FLAG_TOLL_FIGHT_ENGAGED):
        return None
    folded = _folded(action)
    if not re.search(
        r"\b(persuade|convince|talk\s+(?:to\s+)?rell|negotiate|reason|"
        r"přesvědč|presvedc)\b",
        folded,
    ):
        # Bare "mluv" / talk without persuade intent — leave for other talk handlers.
        if not re.search(r"\btalk\s+to\s+rell\b", folded):
            return None

    from .story_beat_common import is_persuasion_inquiry

    if is_persuasion_inquiry(folded, subjects=("rell", "toll", "collector")):
        flags = character.quest_flags
        dc = persuasion_dc(flags)
        return TurnResult(
            action,
            [
                f"Rell's false toll is a Green Hand shakedown — a real Persuasion attempt is DC {dc}"
                f"{persuasion_dc_hint(flags)} "
                f"Name persuading him to drop the rope when you mean it, pay {TOLL_GOLD_GP} gp, or cut the rope with steel."
            ],
            False,
            costs_adventure_mana=False,
        )

    flags = character.quest_flags
    if flags.get(FLAG_TOLL_PERSUADE_FAILED):
        return TurnResult(
            action,
            [
                "Rell already refused your words. Persuasion will not work again — "
                "pay the toll gold, or cut the rope with steel."
            ],
            False,
            costs_adventure_mana=False,
        )

    dc = persuasion_dc(flags)
    check, success, lucky = engine.skill_check(character, "Persuasion", dc)
    skill_facts = {
        "skill": "Persuasion",
        "dc": dc,
        "total": check.total,
        "success": success,
        "challenge_id": "green_hand_toll_persuade",
    }
    if success:
        flags[FLAG_TOLL_PERSUADED] = True
        flags[FLAG_QUEST_COMPLETE] = True
        events = [
            f"Persuasion check: {check.total} vs DC {dc} — success.{lucky}",
            "Rell cuts the toll rope. The cracked bells fall silent.",
            "He presses a smudged courier mark into your palm — a Green Hand contact at the Goblin Market "
            "will answer that brand once.",
            "The Green Hand will hear that this road answers to the shrine's quiet now — quest complete.",
        ]
        if flags.get(FLAG_MC_HELPED_BANDIT):
            events.insert(
                1,
                "Your mercy at the bandit camp opens Rell's ear — the collector stands down without a fight.",
            )
        return TurnResult(
            action, events, True, save_facts={"skill": skill_facts}, costs_adventure_mana=False
        )
    flags[FLAG_TOLL_PERSUADE_FAILED] = True
    flags[FLAG_TOLL_BRIBE_OFFERED] = True
    events = [
        f"Persuasion check: {check.total} vs DC {dc} — failure.{lucky}",
        "Rell sneers: pay the toll in gold, or cut the rope with steel. Words will not work twice.",
    ]
    return TurnResult(
        action, events, True, save_facts={"skill": skill_facts}, costs_adventure_mana=False
    )


def try_inquire_or_pay_green_hand_toll(
    character: CharacterState, action: str
) -> TurnResult | None:
    if character.location != LANDING or character.in_combat:
        return None
    if not green_hand_quest_active(character.quest_flags):
        return None
    if green_hand_toll_cleared(character.quest_flags):
        return None
    if character.quest_flags.get(FLAG_TOLL_FIGHT_ENGAGED):
        return None
    folded = _folded(action)

    if _is_price_inquiry(folded) or (
        re.search(r"\b(toll|mýt|myto)\b", folded)
        and re.search(r"\b(gold|gp|zl)\b", folded)
        and not _is_pay_toll_consent(folded)
    ):
        return TurnResult(
            action,
            [
                f"Rell names the price without warmth: {TOLL_GOLD_GP} gp buys silence. "
                "Say you pay the toll if you agree — or walk away."
            ],
            False,
            costs_adventure_mana=False,
        )

    if not _is_pay_toll_consent(folded):
        return None

    flags = character.quest_flags
    gold = int(getattr(character, "gold", 0) or 0)
    if gold < TOLL_GOLD_GP:
        return TurnResult(
            action,
            [f"You need {TOLL_GOLD_GP} gp to buy the toll silence — you have {gold} gp."],
            False,
            costs_adventure_mana=False,
        )
    character.gold = gold - TOLL_GOLD_GP
    flags[FLAG_TOLL_PAID] = True
    flags[FLAG_QUEST_COMPLETE] = True
    return TurnResult(
        action,
        [
            f"You count out {TOLL_GOLD_GP} gp. Rell pockets the coin and drops the bell rope.",
            "The false toll ends in quiet — bought, not broken. The Green Hand now marks you as a paying customer.",
            "Quest complete.",
        ],
        True,
        costs_adventure_mana=False,
    )


def try_fight_green_hand_toll(
    character: CharacterState, action: str, engine
) -> tuple[TurnResult, object | None] | None:
    if character.location != LANDING or character.in_combat:
        return None
    if not green_hand_quest_active(character.quest_flags):
        return None
    if green_hand_toll_cleared(character.quest_flags):
        return None
    folded = _folded(action)
    if not re.search(
        r"\b(attack|fight|cut\s+the\s+(?:rope|toll)|strike|assault|"
        r"zaútoč|zautoc|bojuj|prořízni)\b",
        folded,
    ):
        return None

    from .story_beat_common import begin_story_combat

    monster, events = begin_story_combat(
        character,
        template=TOLL_BLADE_TEMPLATE,
        engaged_flag=FLAG_TOLL_FIGHT_ENGAGED,
        lead="You cut for the toll rope — Rell's hired blade steps in!",
        engine=engine,
    )
    return (
        TurnResult(action, events, True, costs_adventure_mana=False),
        monster,
    )


def note_green_hand_toll_fight_fled(character: CharacterState) -> list[str]:
    """Flee from Rell's blade — quest stays open; other resolutions remain available."""
    flags = character.quest_flags
    if not flags.get(FLAG_TOLL_FIGHT_ENGAGED):
        return []
    flags.pop(FLAG_TOLL_FIGHT_ENGAGED, None)
    flags[FLAG_TOLL_FLED] = True
    if flags.get(FLAG_TOLL_PERSUADE_FAILED):
        return [
            "You leave Rell's hired blade behind. The false toll rope still bars the pier — "
            f"pay {TOLL_GOLD_GP} gp if you have it, or return to cut the rope with steel."
        ]
    return [
        "You leave Rell's hired blade behind. The false toll rope still bars the pier — "
        "persuade him, pay the toll, or return to cut the rope."
    ]


def note_green_hand_toll_fight_defeated(character: CharacterState) -> list[str]:
    """Hero defeated while fighting the blade — clear engaged; quest remains open."""
    flags = character.quest_flags
    if not flags.get(FLAG_TOLL_FIGHT_ENGAGED):
        return []
    flags.pop(FLAG_TOLL_FIGHT_ENGAGED, None)
    flags[FLAG_TOLL_FLED] = True
    if flags.get(FLAG_TOLL_PERSUADE_FAILED):
        return [
            "Rell's blade left you broken. The Moonbroken Landing toll still stands — "
            f"return when you can pay {TOLL_GOLD_GP} gp or cut the rope again."
        ]
    return [
        "Rell's blade left you broken. The Moonbroken Landing toll still stands — "
        "return when you can pay, persuade, or fight again."
    ]


def note_green_hand_toll_fight_victory(
    character: CharacterState, defeated_key: str | None
) -> list[str]:
    """Complete only when the engaged hired blade is the one defeated."""
    flags = character.quest_flags
    if character.location != LANDING:
        return []
    if not flags.get(FLAG_TOLL_FIGHT_ENGAGED):
        return []
    if flags.get(FLAG_QUEST_COMPLETE):
        flags.pop(FLAG_TOLL_FIGHT_ENGAGED, None)
        return []
    if defeated_key != TOLL_BLADE_TEMPLATE:
        # Wrong encounter while engaged — keep engaged only if somehow still true;
        # do not complete the toll quest on an unrelated kill.
        return []
    flags.pop(FLAG_TOLL_FIGHT_ENGAGED, None)
    flags[FLAG_TOLL_FOUGHT] = True
    flags[FLAG_QUEST_COMPLETE] = True
    return [
        "The hired blade falls. You sever the false toll rope — the cracked bells go quiet.",
        "The Green Hand will brand you a threat on this road — quest complete.",
    ]


def try_green_hand_courier_aftermath(
    character: CharacterState, action: str
) -> TurnResult | None:
    """Path-dependent market beat after the toll is resolved — reuses Nib/market location."""
    flags = character.quest_flags
    if character.location != MARKET or character.in_combat:
        return None
    if not flags.get(FLAG_QUEST_COMPLETE) or flags.get(FLAG_COURIER_MET):
        return None
    folded = _folded(action)
    if not re.search(
        r"\b(courier|contact|rell|smuggler|green\s*hand|mark|brand|"
        r"pašer|kurýr|kuryr)\b",
        folded,
    ):
        return None

    flags[FLAG_COURIER_MET] = True
    if flags.get(FLAG_TOLL_PERSUADED):
        events = [
            "A thin courier at Nib's alley reads Rell's mark and nods once.",
            "They name a night drop beyond the market — Soft Ledger Cut — where Green Hand fences "
            "still move shrine brass without ringing false bells.",
        ]
        if flags.get(FLAG_MC_HELPED_BANDIT):
            events.append(
                "They add that camp mercy made you known as safe passage — an extra name on the Soft Ledger."
            )
        return TurnResult(action, events, True, costs_adventure_mana=False)
    if flags.get(FLAG_TOLL_PAID):
        return TurnResult(
            action,
            [
                "A Green Hand runner recognizes a paying customer. They offer a sealed tip for 2 gp later — "
                "customer, not enemy — and say the Soft Ledger Cut opens for coin, not steel.",
            ],
            True,
            costs_adventure_mana=False,
        )
    if flags.get(FLAG_TOLL_FOUGHT):
        return TurnResult(
            action,
            [
                "Nib hisses that Rell's blade fell by your hand. Green Hand heat is up — "
                "the Soft Ledger Cut will meet you with drawn knives, not courtesy.",
            ],
            True,
            costs_adventure_mana=False,
        )
    return TurnResult(
        action,
        ["No Green Hand courier answers — finish the Moonbroken Landing toll first."],
        False,
        costs_adventure_mana=False,
    )


def try_soft_ledger_cut(character: CharacterState, action: str) -> TurnResult | None:
    """Second Green Hand situation — outcome depends on how the Moonbroken toll ended."""
    if character.location != SOFT_LEDGER or character.in_combat:
        return None
    flags = character.quest_flags
    if not flags.get(FLAG_COURIER_MET):
        return None
    folded = _folded(action)
    if not re.search(
        r"\b(read|inspect|study|open|ledger|soft\s*ledger|"
        r"threaten|draw|steel|negotiate|přečti|preceti|vyhrož)\b",
        folded,
    ):
        return None

    if flags.get(FLAG_SOFT_LEDGER_READ) or flags.get(FLAG_SOFT_LEDGER_HEAT):
        return TurnResult(
            action,
            ["You already pressed the Soft Ledger Cut — chalk dust and old brass smell remain."],
            False,
            costs_adventure_mana=False,
        )

    hostile = bool(flags.get(FLAG_TOLL_FOUGHT))
    steel = bool(re.search(r"\b(threaten|draw|steel|vyhrož)\b", folded))
    if hostile or steel:
        flags[FLAG_SOFT_LEDGER_HEAT] = True
        flags[FLAG_PARTIAL_INTEL] = True
        flags[FLAG_NORTH_YARD_KNOWN] = True
        return TurnResult(
            action,
            [
                "Knives flash in the culvert. The Soft Ledger snaps shut — Green Hand heat answers steel.",
                "You still catch a north mark: The North Brass Yard — incomplete, but enough to find the fence.",
                "Expect an ambush there; courtesy is spent.",
            ],
            True,
            costs_adventure_mana=False,
        )

    flags[FLAG_SOFT_LEDGER_READ] = True
    flags[FLAG_NORTH_YARD_KNOWN] = True
    events = [
        "You open the soft-bound ledger under chalk light. Shrine brass routes crawl north without false bells.",
        "The pages name The North Brass Yard — Vex's fence stacks the stolen shrine metal there.",
    ]
    if flags.get(FLAG_TOLL_PERSUADED):
        flags[FLAG_NAMED_FENCE] = True
        events.append(
            "Rell's contact brand opens a named fence line — Vex will hear you as more than a stranger."
        )
    elif flags.get(FLAG_TOLL_PAID):
        flags[FLAG_CUSTOMER_RATE] = True
        events.append(
            "Customer rates list hush gold for Vex — coin still buys a quieter deal than steel."
        )
    if flags.get(FLAG_MC_HELPED_BANDIT):
        flags[FLAG_SAFE_PASSAGE] = True
        events.append(
            "A side note marks camp mercy as safe passage — an old bandit debt softens the yard."
        )
    events.append(
        "Objective: travel to The North Brass Yard and end Vex's brass racket — "
        "negotiate, buy hush, investigate for Caldus, or fight."
    )
    return TurnResult(action, events, True, costs_adventure_mana=False)


def try_green_hand_arc(
    engine: GameEngine, character: CharacterState, action: str, monster
):
    """Router entry — returns (TurnResult, monster) or None."""
    from .bandit_camp_fallout import try_bandit_camp_fallout_arc
    from .broken_moon_wharf import try_broken_moon_wharf_arc
    from .green_hand_brass_yard import try_brass_yard_arc
    from .echo_ward import try_echo_ward_arc
    from .green_hand_coda import try_green_hand_coda
    from .river_brass_scavenge import try_river_brass_scavenge_arc
    from .silt_heart_echo import try_silt_heart_echo

    accept = try_accept_green_hand_quest(character, action)
    if accept is not None:
        return accept, monster

    echo = try_echo_ward_arc(engine, character, action, monster)
    if echo is not None:
        return echo

    coda = try_green_hand_coda(engine, character, action)
    if coda is not None:
        return coda

    from .waterway_silt_coda import (
        try_close_waterway_ledger_at_caldus,
        try_pilgrim_watch_patrol,
        try_search_waterway_fence_chalk,
        try_seal_waterway_gossip_at_caldus,
    )

    ledger_close = try_close_waterway_ledger_at_caldus(engine, character, action)
    if ledger_close is not None:
        return ledger_close

    gossip_seal = try_seal_waterway_gossip_at_caldus(
        character, action, engine=engine
    )
    if gossip_seal is not None:
        return gossip_seal, monster

    pilgrim_watch = try_pilgrim_watch_patrol(engine, character, action)
    if pilgrim_watch is not None:
        return pilgrim_watch, monster

    fence_chalk = try_search_waterway_fence_chalk(engine, character, action)
    if fence_chalk is not None:
        return fence_chalk, monster

    from .waterway_silt_breach import try_waterway_silt_breach_arc

    breach = try_waterway_silt_breach_arc(engine, character, action, monster)
    if breach is not None:
        return breach

    silt_echo = try_silt_heart_echo(engine, character, action, monster)
    if silt_echo is not None:
        return silt_echo

    river = try_river_brass_scavenge_arc(engine, character, action, monster)
    if river is not None:
        return river

    fallout = try_bandit_camp_fallout_arc(engine, character, action, monster)
    if fallout is not None:
        return fallout

    wharf = try_broken_moon_wharf_arc(engine, character, action, monster)
    if wharf is not None:
        return wharf

    brass = try_brass_yard_arc(engine, character, action, monster)
    if brass is not None:
        return brass

    courier = try_green_hand_courier_aftermath(character, action)
    if courier is not None:
        return courier, monster

    soft = try_soft_ledger_cut(character, action)
    if soft is not None:
        return soft, monster

    survey = try_survey_moonbroken_landing(character, action)
    if survey is not None:
        return survey, monster

    persuade = try_persuade_green_hand_toll(engine, character, action)
    if persuade is not None:
        return persuade, monster

    pay = try_inquire_or_pay_green_hand_toll(character, action)
    if pay is not None:
        return pay, monster

    fight = try_fight_green_hand_toll(character, action, engine)
    if fight is not None:
        return fight

    return None


def _register_toll_combat_hook() -> None:
    from .story_beat_common import StoryCombatHook, register_story_combat_hook

    register_story_combat_hook(
        StoryCombatHook(
            engaged_flag=FLAG_TOLL_FIGHT_ENGAGED,
            location=LANDING,
            monster_key=TOLL_BLADE_TEMPLATE,
            on_flee=note_green_hand_toll_fight_fled,
            on_player_defeat=note_green_hand_toll_fight_defeated,
            on_victory=lambda c, _lu: note_green_hand_toll_fight_victory(c, TOLL_BLADE_TEMPLATE),
        )
    )


_register_toll_combat_hook()

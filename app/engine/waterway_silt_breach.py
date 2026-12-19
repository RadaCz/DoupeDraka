"""Underground River — kobold silt breach after market gossip is sealed.

Burning the wet brass chalk wakes a nest under the ferry stones. Multiple beats:
Caldus names the threat, Mara briefs the ferry run, the river offers deal / pay / hush / fight.
Echo silence and pilgrim watch change DCs; quelling the breach softens later river heat.
"""

from __future__ import annotations

import re
from typing import TYPE_CHECKING

from .chapter_one_progression import grant_idempotent_story_xp
from .models import CharacterState, TurnResult
from .waterway_silt_coda import FLAG_GOSSIP_SEALED

if TYPE_CHECKING:
    from .service import GameEngine

RIVER = "The Underground River"
SHRINE = "The Shrine of the Forgotten"
CORRIDOR = "The Sunken Corridor"
MARKET = "The Goblin Market"

FLAG_BREACH_KNOWN = "waterway_silt_breach_known"
FLAG_MARA_BRIEFED = "waterway_silt_breach_mara_briefed"
FLAG_BREACH_SCOUTED = "waterway_silt_breach_scouted"
FLAG_BREACH_COMPLETE = "waterway_silt_breach_complete"
FLAG_BREACH_DEAL = "waterway_silt_breach_deal"
FLAG_BREACH_PAID = "waterway_silt_breach_paid"
FLAG_BREACH_HUSHED = "waterway_silt_breach_hushed"
FLAG_BREACH_FOUGHT = "waterway_silt_breach_fought"
FLAG_BREACH_FIGHT_ENGAGED = "waterway_silt_breach_fight_engaged"
FLAG_BREACH_DEAL_FAILED = "waterway_silt_breach_deal_failed"
FLAG_STORY_XP = "story_xp_waterway_silt_breach_awarded"
FLAG_BREACH_REPORTED = "waterway_silt_breach_reported_caldus"
FLAG_STORY_XP_REPORT = "story_xp_waterway_silt_breach_report_awarded"
FLAG_FERRY_STANDING = "waterway_ferry_quiet_standing_acknowledged"
FLAG_RUMORMONGER_STUNG = "waterway_ferry_rumormonger_stung"
FLAG_STORY_XP_STING = "story_xp_waterway_ferry_rumormonger_awarded"
FLAG_INVENT_SCHEME_DONE = "waterway_brass_invent_scheme_done"
FLAG_STORY_XP_INVENT = "story_xp_waterway_brass_invent_scheme_awarded"
FLAG_FERRY_HEAT_SOFTENED = "waterway_ferry_breach_heat_softened"

KOBOID_TEMPLATE = "kobold"
BREACH_XP = 55
REPORT_XP = 30
PAYOFF_BASE = 14
PAYOFF_QUIET = 8
PAYOFF_STEEL = 20
CACHE_GP = 15
STING_XP = 45
STING_GP = 18
INVENT_SCHEME_XP = 20
INVENT_SCHEME_GP = 12


def _folded(action: str) -> str:
    return " ".join((action or "").casefold().split())


def silt_breach_eligible(flags: dict) -> bool:
    return bool(
        flags.get("green_hand_campaign_complete")
        and flags.get("echo_ward_complete")
        and flags.get("silt_heart_echo_settled")
        and flags.get(FLAG_GOSSIP_SEALED)
        and not flags.get(FLAG_BREACH_COMPLETE)
    )


def breach_resolved(flags: dict) -> bool:
    return bool(
        flags.get(FLAG_BREACH_DEAL)
        or flags.get(FLAG_BREACH_PAID)
        or flags.get(FLAG_BREACH_HUSHED)
        or flags.get(FLAG_BREACH_FOUGHT)
        or flags.get(FLAG_BREACH_COMPLETE)
    )


def breach_needs_caldus_naming(flags: dict) -> bool:
    return silt_breach_eligible(flags) and not flags.get(FLAG_BREACH_KNOWN)


def breach_needs_scout(flags: dict) -> bool:
    return (
        silt_breach_eligible(flags)
        and flags.get(FLAG_BREACH_KNOWN)
        and not flags.get(FLAG_BREACH_SCOUTED)
    )


def breach_needs_river_resolution(flags: dict) -> bool:
    return (
        silt_breach_eligible(flags)
        and flags.get(FLAG_BREACH_SCOUTED)
        and not breach_resolved(flags)
    )


def persuade_breach_dc(flags: dict) -> int:
    dc = 13
    if flags.get(FLAG_MARA_BRIEFED) or flags.get("waterway_pilgrim_watch_complete"):
        dc -= 2
    if flags.get("echo_ward_silenced") or flags.get("silt_heart_echo_quiet"):
        dc -= 1
    if flags.get("echo_ward_fought") or flags.get("silt_heart_echo_steel"):
        dc += 2
    if flags.get("soft_ledger_cut_heat"):
        dc += 1
    return max(8, dc)


def hush_breach_dc(flags: dict) -> int:
    dc = 14
    if flags.get("echo_ward_silenced") or flags.get("silt_heart_echo_quiet"):
        dc -= 3
    if flags.get(FLAG_MARA_BRIEFED):
        dc -= 2
    if flags.get("waterway_pilgrim_watch_complete"):
        dc -= 1
    return max(9, dc)


def breach_report_pending(flags: dict) -> bool:
    return bool(
        flags.get(FLAG_BREACH_COMPLETE)
        and flags.get(FLAG_GOSSIP_SEALED)
        and flags.get("green_hand_campaign_complete")
        and flags.get("echo_ward_complete")
        and flags.get("silt_heart_echo_settled")
        and not flags.get(FLAG_BREACH_REPORTED)
    )


def ferry_standing_pending(flags: dict) -> bool:
    return bool(flags.get(FLAG_BREACH_REPORTED) and not flags.get(FLAG_FERRY_STANDING))


def ferry_rumormonger_pending(flags: dict) -> bool:
    return bool(
        flags.get(FLAG_GOSSIP_SEALED)
        and flags.get(FLAG_BREACH_COMPLETE)
        and flags.get(FLAG_FERRY_STANDING)
        and not flags.get(FLAG_RUMORMONGER_STUNG)
    )


def waterway_brass_road_closed(flags: dict) -> bool:
    """Post-coda retention — gossip sealed, breach slept, watch held, rumormonger caught."""
    return bool(
        flags.get("green_hand_campaign_complete")
        and flags.get("echo_ward_complete")
        and flags.get("silt_heart_echo_settled")
        and flags.get(FLAG_GOSSIP_SEALED)
        and flags.get(FLAG_BREACH_COMPLETE)
        and flags.get(FLAG_FERRY_STANDING)
        and flags.get(FLAG_RUMORMONGER_STUNG)
    )


def preferred_ferry_rumormonger_action(character: CharacterState) -> str:
    cls = (character.character_class or "").casefold()
    if cls == "rogue":
        return "sting the rumormonger with the claw grease scrape from the ferry chain"
    if cls == "fighter":
        return "intimidate the claw rumor hawker behind Nib's fence"
    if cls == "cleric":
        return "expose the claw rumor hawker to pilgrims at Nib's stall"
    if cls == "wizard":
        return "prove the claw rumor hawker faked the ferry grease marks"
    return "confront the claw rumor hawker at the market fence"


def brass_invent_scheme_pending(flags: dict) -> bool:
    """One-shot casing beat after the rumormonger sting — before brass-road closure overlay."""
    return bool(waterway_brass_road_closed(flags) and not flags.get(FLAG_INVENT_SCHEME_DONE))


def preferred_brass_invent_scheme_action(character: CharacterState) -> str:
    cls = (character.character_class or "").casefold()
    if cls == "rogue":
        return (
            "invent a stealth scheme to trace the brass chalk smugglers at Nib's fence board"
        )
    if cls == "fighter":
        return (
            "invent a scheme to intimidate the brass chalk smugglers at Nib's fence board"
        )
    if cls == "cleric":
        return (
            "read the ferry grease trail and trace the brass chalk smugglers at Nib fence"
        )
    if cls == "wizard":
        return (
            "trace the brass chalk smugglers at Nib's fence with arcane study"
        )
    return "invent a scheme against the brass chalk smugglers at Nib's fence"


def _rumormonger_skill_dc(character: CharacterState, flags: dict, folded: str) -> tuple[str, int]:
    cls = (character.character_class or "").casefold()
    level = int(character.level or 1)
    if cls == "rogue":
        skill = (
            "Deception"
            if re.search(r"\b(bluff|deceive|deception|lie|klam|lži|lzi)\b", folded)
            else "Stealth"
        )
        dc = 12 if level >= 5 else 14
    elif cls == "fighter":
        skill = "Intimidation"
        dc = 13
    elif cls == "cleric":
        skill = (
            "Persuasion"
            if re.search(
                r"\b(persuade|bless|pilgrims?|expose|přesvědč|presvedc)\b",
                folded,
            )
            else "Insight"
        )
        dc = 13
    elif cls == "wizard":
        skill = "Investigation"
        dc = 14
    else:
        skill = "Persuasion"
        dc = 15
    if flags.get(FLAG_BREACH_HUSHED) or flags.get("echo_ward_silenced"):
        dc = max(10, dc - 1)
    return skill, dc


def _is_rumormonger_action(folded: str) -> bool:
    if re.search(
        r"\b(rumormonger|rumor seller|rumor hawker|claw rumor|fence hawker|fake claw)\b",
        folded,
    ):
        return True
    if re.search(r"\b(sting|expose|confront|catch|unmask|odhal|chyt)\b", folded) and re.search(
        r"\b(rumor|gossip|chalk|claw|ferry|grease|hawker|fence|nib)\b",
        folded,
    ):
        return True
    return bool(
        re.search(r"\b(grease|chain scrape|third link|claw grease)\b", folded)
        and re.search(r"\b(rumor|hawker|seller|fence|nib|market)\b", folded)
    )


def _breach_path_tail(flags: dict) -> str:
    if flags.get(FLAG_BREACH_HUSHED):
        return (
            "You describe hushing the nest without a claw finding stone — he bows because "
            "pilgrims cross without hearing a fight."
        )
    if flags.get(FLAG_BREACH_PAID):
        return (
            "You admit the kobolds took coin to drag chalk deeper — he sighs but accepts a quiet chain."
        )
    if flags.get(FLAG_BREACH_DEAL):
        return "You bargained the nest into silence — he marks the deal in the shrine book without sermon."
    if flags.get(FLAG_BREACH_FOUGHT):
        return (
            "You name the steel that broke the nest — he thanks you while remarking how loud claws echoed."
        )
    return "You tell him the tunnel sleeps — he closes the claw rumor in the pilgrim ferry ledger."


def _class_ferry_standing_line(character: CharacterState, flags: dict) -> str:
    cls = (character.character_class or "").casefold()
    if cls == "rogue":
        tail = (
            "Your Expertise reads claw grease on the third chain link — pilgrims never see the scrape "
            "you memorized for the next rumormonger."
        )
        if flags.get(FLAG_BREACH_HUSHED) or flags.get("echo_ward_silenced"):
            tail += " Normal narrator can weave quieter schemes here; Lite keeps to prepared chips."
        return tail
    if cls == "fighter":
        return (
            "You lean on the warmed stone where steel already rang — pilgrims trust the crossing because "
            "your guard is visible, not hidden."
        )
    if cls == "cleric":
        return (
            "You murmur a pilgrim blessing over the wet chalk — duty steadies the chain more than another sermon."
        )
    if cls == "wizard":
        return (
            "You chalk three runes under the ferry lip — proof for yourself that the nest's echo stayed asleep."
        )
    return (
        "You pace the stones once — the crossing holds because someone living still cares to watch it."
    )


def try_report_silt_breach_at_caldus(
    engine: "GameEngine", character: CharacterState, action: str
) -> TurnResult | None:
    if character.location != SHRINE or character.in_combat:
        return None
    flags = character.quest_flags
    if not breach_report_pending(flags):
        return None
    folded = _folded(action)
    if "caldus" not in folded:
        return None
    if not re.search(
        r"\b(breach|ferry|kobold|silt|quell|quiet|hush|tunnel|report|crossing|chain|nest|claw)\b",
        folded,
    ):
        return None

    flags[FLAG_BREACH_REPORTED] = True
    from app.campaign_facts import record_fact_for_quest_flag

    record_fact_for_quest_flag(character, FLAG_BREACH_REPORTED)
    events = [
        "Caldus writes how the real claws under the ferry stones slept after the gossip chalk burned.",
        _breach_path_tail(flags),
        "He asks you to stand one honest watch at the crossing — pilgrims read fear in empty chains.",
    ]
    xp_events, _, _ = grant_idempotent_story_xp(
        character,
        REPORT_XP,
        FLAG_STORY_XP_REPORT,
        engine._level_up,
        f"You gain {REPORT_XP} XP for telling Caldus the ferry is quiet.",
    )
    events.extend(xp_events)
    return TurnResult(action, events, True, costs_adventure_mana=False)


def try_quiet_ferry_standing(
    engine: "GameEngine", character: CharacterState, action: str
) -> TurnResult | None:
    if character.location != RIVER or character.in_combat:
        return None
    flags = character.quest_flags
    if not ferry_standing_pending(flags):
        return None
    folded = _folded(action)
    if not re.search(
        r"\b(watch|guard|stand|patrol|keep|vigil|hlíd|hlid|střež|strez|crossing|ferry|chain)\b",
        folded,
    ):
        return None
    flags[FLAG_FERRY_STANDING] = True
    from app.campaign_facts import record_fact_for_quest_flag

    record_fact_for_quest_flag(character, FLAG_FERRY_STANDING)
    events = [
        "You hold the ferry stones until a pilgrim bell passes without clutching the rail.",
        _class_ferry_standing_line(character, flags),
    ]
    if (character.level or 1) >= 4:
        events.append(
            "Chapter One's road ended — keep playing with free text on Normal if you want the narrator "
            "to braid class strengths into what you invent next."
        )
    return TurnResult(action, events, True, costs_adventure_mana=False)


def try_sting_ferry_rumormonger(
    engine: "GameEngine", character: CharacterState, action: str
) -> TurnResult | None:
    """L5 class-shaped beat — rogues weaponize the ferry grease read; skill check moves coin and rumor heat."""
    if character.location != MARKET or character.in_combat:
        return None
    flags = character.quest_flags
    if not ferry_rumormonger_pending(flags):
        return None
    folded = _folded(action)
    if not _is_rumormonger_action(folded):
        return None

    skill, dc = _rumormonger_skill_dc(character, flags, folded)
    roll, success, detail = engine.skill_check(character, skill, dc)
    skill_facts = {
        "skill": skill,
        "dc": dc,
        "total": roll.total,
        "success": success,
        "challenge_id": "waterway_ferry_rumormonger_sting",
    }
    events = [
        f"{skill} check: {roll.total} vs DC {dc} — {'success' if success else 'failure'}.{detail}",
    ]
    if not success:
        events.append(
            "The hawker ducks behind Nib's boards — you still know the grease scrape from the ferry watch; try again."
        )
        return TurnResult(
            action,
            events,
            True,
            save_facts={"skill": skill_facts},
            costs_adventure_mana=False,
        )

    flags[FLAG_RUMORMONGER_STUNG] = True
    from app.campaign_facts import record_fact_for_quest_flag

    record_fact_for_quest_flag(character, FLAG_RUMORMONGER_STUNG)
    character.gold = int(getattr(character, "gold", 0) or 0) + STING_GP

    cls = (character.character_class or "").casefold()
    level = int(character.level or 1)
    if cls == "rogue" and level >= 5:
        events.append(
            "Your Expertise doubles the tell — wet chalk on his cuff matches the third ferry link you memorized. "
            f"Nib confiscates the rumor coin ({STING_GP} gp) and runners stop selling fake claw fright."
        )
    elif cls == "fighter":
        events.append(
            f"Steel in your voice empties his chalk tray — Nib pays you the confiscated rumor coin ({STING_GP} gp) "
            "and the fence goes cold on claw talk."
        )
    elif cls == "cleric":
        events.append(
            f"Pilgrims hear you name the lie aloud — Nib slides you {STING_GP} gp of seized rumor tax "
            "and the hawker vanishes from the fence line."
        )
    elif cls == "wizard":
        events.append(
            f"You chalk the false grease pattern beside his real smear — Nib hands you {STING_GP} gp "
            "and the fake claw stories die on the board."
        )
    else:
        events.append(
            f"The hawker folds when caught — Nib gives you {STING_GP} gp of rumor coin and the market stops "
            "taxing pilgrims with ferry claw fiction."
        )

    xp_events, _, _ = grant_idempotent_story_xp(
        character,
        STING_XP,
        FLAG_STORY_XP_STING,
        engine._level_up,
        f"You gain {STING_XP} XP for stinging the ferry rumormonger.",
    )
    events.extend(xp_events)
    events.append(
        "Chapter One's brass road is closed — on Normal billing, free text still resolves through the engine "
        "if you invent schemes; Lite stays on prepared chips."
    )
    return TurnResult(
        action,
        events,
        True,
        save_facts={"skill": skill_facts},
        costs_adventure_mana=False,
    )


def _is_invent_scheme_action(folded: str) -> bool:
    """Free-text schemes after the brass coda — not travel/rest, not bell-era chips."""
    if re.search(r"^\s*(?:travel to|rest|take a short rest|attack |cast )", folded):
        return False
    has_verb = bool(
        re.search(
            r"\b(invent|scheme|trace|track|case|tail|follow|map|sniff|read|study)\b",
            folded,
        )
    )
    has_topic = bool(
        re.search(
            r"\b(brass|chalk|smuggl|fence|grease|rumor|runner|ferry|hawker|board)\b",
            folded,
        )
    )
    return has_topic and (has_verb or re.search(r"\b(smuggl|runner|hawker|fence board)\b", folded))


def _invent_scheme_skill_dc(character: CharacterState, flags: dict, folded: str) -> tuple[str, int]:
    cls = (character.character_class or "").casefold()
    level = int(character.level or 1)
    if cls == "rogue":
        skill = (
            "Stealth"
            if re.search(r"\b(stealth|tail|shadow|sled|stalk|hide)\b", folded)
            else "Investigation"
        )
        dc = 12 if level >= 5 else 14
    elif cls == "fighter":
        skill = "Intimidation"
        dc = 13
    elif cls == "cleric":
        skill = "Insight"
        dc = 13
    elif cls == "wizard":
        skill = "Investigation"
        dc = 14
    else:
        skill = "Investigation"
        dc = 15
    if flags.get(FLAG_BREACH_HUSHED) or flags.get("echo_ward_silenced"):
        dc = max(10, dc - 1)
    return skill, dc


def try_invent_post_brass_scheme(
    engine: "GameEngine", character: CharacterState, action: str
) -> TurnResult | None:
    """One-shot post-coda invent — Normal free text maps to a class skill in the existing market world."""
    if character.in_combat:
        return None
    flags = character.quest_flags
    if not waterway_brass_road_closed(flags) or flags.get(FLAG_INVENT_SCHEME_DONE):
        return None
    if character.location not in {MARKET, SHRINE}:
        return None
    folded = _folded(action)
    if not _is_invent_scheme_action(folded):
        return None

    skill, dc = _invent_scheme_skill_dc(character, flags, folded)
    roll, success, detail = engine.skill_check(character, skill, dc)
    skill_facts = {
        "skill": skill,
        "dc": dc,
        "total": roll.total,
        "success": success,
        "challenge_id": "waterway_brass_invent_scheme",
    }
    events = [
        f"{skill} check: {roll.total} vs DC {dc} — {'success' if success else 'failure'}.{detail}",
    ]
    if not success:
        events.append(
            "The wet chalk trail frays behind Nib's boards — your ferry read still matters; try another angle."
        )
        return TurnResult(
            action,
            events,
            True,
            save_facts={"skill": skill_facts},
            costs_adventure_mana=False,
        )

    flags[FLAG_INVENT_SCHEME_DONE] = True
    from app.campaign_facts import record_fact_for_quest_flag

    record_fact_for_quest_flag(character, FLAG_INVENT_SCHEME_DONE)
    character.gold = int(getattr(character, "gold", 0) or 0) + INVENT_SCHEME_GP
    cls = (character.character_class or "").casefold()
    if cls == "rogue":
        events.append(
            "Your grease read maps the runner cache under the third fence nail — Nib slides you "
            f"{INVENT_SCHEME_GP} gp hush coin and names which lantern path they use after dark."
        )
    else:
        events.append(
            f"You tie the brass chalk smear to a repeat runner — Nib pays {INVENT_SCHEME_GP} gp to keep "
            "the fence quiet and points you at the lantern path they use after dark."
        )
    xp_events, _, _ = grant_idempotent_story_xp(
        character,
        INVENT_SCHEME_XP,
        FLAG_STORY_XP_INVENT,
        engine._level_up,
        f"You gain {INVENT_SCHEME_XP} XP for casing the brass chalk trail.",
    )
    events.extend(xp_events)
    events.append(
        "Invent your next move still holds — travel chips stay honest, or keep describing schemes in free text."
    )
    return TurnResult(
        action,
        events,
        True,
        save_facts={"skill": skill_facts},
        costs_adventure_mana=False,
    )


def _is_post_brass_creative_market(folded: str) -> bool:
    if _is_invent_scheme_action(folded):
        return True
    if re.search(r"\b(listen|overhear|eavesdrop|gossip|rumor|whisper)\b", folded) and re.search(
        r"\b(nib|fence|stall|market|runner|chalk|brass|board)\b",
        folded,
    ):
        return True
    return bool(
        re.search(r"\b(case|tail|watch|shadow|lean|press)\b", folded)
        and re.search(r"\b(nib|fence|runner|stall|board)\b", folded)
    )


def _is_post_brass_creative_river(folded: str) -> bool:
    if not re.search(
        r"\b(search|scout|listen|track|watch|study|investigate|probe|scan)\b",
        folded,
    ):
        return False
    return bool(
        re.search(
            r"\b(river|water|ferry|chain|silt|brass|buyer|runner|fence|smuggl|chalk|gossip|hawker)\b",
            folded,
        )
    )


def _is_post_brass_creative_mara(folded: str) -> bool:
    if not re.search(r"\b(mara|pilgrim|shrine|ferry)\b", folded):
        return False
    return bool(re.search(r"\b(ask|what|fear|dread|still|whisper|worry)\b", folded))


def try_post_brass_creative_intent(
    engine: "GameEngine", character: CharacterState, action: str
) -> TurnResult | None:
    """Repeatable Normal free text after the brass coda — skill checks, not one-shot flags."""
    if character.in_combat:
        return None
    flags = character.quest_flags
    if not waterway_brass_road_closed(flags):
        return None
    folded = _folded(action)
    if re.search(r"^\s*(?:travel to|take a short rest|attack |cast )", folded):
        return None

    if character.location == RIVER and _is_post_brass_creative_river(folded):
        skill = "Investigation"
        if re.search(r"\b(listen|watch|track|scout)\b", folded):
            skill = "Perception" if re.search(r"\b(listen|watch)\b", folded) else "Survival"
        dc = 12
        if flags.get(FLAG_INVENT_SCHEME_DONE):
            dc -= 1
        if flags.get(FLAG_BREACH_HUSHED) or flags.get("echo_ward_silenced"):
            dc = max(10, dc - 1)
        roll, success, detail = engine.skill_check(character, skill, dc)
        skill_facts = {
            "skill": skill,
            "dc": dc,
            "total": roll.total,
            "success": success,
            "challenge_id": "waterway_post_brass_river_read",
        }
        if not success:
            return TurnResult(
                action,
                [
                    f"{skill} check: {roll.total} vs DC {dc} — failure.{detail}",
                    "Black water hides who still trades brass — try another angle or ask Mara what pilgrims fear.",
                ],
                True,
                save_facts={"skill": skill_facts},
                costs_adventure_mana=False,
            )
        events = [
            f"{skill} check: {roll.total} vs DC {dc} — success.{detail}",
            "No fresh buyers — only silted hoof-prints and a snapped ferry lantern hook where runners quit after "
            "Caldus burned the gossip chalk.",
            "Chapter One's brass road stays closed; you still own travel chips and every honest scheme in free text.",
        ]
        return TurnResult(action, events, True, save_facts={"skill": skill_facts}, costs_adventure_mana=False)

    if character.location in {MARKET, SHRINE} and _is_post_brass_creative_market(folded):
        # One-shot invent scheme owns the first brass-coda casing beat; repeatable reads come after.
        if not flags.get(FLAG_INVENT_SCHEME_DONE) and _is_invent_scheme_action(folded):
            return None
        skill, dc = _invent_scheme_skill_dc(character, flags, folded)
        if re.search(r"\b(listen|overhear|eavesdrop|gossip|rumor|whisper)\b", folded):
            skill = "Insight" if skill == "Investigation" else skill
        roll, success, detail = engine.skill_check(character, skill, dc)
        skill_facts = {
            "skill": skill,
            "dc": dc,
            "total": roll.total,
            "success": success,
            "challenge_id": "waterway_post_brass_market_read",
        }
        if not success:
            return TurnResult(
                action,
                [
                    f"{skill} check: {roll.total} vs DC {dc} — failure.{detail}",
                    "Runners still duck when you lean too obvious — invent a quieter read on Nib's fence.",
                ],
                True,
                save_facts={"skill": skill_facts},
                costs_adventure_mana=False,
            )
        events = [
            f"{skill} check: {roll.total} vs DC {dc} — success.{detail}",
            "Nib's board only carries pilgrim fear now — no brass moving, just wet chalk ghosts and honest ferry watch.",
        ]
        if flags.get(FLAG_INVENT_SCHEME_DONE):
            events.append(
                "You already cased the runner cache; today's read still lands — travel chips stay honest, "
                "or keep inventing in free text."
            )
        else:
            events.append("Trace a tighter scheme if you want Nib's hush coin to name a lantern path.")
        return TurnResult(action, events, True, save_facts={"skill": skill_facts}, costs_adventure_mana=False)

    if character.location == CORRIDOR and _is_post_brass_creative_mara(folded):
        chip_phrase = "ask mara what pilgrims still fear on the shrine road"
        if folded == chip_phrase:
            events = [
                "Mara names what pilgrims still fear: empty ferry chains and fence chalk that pretends claws remain.",
                "She says Caldus sealed the real threat — invent your next move on Normal; Lite stays on chips.",
            ]
            return TurnResult(action, events, True, costs_adventure_mana=False)

        skill = "Insight"
        dc = 12
        roll, success, detail = engine.skill_check(character, skill, dc)
        skill_facts = {
            "skill": skill,
            "dc": dc,
            "total": roll.total,
            "success": success,
            "challenge_id": "waterway_post_brass_mara_read",
        }
        if not success:
            return TurnResult(
                action,
                [
                    f"{skill} check: {roll.total} vs DC {dc} — failure.{detail}",
                    "Mara withholds the pilgrim worry — try asking what still frightens them on the shrine road.",
                ],
                True,
                save_facts={"skill": skill_facts},
                costs_adventure_mana=False,
            )
        events = [
            f"{skill} check: {roll.total} vs DC {dc} — success.{detail}",
            "Mara names what pilgrims still fear: empty ferry chains and fence chalk that pretends claws remain.",
            "She says Caldus sealed the real threat — invent your next move on Normal; Lite stays on chips.",
        ]
        return TurnResult(action, events, True, save_facts={"skill": skill_facts}, costs_adventure_mana=False)

    if _is_post_brass_creative_river(folded) and character.location != RIVER:
        where = character.location or "here"
        return TurnResult(
            action,
            [
                f"Leftover brass buyers trade under the ferry chain at the Underground River — not at {where}.",
                "Travel to the Underground River on the map or chip row, then search or listen for buyers in free text.",
                "Invent your next move still holds; Normal resolves the skill check once you stand at the crossing.",
            ],
            False,
            costs_adventure_mana=False,
        )

    return None


def breach_payoff_gp(flags: dict) -> int:
    if flags.get("echo_ward_silenced") or flags.get("silt_heart_echo_quiet"):
        return PAYOFF_QUIET
    if flags.get("echo_ward_fought") or flags.get("silt_heart_echo_steel"):
        return PAYOFF_STEEL
    return PAYOFF_BASE


def note_breach_after_gossip_seal(character: CharacterState) -> list[str]:
    if not silt_breach_eligible(character.quest_flags):
        return []
    if character.quest_flags.get(FLAG_BREACH_KNOWN):
        return []
    character.quest_flags[FLAG_BREACH_KNOWN] = True
    from app.campaign_facts import record_fact_for_quest_flag

    record_fact_for_quest_flag(character, FLAG_BREACH_KNOWN)
    return [
        "Ash from the burned chalk drifts toward the ferry stones — Caldus hears kobold claws "
        "scratching silt under the crossing where rumor tax hid their nest.",
        "Objective: travel to the Underground River and scout the breach before pilgrims cross blind.",
    ]


def try_name_silt_breach_at_caldus(
    character: CharacterState,
    action: str,
    *,
    engine: "GameEngine | None" = None,
) -> TurnResult | None:
    """Retroactive naming for saves that sealed gossip before breach shipped."""
    if character.location != SHRINE or character.in_combat:
        return None
    if not breach_needs_caldus_naming(character.quest_flags):
        return None
    folded = _folded(action)
    if "caldus" not in folded:
        return None
    if not re.search(
        r"\b(breach|ferry|kobold|silt|claw|threat|danger|scratch|nest|crossing|real)\b",
        folded,
    ):
        return None
    character.quest_flags[FLAG_BREACH_KNOWN] = True
    from app.campaign_facts import record_fact_for_quest_flag

    record_fact_for_quest_flag(character, FLAG_BREACH_KNOWN)
    events = [
        "Caldus admits the burned chalk stirred a kobold nest under the ferry stones — "
        "pilgrims still cross while claws rake the silt.",
        "Scout the breach at the Underground River before the crossing claims another rumor victim.",
    ]
    if character.quest_flags.get("echo_ward_silenced"):
        events.append(
            "He notes your crypt silence — hush may work where steel would flood the tunnels."
        )
    return TurnResult(action, events, True, costs_adventure_mana=False)


def try_mara_brief_silt_breach(character: CharacterState, action: str) -> TurnResult | None:
    if character.location != CORRIDOR or character.in_combat:
        return None
    flags = character.quest_flags
    if not flags.get(FLAG_BREACH_KNOWN) or flags.get(FLAG_MARA_BRIEFED):
        return None
    if flags.get(FLAG_BREACH_COMPLETE):
        return None
    folded = _folded(action)
    if not re.search(r"\b(mara|ferry|breach|kobold|silt|claw|crossing)\b", folded):
        return None
    flags[FLAG_MARA_BRIEFED] = True
    from app.campaign_facts import record_fact_for_quest_flag

    record_fact_for_quest_flag(character, FLAG_MARA_BRIEFED)
    events = [
        "Mara traces wet claw marks along the chain stones — kobolds dug behind the gossip board "
        "while Nib sold fence chalk.",
        "She marks which ferry link still hides their tunnel mouth; your next river scout should read easier.",
    ]
    if flags.get("waterway_pilgrim_watch_complete"):
        events.append("Your pilgrim watch already logged runner gossip — she folds that into her chalk map.")
    return TurnResult(action, events, True, costs_adventure_mana=False)


def try_scout_silt_breach(engine: "GameEngine", character: CharacterState, action: str) -> TurnResult | None:
    if character.location != RIVER or character.in_combat:
        return None
    if not breach_needs_scout(character.quest_flags):
        return None
    folded = _folded(action)
    if not re.search(
        r"\b(scout|listen|search|inspect|study|examine|prohledej|prozkoumej|poslouchej)\b",
        folded,
    ):
        return None
    if not re.search(r"\b(breach|ferry|chain|kobold|silt|claw|nest|tunnel|crossing)\b", folded):
        return None
    dc = 12
    flags = character.quest_flags
    if flags.get(FLAG_MARA_BRIEFED):
        dc -= 2
    if flags.get("echo_ward_silenced"):
        dc -= 1
    skill = "Survival"
    if re.search(r"\b(investigation|investigate|prozkoumej)\b", folded):
        skill = "Investigation"
    check, success, lucky = engine.skill_check(character, skill, dc)
    skill_facts = {
        "skill": skill,
        "dc": dc,
        "total": check.total,
        "success": success,
        "challenge_id": "waterway_silt_breach_scout",
    }
    if not success:
        return TurnResult(
            action,
            [
                f"{skill} check: {check.total} vs DC {dc} — failure.{lucky}",
                "Silt clouds the tunnel mouth — try again when Mara or Caldus briefed you better.",
            ],
            True,
            save_facts={"skill": skill_facts},
            costs_adventure_mana=False,
        )
    flags[FLAG_BREACH_SCOUTED] = True
    from app.campaign_facts import record_fact_for_quest_flag

    record_fact_for_quest_flag(character, FLAG_BREACH_SCOUTED)
    events = [
        f"{skill} check: {check.total} vs DC {dc} — success.{lucky}",
        "Under the ferry chain you find a silt tunnel — kobolds hiss over shrine chalk they stole "
        "when market gossip masked their digging.",
        "Deal, buy them off, hush the nest with stealth, or fight before pilgrims cross.",
    ]
    return TurnResult(action, events, True, save_facts={"skill": skill_facts}, costs_adventure_mana=False)


def _spawn_kobolds(character: CharacterState, *, ambush: bool, engine) -> tuple[object, list[str]]:
    from .story_beat_common import begin_story_combat

    lead = (
        "Kobolds burst from the silt tunnel under the ferry chain — the burned chalk woke their nest!"
        if ambush
        else "Kobolds rake the tunnel mouth with rusted picks over stolen shrine chalk."
    )
    return begin_story_combat(
        character,
        template=KOBOID_TEMPLATE,
        engaged_flag=FLAG_BREACH_FIGHT_ENGAGED,
        lead=lead,
        engine=engine,
    )


def try_fight_silt_breach(character: CharacterState, action: str, engine) -> tuple[TurnResult, object | None] | None:
    if character.location != RIVER or character.in_combat:
        return None
    flags = character.quest_flags
    if not breach_needs_river_resolution(flags):
        return None
    folded = _folded(action)
    if not re.search(r"\b(attack|fight|strike|stab|kill|zautoc|boj)\b", folded):
        return None
    if "kobold" not in folded and "breach" not in folded and "tunnel" not in folded and "scavenger" not in folded:
        folded = _folded(action + " kobold breach")
    monster, events = _spawn_kobolds(character, ambush=False, engine=engine)
    return TurnResult(action, events, True, costs_adventure_mana=False), monster


def try_deal_silt_breach(engine: "GameEngine", character: CharacterState, action: str) -> TurnResult | None:
    from .story_beat_common import one_shot_skill_check

    if character.location != RIVER or character.in_combat:
        return None
    flags = character.quest_flags
    if not breach_needs_river_resolution(flags):
        return None
    folded = _folded(action)
    if not re.search(r"\b(deal|negotiate|persuade|bargain|přesvědč|presvedc)\b", folded):
        return None
    if re.search(r"\b(pay|attack|fight|hush|stealth|hide)\b", folded):
        return None
    dc = persuade_breach_dc(flags)
    share = CACHE_GP // 2
    result = one_shot_skill_check(
        engine,
        character,
        action,
        skill="Persuasion",
        dc=dc,
        challenge_id="waterway_silt_breach_deal",
        fail_flag=FLAG_BREACH_DEAL_FAILED,
        already_failed_lines=[
            "The kobolds already refused your words — coin, hush, or steel remain.",
        ],
        failure_lines=[
            "Claws tighten on the stolen chalk. Coin, stealth, or steel may still move them.",
        ],
        success_lines=[
            "You trade quiet crossing rights for scrap brass — the kobolds melt deeper under the ferry.",
            f"You gain {share} gp from their silt hoard.",
        ],
    )
    skill = (result.save_facts or {}).get("skill") or {}
    if skill.get("success"):
        flags[FLAG_BREACH_DEAL] = True
        character.gold = int(getattr(character, "gold", 0) or 0) + share
        events = list(result.events)
        events.extend(_complete_breach(character, engine._level_up, path="deal"))
        return TurnResult(action, events, True, save_facts=result.save_facts, costs_adventure_mana=False)
    return result


def try_pay_silt_breach(character: CharacterState, action: str, level_up) -> TurnResult | None:
    from .story_beat_common import quote_or_pay_gold

    if character.location != RIVER or character.in_combat:
        return None
    flags = character.quest_flags
    if not breach_needs_river_resolution(flags):
        return None
    cost = breach_payoff_gp(flags)
    result = quote_or_pay_gold(
        character,
        action,
        cost=cost,
        quote_line=f"The kobolds want {cost} gp to abandon the tunnel. Say you pay if you agree.",
        paid_events=[
            f"You count out {cost} gp. The kobolds drag stolen chalk deeper — the ferry chain stops rattling.",
        ],
        subjects=("kobold", "breach", "ferry", "silt", "tunnel"),
    )
    if result is None:
        return None
    if not result.state_changed:
        return result
    flags[FLAG_BREACH_PAID] = True
    events = list(result.events)
    events.extend(_complete_breach(character, level_up, path="paid"))
    return TurnResult(action, events, True, costs_adventure_mana=False)


def try_hush_silt_breach(engine: "GameEngine", character: CharacterState, action: str) -> TurnResult | None:
    if character.location != RIVER or character.in_combat:
        return None
    flags = character.quest_flags
    if not breach_needs_river_resolution(flags):
        return None
    folded = _folded(action)
    if not re.search(
        r"\b(hush|quiet|stealth|hide|sneak|mute|tiše|tise|plíž|pliz)\b",
        folded,
    ):
        return None
    dc = hush_breach_dc(flags)
    check, success, lucky = engine.skill_check(character, "Stealth", dc)
    skill_facts = {
        "skill": "Stealth",
        "dc": dc,
        "total": check.total,
        "success": success,
        "challenge_id": "waterway_silt_breach_hush",
    }
    if not success:
        return TurnResult(
            action,
            [
                f"Stealth check: {check.total} vs DC {dc} — failure.{lucky}",
                "A chain link squeals — kobolds stir. Deal, pay, or fight before pilgrims arrive.",
            ],
            True,
            save_facts={"skill": skill_facts},
            costs_adventure_mana=False,
        )
    flags[FLAG_BREACH_HUSHED] = True
    flags[FLAG_FERRY_HEAT_SOFTENED] = True
    events = [
        f"Stealth check: {check.total} vs DC {dc} — success.{lucky}",
        "You drag chalk dust over the tunnel mouth and lash the chain — kobolds nest in silence again.",
        "Ferry crossings run cooler until another brass rumor stirs the silt.",
    ]
    if flags.get("echo_ward_silenced"):
        events.append("Crypt-quiet steps let you hush the nest without a single claw finding your heel.")
    events.extend(_complete_breach(character, engine._level_up, path="hushed"))
    return TurnResult(action, events, True, save_facts={"skill": skill_facts}, costs_adventure_mana=False)


def note_breach_fight_victory(
    character: CharacterState, defeated_key: str | None, level_up
) -> list[str]:
    flags = character.quest_flags
    if character.location != RIVER or not flags.get(FLAG_BREACH_FIGHT_ENGAGED):
        return []
    if defeated_key != KOBOID_TEMPLATE:
        return []
    flags.pop(FLAG_BREACH_FIGHT_ENGAGED, None)
    flags[FLAG_BREACH_FOUGHT] = True
    character.gold = int(getattr(character, "gold", 0) or 0) + CACHE_GP
    events = [
        "The kobold nest breaks — stolen shrine chalk spills into the black water.",
        f"You gain {CACHE_GP} gp from their silt cache.",
    ]
    events.extend(_complete_breach(character, level_up, path="fought"))
    return events


def note_breach_fight_fled(character: CharacterState) -> list[str]:
    if not character.quest_flags.get(FLAG_BREACH_FIGHT_ENGAGED):
        return []
    character.quest_flags.pop(FLAG_BREACH_FIGHT_ENGAGED, None)
    return [
        "You break from the ferry chain. The silt tunnel still breathes — return with words, coin, hush, or steel."
    ]


def _complete_breach(character: CharacterState, level_up, *, path: str) -> list[str]:
    flags = character.quest_flags
    if flags.get(FLAG_BREACH_COMPLETE):
        return []
    flags[FLAG_BREACH_COMPLETE] = True
    from app.campaign_facts import record_fact_for_quest_flag

    record_fact_for_quest_flag(character, FLAG_BREACH_COMPLETE)
    for path_flag in (FLAG_BREACH_DEAL, FLAG_BREACH_PAID, FLAG_BREACH_HUSHED, FLAG_BREACH_FOUGHT):
        if flags.get(path_flag):
            record_fact_for_quest_flag(character, path_flag)
    if flags.get(FLAG_BREACH_HUSHED):
        flags[FLAG_FERRY_HEAT_SOFTENED] = True
    events, _, _ = grant_idempotent_story_xp(
        character,
        BREACH_XP,
        FLAG_STORY_XP,
        level_up,
        f"You gain {BREACH_XP} XP for quelling the ferry silt breach ({path}).",
    )
    events.append(
        "The Underground River ferry stones go still — Caldus can tell pilgrims the real threat slept."
    )
    return events


def try_waterway_silt_breach_arc(
    engine: "GameEngine", character: CharacterState, action: str, monster
):
    invent = try_invent_post_brass_scheme(engine, character, action)
    if invent is not None:
        return invent, monster
    sting = try_sting_ferry_rumormonger(engine, character, action)
    if sting is not None:
        return sting, monster
    report = try_report_silt_breach_at_caldus(engine, character, action)
    if report is not None:
        return report, monster
    standing = try_quiet_ferry_standing(engine, character, action)
    if standing is not None:
        return standing, monster
    named = try_name_silt_breach_at_caldus(character, action, engine=engine)
    if named is not None:
        return named, monster
    mara = try_mara_brief_silt_breach(character, action)
    if mara is not None:
        return mara, monster
    scout = try_scout_silt_breach(engine, character, action)
    if scout is not None:
        return scout, monster
    deal = try_deal_silt_breach(engine, character, action)
    if deal is not None:
        return deal, monster
    hush = try_hush_silt_breach(engine, character, action)
    if hush is not None:
        return hush, monster
    pay = try_pay_silt_breach(character, action, engine._level_up)
    if pay is not None:
        return pay, monster
    fight = try_fight_silt_breach(character, action, engine)
    if fight is not None:
        return fight
    return None


def _register_breach_combat_hook() -> None:
    from .story_beat_common import StoryCombatHook, register_story_combat_hook

    register_story_combat_hook(
        StoryCombatHook(
            engaged_flag=FLAG_BREACH_FIGHT_ENGAGED,
            location=RIVER,
            monster_key=KOBOID_TEMPLATE,
            on_flee=note_breach_fight_fled,
            on_player_defeat=lambda c: [
                "Kobolds leave you bleeding on the ferry stones. Recover, then try words, coin, hush, or steel."
            ],
            on_victory=lambda c, lu: note_breach_fight_victory(c, KOBOID_TEMPLATE, lu),
        )
    )


_register_breach_combat_hook()
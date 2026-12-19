"""Close the post–Echo river ledger at Caldus, then walk a pilgrim watch beat.

After GH + Echo + silt-heart, every path needs mechanical forward motion — not only
bind-path Mara / pilgrim pier chips. Caldus settles the river ledger; the corridor
watch gives silence and steel heroes a social / skill beat with XP before market loose ends.
"""

from __future__ import annotations

import re
from typing import TYPE_CHECKING

from .chapter_one_progression import grant_idempotent_story_xp
from .models import CharacterState, TurnResult
from .story_beat_common import fold_action

if TYPE_CHECKING:
    from .service import GameEngine

SHRINE = "The Shrine of the Forgotten"
CORRIDOR = "The Sunken Corridor"

FLAG_LEDGER_CLOSED = "waterway_river_ledger_closed"
FLAG_PILGRIM_WATCH_NAMED = "waterway_pilgrim_watch_named"
FLAG_PILGRIM_WATCH_COMPLETE = "waterway_pilgrim_watch_complete"
FLAG_STORY_XP_CLOSE = "story_xp_waterway_ledger_close_awarded"
FLAG_STORY_XP_WATCH = "story_xp_waterway_pilgrim_watch_awarded"
FLAG_HUSH_COLLECTED = "soft_ledger_silt_market_hush_collected"
FLAG_FENCE_HEARD = "waterway_market_fence_line_heard"
FLAG_CHALK_SECURED = "waterway_fence_chalk_secured"
FLAG_GOSSIP_SEALED = "waterway_market_gossip_sealed"
FLAG_STORY_XP_HUSH = "story_xp_silt_market_hush_collected"
FLAG_STORY_XP_FENCE = "story_xp_waterway_market_fence_heard"
FLAG_STORY_XP_CHALK = "story_xp_waterway_fence_chalk_secured"
FLAG_STORY_XP_GOSSIP = "story_xp_waterway_market_gossip_sealed"

MARKET = "The Goblin Market"

CLOSE_XP = 60
WATCH_XP = 45
QUIET_BOUNTY_GP = 15
STEEL_BOUNTY_GP = 10
MEMORY_BOUNTY_GP = 14
WATCH_SCRAP_GP = 8
HUSH_COLLECT_XP = 20
FENCE_LINE_XP = 25
CHALK_SEARCH_XP = 30
GOSSIP_SEAL_XP = 45
CHALK_ITEM = "Wet brass chalk scrap"
CHALK_GP = 12


def _folded(action: str) -> str:
    return fold_action(action)


def silt_ledger_report_eligible(flags: dict) -> bool:
    return bool(
        flags.get("green_hand_campaign_complete")
        and flags.get("echo_ward_complete")
        and flags.get("silt_heart_echo_settled")
        and not flags.get(FLAG_LEDGER_CLOSED)
    )


def _shrine_bounty_gp(flags: dict) -> int:
    if flags.get("silt_heart_echo_steel"):
        return STEEL_BOUNTY_GP
    if flags.get("silt_heart_echo_quiet") or flags.get("soft_ledger_silt_crossing_hush"):
        return QUIET_BOUNTY_GP
    if flags.get("silt_heart_echo_memory"):
        return MEMORY_BOUNTY_GP
    return 12


def _close_narrative(flags: dict) -> list[str]:
    if flags.get("silt_heart_echo_memory"):
        tail = (
            "Bound warning memory matched the ferry stones — he marks the pilgrim bell hum "
            "in the shrine ledger and refuses another scavenger brawl."
        )
    elif flags.get("silt_heart_echo_quiet") or flags.get("soft_ledger_silt_crossing_hush"):
        tail = (
            "Crypt hush bought the crossing — he closes the river ledger knowing Nib's cut "
            "went cold when the silt-heart slept under your muted steps."
        )
    elif flags.get("silt_heart_echo_steel"):
        tail = (
            "Steel ended the echo-touched remnant — he closes the ledger without asking whose "
            "blade warmed the foam, and warns that market gossip will taste of wet brass awhile."
        )
    else:
        tail = (
            "The named silt-heart went still after your Echo Ward — he scratches the last "
            "Green Hand brass trail from the river pages."
        )
    return [
        "Caldus listens to how the Underground River finally matched your crypt rite.",
        tail,
    ]


def try_close_waterway_ledger_at_caldus(
    engine: "GameEngine", character: CharacterState, action: str
):
    if character.location != SHRINE or character.in_combat:
        return None
    flags = character.quest_flags
    if not silt_ledger_report_eligible(flags):
        return None
    folded = _folded(action)
    if "caldus" not in folded:
        return None
    if not re.search(
        r"\b(silt|heart|pulse|river|ledger|stilled|still|report|close)\b",
        folded,
    ):
        return None
    if re.search(r"\b(echo\s*ward|green\s*hand|brass\s+war)\b", folded) and not re.search(
        r"\b(silt|heart|river|ledger|stilled|still|pulse)\b", folded
    ):
        return None

    flags[FLAG_LEDGER_CLOSED] = True
    flags[FLAG_PILGRIM_WATCH_NAMED] = True
    from app.campaign_facts import record_fact_for_quest_flag

    record_fact_for_quest_flag(character, FLAG_LEDGER_CLOSED)
    record_fact_for_quest_flag(character, FLAG_PILGRIM_WATCH_NAMED)

    bounty = _shrine_bounty_gp(flags)
    character.gold = int(getattr(character, "gold", 0) or 0) + bounty

    events = _close_narrative(flags)
    events.append(f"Caldus pays {bounty} gp for closing the river ledger at the shrine coffer.")
    events.append(
        "Smugglers are not the only pilgrims' worry now — walk a quiet watch in the Sunken Corridor "
        "before Nib's fence rumor hardens. Mara will read wet chalk if you ask about the pier."
    )

    xp_events, _, _ = grant_idempotent_story_xp(
        character,
        CLOSE_XP,
        FLAG_STORY_XP_CLOSE,
        engine._level_up,
        f"You gain {CLOSE_XP} XP for closing the river ledger with Caldus.",
    )
    events.extend(xp_events)
    return TurnResult(action, events, True, costs_adventure_mana=False), None


def try_pilgrim_watch_patrol(engine: "GameEngine", character: CharacterState, action: str):
    if character.location != CORRIDOR or character.in_combat:
        return None
    flags = character.quest_flags
    if not flags.get(FLAG_PILGRIM_WATCH_NAMED) or flags.get(FLAG_PILGRIM_WATCH_COMPLETE):
        return None
    if not flags.get(FLAG_LEDGER_CLOSED):
        return None

    folded = _folded(action)
    patrolish = any(
        token in folded
        for token in (
            "pilgrim watch",
            "walk the watch",
            "patrol",
            "watch the corridor",
            "listen for pilgrims",
            "chytra",
            "poutnick",
            "hlídka",
            "hlidka",
        )
    )
    if not patrolish and not re.search(r"\b(watch|patrol|listen)\b", folded):
        return None

    dc = 12
    if flags.get("folk_hero_mara_bond"):
        dc = max(8, dc - 1)
    if flags.get("silt_heart_echo_quiet") or flags.get("soft_ledger_silt_crossing_hush"):
        dc = max(8, dc - 1)

    roll, success, detail = engine.skill_check(character, "Survival", dc)
    skill_facts = {
        "skill": "Survival",
        "dc": dc,
        "total": roll.total,
        "success": success,
        "challenge_id": "waterway_pilgrim_watch",
    }

    flags[FLAG_PILGRIM_WATCH_COMPLETE] = True
    from app.campaign_facts import record_fact_for_quest_flag

    record_fact_for_quest_flag(character, FLAG_PILGRIM_WATCH_COMPLETE)

    events = [
        f"Survival check: {roll.total} vs DC {dc} — {'success' if success else 'failure'}.{detail}",
    ]
    if success:
        character.gold = int(getattr(character, "gold", 0) or 0) + WATCH_SCRAP_GP
        events.append(
            "You trace fresh wet chalk where pilgrims cut across the flood — a scrap of honest brass "
            f"and runner gossip ({WATCH_SCRAP_GP} gp) proves the corridor still breathes under the war's end."
        )
        if flags.get("soft_ledger_pilgrim_door") and not flags.get("mara_pilgrim_pier_tip"):
            events.append(
                "Mara's lantern catches your eye — ask her about the pilgrim pier while the chalk is still wet."
            )
        else:
            events.append(
                "Nib's fence will want this rumor at the Goblin Market when you are ready for coin, not steel."
            )
    else:
        events.append(
            "The flood hides who's still using the corridor — you mark the risk, but the chalk stays unread. "
            "Try the market fence line or ask Mara before the watch hardens."
        )

    xp_events, _, _ = grant_idempotent_story_xp(
        character,
        WATCH_XP,
        FLAG_STORY_XP_WATCH,
        engine._level_up,
        f"You gain {WATCH_XP} XP for walking Caldus's pilgrim watch.",
    )
    events.extend(xp_events)
    return TurnResult(
        action,
        events,
        True,
        save_facts={"skill": skill_facts},
        costs_adventure_mana=False,
    )


def silt_market_hush_pending(flags: dict) -> bool:
    return bool(
        flags.get("green_hand_campaign_complete")
        and flags.get("echo_ward_complete")
        and flags.get("silt_heart_echo_settled")
        and flags.get(FLAG_LEDGER_CLOSED)
        and flags.get("soft_ledger_silt_crossing_hush")
        and not flags.get(FLAG_HUSH_COLLECTED)
    )


def waterway_fence_line_pending(flags: dict) -> bool:
    return bool(
        flags.get("green_hand_campaign_complete")
        and flags.get("echo_ward_complete")
        and flags.get("silt_heart_echo_settled")
        and flags.get(FLAG_LEDGER_CLOSED)
        and flags.get(FLAG_PILGRIM_WATCH_COMPLETE)
        and not flags.get(FLAG_FENCE_HEARD)
        and not silt_market_hush_pending(flags)
    )


def waterway_fence_chalk_pending(flags: dict) -> bool:
    return bool(
        flags.get("green_hand_campaign_complete")
        and flags.get("echo_ward_complete")
        and flags.get("silt_heart_echo_settled")
        and flags.get(FLAG_FENCE_HEARD)
        and not flags.get(FLAG_CHALK_SECURED)
        and not flags.get(FLAG_GOSSIP_SEALED)
    )


def waterway_gossip_seal_pending(flags: dict) -> bool:
    return bool(
        flags.get(FLAG_CHALK_SECURED)
        and not flags.get(FLAG_GOSSIP_SEALED)
        and flags.get(FLAG_FENCE_HEARD)
    )


def _nib_talkish(folded: str) -> bool:
    if "nib" not in folded:
        return False
    return bool(
        re.search(r"\b(talk|speak|ask|promluv|mluv|collect|hush|fence|gossip|runner|pilgrim)\b", folded)
        or folded.strip() in {"talk to nib", "speak with nib", "speak to nib"}
    )


def mark_silt_market_hush_collected(character: CharacterState) -> bool:
    if not silt_market_hush_pending(character.quest_flags):
        return False
    character.quest_flags[FLAG_HUSH_COLLECTED] = True
    from app.campaign_facts import record_fact_for_quest_flag

    record_fact_for_quest_flag(character, FLAG_HUSH_COLLECTED)
    return True


def try_collect_silt_market_hush_at_nib(
    character: CharacterState,
    action: str,
    *,
    level_up=None,
) -> TurnResult | None:
    """Acknowledge the Soft Ledger crossing hush at Nib's stall (buy or talk)."""
    if character.location != MARKET or character.in_combat:
        return None
    if not silt_market_hush_pending(character.quest_flags):
        return None
    folded = _folded(action)
    from .economy_balance import SILT_HEART_LEDGER_HUSH_DISCOUNT_GP, healing_potion_price_gp
    from .shop import HEALING_POTION_ITEM_KEY, match_shop_listing

    listing = match_shop_listing(action)
    if listing and listing.key == HEALING_POTION_ITEM_KEY:
        return None  # shop resolver owns purchase + hush flag
    if not _nib_talkish(folded):
        return None

    flags = character.quest_flags
    price = healing_potion_price_gp(flags)
    inv = {str(i).casefold() for i in (character.inventory or [])}
    has_potion = "healing potion" in inv
    mark_silt_market_hush_collected(character)
    events = [
        "Nib traces the Soft Ledger hush-mark you bought at the silt crossing — "
        f"his potion chalk reads {price} gp ({SILT_HEART_LEDGER_HUSH_DISCOUNT_GP} gp softer) while that quiet holds.",
    ]
    if has_potion:
        events.append(
            "You already carry a healing potion; he names the counter price anyway — the hush is collected, not another vial."
        )
    else:
        events.append("Buy a healing potion from his shelf if you want the discount in your pack before the mark fades from gossip.")
    if level_up is not None:
        xp_events, _, _ = grant_idempotent_story_xp(
            character,
            HUSH_COLLECT_XP,
            FLAG_STORY_XP_HUSH,
            level_up,
            f"You gain {HUSH_COLLECT_XP} XP for collecting Nib's Soft Ledger hush.",
        )
        events.extend(xp_events)
    return TurnResult(action, events, True, costs_adventure_mana=False)


def try_hear_waterway_market_fence_line_at_nib(
    character: CharacterState,
    action: str,
    *,
    level_up=None,
) -> TurnResult | None:
    if character.location != MARKET or character.in_combat:
        return None
    if not waterway_fence_line_pending(character.quest_flags):
        return None
    if not _nib_talkish(folded := _folded(action)):
        return None

    flags = character.quest_flags
    flags[FLAG_FENCE_HEARD] = True
    from app.campaign_facts import record_fact_for_quest_flag

    record_fact_for_quest_flag(character, FLAG_FENCE_HEARD)
    events = [
        "Nib leans close over the stall — pilgrim-watch gossip still rides the market air.",
        "Runners whisper that shrine brass stopped moving through the silt, but loose fence chalk "
        "behind his boards still sells rumors to anyone with coin.",
    ]
    if flags.get(FLAG_PILGRIM_WATCH_COMPLETE):
        events.append(
            "He heard you walked Caldus's corridor watch — his claws still, but not surprised "
            "you traced wet chalk before asking him."
        )
    events.append(
        "He taps the loose fence board behind his stall — post-war pilgrims still buy rumors written in wet brass chalk."
    )
    if level_up is not None:
        xp_events, _, _ = grant_idempotent_story_xp(
            character,
            FENCE_LINE_XP,
            FLAG_STORY_XP_FENCE,
            level_up,
            f"You gain {FENCE_LINE_XP} XP for hearing Nib's market fence line.",
        )
        events.extend(xp_events)
    return TurnResult(action, events, True, costs_adventure_mana=False)


def _has_chalk_item(character: CharacterState) -> bool:
    return any(CHALK_ITEM.casefold() in str(i).casefold() for i in (character.inventory or []))


def _add_chalk_item(character: CharacterState) -> None:
    if not _has_chalk_item(character):
        character.inventory.append(CHALK_ITEM)
        from .equipment import sync_item_instances

        sync_item_instances(character)


def preferred_waterway_fence_chalk_action(character: CharacterState) -> str:
    from .cellar_passage import carries_thieves_tools, knows_guidance

    if carries_thieves_tools(character):
        return "pick the fence board for wet brass chalk with thieves' tools"
    if (character.character_class or "").casefold() == "fighter":
        return "pry the fence board for wet brass chalk"
    if knows_guidance(character):
        return "search the fence board for wet brass chalk with Guidance"
    return "search the loose fence board for wet brass chalk"


def _is_waterway_fence_chalk_search(folded: str) -> bool:
    if "wet brass chalk" in folded:
        return True
    if "post-war chalk" in folded or "fence chalk" in folded:
        return True
    fence = any(token in folded for token in ("fence", "board", "plank", "prkno", "deska"))
    chalk = "chalk" in folded or "křída" in folded or "krida" in folded
    search = any(
        token in folded
        for token in (
            "search",
            "inspect",
            "examine",
            "pick",
            "pry",
            "prohledej",
            "prohléd",
            "vypáč",
            "vypac",
        )
    )
    tools = "thieves" in folded or "zloděj" in folded or "zlodej" in folded
    return fence and (chalk or (search and "nib" in folded) or tools)


def try_search_waterway_fence_chalk(
    engine: "GameEngine", character: CharacterState, action: str
) -> TurnResult | None:
    """Post–river-war beat: recover rumor chalk Nib still sells behind the stall."""
    if character.location != MARKET or character.in_combat:
        return None
    if not waterway_fence_chalk_pending(character.quest_flags):
        return None
    folded = _folded(action)
    if not _is_waterway_fence_chalk_search(folded):
        return None

    from .cellar_passage import carries_thieves_tools, knows_guidance

    approach = "investigation"
    if carries_thieves_tools(character) and (
        "thieves" in folded or "pick" in folded or approach == "investigation"
    ):
        approach = "thieves_tools"
    elif (character.character_class or "").casefold() == "fighter" and any(
        token in folded for token in ("pry", "force", "wrench", "vypáč", "vypac")
    ):
        approach = "athletics"
    elif knows_guidance(character) and "guidance" in folded:
        approach = "guidance"

    guidance_prelude: list[str] = []
    if approach == "guidance":
        if not knows_guidance(character):
            return TurnResult(
                action,
                ["You do not know Guidance — search the board with plain care or another approach."],
                False,
                costs_adventure_mana=False,
            )
        from .concentration import EFFECT_GUIDANCE, start_concentration

        guidance_roll = engine.roll("1d4", 0).total
        guidance_prelude = start_concentration(
            character,
            spell_name="Guidance",
            effect=EFFECT_GUIDANCE,
            bless_roll=guidance_roll,
        )

    flags = character.quest_flags
    if approach == "thieves_tools":
        dc = 10
        skill = "Investigation"
    elif approach == "athletics":
        dc = 12
        skill = "Athletics"
    elif approach == "guidance":
        dc = 12
        skill = "Investigation"
    else:
        dc = 12
        skill = "Investigation"

    if flags.get("silt_heart_echo_quiet") or flags.get("soft_ledger_silt_crossing_hush"):
        dc = max(8, dc - 1)
    if flags.get("waterway_pilgrim_watch_complete"):
        dc = max(8, dc - 1)

    roll, success, detail = engine.skill_check(character, skill, dc)
    skill_facts = {
        "skill": skill,
        "dc": dc,
        "total": roll.total,
        "success": success,
        "challenge_id": "waterway_fence_chalk",
    }

    events = [
        *guidance_prelude,
        f"{skill} check: {roll.total} vs DC {dc} — {'success' if success else 'failure'}.{detail}",
    ]
    if success:
        character.quest_flags[FLAG_CHALK_SECURED] = True
        from app.campaign_facts import record_fact_for_quest_flag

        record_fact_for_quest_flag(character, FLAG_CHALK_SECURED)
        _add_chalk_item(character)
        events.append(
            "Behind Nib's stall you peel a sliver of wet brass chalk — still warm with pilgrim gossip "
            "that shrine brass died in the silt, even though the Green Hand river is closed."
        )
        if flags.get("silt_heart_echo_steel"):
            events.append("Rust flakes on the chalk smell like the steel that ended your Echo Ward.")
        elif flags.get("silt_heart_echo_memory") or flags.get("echo_ward_bound"):
            events.append("Bound warning memory makes the chalk hum faintly — Caldus should read it before market runners copy it.")
        elif flags.get("silt_heart_echo_quiet") or flags.get("echo_ward_silenced"):
            events.append("Crypt-quiet steps let you lift the chalk without a nail snag — pilgrims will not hear you prying.")
        character.gold = int(getattr(character, "gold", 0) or 0) + CHALK_GP
        events.append(f"Honest brass dust in the groove is worth {CHALK_GP} gp to a shrine clerk.")
        xp_events, _, _ = grant_idempotent_story_xp(
            character,
            CHALK_SEARCH_XP,
            FLAG_STORY_XP_CHALK,
            engine._level_up,
            f"You gain {CHALK_SEARCH_XP} XP for securing Nib's wet brass chalk.",
        )
        events.extend(xp_events)
    else:
        if approach != "thieves_tools":
            damage = 1
            character.hp = max(0, int(character.hp) - damage)
            events.append(
                f"A rusted nail bites your glove (−{damage} HP) — the chalk smears unread, but you know it is still there."
            )
        else:
            events.append("The pick slips — the chalk stays hidden until you try again with a steadier hand.")

    changed = success or (not success and approach != "thieves_tools")
    return TurnResult(
        action,
        events,
        changed,
        save_facts={"skill": skill_facts},
        costs_adventure_mana=False,
    )


def try_seal_waterway_gossip_at_caldus(
    character: CharacterState,
    action: str,
    *,
    level_up=None,
    engine: "GameEngine | None" = None,
):
    if character.location != SHRINE or character.in_combat:
        return None
    if not waterway_gossip_seal_pending(character.quest_flags):
        return None
    if not _has_chalk_item(character) and not character.quest_flags.get(FLAG_CHALK_SECURED):
        return None
    folded = _folded(action)
    if "caldus" not in folded:
        return None
    if not re.search(r"\b(chalk|gossip|rumor|rumour|fence|market|scrap|seal|ledger)\b", folded):
        return None

    flags = character.quest_flags
    flags[FLAG_GOSSIP_SEALED] = True
    from app.campaign_facts import record_fact_for_quest_flag

    record_fact_for_quest_flag(character, FLAG_GOSSIP_SEALED)

    events = [
        "Caldus scrapes the wet brass chalk into the shrine ledger and burns the rumor line pilgrims were copying.",
    ]
    if flags.get("silt_heart_echo_memory") or flags.get("echo_ward_bound"):
        events.append(
            "Bound warning memory matches the chalk scrape — he notes your Echo mercy kept the fence board from waking kobold claws twice."
        )
    elif flags.get("silt_heart_echo_quiet") or flags.get("echo_ward_silenced"):
        events.append(
            "He hears how crypt silence let you lift the chalk without market steel — Nib's runners lose their headline by morning."
        )
    elif flags.get("silt_heart_echo_steel"):
        events.append(
            "Steel that ended the Echo Ward still tastes in the chalk — Caldus pays the gossip bounty without asking whose blade warmed the foam."
        )
    else:
        events.append("The Green Hand river is closed; the last fence chalk dies here so honest pilgrims stop paying rumor tax.")
    bounty = 18
    character.gold = int(getattr(character, "gold", 0) or 0) + bounty
    events.append(
        f"Caldus pays {bounty} gp from the coffer and tells you the shrine road is yours until a real threat names itself — not another brass ledger."
    )
    lu = level_up
    if lu is None and engine is not None:
        lu = engine._level_up
    if lu is not None:
        xp_events, _, _ = grant_idempotent_story_xp(
            character,
            GOSSIP_SEAL_XP,
            FLAG_STORY_XP_GOSSIP,
            lu,
            f"You gain {GOSSIP_SEAL_XP} XP for sealing the market gossip with Caldus.",
        )
        events.extend(xp_events)
    from .waterway_silt_breach import note_breach_after_gossip_seal

    events.extend(note_breach_after_gossip_seal(character))
    return TurnResult(action, events, True, costs_adventure_mana=False)
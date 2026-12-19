"""Structured quest definitions and resolvers (Etapa 4)."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Callable

from .chapter_one_progression import apply_xp_with_level_ups, award_vault_route_reveal_xp
from .economy_balance import QUEST_BELL_RETURN_GOLD_GP, bell_return_gold_gp
from .equipment import add_carried_item, caldus_notices_worn_craft, nib_notices_worn_craft
from .models import CharacterState, RollResult, TurnResult
from .ruleset_v1 import MAX_MVP_LEVEL
from .skill_challenges import preferred_nib_bell_social_action, social_skill_from_intent
from .srd_chapter_one_facts import (
    FLAG_NIB_BELL_DECEPTION_USED,
    FLAG_NIB_BELL_INTIMIDATION_USED,
    FLAG_NIB_BELL_PERSUADED,
    FLAG_NIB_BELL_PERSUASION_FAILED,
    FLAG_NIB_LEDGER_TRADED_FOR_BELL,
    NIB_BELL_SOCIAL_DC,
)

LevelUpFn = Callable[[CharacterState], tuple[list[str], dict]]
SkillCheckFn = Callable[[CharacterState, str, int], tuple[RollResult, bool, str]]


def _bell_talk_with_worn_craft(character: CharacterState, lines: list[str]) -> list[str]:
    notice = caldus_notices_worn_craft(character)
    if not notice:
        return lines
    return [*lines, notice]


def grant_shrine_bell(character: CharacterState) -> bool:
    """Grant the quest bell once through the existing authoritative quest state."""
    flags = character.quest_flags
    if flags.get("bell_quest_complete"):
        return False
    already_held = any(str(item).casefold().strip() == "shrine bell" for item in (character.inventory or []))
    changed = not (flags.get("bell_found") and flags.get("bell_acquired") and already_held)
    flags["bell_found"] = True
    flags["bell_acquired"] = True
    if not already_held:
        add_carried_item(character, "Shrine bell")
    return changed


def nib_bell_proof(flags: dict[str, bool]) -> str | None:
    """Return existing campaign proof that lets Nib's bell handoff skip a roll."""
    if flags.get("corridor_brass_moon_pressed_on_nib"):
        return "the broken-moon token"
    if flags.get("green_hand_pressed_on_nib"):
        return "the green-hand brand"
    if flags.get("bandit_bounty_pressed_on_nib"):
        return "the Bandit Camp bounty"
    return None


@dataclass(frozen=True)
class QuestStepPublic:
    id: str
    label: str
    hint: str
    location: str | None = None


@dataclass(frozen=True)
class CampaignQuestPublic:
    id: str
    title: str
    category: str
    steps: tuple[QuestStepPublic, ...]


@dataclass(frozen=True)
class SideQuestPublic:
    id: str
    title: str
    hint: str
    location: str
    reward_flag: str


CHAPTER_ONE_STEPS: tuple[QuestStepPublic, ...] = (
    QuestStepPublic(
        "bell_quest_accepted",
        "Recover the stolen shrine bell",
        "At the Shrine of the Forgotten, talk to Caldus about the bell.",
        "The Shrine of the Forgotten",
    ),
    QuestStepPublic(
        "bell_acquired",
        "Obtain the bell from Nib",
        "Travel to the Goblin Market and ask Nib about the shrine bell.",
        "The Goblin Market",
    ),
    QuestStepPublic(
        "bell_quest_complete",
        "Return the bell to Caldus",
        "Return to the shrine and give the bell back to Caldus.",
        "The Shrine of the Forgotten",
    ),
    QuestStepPublic(
        "vault_hint_given",
        "Learn about the Vault of Echoes",
        "Return to the Shrine of the Forgotten and speak with Caldus again. After the bell is returned, he reveals the path to the Vault of Echoes.",
        "The Shrine of the Forgotten",
    ),
    QuestStepPublic(
        "vault_first_descent",
        "Brave the Vault of Echoes",
        "From the shrine, descend into the Vault of Echoes — Caldus warned of danger. Survive the first descent and grow strong enough (at least level 3) before the Bell Warden.",
        "The Vault of Echoes",
    ),
    QuestStepPublic(
        "chapter_one_complete",
        "Defeat the Bell Warden",
        "Enter the Bell Warden's Pit when you are at least level 3, then face the Warden.",
        "The Bell Warden's Pit",
    ),
    QuestStepPublic(
        "caldus_warden_victory_reported",
        "Tell Caldus the Warden fell",
        "Return to the Shrine of the Forgotten and report the Bell Warden's fall — the chapter coda waits there.",
        "The Shrine of the Forgotten",
    ),
)

# Post–Chapter One continuation (same hero / campaign — not a second engine).
CONTINUATION_STEPS: tuple[QuestStepPublic, ...] = (
    QuestStepPublic(
        "green_hand_quest_accepted",
        "Take the Green Hand toll quest",
        "After reporting the Warden, ask Caldus what still stirs — he names false tolls at the Moonbroken Landing.",
        "The Shrine of the Forgotten",
    ),
    QuestStepPublic(
        "green_hand_quest_complete",
        "Silence the false tolls",
        "Travel past the Goblin Market to the Moonbroken Landing. Persuade Rell, pay the toll, or cut the rope in a fight.",
        "The Moonbroken Landing",
    ),
    QuestStepPublic(
        "green_hand_courier_met",
        "Find the Green Hand courier",
        "After the toll, seek the Green Hand courier at the Goblin Market — the Soft Ledger Cut opens from their tip.",
        "The Goblin Market",
    ),
    QuestStepPublic(
        "green_hand_north_yard_known",
        "Read the Soft Ledger Cut",
        "Press the Soft Ledger for the north brass route. How you silenced Rell changes what the pages give you.",
        "The Soft Ledger Cut",
    ),
    QuestStepPublic(
        "green_hand_adventure_complete",
        "End Vex's brass racket",
        "Travel to The North Brass Yard. Negotiate, buy hush, investigate for Caldus, or fight — Chapter One debts change the yard.",
        "The North Brass Yard",
    ),
    QuestStepPublic(
        "broken_moon_wharf_known",
        "Find the Broken Moon Wharf",
        "After Vex, Soft Ledger scrap names The Broken Moon Wharf — the last shrine-brass crate under a broken moon.",
        "The Broken Moon Wharf",
    ),
    QuestStepPublic(
        "broken_moon_wharf_complete",
        "Close the last Green Hand crate",
        "At the Broken Moon Wharf negotiate with Sera, buy hush, investigate seals for Caldus, or fight — your Vex path changes the pier.",
        "The Broken Moon Wharf",
    ),
    QuestStepPublic(
        "green_hand_camp_fallout_known",
        "Face the Bandit Camp fallout",
        "After the pier goes quiet, camp runners want a cut of the Green Hand brass that used to move through their tents.",
        "The Bandit Camp",
    ),
    QuestStepPublic(
        "green_hand_camp_fallout_complete",
        "Settle the Bandit Camp brass heat",
        "At the Bandit Camp cut a deal, pay camp heat, or fight the captain's second — Ch1 mercy and pier steel change the tents.",
        "The Bandit Camp",
    ),
    QuestStepPublic(
        "river_brass_scavenge_known",
        "Find river brass scavengers",
        "After the camp settles, scrap names Green Hand brass still washing The Underground River.",
        "The Underground River",
    ),
    QuestStepPublic(
        "river_brass_scavenge_complete",
        "Clear the river brass silt",
        "At the Underground River bargain, buy scavengers off, recover seals for Caldus, or fight — ferry chain and steel paths change the bank.",
        "The Underground River",
    ),
    QuestStepPublic(
        "green_hand_coda_ready",
        "Close the Green Hand war with Caldus",
        "Return to the shrine. Caldus settles lasting consequences from how you walked the brass road — then names a different conflict.",
        "The Shrine of the Forgotten",
    ),
    QuestStepPublic(
        "green_hand_campaign_complete",
        "End the Green Hand campaign",
        "Caldus closes the brass war with bounty, standing, and a pilgrim draught — not another smuggler ledger.",
        "The Shrine of the Forgotten",
    ),
    QuestStepPublic(
        "echo_ward_quest_accepted",
        "Ask Caldus about the Echo Ward",
        "After the Green Hand war closes, the returned bell hums wrong — accept the Echo Ward charge.",
        "The Shrine of the Forgotten",
    ),
    QuestStepPublic(
        "echo_ward_complete",
        "Face the Echo Ward",
        "In the Forgotten Crypt study the ward, disarm its glyph, then bind or silence the echo — magic and morals, not hush gold.",
        "The Forgotten Crypt",
    ),
)

_CELLAR = "The Whispering Cellar"
_SHRINE = "The Shrine of the Forgotten"


_MARKET = "The Goblin Market"
_PIT = "The Bell Warden's Pit"


def _warden_coda_objective_deferred(flags: dict) -> bool:
    """Match chapter_one_catalog coda travel — do not mask post-vault continuation."""
    if flags.get("green_hand_campaign_complete") or flags.get("echo_ward_complete"):
        return True
    if flags.get("silt_heart_echo_settled"):
        return True
    from .silt_heart_echo import FLAG_FIGHT_ENGAGED, FLAG_SETTLED, silt_heart_echo_eligible

    if silt_heart_echo_eligible(flags) or (
        flags.get(FLAG_FIGHT_ENGAGED) and not flags.get(FLAG_SETTLED)
    ):
        return True
    return False


def chapter_one_objective_overlay(character: CharacterState) -> dict[str, str]:
    """Player-facing quest_context hints for active steps (after Caldus accepts)."""
    from .nib_ledger_bargain import nib_ledger_bargain_eligible

    flags = character.quest_flags or {}
    if (
        flags.get("green_hand_campaign_complete")
        and flags.get("echo_ward_complete")
        and flags.get("silt_heart_echo_settled")
    ):
        ledger_closed = flags.get("waterway_river_ledger_closed")
        if not ledger_closed:
            if flags.get("soft_ledger_silt_crossing_hush"):
                return {
                    "objective_label": "Collect the Soft Ledger hush at Nib's stall",
                    "objective_hint": (
                        "Travel to the Goblin Market — healing potions should run 5 gp softer "
                        "while the crossing hush rides your Soft Ledger mark."
                    ),
                    "objective_location": _MARKET,
                }
            return {
                "objective_label": "Tell Caldus the silt-heart stilled",
                "objective_hint": (
                    "Return to the Shrine of the Forgotten — Caldus closes the river ledger "
                    "and names how your Echo rite still echoes in the mud."
                ),
                "objective_location": _SHRINE,
            }
        if flags.get("soft_ledger_pilgrim_door") and not flags.get("mara_pilgrim_pier_tip"):
            return {
                "objective_label": "Ask Mara about the pilgrim pier",
                "objective_hint": (
                    "In the Sunken Corridor, ask Mara about the pilgrim pier — "
                    "her chalk ferry tip softens the river chain when you cross again."
                ),
                "objective_location": "The Sunken Corridor",
            }
        if flags.get("waterway_pilgrim_watch_named") and not flags.get(
            "waterway_pilgrim_watch_complete"
        ):
            return {
                "objective_label": "Walk the pilgrim watch",
                "objective_hint": (
                    "In the Sunken Corridor, walk Caldus's pilgrim watch — Survival reads wet chalk "
                    "and runner gossip before the fence rumor hardens at the Goblin Market."
                ),
                "objective_location": "The Sunken Corridor",
            }
        if character.pending_ability_score_improvement:
            return {
                "objective_label": "Claim your level training",
                "objective_hint": (
                    "Your road earned a rank — on Play, choose an ability score improvement "
                    "before the next serious fight."
                ),
                "objective_location": character.location or _SHRINE,
            }
        from .waterway_silt_coda import silt_market_hush_pending, waterway_fence_line_pending

        if silt_market_hush_pending(flags):
            return {
                "objective_label": "Collect the Soft Ledger hush at Nib's stall",
                "objective_hint": (
                    "At the Goblin Market, talk to Nib or buy a healing potion — the Soft Ledger "
                    "hush should read 5 gp softer on his counter while the crossing stays quiet."
                ),
                "objective_location": _MARKET,
            }
        if waterway_fence_line_pending(flags):
            return {
                "objective_label": "Hear the market fence line",
                "objective_hint": (
                    "The Green Hand river is closed — at the Goblin Market, talk to Nib about what "
                    "pilgrims and runners whisper now that shrine brass stopped moving through the silt."
                ),
                "objective_location": _MARKET,
            }
        from .waterway_silt_coda import waterway_fence_chalk_pending, waterway_gossip_seal_pending

        if waterway_fence_chalk_pending(flags):
            echo_tail = ""
            if flags.get("silt_heart_echo_quiet") or flags.get("echo_ward_silenced"):
                echo_tail = " Crypt silence should let you lift the chalk without market steel."
            elif flags.get("silt_heart_echo_steel"):
                echo_tail = " Rust on the chalk still smells of the steel that ended your Echo Ward."
            return {
                "objective_label": "Recover Nib's wet brass chalk",
                "objective_hint": (
                    "At the Goblin Market, search the loose fence board behind Nib's stall — "
                    "runners still copy rumors that shrine brass died in the silt."
                    + echo_tail
                ),
                "objective_location": _MARKET,
            }
        if waterway_gossip_seal_pending(flags):
            return {
                "objective_label": "Seal the market gossip with Caldus",
                "objective_hint": (
                    "Return to the Shrine of the Forgotten with the wet brass chalk scrap — "
                    "Caldus must burn the rumor line before pilgrims pay fence tax again."
                ),
                "objective_location": _SHRINE,
            }
        from .waterway_silt_breach import (
            breach_needs_caldus_naming,
            breach_needs_river_resolution,
            breach_needs_scout,
            silt_breach_eligible,
        )

        if silt_breach_eligible(flags):
            if breach_needs_caldus_naming(flags):
                return {
                    "objective_label": "Ask Caldus about the ferry threat",
                    "objective_hint": (
                        "Burning the gossip chalk stirred claws under the ferry stones — "
                        "ask Caldus at the shrine what woke in the silt."
                    ),
                    "objective_location": _SHRINE,
                }
            if breach_needs_scout(flags):
                echo_tail = ""
                if flags.get("echo_ward_silenced"):
                    echo_tail = " Crypt silence may let you scout without waking the nest."
                return {
                    "objective_label": "Scout the ferry silt breach",
                    "objective_hint": (
                        "Travel to the Underground River — listen or search under the ferry chain "
                        "for the kobold tunnel the burned chalk exposed."
                        + echo_tail
                    ),
                    "objective_location": "The Underground River",
                }
            if breach_needs_river_resolution(flags):
                return {
                    "objective_label": "Quell the ferry silt breach",
                    "objective_hint": (
                        "Under the ferry chain, deal with the kobolds: bargain, pay them off, "
                        "hush the tunnel with stealth, or fight — Mara and pilgrim watch change the odds."
                    ),
                    "objective_location": "The Underground River",
                }
        from .waterway_silt_breach import (
            FLAG_INVENT_SCHEME_DONE,
            breach_report_pending,
            ferry_rumormonger_pending,
            ferry_standing_pending,
            waterway_brass_road_closed,
        )

        if breach_report_pending(flags):
            return {
                "objective_label": "Tell Caldus the ferry is quiet",
                "objective_hint": (
                    "Return to the Shrine of the Forgotten — report how you quelled the silt breach "
                    "so pilgrims stop paying rumor tax for claws that already slept."
                ),
                "objective_location": _SHRINE,
            }
        if ferry_standing_pending(flags):
            return {
                "objective_label": "Stand watch at the quiet ferry",
                "objective_hint": (
                    "At the Underground River, guard the crossing once — rogues read claw grease, "
                    "fighters show steel, clerics bless pilgrims. On Normal, free text lets the narrator "
                    "braid your class into what you invent."
                ),
                "objective_location": "The Underground River",
            }
        if ferry_rumormonger_pending(flags):
            cls = (character.character_class or "").casefold()
            if cls == "rogue" and int(character.level or 1) >= 5:
                hint = (
                    "At the Goblin Market, sting the hawker selling fake claw fright — your ferry-watch "
                    "grease read counts as real L5 expertise on Stealth or Deception."
                )
            else:
                hint = (
                    "At the Goblin Market, confront the hawker still selling ferry claw rumors after Caldus "
                    "sealed gossip — class skills apply; rogues at fifth rank read the grease scrape."
                )
            return {
                "objective_label": "Sting the ferry rumormonger",
                "objective_hint": hint,
                "objective_location": _MARKET,
            }
        if waterway_brass_road_closed(flags):
            if not flags.get(FLAG_INVENT_SCHEME_DONE):
                return {
                    "objective_label": "Invent your next move",
                    "objective_hint": (
                        "At the Goblin Market or shrine, use the invent-scheme chip against the brass chalk "
                        "smugglers — trace runners at Nib's fence or map a hush angle. Normal free text "
                        "still resolves the same class skill check."
                    ),
                    "objective_location": _MARKET,
                }
            return {
                "objective_label": "The brass road is closed",
                "objective_hint": (
                    "Chapter One's brass smuggler arc is done — ask Mara what pilgrims still fear, search the "
                    "river for leftover brass buyers, or scheme at Nib's fence in free text. Normal resolves "
                    "skill checks; Lite uses prepared chips only."
                ),
                "objective_location": character.location or _MARKET,
            }
        return {}
    if (
        flags.get("chapter_one_complete")
        and not flags.get("caldus_warden_victory_reported")
        and not _warden_coda_objective_deferred(flags)
    ):
        if character.location == _SHRINE:
            return {
                "objective_label": "Tell Caldus the Warden fell",
                "objective_hint": (
                    "Caldus waits to hear how the Bell Warden fell — and what still stirs beneath the quiet."
                ),
                "objective_location": _SHRINE,
            }
        return {
            "objective_label": "Tell Caldus the Warden fell",
            "objective_hint": "Chapter One is done. Travel to the shrine and tell Caldus the Warden fell.",
            "objective_location": _SHRINE,
        }
    if flags.get("caldus_warden_victory_reported") and not (
        flags.get("green_hand_quest_accepted") or flags.get("green_hand_quest_complete")
    ):
        return {
            "objective_label": "Take the Green Hand toll quest",
            "objective_hint": (
                "Ask Caldus what still stirs — he names false Green Hand tolls at the Moonbroken Landing "
                "beyond the Goblin Market."
            ),
            "objective_location": _SHRINE,
        }
    if flags.get("green_hand_quest_accepted") and not flags.get("green_hand_quest_complete"):
        from .green_hand_arc import FLAG_TOLL_PERSUADE_FAILED, TOLL_GOLD_GP, green_hand_toll_cleared

        if flags.get(FLAG_TOLL_PERSUADE_FAILED) and not green_hand_toll_cleared(flags):
            gold = character.gold or 0
            if gold < TOLL_GOLD_GP:
                toll_hint = (
                    f"Rell already refused persuasion at Moonbroken Landing. "
                    f"Cut the false toll rope with steel — the {TOLL_GOLD_GP} gp buy-in waits until you have coin."
                )
            else:
                toll_hint = (
                    f"Rell already refused persuasion at Moonbroken Landing. "
                    f"Pay the {TOLL_GOLD_GP} gp toll or cut the false toll rope with steel — "
                    "words will not work again."
                )
            objective_hint = toll_hint
        elif flags.get("moonbroken_landing_surveyed"):
            objective_hint = (
                f"Rell holds a false Green Hand toll at Moonbroken Landing. "
                f"Persuade him once, pay {TOLL_GOLD_GP} gp, or cut the rope to open the courier trail."
            )
        else:
            objective_hint = (
                "Travel to the Moonbroken Landing past the Goblin Market. "
                "Persuade Rell, pay the toll gold, or cut the rope in a fight — "
                "Chapter One choices change how hard Rell is to move."
            )
        return {
            "objective_label": "Silence the false tolls",
            "objective_hint": objective_hint,
            "objective_location": "The Moonbroken Landing",
        }
    if flags.get("green_hand_quest_complete") and not (
        flags.get("green_hand_courier_met") or flags.get("green_hand_north_yard_known")
    ):
        return {
            "objective_label": "Find the Green Hand courier",
            "objective_hint": (
                "Return to the Goblin Market and seek the Green Hand courier — "
                "how you silenced Rell changes whether you meet a contact, a customer tip, or heat."
            ),
            "objective_location": _MARKET,
        }
    if flags.get("green_hand_courier_met") and not flags.get("green_hand_north_yard_known"):
        return {
            "objective_label": "Read the Soft Ledger Cut",
            "objective_hint": (
                "Travel to the Soft Ledger Cut under the market. The pages name the North Brass Yard — "
                "persuade/pay/fight at the landing change what intel and standing you gain."
            ),
            "objective_location": "The Soft Ledger Cut",
        }
    if flags.get("green_hand_north_yard_known") and not flags.get("green_hand_adventure_complete"):
        from .green_hand_brass_yard import FLAG_VEX_PERSUADE_FAILED, vex_hush_gp

        if flags.get("green_hand_vex_exposed") and not flags.get("green_hand_adventure_complete"):
            return {
                "objective_label": "Bring brass proof to Caldus",
                "objective_hint": (
                    "You copied Vex's manifests — return to the Shrine of the Forgotten and report to Caldus."
                ),
                "objective_location": _SHRINE,
            }
        if flags.get(FLAG_VEX_PERSUADE_FAILED):
            gold = character.gold or 0
            hush = vex_hush_gp(flags)
            if gold < hush:
                yard_hint = (
                    f"Vex already refused persuasion and your purse holds only {gold} gp — "
                    f"investigate the north brass manifests or draw steel; the {hush} gp hush waits until you have coin."
                )
            else:
                yard_hint = (
                    f"Vex already refused persuasion at the North Brass Yard. "
                    f"Pay {hush} gp hush, investigate the manifests, or fight — words will not work again."
                )
        elif flags.get("green_hand_brass_yard_arrived"):
            yard_hint = (
                "Vex hides north brass manifests behind stacked bells at the yard. Negotiate with him, "
                "buy hush, investigate for Caldus, or fight — bandit mercy, altar heat, and toll path "
                "change DCs, prices, and ambush risk."
            )
        else:
            yard_hint = (
                "Travel to The North Brass Yard. Negotiate with Vex, buy hush, investigate for Caldus, "
                "or fight — bandit mercy, altar heat, and toll path change DCs, prices, and ambush risk."
            )
        return {
            "objective_label": "End Vex's brass racket",
            "objective_hint": yard_hint,
            "objective_location": "The North Brass Yard",
        }
    if flags.get("green_hand_adventure_complete") and not (
        flags.get("broken_moon_wharf_known") or flags.get("broken_moon_wharf_complete")
    ):
        # Safety: older saves that finished Vex before the wharf tip existed.
        return {
            "objective_label": "Ask about remaining Green Hand brass",
            "objective_hint": (
                "Vex's yard is quiet — return to Caldus or the Soft Ledger for the Broken Moon Wharf tip."
            ),
            "objective_location": _SHRINE,
        }
    if flags.get("broken_moon_wharf_known") and not flags.get("broken_moon_wharf_complete"):
        if flags.get("broken_moon_sera_exposed") and not flags.get("broken_moon_wharf_complete"):
            return {
                "objective_label": "Bring crate seals to Caldus",
                "objective_hint": (
                    "You copied the broken-moon crate seals — report to Caldus at the Shrine of the Forgotten."
                ),
                "objective_location": _SHRINE,
            }
        return {
            "objective_label": "Close the last Green Hand crate",
            "objective_hint": (
                "Travel to The Broken Moon Wharf. Negotiate with Sera, buy hush, investigate seals, "
                "or fight — how you ended Vex changes DCs, prices, and ambush risk."
            ),
            "objective_location": "The Broken Moon Wharf",
        }
    if flags.get("broken_moon_wharf_complete") and not (
        flags.get("green_hand_camp_fallout_known") or flags.get("green_hand_camp_fallout_complete")
    ):
        return {
            "objective_label": "Ask about Bandit Camp Green Hand heat",
            "objective_hint": (
                "The pier is quiet — return to the market or Bandit Camp; runners already whisper about missing brass."
            ),
            "objective_location": "The Bandit Camp",
        }
    if flags.get("green_hand_camp_fallout_known") and not flags.get(
        "green_hand_camp_fallout_complete"
    ):
        return {
            "objective_label": "Settle the Bandit Camp brass heat",
            "objective_hint": (
                "Travel to The Bandit Camp. Cut a deal, pay camp heat, or fight the captain's second — "
                "camp mercy and pier steel change DCs, prices, and ambush risk."
            ),
            "objective_location": "The Bandit Camp",
        }
    if flags.get("green_hand_camp_fallout_complete") and not (
        flags.get("river_brass_scavenge_known") or flags.get("river_brass_scavenge_complete")
    ):
        return {
            "objective_label": "Ask about river Green Hand brass",
            "objective_hint": (
                "Camp heat is settled — scrap still names brass washing The Underground River."
            ),
            "objective_location": "The Underground River",
        }
    if flags.get("river_brass_scavenge_known") and not flags.get("river_brass_scavenge_complete"):
        if flags.get("river_brass_scavenge_recovered") and not flags.get(
            "river_brass_scavenge_complete"
        ):
            return {
                "objective_label": "Bring river seals to Caldus",
                "objective_hint": (
                    "You recovered silt-stained seals — report to Caldus at the Shrine of the Forgotten."
                ),
                "objective_location": _SHRINE,
            }
        return {
            "objective_label": "Clear the river brass silt",
            "objective_hint": (
                "Travel to The Underground River. Bargain, buy scavengers off, recover seals for Caldus, "
                "or fight — ferry chain and pier steel change DCs, prices, and ambush risk."
            ),
            "objective_location": "The Underground River",
        }
    if flags.get("green_hand_coda_ready") and not flags.get("green_hand_campaign_complete"):
        return {
            "objective_label": "Close the Green Hand war with Caldus",
            "objective_hint": (
                "Return to the Shrine of the Forgotten. Caldus settles lasting market and shrine "
                "consequences from quiet vs steel — then names the Echo Ward, not another brass ledger."
            ),
            "objective_location": _SHRINE,
        }
    if (
        flags.get("green_hand_campaign_complete")
        and flags.get("echo_ward_quest_offered")
        and not flags.get("echo_ward_quest_accepted")
        and not flags.get("echo_ward_complete")
    ):
        return {
            "objective_label": "Ask Caldus about the Echo Ward",
            "objective_hint": (
                "The returned bell hums wrong — an Echo Ward stirs in the Forgotten Crypt. "
                "Ask Caldus; this is magic and memory, not Green Hand coin."
            ),
            "objective_location": _SHRINE,
        }
    if flags.get("echo_ward_quest_accepted") and not flags.get("echo_ward_complete"):
        crypt = "The Forgotten Crypt"
        if (character.location or "").strip() == crypt:
            if not flags.get("echo_ward_studied") and not flags.get("echo_ward_study_failed"):
                crypt_hint = (
                    "Study the Echo Ward in the niche — Investigation or Arcana before you touch the glyph trap."
                )
            elif not flags.get("echo_ward_trap_disarmed") and not flags.get(
                "echo_ward_trap_triggered"
            ):
                crypt_hint = (
                    "Disarm the glyph trap — Dexterity, thieves' tools, or careful magic. "
                    "Failure may spawn the brass shadow."
                )
            else:
                crypt_hint = (
                    "Bind the echo to preserve the warning, silence it to erase the memory — "
                    "or attack if you will not bargain with the haunt."
                )
        else:
            crypt_hint = (
                "Travel to the Forgotten Crypt through the Sunken Corridor and Underground River. "
                "Then study the ward, disarm its trap, and bind or silence the echo."
            )
        return {
            "objective_label": "Face the Echo Ward",
            "objective_hint": crypt_hint,
            "objective_location": crypt,
        }
    if (
        flags.get("green_hand_campaign_complete")
        and flags.get("echo_ward_complete")
        and flags.get("echo_ward_bound")
        and not flags.get("silt_heart_echo_settled")
        and not flags.get("waterway_silt_heart_named")
    ):
        if (
            flags.get("echo_charm_shrine_blessing")
            and not flags.get("echo_pilgrim_hush_used")
            and not flags.get("soft_ledger_pilgrim_door")
        ):
            return {
                "objective_label": "Carry the pilgrim hush-sign",
                "objective_hint": (
                    "Travel to The Soft Ledger Cut — give Caldus's pilgrim hush-sign at the ledger "
                    "for a chalk side door, not a potion discount."
                ),
                "objective_location": "The Soft Ledger Cut",
            }
        if (
            (flags.get("soft_ledger_pilgrim_door") or flags.get("echo_pilgrim_hush_used"))
            and not flags.get("mara_pilgrim_pier_tip")
        ):
            return {
                "objective_label": "Ask Mara about the pilgrim pier",
                "objective_hint": (
                    "In the Sunken Corridor, ask Mara about the pilgrim pier — "
                    "her chalk ferry tip softens the river chain when you cross again."
                ),
                "objective_location": "The Sunken Corridor",
            }
        return {
            "objective_label": "Ask Mara about the deeper pulse",
            "objective_hint": (
                "In the Sunken Corridor or Underground River, ask Mara about the deeper pulse — "
                "she names the silt-heart where Green Hand brass still washes."
            ),
            "objective_location": "The Sunken Corridor",
        }
    if flags.get("echo_ward_complete") and flags.get("waterway_silt_heart_named"):
        if flags.get("river_brass_scavenge_known") and not flags.get("river_brass_scavenge_complete"):
            echo_hint = ""
            if flags.get("echo_ward_bound"):
                echo_hint = " Your bound crypt warning softens words at the silt crate."
            elif flags.get("echo_ward_silenced"):
                echo_hint = " Crypt silence makes bargains harder — coin, seals, or steel may still move scavengers."
            elif flags.get("echo_ward_fought"):
                echo_hint = " River scavengers smell the steel that ended your Echo Ward."
            return {
                "objective_label": "Clear the river brass silt",
                "objective_hint": (
                    "Travel to The Underground River. Bargain, buy scavengers off, recover seals for Caldus, "
                    "or fight — the silt-heart turns where Green Hand brass still washes."
                    + echo_hint
                ),
                "objective_location": "The Underground River",
            }
        if flags.get("river_brass_scavenge_complete") and not flags.get("silt_heart_echo_settled"):
            attuned = bool(flags.get("silt_heart_echo_attuned"))
            agitated = bool(flags.get("silt_heart_echo_agitated"))
            if attuned:
                if agitated:
                    pulse_hint = (
                        "The pulse doubled when your first listen slipped — answer with bound memory "
                        "at the ferry stones, or steel before the remnant climbs."
                    )
                else:
                    pulse_hint = (
                        "You caught the rhythm under the ferry stones — answer the echo-touched "
                        "remnant with memory, your Echo charm, or steel."
                    )
            elif flags.get("echo_ward_bound"):
                pulse_hint = (
                    "Listen at the ferry stones — bound warning memory or your Echo charm may calm the pulse."
                )
            elif flags.get("echo_ward_silenced"):
                pulse_hint = (
                    "Listen at the ferry stones — Stealth and muted brass dust can hush the pulse without steel."
                )
            elif flags.get("echo_ward_fought"):
                pulse_hint = (
                    "The silt-heart foams for steel — listen, or attack what rises from the echo-touched mud."
                )
            else:
                pulse_hint = "Listen at the ferry stones — study how your Echo rite changed the black water."
            return {
                "objective_label": "Answer the silt-heart pulse",
                "objective_hint": pulse_hint,
                "objective_location": "The Underground River",
            }
    if flags.get("chapter_one_complete") and flags.get("green_hand_campaign_complete"):
        return {}
    if flags.get("chapter_one_complete") and flags.get("river_brass_scavenge_complete"):
        return {}
    if flags.get("chapter_one_complete") and flags.get("green_hand_camp_fallout_complete"):
        return {}
    if flags.get("chapter_one_complete") and flags.get("broken_moon_wharf_complete"):
        return {}
    if flags.get("chapter_one_complete") and flags.get("green_hand_adventure_complete"):
        return {}
    if flags.get("chapter_one_complete") and flags.get("green_hand_quest_complete"):
        return {}
    if flags.get("chapter_one_complete"):
        return {}
    if (
        flags.get(FLAG_NIB_LEDGER_TRADED_FOR_BELL)
        and not flags.get("vault_briefed_bandits")
        and flags.get("vault_unlocked")
        and not flags.get("chapter_one_complete")
    ):
        return {
            "objective_label": "Prepare for the Bell Warden",
            "objective_hint": (
                "You traded the ledger to Nib — Caldus has no pages to study. "
                "Optional vault prep still waits in the Vault of Echoes."
            ),
            "objective_location": character.location or _SHRINE,
        }
    step = main_quest_step_id(flags)
    if step == "bell_acquired" and not (flags.get("bell_acquired") or flags.get("bell_found")):
        if nib_ledger_bargain_eligible(character):
            return {
                "objective_label": "Obtain the bell from Nib",
                "objective_hint": (
                    "At the Goblin Market, trade the Shrine goods ledger for the bell (no roll), "
                    "or try Persuasion, Deception, or Intimidation — bluff and threat forfeit the ledger bargain."
                ),
                "objective_location": _MARKET,
            }
        if flags.get(FLAG_NIB_BELL_PERSUASION_FAILED):
            parts: list[str] = []
            if not flags.get(FLAG_NIB_BELL_DECEPTION_USED):
                parts.append("bluff Nib")
            if not flags.get(FLAG_NIB_BELL_INTIMIDATION_USED):
                parts.append("threaten Nib")
            if nib_bell_proof(flags) or flags.get("disc_clue_sunken_corridor"):
                parts.append("show proof from the corridor, shrine, or Bandit Camp")
            tail = ", ".join(parts) if parts else "show proof from the corridor, shrine, or Bandit Camp"
            return {
                "objective_label": "Obtain the bell from Nib",
                "objective_hint": f"Persuasion failed — {tail}.",
                "objective_location": _MARKET,
            }
        if character.location != _MARKET:
            return {
                "objective_label": "Obtain the bell from Nib",
                "objective_hint": "Travel to the Goblin Market and press Nib for the stolen shrine bell.",
                "objective_location": _MARKET,
            }
        return {
            "objective_label": "Obtain the bell from Nib",
            "objective_hint": (
                "Press Nib for the stolen shrine bell — Persuasion, bluff, threaten, "
                "or trade the ledger if you earned it."
            ),
            "objective_location": _MARKET,
        }
    if step == "bell_quest_complete":
        if flags.get("bell_acquired") or flags.get("bell_found"):
            if character.location == _SHRINE:
                return {
                    "objective_label": "Return the bell to Caldus",
                    "objective_hint": "Give the stolen shrine bell back to Caldus at the altar.",
                    "objective_location": _SHRINE,
                }
            return {
                "objective_label": "Return the bell to Caldus",
                "objective_hint": (
                    "Return to the Shrine of the Forgotten and give the bell back to Caldus."
                ),
                "objective_location": _SHRINE,
            }
    if (
        step == "vault_hint_given"
        and not flags.get("vault_hint_given")
        and not flags.get("vault_unlocked")
    ):
        return {
            "objective_label": "Learn about the Vault of Echoes",
            "objective_hint": (
                "Caldus is ready to name the thief's escape route — ask him about the Vault of Echoes."
            ),
            "objective_location": _SHRINE,
        }
    if step == "vault_first_descent" and flags.get("vault_unlocked") and character.level < 3:
        return {
            "objective_label": "Reach level 3 before the Bell Warden",
            "objective_hint": (
                "Brave the Vault of Echoes, the Forgotten Crypt relic, or the Bandit Camp — "
                "Caldus warned the Bell Warden needs experience before the pit."
            ),
            "objective_location": character.location or _SHRINE,
        }
    if step == "chapter_one_complete" and not flags.get("chapter_one_complete"):
        if character.level < 3:
            return {
                "objective_label": "Reach level 3 before the Bell Warden",
                "objective_hint": (
                    "Brave the Vault of Echoes, the Forgotten Crypt relic, or the Bandit Camp — "
                    "Caldus warned the Bell Warden needs experience before the pit."
                ),
                "objective_location": character.location or _SHRINE,
            }
        if flags.get("pit_toll_carving_studied"):
            pit_hint = (
                "The carving warned how the Chorus feeds on sound — face the Bell Warden when you are ready."
            )
            if character.location != _PIT:
                pit_hint = (
                    "Return to the Bell Warden's Pit — you already studied the toll carving; face the Warden when ready."
                )
        elif character.location == _PIT:
            pit_hint = (
                "Study the toll carving on the pit wall for Bell Chorus lore, then face the Bell Warden "
                "when you are ready."
            )
        else:
            pit_hint = (
                "Travel to the Bell Warden's Pit when you are ready — study the toll carving for a "
                "clue before you face the Warden."
            )
        return {
            "objective_label": "Defeat the Bell Warden",
            "objective_hint": pit_hint,
            "objective_location": _PIT,
        }
    return {}


def opening_bell_objective(character: CharacterState) -> dict[str, str]:
    """Player-facing bell objective before Caldus accepts the quest.

    ScenePackage quest_context carries this copy. The cellar survey line is only
    valid while the hero is still in the cellar and has not reached the shrine.
    """
    flags = character.quest_flags or {}
    if (
        flags.get("bell_quest_accepted")
        or flags.get("bell_quest_complete")
        or flags.get("chapter_one_complete")
    ):
        return {}
    location = character.location or ""
    visited = set(character.visited_locations or [])
    if location:
        visited.add(location)
    if _SHRINE in visited:
        return {
            "objective_label": "Ask about the stolen shrine bell",
            "objective_hint": "You reached the shrine. Ask what happened to the bell.",
            "objective_location": _SHRINE,
        }
    if location and location != _CELLAR:
        return {
            "objective_label": "Find out what happened to the shrine bell",
            "objective_hint": "The cellar is behind you. Continue toward the shrine.",
            "objective_location": _SHRINE,
        }
    return {
        "objective_label": "Find out what happened to the shrine bell",
        "objective_hint": "Explore the cellar and follow clues deeper underground.",
    }


CHAPTER_ONE = CampaignQuestPublic(
    id="chapter_one",
    title="The Stolen Bell",
    category="main",
    steps=CHAPTER_ONE_STEPS,
)

SIDE_QUESTS: tuple[SideQuestPublic, ...] = (
    SideQuestPublic(
        id="crypt_echo_relic",
        title="Echo of the Forgotten",
        hint="At the Forgotten Crypt, inspect the sarcophagus, then claim the echo relic with History or Investigation.",
        location="The Forgotten Crypt",
        reward_flag="crypt_relic_claimed",
    ),
)


def quest_catalog() -> dict:
    spine_steps = CHAPTER_ONE.steps + CONTINUATION_STEPS
    return {
        "campaigns": [
            {
                "id": CHAPTER_ONE.id,
                "title": CHAPTER_ONE.title,
                "category": CHAPTER_ONE.category,
                "steps": [
                    {"id": s.id, "label": s.label, "hint": s.hint, "location": s.location}
                    for s in spine_steps
                ],
            }
        ],
        "side_quests": [
            {
                "id": q.id,
                "title": q.title,
                "hint": q.hint,
                "location": q.location,
                "reward_flag": q.reward_flag,
            }
            for q in SIDE_QUESTS
        ],
    }


def quest_step_is_complete(step_id: str, flags: dict[str, bool]) -> bool:
    """Whether a chapter-one or continuation step is done — API / director / UI contract."""
    if step_id == "caldus_warden_victory_reported":
        return bool(flags.get("caldus_warden_victory_reported"))
    if step_id == "green_hand_quest_accepted":
        return bool(flags.get("green_hand_quest_accepted") or flags.get("green_hand_quest_complete"))
    if step_id == "green_hand_quest_complete":
        return bool(flags.get("green_hand_quest_complete"))
    if step_id == "green_hand_courier_met":
        return bool(flags.get("green_hand_courier_met") or flags.get("green_hand_north_yard_known"))
    if step_id == "green_hand_north_yard_known":
        return bool(flags.get("green_hand_north_yard_known"))
    if step_id == "green_hand_adventure_complete":
        return bool(flags.get("green_hand_adventure_complete"))
    if step_id == "broken_moon_wharf_known":
        return bool(flags.get("broken_moon_wharf_known") or flags.get("broken_moon_wharf_complete"))
    if step_id == "broken_moon_wharf_complete":
        return bool(flags.get("broken_moon_wharf_complete"))
    if step_id == "green_hand_camp_fallout_known":
        return bool(
            flags.get("green_hand_camp_fallout_known")
            or flags.get("green_hand_camp_fallout_complete")
        )
    if step_id == "green_hand_camp_fallout_complete":
        return bool(flags.get("green_hand_camp_fallout_complete"))
    if step_id == "river_brass_scavenge_known":
        return bool(
            flags.get("river_brass_scavenge_known") or flags.get("river_brass_scavenge_complete")
        )
    if step_id == "river_brass_scavenge_complete":
        return bool(flags.get("river_brass_scavenge_complete"))
    if step_id == "green_hand_coda_ready":
        return bool(flags.get("green_hand_coda_ready") or flags.get("green_hand_campaign_complete"))
    if step_id == "green_hand_campaign_complete":
        return bool(flags.get("green_hand_campaign_complete"))
    if step_id == "echo_ward_quest_accepted":
        return bool(flags.get("echo_ward_quest_accepted") or flags.get("echo_ward_complete"))
    if step_id == "echo_ward_complete":
        return bool(flags.get("echo_ward_complete"))
    if flags.get("chapter_one_complete") and step_id not in {
        "green_hand_quest_accepted",
        "green_hand_quest_complete",
        "green_hand_courier_met",
        "green_hand_north_yard_known",
        "green_hand_adventure_complete",
        "broken_moon_wharf_known",
        "broken_moon_wharf_complete",
        "green_hand_camp_fallout_known",
        "green_hand_camp_fallout_complete",
        "river_brass_scavenge_known",
        "river_brass_scavenge_complete",
        "green_hand_coda_ready",
        "green_hand_campaign_complete",
        "echo_ward_quest_accepted",
        "echo_ward_complete",
    }:
        return True
    if step_id == "bell_acquired":
        return bool(flags.get("bell_acquired") or flags.get("bell_found"))
    if step_id == "vault_hint_given":
        return bool(
            flags.get("vault_hint_given")
            or flags.get("vault_unlocked")
            or flags.get("chapter_one_complete")
        )
    if step_id == "vault_first_descent":
        return bool(
            flags.get("vault_first_descent_story_awarded") or flags.get("chapter_one_complete")
        )
    return bool(flags.get(step_id))


def quest_step_is_open(step_id: str, flags: dict[str, bool]) -> bool:
    """Whether this step is the engine's next unresolved objective."""
    if step_id == "caldus_warden_victory_reported":
        return bool(
            flags.get("chapter_one_complete") and not flags.get("caldus_warden_victory_reported")
        )
    if step_id == "green_hand_quest_accepted":
        return bool(
            flags.get("caldus_warden_victory_reported")
            and not flags.get("green_hand_quest_accepted")
            and not flags.get("green_hand_quest_complete")
        )
    if step_id == "green_hand_quest_complete":
        return bool(
            flags.get("green_hand_quest_accepted") and not flags.get("green_hand_quest_complete")
        )
    if step_id == "green_hand_courier_met":
        return bool(
            flags.get("green_hand_quest_complete")
            and not flags.get("green_hand_courier_met")
            and not flags.get("green_hand_north_yard_known")
        )
    if step_id == "green_hand_north_yard_known":
        return bool(
            flags.get("green_hand_courier_met")
            and not flags.get("green_hand_north_yard_known")
        )
    if step_id == "green_hand_adventure_complete":
        return bool(
            flags.get("green_hand_north_yard_known")
            and not flags.get("green_hand_adventure_complete")
        )
    if step_id == "broken_moon_wharf_known":
        return bool(
            flags.get("green_hand_adventure_complete")
            and not flags.get("broken_moon_wharf_known")
            and not flags.get("broken_moon_wharf_complete")
        )
    if step_id == "broken_moon_wharf_complete":
        return bool(
            flags.get("broken_moon_wharf_known")
            and not flags.get("broken_moon_wharf_complete")
        )
    if step_id == "green_hand_camp_fallout_known":
        return bool(
            flags.get("broken_moon_wharf_complete")
            and not flags.get("green_hand_camp_fallout_known")
            and not flags.get("green_hand_camp_fallout_complete")
        )
    if step_id == "green_hand_camp_fallout_complete":
        return bool(
            flags.get("green_hand_camp_fallout_known")
            and not flags.get("green_hand_camp_fallout_complete")
        )
    if step_id == "river_brass_scavenge_known":
        return bool(
            flags.get("green_hand_camp_fallout_complete")
            and not flags.get("river_brass_scavenge_known")
            and not flags.get("river_brass_scavenge_complete")
        )
    if step_id == "river_brass_scavenge_complete":
        return bool(
            flags.get("river_brass_scavenge_known")
            and not flags.get("river_brass_scavenge_complete")
        )
    if step_id == "green_hand_coda_ready":
        return bool(
            flags.get("river_brass_scavenge_complete")
            and not flags.get("green_hand_coda_ready")
            and not flags.get("green_hand_campaign_complete")
        )
    if step_id == "green_hand_campaign_complete":
        return bool(
            flags.get("green_hand_coda_ready") and not flags.get("green_hand_campaign_complete")
        )
    if step_id == "echo_ward_quest_accepted":
        return bool(
            flags.get("green_hand_campaign_complete")
            and flags.get("echo_ward_quest_offered")
            and not flags.get("echo_ward_quest_accepted")
            and not flags.get("echo_ward_complete")
        )
    if step_id == "echo_ward_complete":
        return bool(
            flags.get("echo_ward_quest_accepted") and not flags.get("echo_ward_complete")
        )
    if flags.get("chapter_one_complete"):
        return False
    if step_id == "bell_acquired":
        return not (flags.get("bell_acquired") or flags.get("bell_found"))
    if step_id == "vault_hint_given":
        return not (flags.get("vault_hint_given") or flags.get("vault_unlocked"))
    if step_id == "vault_first_descent":
        return not flags.get("vault_first_descent_story_awarded")
    return not flags.get(step_id)


def main_quest_step_id(flags: dict[str, bool]) -> str | None:
    for step in CHAPTER_ONE_STEPS:
        if quest_step_is_open(step.id, flags):
            return step.id
    for step in CONTINUATION_STEPS:
        if quest_step_is_open(step.id, flags):
            return step.id
    return None


def completed_chapter_one_step_ids(flags: dict[str, bool]) -> list[str]:
    """Completed main-spine steps (Chapter One + Green Hand + Echo Ward) for Quest UI."""
    spine = CHAPTER_ONE_STEPS + CONTINUATION_STEPS
    return [step.id for step in spine if quest_step_is_complete(step.id, flags)]


def resolve_main_quest_step(
    character: CharacterState,
    action: str,
    step: str,
    level_up: LevelUpFn,
    skill_check: SkillCheckFn | None = None,
) -> TurnResult | None:
    if character.in_combat:
        return TurnResult(action, ["You cannot deal with the quest while a fight is still raging."], False)
    flags = character.quest_flags

    if step == "return_bell" and character.location == "The Shrine of the Forgotten":
        if flags.get("bell_quest_complete"):
            return TurnResult(action, ["Caldus has already received the shrine bell."], False, costs_adventure_mana=False)
        if not (flags.get("bell_found") or flags.get("bell_acquired")):
            return TurnResult(action, ["You do not have the shrine bell to return."], False, costs_adventure_mana=False)
        flags["bell_quest_complete"] = True
        flags["bell_acquired"] = True
        character.inventory = [item for item in character.inventory if item.casefold() != "shrine bell"]
        gold_award = bell_return_gold_gp(flags)
        character.gold += gold_award
        events = [
            f"You return the shrine bell to Caldus and receive {gold_award} gold pieces.",
        ]
        if flags.get("mc_took_altar_gold") and gold_award < QUEST_BELL_RETURN_GOLD_GP:
            events.append(
                "Caldus's smile does not reach his eyes — he noticed the shrine offering is lighter "
                "than it should be."
            )
        xp_events, level_up_facts = apply_xp_with_level_ups(
            character,
            30,
            level_up,
            reason_line="You gain 30 XP for returning the shrine bell.",
        )
        events.extend(xp_events)
        notice = caldus_notices_worn_craft(character)
        if notice:
            events.append(notice)
        return TurnResult(action, events, True, level_up_facts=level_up_facts)

    if step == "accept_caldus" and character.location == "The Shrine of the Forgotten":
        if flags.get("bell_quest_complete"):
            if not flags.get("vault_hint_given"):
                flags["vault_hint_given"] = True
                flags["vault_unlocked"] = True
                events = [
                    "Caldus thanks you and warns that the bell thief fled toward "
                    "The Vault of Echoes beneath the corridor. The Bell Warden still guards the pit.",
                    "He urges you to brave the vault first — you will need experience before the pit.",
                ]
                xp_events, level_up_facts, _ = award_vault_route_reveal_xp(character, level_up)
                events.extend(xp_events)
                notice = caldus_notices_worn_craft(character)
                if notice:
                    events.append(notice)
                return TurnResult(action, events, True, level_up_facts=level_up_facts)
            return TurnResult(action, ["Caldus thanks you again for returning the shrine bell."], False, costs_adventure_mana=False)
        if flags.get("bell_quest_accepted"):
            return TurnResult(
                action,
                _bell_talk_with_worn_craft(
                    character,
                    ["Caldus reminds you that Nib at the market saw the stolen bell."],
                ),
                False,
                costs_adventure_mana=False,
            )
        had_unsanctioned_rumor = bool(flags.get("bell_market_rumor"))
        flags["bell_quest_accepted"] = True
        accept_lines = [
            "You agree to recover the stolen shrine bell. "
            "Caldus says Nib at the Goblin Market may know where it went.",
        ]
        if had_unsanctioned_rumor:
            accept_lines.append(
                "His sanction cools the market heat — Nib's potion surcharge for unsanctioned brass gossip ends."
            )
        return TurnResult(
            action,
            _bell_talk_with_worn_craft(character, accept_lines),
            True,
        )

    if step == "ask_nib" and character.location == "The Goblin Market":
        if flags.get("bell_quest_complete"):
            return TurnResult(action, ["Nib has nothing more to say about the shrine bell."], False, costs_adventure_mana=False)
        if flags.get("bell_acquired") or flags.get("bell_found"):
            if grant_shrine_bell(character):
                return TurnResult(
                    action,
                    ["Nib already handed over the shrine bell; you find it safely in your pack."],
                    True,
                    costs_adventure_mana=False,
                )
            return TurnResult(action, ["Nib has nothing more to say about the shrine bell."], False, costs_adventure_mana=False)
        if not flags.get("bell_quest_accepted"):
            return TurnResult(action, ["Nib shrugs. You need a better reason to ask about the shrine bell."], False, costs_adventure_mana=False)

        explicit_skill = social_skill_from_intent(action)
        proof = nib_bell_proof(flags)
        if proof and not explicit_skill:
            grant_shrine_bell(character)
            handoff = [
                f"Nib recognizes {proof} as proof the bell passed through his stall and hands it over.",
                "The evidence settles the question without another risky appeal.",
            ]
            notice = nib_notices_worn_craft(character)
            if notice:
                handoff.append(notice)
            return TurnResult(action, handoff, True, costs_adventure_mana=False)

        skill = explicit_skill or "Persuasion"
        used_flag = {
            "Persuasion": FLAG_NIB_BELL_PERSUASION_FAILED,
            "Deception": FLAG_NIB_BELL_DECEPTION_USED,
            "Intimidation": FLAG_NIB_BELL_INTIMIDATION_USED,
        }[skill]
        if flags.get(used_flag):
            remaining = []
            if not flags.get(FLAG_NIB_BELL_PERSUASION_FAILED):
                remaining.append("reason with him")
            if not flags.get(FLAG_NIB_BELL_DECEPTION_USED):
                remaining.append("try a bluff")
            if not flags.get(FLAG_NIB_BELL_INTIMIDATION_USED):
                remaining.append("threaten him")
            choices = ", ".join(remaining) if remaining else "show him proof from the corridor, shrine, or Bandit Camp"
            return TurnResult(
                action,
                [f"Nib has heard that approach already; it will not work a second time. You can {choices}."],
                False,
                costs_adventure_mana=False,
            )
        if skill_check is None:
            return TurnResult(
                action,
                ["A social approach needs the engine's skill-check resolver; no change is made."],
                False,
                costs_adventure_mana=False,
            )

        check, success, detail = skill_check(character, skill, NIB_BELL_SOCIAL_DC)
        if skill == "Deception":
            flags[FLAG_NIB_BELL_DECEPTION_USED] = True
            fact_flag = FLAG_NIB_BELL_DECEPTION_USED
        elif skill == "Intimidation":
            flags[FLAG_NIB_BELL_INTIMIDATION_USED] = True
            fact_flag = FLAG_NIB_BELL_INTIMIDATION_USED
        else:
            fact_flag = FLAG_NIB_BELL_PERSUADED

        from app.campaign_facts import record_fact_for_quest_flag

        if success:
            if skill == "Persuasion":
                flags[FLAG_NIB_BELL_PERSUADED] = True
                fact_flag = FLAG_NIB_BELL_PERSUADED
            record_fact_for_quest_flag(character, fact_flag)
            grant_shrine_bell(character)
            result_line = {
                "Persuasion": "Nib accepts your honest appeal and slides the shrine bell across the counter.",
                "Deception": "Nib believes your story long enough to slide the shrine bell across the counter.",
                "Intimidation": "Nib flinches and slides the shrine bell across the counter; the threat ends any later ledger bargain with him.",
            }[skill]
            handoff = [result_line]
            notice = nib_notices_worn_craft(character)
            if notice:
                handoff.append(notice)
        else:
            if skill == "Persuasion":
                flags[FLAG_NIB_BELL_PERSUASION_FAILED] = True
                fact_flag = FLAG_NIB_BELL_PERSUASION_FAILED
                result_line = "Nib keeps the bell back, but a different appeal or proof may still change his mind."
            elif skill == "Deception":
                result_line = "Nib sees through the bluff. That approach is spent, and the lie will cost you any later ledger bargain."
            else:
                result_line = "Nib holds his ground. The threat is spent and closes any later ledger bargain, but proof can still force the truth."
            record_fact_for_quest_flag(character, fact_flag)
            handoff = [result_line]

        outcome = "success" if success else "failure"
        return TurnResult(
            action,
            [f"{skill} check: {check.total} vs DC {NIB_BELL_SOCIAL_DC} — {outcome}.{detail}", *handoff],
            True,
            save_facts={
                "skill": {
                    "challenge_id": "nib_bell_social",
                    "skill": skill,
                    "dc": NIB_BELL_SOCIAL_DC,
                    "total": check.total,
                    "success": success,
                }
            },
            costs_adventure_mana=False,
        )

    return None



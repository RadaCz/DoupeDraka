"""NPC talk outcomes with persistent quest/discovered state."""

from __future__ import annotations

import re
from collections.abc import Callable

from .srd_chapter_one_facts import (
    BANDIT_SHRINE_EVIDENCE_FLAG,
    FLAG_NIB_BELL_DECEPTION_USED,
    FLAG_NIB_BELL_INTIMIDATION_USED,
    FLAG_NIB_BELL_PERSUADED,
    FLAG_NIB_BELL_PERSUASION_FAILED,
    FLAG_NIB_LEDGER_TRADED_FOR_BELL,
)
from .chapter_one_prep import (
    FLAG_CAMP_CHORUS_TIP_SPENT,
    FLAG_DETECT_MAGIC_CHORUS_TIP_SPENT,
    FLAG_SCRIBE_CHALK_UNREADABLE,
    FLAG_SCRIBE_CHORUS_TIP_SPENT,
    FLAG_VAULT_BRIEFED_BANDITS,
    FLAG_VAULT_BRIEFED_BANDITS_SPENT,
    FLAG_WARDEN_BELL_WEAKNESS,
    FLAG_WARDEN_WEAKNESS_SPENT,
    PRISONER_ABANDONED_FLAG,
    PRISONER_FREED_FLAG,
    PRISONER_FREED_NOISY_FLAG,
)
from .economy_balance import (
    ALTAR_COIN_HEAT_SURCHARGE_GP,
    BANDIT_OWED_POTION_SURCHARGE_GP,
    BANDIT_REFUSE_POTION_SURCHARGE_GP,
    FLAG_CALDUS_RESPECT_HEAL_USED,
    FLAG_MC_BANDIT_OWED,
    FLAG_NIB_SHOP_HEALING_POTION_BOUGHT,
    FLAG_NIB_SHOP_SHORTSWORD_PLUS_1_BOUGHT,
    GREEN_HAND_QUIET_DISCOUNT_GP,
    GREEN_HAND_STEEL_HEAT_GP,
    MARKET_BRASS_RUMOR_SURCHARGE_GP,
    VAULT_ABANDON_HEAT_SURCHARGE_GP,
    VAULT_SCRIBE_MERCY_DISCOUNT_GP,
    WATERWAY_SAFE_ROUTE_DISCOUNT_GP,
    bandit_refuse_heat_active,
    healing_potion_price_gp,
    market_unsanctioned_rumor_heat_active,
    shortsword_plus_one_price_gp,
    vault_abandon_heat_active,
    vault_scribe_mercy_active,
    waterway_safe_route_active,
)
from .models import CharacterState, TurnResult

NPC_HOME = {
    "caldus": "The Shrine of the Forgotten",
    "nib": "The Goblin Market",
    "mara": "The Sunken Corridor",
}


def npc_id_from_action(action: str) -> str | None:
    folded = re.sub(r"\s+", " ", action.casefold())
    bound_target = re.match(r"^\s*talk to (caldus|nib|mara)\s*:\s*", folded)
    if bound_target:
        return bound_target.group(1)
    if not re.search(
        r"\b(talk|speak|ask|greet|show|explain|tell|present|remember|recall|"
        r"pamatu|vzpom|mluv|zeptej|promluv|předlož|predloz)\b",
        folded,
    ):
        return None
    for npc_id in NPC_HOME:
        if re.search(rf"\b{npc_id}\b", folded):
            return npc_id
    return None


FLAG_CALDUS_WARDEN_REPORT = "caldus_warden_victory_reported"


def _caldus_altar_tone(flags: dict[str, bool]) -> str:
    if flags.get("mc_took_altar_gold"):
        # Wash is recorded at the shrine via campaign_facts; talk must echo it.
        if flags.get("mc_altar_coins_washed"):
            return (
                "He knows Nib washed the pilgrim marks from the gold you took — "
                "the empty bowl still troubles him, even if the market heat is gone."
            )
        return "His gaze lingers on the cracked altar before he speaks."
    if flags.get("mc_respected_altar"):
        # Favor is paid at Nib's stall; Caldus at the shrine must echo that market gift.
        if flags.get("mc_altar_favor_claimed"):
            return (
                "He knows Nib already paid pilgrim charity for the offering you left untouched — "
                "that market gift still steadies the shrine."
            )
        return "He seems reassured by the untouched offering bowl."
    return ""


def _caldus_waterway_line(flags: dict[str, bool]) -> str:
    """Mara's secured ferry reaches the shrine — points at Nib's softer prices."""
    if not waterway_safe_route_active(flags):
        return ""
    return (
        "Caldus has heard Mara's ferry line holds — safer goods on the waterway. "
        "Nib softens healing potions at the Goblin Market while that route lasts."
    )


def _caldus_corridor_trail_line(flags: dict[str, bool]) -> str:
    """Wet corridor footprints logged before arriving — shrine caretaker notices the damp trail."""
    if flags.get("chapter_one_complete"):
        return ""
    if not (flags.get("disc_track_sunken_corridor") or flags.get("shrine_trail_noted")):
        return ""
    return (
        "Caldus glances at the damp prints you tracked from the flooded corridor — "
        "Mara's lantern already marked that same trail under these doors."
    )


def _caldus_brass_moon_line(flags: dict[str, bool]) -> str:
    """Corridor broken-moon brass token — caretaker names the Market fence stamp."""
    if flags.get("chapter_one_complete"):
        return ""
    if not flags.get("disc_clue_sunken_corridor"):
        return ""
    if flags.get("corridor_brass_moon_pressed_on_nib"):
        return (
            "Caldus heard you pressed Nib with the broken-moon brass token — "
            "the fence admission from that silt stamp still holds."
        )
    return (
        "Caldus nods at the broken-moon brass token from the corridor silt — "
        "a Goblin Market fence stamp; press Nib with it or ask him to sanction the hunt."
    )


def _caldus_answering_echo_line(flags: dict[str, bool]) -> str:
    """Corridor study of abandoned-chain scrapes reaches the shrine before the Pit."""
    if flags.get("chapter_one_complete"):
        return ""
    if not (
        flags.get("mc_abandoned_prisoner") and flags.get("corridor_answering_echo_studied")
    ):
        return ""
    return (
        "Caldus already heard you studied the answering scrapes in the corridor — "
        "guilt still stains the vault stone, and Nib charges abandon heat at the Market."
    )


def _caldus_vault_shrine_tag_line(flags: dict[str, bool]) -> str:
    """Vault key-ring shrine tag studied — caretaker presses return-what-was-stolen."""
    if flags.get("chapter_one_complete"):
        return ""
    if not flags.get("disc_clue_vault_of_echoes"):
        return ""
    if flags.get("bell_quest_complete"):
        return (
            "Caldus recognizes the vault shrine tag you studied — proof you understood "
            "'return what was stolen' before the brass came home."
        )
    if flags.get("bell_acquired") or flags.get("bell_found"):
        return (
            "Caldus saw the vault shrine tag in your report — return the stolen brass now; "
            "the tag's charge will not wait."
        )
    if flags.get("bell_quest_accepted"):
        return (
            "Caldus nods at the vault shrine tag you studied — the charge is accepted; "
            "Nib at the Goblin Market still holds the trail to the stolen brass."
        )
    return (
        "Caldus nods at the vault shrine tag you studied — ask him about the vault tag "
        "to accept 'return what was stolen' as the shrine charge."
    )


def _caldus_pit_toll_lore_line(flags: dict[str, bool]) -> str:
    """Pit wall toll carving studied — caretaker confirms the Bell Chorus Wisdom warning."""
    if flags.get("chapter_one_complete"):
        return ""
    if not (flags.get("pit_toll_carving_studied") or flags.get("sage_vault_toll_lore")):
        return ""
    if flags.get(FLAG_VAULT_BRIEFED_BANDITS) and not flags.get(FLAG_VAULT_BRIEFED_BANDITS_SPENT):
        return (
            "Caldus already taught you the Bell Chorus rhythm from the Warden's toll lore — "
            "your first Wisdom save at half strength will be DC 11."
        )
    if flags.get("pit_toll_carving_studied"):
        return (
            "Caldus nods at the pit carving you studied — 'The Warden keeps tolls even in death' — "
            "ask him about the Warden's tolls to learn the Bell Chorus rhythm before you strike."
        )
    return (
        "Caldus recognizes the vault toll lore you carry — ask him about the Warden's tolls "
        "to learn the Bell Chorus rhythm before the Pit."
    )


def _caldus_warden_toll_talk(action: str) -> bool:
    folded = re.sub(r"\s+", " ", action.casefold()).strip()
    if any(
        phrase in folded
        for phrase in (
            "warden's tolls",
            "warden tolls",
            "pit carving",
            "toll carving",
            "bell chorus",
            "warden keeps tolls",
        )
    ):
        return True
    if "toll" in folded and any(
        token in folded for token in ("ask", "talk", "speak", "caldus", "warden", "chorus", "pit")
    ):
        return True
    if "chorus" in folded and any(
        token in folded for token in ("ask", "talk", "speak", "caldus", "bell", "rhythm", "wisdom")
    ):
        return True
    return False


def _caldus_crypt_shard_line(character: CharacterState, flags: dict[str, bool]) -> str:
    """Crypt diversion — claw-marked lid / unused Echo shard should reach Vault bells before the Pit."""
    if flags.get("chapter_one_complete"):
        return ""
    if flags.get(FLAG_WARDEN_BELL_WEAKNESS):
        return ""
    if flags.get("crypt_relic_claimed"):
        if not any(str(i).casefold() == "echo shard" for i in character.inventory):
            return ""
        return (
            "Caldus senses the crypt's Echo shard in your pack — take it to the Vault bells "
            "before the Pit if you mean that diversion to matter."
        )
    if flags.get("crypt_sarcophagus_inspected") or flags.get("disc_clue_forgotten_crypt"):
        return (
            "Caldus heard you studied claw marks under the crypt sarcophagus lid — "
            "finish studying those wards and bring any Echo shard to the Vault bells before the Pit."
        )
    return ""


def _caldus_green_hand_coda_ready_line(flags: dict[str, bool]) -> str:
    """River silt is settled — Caldus waits to close the brass war with real standing."""
    if flags.get("green_hand_campaign_complete") or not flags.get("green_hand_coda_ready"):
        return ""
    return (
        "Caldus keeps the altar road open — the brass war from landing to river is broken, "
        "and he waits to weigh quiet against steel when you report the close."
    )


def _caldus_green_hand_lasting_standing_line(flags: dict[str, bool]) -> str:
    """Post-coda shrine judgment — not another smuggler beat."""
    if not flags.get("green_hand_campaign_complete"):
        return ""
    if flags.get("green_hand_lasting_steel_heat"):
        return (
            "Caldus still counts the steel on your brass road — Nib keeps Green Hand heat on your purse, "
            "and camp runners remember the blood that closed the war."
        )
    if flags.get("green_hand_lasting_quiet_favor"):
        return (
            "Caldus breathes easier after the close — he named you a quiet hand, "
            "and Nib softens while that shrine favor holds."
        )
    if flags.get("green_hand_lasting_mixed_standing"):
        return (
            "Caldus weighed a mixed ledger on the brass road — the shrine paid fair bounty, "
            "and the market still measures your road."
        )
    return (
        "Caldus closed the Green Hand brass war at this altar — false tolls and fenced shrine metal are done."
    )


def _caldus_silt_heart_echo_line(flags: dict[str, bool]) -> str:
    if not flags.get("silt_heart_echo_settled"):
        return ""
    if flags.get("silt_heart_echo_memory"):
        return (
            "Caldus hears the silt-heart matched your bound warning — the ferry stones hum like a pilgrim bell again, "
            "and the river ledger can close without another scavenger brawl."
        )
    if flags.get("silt_heart_echo_quiet"):
        return (
            "Caldus heard you hushed the silt-heart without waking kobold claws — crypt silence bought the crossing, "
            "even if Nib grumbles that the Soft Ledger cut went cold."
        )
    if flags.get("silt_heart_echo_steel"):
        return (
            "Caldus heard steel ended what the silt-heart raised — Green Hand brass foam sank, "
            "and he will not ask whose blade warmed the current."
        )
    return (
        "Caldus knows the named silt-heart went still after your Echo Ward — the Underground River finally "
        "matched the rite you swore in the crypt."
    )


def _caldus_river_brass_line(flags: dict[str, bool]) -> str:
    """Underground River brass scavengers — shrine echoes after the silt crate settles."""
    if not flags.get("river_brass_scavenge_complete"):
        return ""
    if flags.get("river_brass_scavenge_recovered"):
        return (
            "Caldus fingers the silt-stained seals you brought up from the river crate — "
            "he heard you recovered Green Hand marks for the shrine without spilling blood in the tunnels."
        )
    if flags.get("river_brass_scavenge_deal"):
        return (
            "Caldus heard you bargained scavengers off the Underground River silt — "
            "quiet coin kept Green Hand brass from fouling the current."
        )
    if flags.get("river_brass_scavenge_paid"):
        return (
            "Caldus heard gold bought the river scavengers off their crate — "
            "the silt runs clear, and he does not ask whose purse warmed their claws."
        )
    if flags.get("river_brass_scavenge_fought"):
        return (
            "Caldus heard steel ended the river brass scavengers — "
            "Green Hand crate marks sank with them, and Nib will smell that heat at market."
        )
    return (
        "Caldus knows the Underground River silt went quiet — no more Green Hand brass washing the current."
    )


def _caldus_broken_moon_wharf_line(flags: dict[str, bool]) -> str:
    """Broken Moon Wharf crate — shrine memory before camp and river beats."""
    if not flags.get("broken_moon_wharf_complete"):
        return ""
    if flags.get("broken_moon_sera_exposed"):
        return (
            "Caldus still holds the broken-moon crate seals you copied — "
            "the last pier ledger closed before the river scavengers stirred."
        )
    if flags.get("broken_moon_sera_persuaded"):
        return (
            "Word reached him that Sera released the broken-moon crate after your words — "
            "he prefers that quiet pier end to steel."
        )
    if flags.get("broken_moon_sera_bought"):
        return (
            "Caldus heard coin bought Sera's hush at the Broken Moon Wharf — "
            "the pier went dark before bandit runners chased the last brass."
        )
    if flags.get("broken_moon_sera_defeated"):
        return (
            "Caldus heard steel decided the Broken Moon Wharf — "
            "the crate is gone, and Nib still measures that heat on your purse."
        )
    return "Caldus knows the broken-moon pier crate is settled — the north brass road broke there first."


def _caldus_echo_ward_line(character: CharacterState, flags: dict[str, bool]) -> str:
    """Post–Green Hand Echo Ward — lasting moral residue at the shrine."""
    if flags.get("echo_ward_bound"):
        return (
            "Caldus touches the returned bell and smiles thinly — he heard you bound the Echo Ward. "
            "Pilgrims will still feel the warning hum; the Echo warning charm in your pack marks that mercy."
            if any(str(i).casefold() == "echo warning charm" for i in (character.inventory or []))
            else (
                "Caldus touches the returned bell and smiles thinly — he heard you bound the Echo Ward. "
                "Pilgrims will still feel the warning hum."
            )
        )
    if flags.get("echo_ward_silenced"):
        return (
            "Caldus's hand pauses on the returned bell — he knows the Echo Ward went dark. "
            "The shrine is safer, and emptier; he will not pretend the missing warning costs nothing."
        )
    if flags.get("echo_ward_fought"):
        return (
            "Caldus traces a fresh gouge on the returned bell — he heard you ended the Echo Ward in steel. "
            "The haunt is gone, but so is the warning pilgrims counted on."
        )
    if (
        flags.get("echo_ward_quest_accepted")
        and not flags.get("echo_ward_complete")
        and flags.get("green_hand_campaign_complete")
    ):
        return (
            "Caldus glances toward the crypt road — the Echo Ward still waits where desecrated brass woke memory."
        )
    if (
        flags.get("echo_ward_quest_offered")
        and not flags.get("echo_ward_quest_accepted")
        and flags.get("green_hand_campaign_complete")
    ):
        return (
            "Caldus's voice catches on the returned bell's wrong hum — ask him about the Echo Ward when ready."
        )
    return ""


def _caldus_bandit_mercy_line(flags: dict[str, bool]) -> str:
    """Cross-location echo: camp mercy/refusal is already known at the shrine (no new flags)."""
    # Chapter-end report weaves these beats via `_caldus_chapter_path_echoes` instead.
    if flags.get("chapter_one_complete"):
        return ""
    if flags.get("mc_helped_bandit"):
        if flags.get("mc_bandit_slip_pressed"):
            return (
                "Caldus praises the green-hand proof you wrung from Nib after sparing that wounded runner."
            )
        return (
            "Caldus has heard you spared a wounded bandit — mercy that will sour Nib at the market."
        )
    if flags.get("mc_refused_bandit"):
        if flags.get("mc_bandit_refuse_iou_collected"):
            return (
                "Caldus notes that Nib paid hush gold for the IOU after you refused the wounded runner."
            )
        return (
            "Caldus has heard you refused a wounded bandit — hard justice that still left a debt trail to Nib."
        )
    return ""


def _bell_chorus_prep_spent_sources(flags: dict[str, bool]) -> list[str]:
    """Sources whose Bell Chorus coaching fired during the Warden fight (spent flags only)."""
    spent: list[str] = []
    if flags.get(FLAG_VAULT_BRIEFED_BANDITS_SPENT):
        spent.append("caldus")
    if flags.get(FLAG_SCRIBE_CHORUS_TIP_SPENT):
        spent.append("scribe")
    if flags.get(FLAG_DETECT_MAGIC_CHORUS_TIP_SPENT):
        spent.append("detect_magic")
    if flags.get(FLAG_CAMP_CHORUS_TIP_SPENT):
        spent.append("camp")
    return spent


def bell_warden_defeat_echo_lines(flags: dict[str, bool]) -> list[str]:
    """Player-facing beats when the Bell Warden falls — pit prep only (aligned with Caldus path echoes)."""
    lines: list[str] = []

    if flags.get(PRISONER_FREED_FLAG):
        if flags.get(PRISONER_FREED_NOISY_FLAG):
            lines.append(
                "The vault still remembers the violent free — the Warden kept its opening reaction, "
                "yet your final blow silences the bells."
            )
        elif flags.get("mc_freed_prisoner_tools"):
            lines.append(
                "Thieves' tools turned the locks without a yell — that quiet craft denied the Warden's "
                "first reaction before you broke it at last."
            )
        elif flags.get("mc_freed_prisoner_mage_hand"):
            lines.append(
                "Arcane quiet freed the scribe without a vault outcry — the Warden never marshaled its "
                "opening reaction before you struck it down."
            )
        elif flags.get(FLAG_SCRIBE_CHALK_UNREADABLE):
            lines.append(
                "You freed the scribe, but smeared chalk stole any Bell Chorus tip — only your steel ended the Warden."
            )
        else:
            lines.append(
                "Quiet mercy in the Vault denied the Warden's first reaction — "
                "that breath still lingers as the pit falls silent."
            )
    elif flags.get(PRISONER_ABANDONED_FLAG):
        lines.append(
            "The chained scribe never walked free — guilt weights the silence as the Bell Warden crumbles."
        )

    if flags.get(FLAG_WARDEN_BELL_WEAKNESS) and flags.get(FLAG_WARDEN_WEAKNESS_SPENT):
        lines.append(
            "Vault bells answered your Echo shard — that spent insight edged the strike that broke the Warden."
        )

    chorus_spent = _bell_chorus_prep_spent_sources(flags)
    if chorus_spent:
        if len(chorus_spent) > 1:
            lines.append(
                "Bell Chorus preparation steadied you when the Warden rang — every tip you earned mattered in that save."
            )
        elif "scribe" in chorus_spent:
            lines.append("The scribe's chalk rhythm steadied your will when the Bell Chorus hit.")
        elif "detect_magic" in chorus_spent:
            lines.append("Detect Magic's bell-map steadied your will when the Bell Chorus hit.")
        elif "camp" in chorus_spent:
            lines.append("The captain's stolen Chorus scrap steadied your will when the bells rang.")
        elif "caldus" in chorus_spent:
            lines.append("Caldus's chorus warning steadied your will when the Warden's bells rang.")

    if not lines:
        lines.append(
            "No vault mercy or bell-craft softened the fight — only your victory leaves the pit quiet."
        )

    return lines


def _caldus_chapter_path_echoes(flags: dict[str, bool]) -> list[str]:
    """Moral/path lines woven into Caldus's chapter-end Warden report (existing flags only)."""
    lines: list[str] = []

    if flags.get("mc_respected_altar"):
        if flags.get("mc_altar_favor_claimed"):
            lines.append(
                "He thanks you again for leaving the altar offering — and that Nib already paid pilgrim charity "
                "for that respect still steadies the shrine through the fight."
            )
        else:
            lines.append(
                "He thanks you again for leaving the altar offering untouched — that respect steadied the shrine through the fight."
            )
    elif flags.get("mc_took_altar_gold"):
        if flags.get("mc_altar_coins_washed"):
            lines.append(
                "He does not scold you for the empty offering bowl — nor for washing the pilgrim marks at Nib's — "
                "but the coldness there still troubles him."
            )
        else:
            lines.append(
                "He does not scold you for the empty offering bowl, but the coldness there still troubles him."
            )

    if flags.get("mc_helped_bandit"):
        if flags.get("mc_bandit_slip_pressed"):
            lines.append(
                "He weighs the green-hand proof you wrung from Nib after sparing that wounded runner — mercy with teeth."
            )
        else:
            lines.append(
                "He has not forgotten you spared a wounded bandit before the Vault — mercy that still ripples at the market."
            )
    elif flags.get("mc_refused_bandit"):
        if flags.get("mc_bandit_refuse_iou_collected"):
            lines.append(
                "He notes Nib's hush gold for the IOU after you refused the wounded runner — hard justice with a paper trail."
            )
        else:
            lines.append(
                "He has not forgotten you refused a wounded bandit — hard justice that still left a debt trail to Nib."
            )

    if flags.get("mc_freed_prisoner"):
        if flags.get("vault_scribe_chorus_tip_spent"):
            lines.append(
                "He recognizes the Bell Chorus rhythm chalked by the scribe you freed — "
                "you carried that knowledge into the Warden's chorus."
            )
        elif flags.get("vault_scribe_chorus_tip"):
            lines.append(
                "He recognizes the Bell Chorus rhythm chalked by the scribe you freed — "
                "the notes remain part of your journey, even though that preparation was not spent."
            )
        elif flags.get("vault_scribe_chalk_unreadable"):
            lines.append(
                "He mourns that the noisy free ruined the scribe's chalk — "
                "their Bell Chorus tip is gone; only quieter mercy would have left it readable."
            )
        elif flags.get("mc_freed_prisoner_noisy"):
            lines.append(
                "When you mention wrenching the chained scribe free, he nods — mercy still, "
                "but the vault heard that yank; the Warden retained its opening reaction. "
                "The scribe's fate remains part of your story."
            )
        elif flags.get("mc_freed_prisoner_tools"):
            lines.append(
                "When you mention picking the vault locks with thieves' tools, he smiles — "
                "quiet craft that bought you a breath before the Warden's first reaction."
            )
        elif flags.get("mc_freed_prisoner_mage_hand"):
            lines.append(
                "When you mention Mage Hand turning the vault locks, he smiles — "
                "arcane quiet that bought you a breath before the Warden's first reaction."
            )
        else:
            lines.append(
                "When you mention freeing the chained scribe in the Vault, he smiles — "
                "that quiet mercy bought you a breath before the Warden's first reaction."
            )
    elif flags.get("mc_abandoned_prisoner"):
        if flags.get("corridor_answering_echo_studied"):
            lines.append(
                "When you admit leaving the chained prisoner, his face hardens — "
                "he already heard you studied those answering scrapes; guilt still stains the vault stone."
            )
        else:
            lines.append(
                "When you admit leaving the chained prisoner, his face hardens — "
                "guilt, he warns, still stains the vault stone."
            )

    if flags.get(FLAG_WARDEN_BELL_WEAKNESS):
        lines.append(
            "He heard the Vault bells answer an Echo shard — "
            + ("you used that insight on your first strike against the Warden."
               if flags.get(FLAG_WARDEN_WEAKNESS_SPENT)
               else "you won without spending that insight on your first strike against the Warden.")
        )

    if flags.get("nib_ledger_bargain_gold"):
        lines.append(
            "He knows Nib paid you hush gold over the ledger — the brass trail is still recorded here."
        )
    elif flags.get("nib_ledger_bargain_discount"):
        if flags.get("nib_ledger_discount_consumed"):
            lines.append(
                "He knows Nib honored your ledger potion discount — proof enough that the fence felt the pressure."
            )
        else:
            lines.append(
                "He knows Nib still owes you a ledger potion discount — and that the evidence remains yours."
            )

    return lines


def _caldus_warden_report_talk(action: str) -> bool:
    folded = re.sub(r"\s+", " ", action.casefold())
    return any(
        token in folded
        for token in (
            "warden",
            "strážce",
            "strazce",
            "victory",
            "defeated",
            "poraz",
            "fell",
            "report",
            "ohlás",
            "ohlas",
            "pit",
            "jáma",
            "jama",
            "echo",
            "ozvěn",
            "ozven",
        )
    )


def _mara_followup_lines(flags: dict[str, bool]) -> list[str]:
    """Mid-chapter Mara echoes — same moral axes as coda, before chapter_one_complete."""
    lines: list[str] = []
    if flags.get("disc_track_sunken_corridor") or flags.get("shrine_trail_noted"):
        lines.append(
            "She already watched you study the wet footprints toward the shrine doors — "
            "that trail still matters more than idle talk."
        )
    if flags.get(BANDIT_SHRINE_EVIDENCE_FLAG):
        lines.append("She adds that bandits have been hauling fenced shrine goods through these tunnels.")
    if flags.get("cellar_panel_opened"):
        lines.append("She notes the old cellar passage is open again — the scratches by the panel were not rumor.")
    if (
        flags.get(FLAG_VAULT_BRIEFED_BANDITS)
        and not flags.get(FLAG_VAULT_BRIEFED_BANDITS_SPENT)
        and not flags.get("chapter_one_complete")
    ):
        lines.append(
            "She caught Caldus's Bell Chorus tip on you — press into the Vault while that easier first "
            "Wisdom save still holds."
        )
    elif (
        flags.get("vault_scribe_chorus_tip")
        and not flags.get("vault_scribe_chorus_tip_spent")
        and not flags.get("chapter_one_complete")
    ):
        lines.append(
            "She can feel the scribe's chalk rhythm on you — press the Pit while that easier first "
            "Bell Chorus Wisdom save (DC 11) still holds."
        )
    # Captive fate is independent of bandit goods rumor — do not elif across axes.
    if flags.get("mc_freed_prisoner") and not flags.get("chapter_one_complete"):
        if flags.get("vault_scribe_chorus_tip"):
            lines.append(
                "She saw the freed scribe's chalk marks — and she knows you already studied their "
                "Bell Chorus tip before the Pit."
            )
        elif flags.get("vault_scribe_chalk_unreadable"):
            lines.append(
                "She saw chalk ruin where the noisy free smeared the scribe's notes — "
                "that Chorus tip is lost."
            )
        elif flags.get("mc_freed_prisoner_noisy"):
            lines.append(
                "She saw a freed vault scribe dash past with chalk on their sleeves — and she heard the "
                "yank that freed them ring the vault. Follow the marks and study them before the Pit."
            )
        else:
            lines.append(
                "She saw a freed vault scribe dash past her lantern with chalk still on their sleeves — "
                "follow those marks and study the notes if you want their Bell Chorus tip."
            )
        if vault_scribe_mercy_active(flags):
            lines.append(
                "She also heard Nib softens healing potions while word of that quiet free holds — "
                "take the shrine road to his stall if you need the mercy price."
            )
        elif flags.get("mc_freed_prisoner_noisy"):
            lines.append(
                "She adds that Nib heard the vault ring — that noisy free buys no mercy price at his stall."
            )
    elif flags.get("mc_abandoned_prisoner") and not flags.get("chapter_one_complete"):
        if flags.get("corridor_answering_echo_studied"):
            lines.append(
                "She saw you study the answering scrapes — the prisoner you left still listens. "
                "Return to the Vault before the Pit, or face Nib's abandon heat at the Market."
            )
        else:
            lines.append(
                "She hears answering chain scrapes from the Vault when the bells stir — "
                "the prisoner you left still listens; study those scrapes if guilt will not wait."
            )
        if vault_abandon_heat_active(flags):
            lines.append(
                "She warns Nib already charges heat for those answering chains — "
                "potions cost more at his stall until the chapter ends."
            )
    if flags.get("mc_helped_bandit") and not flags.get("chapter_one_complete"):
        if flags.get("mc_bandit_slip_pressed"):
            lines.append(
                "She heard camp mercy and the green-hand slip pressed on Nib — both still cool the market."
            )
        elif flags.get("mc_bandit_runner_cache_found"):
            lines.append(
                "She heard you pulled a packing slip from Nib's fence board — take the shrine road "
                "and press it on him before that green-hand proof cools."
            )
        else:
            lines.append(
                "She heard you spared a wounded bandit — take the shrine road to Nib's stall and "
                "search the loose fence board he tipped before that mercy cools."
            )
    elif flags.get("mc_refused_bandit") and not flags.get("chapter_one_complete"):
        if flags.get("mc_bandit_refuse_iou_collected"):
            lines.append(
                "She heard Nib paid hush gold for a bloodstained IOU after you refused the wounded runner."
            )
        elif flags.get("mc_bandit_refuse_scrap_taken"):
            lines.append(
                "She heard you carry a bloodstained IOU from hard justice at camp — take the shrine "
                "road and press Nib for hush gold before he shrugs it off."
            )
        else:
            lines.append(
                "She heard you refused a wounded bandit — hard justice that still trails toward the market."
            )
    if flags.get(FLAG_WARDEN_BELL_WEAKNESS) and not flags.get("chapter_one_complete"):
        lines.append(
            "She can feel a spent Echo tone on you — Vault bells already answered that shard; "
            "spend the flaw on your first strike against the Warden."
        )
    if (
        flags.get("mc_respected_altar")
        and not flags.get("mc_altar_favor_claimed")
        and not flags.get("chapter_one_complete")
    ):
        lines.append(
            "She heard Caldus trusts the offering you left untouched — take the shrine road to Nib "
            "if you mean to collect pilgrim charity before that favor cools."
        )
    elif (
        flags.get("mc_took_altar_gold")
        and not flags.get("mc_altar_coins_washed")
        and not flags.get("chapter_one_complete")
    ):
        lines.append(
            "She smells pilgrim-marked coin on you — the shrine road still leads to Nib if you mean "
            "to wash the heat before potions cost more."
        )
    if flags.get("echo_ward_bound"):
        lines.append(
            "She felt the brass hum you bound in the crypt — pilgrims still hear a warning, "
            "and the river carries that mercy back toward Caldus."
        )
    elif flags.get("echo_ward_silenced"):
        lines.append(
            "She knows the Echo Ward went mute below — the current feels oddly quiet, "
            "as if the water lost a warning pilgrims once feared."
        )
    elif flags.get("echo_ward_fought"):
        lines.append(
            "She heard steel ended the haunt in the crypt — muted brass dust on your pack tells her "
            "the warning died with the shadow, not binding rope."
        )
    elif (
        flags.get("echo_ward_quest_accepted")
        and not flags.get("echo_ward_complete")
        and flags.get("green_hand_campaign_complete")
    ):
        lines.append(
            "She nods toward the crypt crossing — Caldus still waits for word on the Echo Ward "
            "you accepted after the brass war closed."
        )
    return lines


def _nib_shop_purchase_recall_note(flags: dict[str, bool]) -> str:
    """Leading-space fragment for in-chapter Nib talk."""
    if flags.get(FLAG_NIB_SHOP_SHORTSWORD_PLUS_1_BOUGHT):
        return (
            " He remembers the enchanted shortsword already left his counter — "
            "no second blade while that sale still names you."
        )
    if flags.get(FLAG_NIB_SHOP_HEALING_POTION_BOUGHT):
        return " He remembers you already bought a healing potion from this stall."
    return ""


def _nib_green_hand_lasting_standing_note(flags: dict[str, bool]) -> str:
    """Leading-space fragment: post-coda quiet/steel residue with a live potion quote."""
    if not flags.get("green_hand_campaign_complete"):
        return ""
    price = healing_potion_price_gp(flags)
    if flags.get("green_hand_lasting_steel_heat"):
        return (
            f" Caldus named the steel on your Green Hand road — healing potions stay {price} gp "
            f"while that heat sticks (+{GREEN_HAND_STEEL_HEAT_GP} gp above his quiet chalk)."
        )
    if flags.get("green_hand_lasting_quiet_favor"):
        return (
            f" Caldus named you a quiet hand — healing potions run {price} gp "
            f"({GREEN_HAND_QUIET_DISCOUNT_GP} gp softer while that favor holds)."
        )
    if flags.get("green_hand_lasting_mixed_standing"):
        return (
            f" Caldus weighed a mixed Green Hand ledger — healing potions sit at {price} gp "
            "while the market still measures your road."
        )
    if flags.get("soft_ledger_silt_crossing_hush"):
        from .economy_balance import SILT_HEART_LEDGER_HUSH_DISCOUNT_GP

        return (
            f" The silt-heart hush crossed his Soft Ledger cut — healing potions run {price} gp "
            f"({SILT_HEART_LEDGER_HUSH_DISCOUNT_GP} gp softer while that crossing stays quiet)."
        )
    return ""


def _nib_chapter_coda_lines(flags: dict[str, bool]) -> list[str]:
    """Post–Chapter One Nib talk: ledger bargain + moral path using existing flags only."""
    lines: list[str] = []
    if flags.get(FLAG_CALDUS_WARDEN_REPORT):
        lines.append(
            "Nib's claws fidget over his charms. Word reached the market that Caldus already knows "
            "the Bell Warden fell."
        )
    else:
        lines.append(
            "Nib glances toward the shrine road. The Vault's silence reached even this stall — "
            "Caldus still waits to hear how the Bell Warden fell."
        )
    if flags.get("echo_charm_shrine_blessing"):
        if flags.get("mara_pilgrim_pier_tip"):
            lines.append(
                "He heard Caldus sealed your warning charm, the Soft Ledger opened its pilgrim door, "
                "and Mara named the quieter ferry chalk — his prices stay honest; the mercy rides paths, not discounts."
            )
        elif flags.get("soft_ledger_pilgrim_door") or flags.get("echo_pilgrim_hush_used"):
            lines.append(
                "He eyes the Soft Ledger hush-mark on your palm — pilgrims whisper your warning charm still rides "
                "the market air. Ask Mara downstream if you want the ferry chalk spelled out."
            )
        else:
            lines.append(
                "He heard Caldus sealed your warning charm into a pilgrim blessing — carry the hush-sign to "
                "the Soft Ledger when brass rumors run hot; he does not cut potions for shrine mercy."
            )
    elif flags.get("echo_ward_bound"):
        lines.append(
            "He heard you bound a brass haunt — pilgrims talk of a warning charm, not cheaper potions. "
            "Take shrine business to Caldus if that charm still hums."
        )
    elif flags.get("echo_ward_silenced"):
        lines.append(
            "He heard the crypt went mute — muted brass dust is for soft steps, not his price chalk. "
            "Caldus will not thank you for erasing the warning."
        )
    elif flags.get("echo_ward_fought"):
        lines.append(
            "He heard you broke the haunt with steel — muted brass dust on your pack is scavenger luck, "
            "not shrine mercy. Caldus feels that blade-work in the bell's hum."
        )

    if flags.get("river_brass_scavenge_complete"):
        if flags.get("river_brass_scavenge_fought"):
            lines.append(
                "He heard steel settled the river silt scavengers — Green Hand crate dust still clings "
                "to market gossip when shrine brass walks in wet boots."
            )
        elif flags.get("river_brass_scavenge_paid"):
            lines.append(
                "He heard coin bought scavengers off the Underground River crate — quiet gold beats "
                "another brawl in the tunnels, for now."
            )
        elif flags.get("river_brass_scavenge_deal"):
            lines.append(
                "He heard you bargained scavengers off the river silt — shared purses beat blood on the stones."
            )
        elif flags.get("river_brass_scavenge_recovered"):
            lines.append(
                "He heard you hauled silt-stained seals to Caldus — fence talk stays cold while shrine proof "
                "still smells of river mud."
            )
        else:
            lines.append(
                "He knows the Underground River silt crate is gone — one fewer Green Hand brass trail through his stall."
            )
    if flags.get("silt_heart_echo_settled"):
        if flags.get("soft_ledger_silt_crossing_hush"):
            lines.append(
                "He heard the silt-heart went quiet under your muted steps — his Soft Ledger cut cooled "
                "when the ferry stones kept your crypt hush."
            )
        elif flags.get("silt_heart_echo_steel"):
            lines.append(
                "He heard steel ended the silt-heart remnant — market gossip still tastes of river foam "
                "when shrine brass walks in wet boots."
            )
        elif flags.get("silt_heart_echo_memory"):
            lines.append(
                "He heard bound memory calmed the silt-heart — pilgrims mutter about bell hum at the ferry stones, "
                "not cheaper potions."
            )
        else:
            lines.append(
                "He knows the named silt-heart went still — one fewer jealous pulse under the crossing."
            )
    if flags.get("broken_moon_wharf_complete"):
        if flags.get("broken_moon_sera_defeated"):
            lines.append(
                "He heard steel took the broken-moon pier — dock heat still warms every crate whisper."
            )
        elif flags.get("broken_moon_sera_bought"):
            lines.append(
                "He heard coin bought Sera's hush at the pier — broken-moon brass went quiet before river mud."
            )
        elif flags.get("broken_moon_sera_persuaded"):
            lines.append(
                "He heard words opened the broken-moon crate — softer than steel, and rarer on the docks."
            )
        elif flags.get("broken_moon_sera_exposed"):
            lines.append(
                "He heard Caldus holds the broken-moon seals you copied — pier gossip dies when shrine proof lands."
            )
        else:
            lines.append(
                "He knows the Broken Moon Wharf crate closed — the last pier brass stopped moving through his fences."
            )

    if flags.get("nib_ledger_bargain_gold"):
        lines.append(
            "He still flinches when you near the counter — the hush gold he paid for ledger silence "
            "has not warmed."
        )
    elif flags.get("nib_ledger_bargain_discount"):
        if flags.get("nib_ledger_discount_consumed") or not flags.get(
            "nib_ledger_discount_available"
        ):
            lines.append(
                "He mutters that the ledger potion discount is spent — and that fence-lines stay closed."
            )
        else:
            lines.append(
                "He scowls that your ledger potion discount still stands — "
                "buy a healing potion if you mean to collect."
            )
    elif flags.get("nib_ledger_bargain_resolved"):
        lines.append(
            "He reminds you the ledger bargain is closed — he will not reopen fence talk."
        )
    elif flags.get(BANDIT_SHRINE_EVIDENCE_FLAG):
        lines.append(
            "He eyes your pack warily — shrine-goods proof from the bandit camp still hangs over "
            "this stall, even with the Warden gone."
        )
    else:
        lines.append(
            "The shrine bell affair is closed for him, yet he still measures every traveler who "
            "walked the Vault path."
        )

    # Prisoner fate and bandit mercy/refuse are independent Chapter One decisions.
    # Do not elif across those axes — stacking matches Caldus's chapter-path echoes.
    if flags.get("mc_freed_prisoner"):
        if flags.get("mc_freed_prisoner_noisy"):
            lines.append(
                "Market gossip says a vault scribe fled in a ringing crash of chains — "
                "Nib hates noisy witnesses even more than quiet ones."
            )
        else:
            lines.append(
                "Market gossip says a freed vault scribe fled past the stalls — "
                "Nib hates witnesses more than bells."
            )
    elif flags.get("mc_abandoned_prisoner"):
        lines.append(
            "He shrugs at vault-chain rumors: abandoned prisoners are not his brass, "
            "so long as the Warden stays quiet."
        )

    if flags.get("mc_helped_bandit"):
        if flags.get("mc_bandit_slip_pressed"):
            lines.append(
                "He still remembers the green-hand proof you wrung from him after camp mercy — "
                "potion surcharges ended with the chapter, but trust has not returned."
            )
        else:
            lines.append(
                "He still remembers the camp mercy rumor — potion surcharges ended with the chapter, "
                "but trust has not returned."
            )
    elif flags.get("mc_refused_bandit"):
        if flags.get("mc_bandit_refuse_iou_collected"):
            lines.append(
                "He still flinches at the hush gold he paid for that bloodstained IOU — "
                "the chapter ending did not buy him peace."
            )
        else:
            lines.append(
                "Hard justice from the bandit camp still cools his greeting, even with the Warden gone."
            )

    if flags.get("green_hand_campaign_complete"):
        price = healing_potion_price_gp(flags)
        if flags.get("green_hand_lasting_steel_heat"):
            lines.append(
                f"He hisses that Caldus closed the brass war counting your steel — healing potions are {price} gp "
                f"while Green Hand heat still sticks (+{GREEN_HAND_STEEL_HEAT_GP} gp above quiet chalk)."
            )
        elif flags.get("green_hand_lasting_quiet_favor"):
            lines.append(
                f"He admits Caldus named you a quiet hand — healing potions are {price} gp "
                f"({GREEN_HAND_QUIET_DISCOUNT_GP} gp softer while that shrine favor holds)."
            )
        elif flags.get("green_hand_lasting_mixed_standing"):
            lines.append(
                f"He mutters that Caldus weighed a mixed Green Hand ledger — healing potions stay {price} gp "
                "while the stall still measures your road."
            )
    elif flags.get("green_hand_adventure_complete"):
        if flags.get("green_hand_vex_defeated"):
            lines.append(
                "He hisses that steel at the North Brass Yard heated every fence — potions cost more while that word sticks."
            )
        elif flags.get("green_hand_vex_persuaded") or flags.get("green_hand_vex_bought_off"):
            lines.append(
                "He admits the north brass wagons stopped quietly — quieter coin keeps his potions softer for now."
            )
        elif flags.get("green_hand_vex_exposed"):
            lines.append(
                "He mutters that Caldus holds Vex's manifests now — quieter brass means softer potions at this stall."
            )
        else:
            lines.append(
                "He knows the Green Hand's north brass road broke — he measures what that means for his prices."
            )

    if flags.get(FLAG_NIB_SHOP_SHORTSWORD_PLUS_1_BOUGHT):
        lines.append(
            "He still measures every traveler who walked away with his enchanted shortsword — "
            "that sale closed his fence line for the chapter."
        )
    elif flags.get(FLAG_NIB_SHOP_HEALING_POTION_BOUGHT):
        lines.append("He remembers the healing potion he sold you — his stall stays wary on repeat visits.")

    return lines


def _mara_chapter_coda_lines(flags: dict[str, bool]) -> list[str]:
    """Post–Chapter One Mara talk: Warden aftermath + prior waterway/moral path (existing flags)."""
    from .discoveries import FLAG_RIVER_CHAIN_SECURED, FLAG_RIVER_CHAIN_SLIPPED
    from .waterway_arc import (
        FLAG_RIVER_ACROBATICS_CROSSED,
        FLAG_RIVER_ACROBATICS_SLIPPED,
        FLAG_RIVER_SHARD_PARTED,
        river_crossing_complete,
    )

    lines: list[str] = []
    if flags.get(FLAG_CALDUS_WARDEN_REPORT):
        lines.append(
            "Mara's lantern steadies. She already heard the shrine bells quiet — "
            "Caldus knows the Bell Warden fell."
        )
    else:
        lines.append(
            "Mara tilts her head toward the shrine road. She can feel the Vault's silence — "
            "tell Caldus how the Bell Warden fell when you are ready."
        )

    if flags.get(FLAG_RIVER_CHAIN_SECURED) or flags.get(FLAG_RIVER_ACROBATICS_CROSSED):
        lines.append(
            "She remembers you opened the Underground River crossing — that ferry still answers you."
        )
    if flags.get("mara_pilgrim_pier_tip"):
        lines.append(
            "She already walked you through the Soft Ledger pilgrim pier — the chalk ferry approach "
            "stays quieter when brass rumors run hot."
        )
    elif flags.get("soft_ledger_pilgrim_door"):
        lines.append(
            "She notices your Soft Ledger pilgrim-pier mark — ask her about the pilgrim pier "
            "and she will name the quieter ferry chalk when brass rumors run hot."
        )
    elif flags.get(FLAG_RIVER_SHARD_PARTED):
        lines.append(
            "She remembers the Echo shard you spent to part the river — costly, but the crypt side stayed open."
        )
    elif flags.get(FLAG_RIVER_CHAIN_SLIPPED) or flags.get(FLAG_RIVER_ACROBATICS_SLIPPED):
        lines.append(
            "She glances at the wet stones — the ferry still fought you once, even with the Warden gone."
        )
    elif river_crossing_complete(flags):
        lines.append("She knows the waterway crossing is already yours.")
    elif flags.get("mara_warned") or flags.get("heard_waterway_danger"):
        lines.append(
            "Her earlier waterway warning still stands — stalkers haunt flooded stone even after a boss falls."
        )

    if flags.get("mc_freed_prisoner"):
        if flags.get("mc_freed_prisoner_noisy"):
            lines.append(
                "Word reached her that a scribe fled after a loud yank of vault chains — mercy, she says, "
                "but the stone still remembers the noise."
            )
        else:
            lines.append(
                "Word reached her that a chained scribe fled the Vault — if that mercy was yours, these tunnels thank you."
            )
    elif flags.get("mc_abandoned_prisoner"):
        lines.append(
            "She heard chains still hang in the Vault. The corridor remembers when prisoners are left behind."
        )

    # Bandit mercy/refuse is independent of captive fate — same stacking contract as Nib/Caldus.
    if flags.get("mc_helped_bandit"):
        if flags.get("mc_bandit_slip_pressed"):
            lines.append(
                "She heard you spared a wounded runner and later pressed Nib with the green-hand slip — "
                "mercy with a paper trail still ripples through these tunnels."
            )
        else:
            lines.append(
                "She heard you spared a wounded bandit at the camp — mercy that still cools Nib's stall."
            )
    elif flags.get("mc_refused_bandit"):
        if flags.get("mc_bandit_refuse_iou_collected"):
            lines.append(
                "She heard Nib paid hush gold for a bloodstained IOU after you refused the wounded runner — "
                "hard justice with a paper trail."
            )
        else:
            lines.append(
                "She heard you refused a wounded bandit — hard justice that still left a debt trail toward the market."
            )

    if flags.get(FLAG_WARDEN_BELL_WEAKNESS):
        lines.append(
            "She still hears how Vault bells answered your Echo shard — "
            + ("you used that insight on your first strike against the Warden."
               if flags.get(FLAG_WARDEN_WEAKNESS_SPENT)
               else "you won without spending that insight on your first strike against the Warden.")
        )

    if not flags.get("echo_ward_complete"):
        lines.append(
            "A deeper pulse still moves under the waterway — not yet named. Stay sharp if you linger here."
        )
    return lines


def _mara_deep_pulse_after_echo(
    character: CharacterState,
    flags: dict[str, bool],
) -> tuple[list[str], bool]:
    """Post–Echo Ward: name the silt-heart and open a playable river hook when eligible."""
    if not flags.get("echo_ward_complete"):
        return [], False
    from .waterway_arc import FLAG_SILT_HEART_NAMED

    if flags.get(FLAG_SILT_HEART_NAMED):
        from .river_brass_scavenge import (
            FLAG_RIVER_COMPLETE,
            FLAG_RIVER_KNOWN,
        )
        from .silt_heart_echo import FLAG_SETTLED

        if flags.get(FLAG_SETTLED):
            if flags.get("soft_ledger_silt_crossing_hush"):
                return [
                    "Mara presses her ear to the wet stone — the silt-heart is gone, and even Nib's "
                    "ledger folk stopped shouting about ferry tolls in the culvert.",
                ], False
            if flags.get("silt_heart_echo_memory"):
                return [
                    "Mara smiles at the bell-hum under the chain — Caldus will feel the bound warning "
                    "you kept when the silt-heart finally answered.",
                ], False
            if flags.get("silt_heart_echo_steel"):
                return [
                    "Mara kicks a brass chip into the current — steel settled the silt-heart, and the "
                    "river carries that gossip toward Nib's fence friends whether you like it or not.",
                ], False
            if flags.get("silt_heart_echo_quiet"):
                return [
                    "Mara listens past the crypt quiet — the silt-heart matched your muted ward, and "
                    "pilgrims may still grumble that the warning never reached the stones.",
                ], False
            return [
                "Mara nods at the still crossing — the silt-heart answered your Echo rite; shrine and "
                "market roads stay open if you want witnesses.",
            ], False

        if (
            flags.get(FLAG_RIVER_KNOWN)
            and not flags.get(FLAG_RIVER_COMPLETE)
        ):
            return [
                "Mara still hears the silt-heart under the ferry stones — "
                "kobold scavengers turn shrine brass in the black water until you finish there.",
            ], False
        inv = {str(i).casefold() for i in (character.inventory or [])}
        if flags.get("echo_ward_silenced") and "muted brass dust" in inv and not (
            flags.get("muted_brass_dust_spent") or flags.get("muted_brass_stealth_ready")
        ):
            return [
                "She listens past the silt-heart — your muted brass dust still waits for the next "
                "Stealth beat that cannot echo.",
            ], False
        return [
            "She listens past the quiet crypt — the silt-heart still turns, slower now that your Echo rite is done.",
        ], False

    flags[FLAG_SILT_HEART_NAMED] = True
    from app.campaign_facts import record_fact_for_quest_flag

    record_fact_for_quest_flag(character, FLAG_SILT_HEART_NAMED)
    from .river_brass_scavenge import (
        FLAG_FALLOUT_COMPLETE,
        FLAG_RIVER_COMPLETE,
        FLAG_RIVER_KNOWN,
        note_river_brass_after_camp,
    )

    out: list[str] = []
    if (
        flags.get(FLAG_FALLOUT_COMPLETE)
        and not flags.get(FLAG_RIVER_COMPLETE)
    ):
        if not flags.get(FLAG_RIVER_KNOWN):
            out.extend(note_river_brass_after_camp(character))
        out.append(
            "Mara names what she hears at last: the silt-heart — kobold scavengers picking "
            "shrine marks from the black water."
        )
        out.append(
            "Travel the Sunken Corridor to the Underground River when you are ready to bargain, "
            "pay them off, recover seals for Caldus, or fight."
        )
        return out, True

    inv = {str(i).casefold() for i in (character.inventory or [])}
    if flags.get("echo_ward_silenced") and "muted brass dust" in inv and not (
        flags.get("muted_brass_dust_spent") or flags.get("muted_brass_stealth_ready")
    ):
        out.append(
            "Mara names the pulse at last: a silt-heart under the ferry stones — jealous of the "
            "warning you silenced in the crypt."
        )
        out.append(
            "Spend muted brass dust on Play before the next Stealth beat that cannot echo, "
            "or walk the waterway if something still stirs in the silt."
        )
        return out, True

    out.append(
        "Mara names the pulse at last: the silt-heart under the ferry stones — slower now that "
        "the crypt warning is gone."
    )
    out.append(
        "Walk the corridor to the Underground River if you want the water to remember what you did in the crypt."
    )
    return out, True


def _mara_waterway_outcome_lines(flags: dict[str, bool]) -> list[str]:
    """State-aware Mara lines after the player has already heard her warning."""
    from .discoveries import FLAG_RIVER_CHAIN_SECURED, FLAG_RIVER_CHAIN_SLIPPED
    from .waterway_arc import (
        FLAG_CORRIDOR_STALKER_SPOOKED,
        FLAG_RIVER_ACROBATICS_CROSSED,
        FLAG_RIVER_ACROBATICS_SLIPPED,
        FLAG_RIVER_SHARD_PARTED,
        FLAG_STALKER_TRAIL_FOUND,
        river_crossing_complete,
    )

    lines: list[str] = []
    if flags.get(FLAG_RIVER_CHAIN_SECURED):
        lines.append(
            "Mara's lantern dips toward the black water. "
            "She heard the ferry line hold — the Underground River crossing is yours to use toward the Forgotten Crypt."
        )
        if waterway_safe_route_active(flags):
            lines.append(
                "She already sent word down the shrine road — Nib softens healing potions while that "
                "safer ferry route holds. Take the market road if you need the price."
            )
    elif flags.get(FLAG_RIVER_SHARD_PARTED):
        lines.append(
            "Mara eyes the empty place at your belt where an Echo shard once hung. "
            "She knows you parted the river with that resonance — costly, but the crypt side is open."
        )
    elif flags.get(FLAG_RIVER_ACROBATICS_CROSSED):
        lines.append(
            "Mara notes you are still mostly dry. "
            "She knows you balanced the ferry chain rather than lashing it — the crypt route is still open to you."
        )
    elif flags.get(FLAG_RIVER_CHAIN_SLIPPED) or flags.get(FLAG_RIVER_ACROBATICS_SLIPPED):
        lines.append(
            "Mara glances at your wet boots. "
            "She knows the ferry still fought you — try securing it, balancing the links, or another approach."
        )

    if flags.get(FLAG_STALKER_TRAIL_FOUND):
        lines.append(
            "She also saw you mark the stalker's trail toward the shrine — that disturbance will not fool you twice."
        )
    elif flags.get(FLAG_CORRIDOR_STALKER_SPOOKED) or flags.get("_corridor_stalker_spook_consumed"):
        lines.append(
            "She can tell the flooded stalker rattled you once — stay sharp if something springs in this corridor."
        )

    if lines:
        return lines

    if river_crossing_complete(flags):
        return [
            "Mara's lantern dips toward the black water. The Underground River crossing is already yours.",
        ]

    return [
        "Mara adjusts her lantern. She already warned you about the waterway.",
        "Listen for the stalker in this corridor, or follow the current to the Underground River — "
        "secure the ferry, balance the chain, or spend an Echo shard if you carry one.",
    ]


def _caldus_bandit_ledger_talk(action: str) -> bool:
    folded = re.sub(r"\s+", " ", action.casefold()).strip()
    if "ledger" in folded:
        return True
    if not re.search(
        r"\b(talk|speak|tell|show|explain|say|present|předlož|predloz|řeknu|reknu)\b",
        folded,
    ):
        return False
    return any(
        token in folded
        for token in (
            "bandit camp",
            "bandit ledger",
            "shrine goods",
            "stolen shrine",
            "fenced shrine",
            "bandits moved",
            "banditů",
            "banditu",
        )
    )


def _caldus_ledger_prep_eligible(flags: dict[str, bool]) -> bool:
    from .chapter_one_prep import caldus_ledger_prep_eligible

    return caldus_ledger_prep_eligible(flags)


def _caldus_post_pit_campaign(flags: dict[str, bool]) -> bool:
    return bool(flags.get("chapter_one_complete") or flags.get("echo_ward_complete"))


def _caldus_ledger_repeat_line(flags: dict[str, bool]) -> str:
    if flags.get("echo_ward_silenced"):
        return (
            "Caldus nods at the ledger you already shared. He will not reopen Bell Chorus coaching — "
            "the Warden is gone, and you silenced the crypt warning he once feared."
        )
    if flags.get("echo_ward_fought"):
        return (
            "Caldus nods at the ledger you already shared. The rhythm he taught is memory now — "
            "steel ended the Echo Ward, and the pit will not ring that chorus again."
        )
    if flags.get("echo_ward_bound"):
        return (
            "Caldus nods at the ledger you already shared. The Bell Chorus coaching still matters as shrine "
            "history — the warning you bound carries farther than these fence pages."
        )
    return (
        "Caldus nods at the ledger you already shared. The Bell Chorus rhythm he taught is shrine history now — "
        "the Bell Warden's pit is behind you."
    )


def _caldus_ledger_first_share_lines(flags: dict[str, bool]) -> list[str]:
    if flags.get("echo_ward_silenced"):
        return [
            "Caldus studies the stolen brass entries without hurry.",
            "He files the Green Hand fences beside your silence rite — the haunt is gone, and he will not pretend "
            "the missing crypt warning cost nothing.",
            "He offers no chorus lesson for a pit already crossed; the ledger closes what the Warden's fall settled.",
        ]
    if flags.get("echo_ward_fought"):
        return [
            "Caldus studies the shrine goods ledger and ties each fence line to the market trail you broke.",
            "Steel ended the Echo Ward — he keeps the accounting, not another chorus lesson for a Warden who fell.",
        ]
    if flags.get("echo_ward_bound"):
        return [
            "Caldus studies the ledger and matches each fence entry to the mercy you kept in the crypt.",
            "The bound warning hum matters more than fresh Bell Chorus coaching for a pit already crossed.",
        ]
    return [
        "Caldus studies the shrine goods ledger line by line and files the Green Hand brass with the Warden's fall.",
        "The Bell Chorus rhythm he might have taught belongs to memory now — the pit is closed.",
    ]


def _try_caldus_respect_heal(
    character: CharacterState,
    flags: dict[str, bool],
    roll_heal: Callable[[], int] | None,
) -> tuple[list[str], bool]:
    if not flags.get("mc_respected_altar") or flags.get(FLAG_CALDUS_RESPECT_HEAL_USED):
        return [], False
    if character.hp >= character.max_hp or roll_heal is None:
        return [], False
    # Abandoned vault chains reach the shrine — Caldus will not bind that wound mid-chapter.
    if flags.get("mc_abandoned_prisoner") and not flags.get("chapter_one_complete"):
        return [
            "Caldus's hand stops short of a healing prayer — word reached him that vault chains "
            "still answer for the prisoner you left. He will not bind that wound while those "
            "scrapes still travel the stone."
        ], False
    if bandit_refuse_heat_active(flags):
        return [
            "Caldus keeps his healing prayer folded — hard justice at the bandit camp still travels, "
            "and the bloodstained IOU trail has not closed at Nib's stall. He will not bind that "
            "wound while that debt still names the market."
        ], False
    amount = roll_heal()
    restored = min(character.max_hp - character.hp, amount)
    if restored <= 0:
        return [], False
    character.hp += restored
    flags[FLAG_CALDUS_RESPECT_HEAL_USED] = True
    return [
        f"Caldus murmurs a prayer of the Forgotten and tends your wounds. You recover {restored} HP "
        f"(HP {character.hp}/{character.max_hp})."
    ], True


def resolve_npc_talk(
    character: CharacterState,
    action: str,
    npc_id: str,
    *,
    roll_heal: Callable[[], int] | None = None,
    level_up: Callable[..., tuple[list[str], dict]] | None = None,
) -> TurnResult:
    """Engine-only dialogue; quest advances stay in quests.resolve_main_quest_step."""
    if character.in_combat:
        return TurnResult(action, ["You cannot parley while blades are drawn."], False)
    home = NPC_HOME.get(npc_id)
    if home and character.location != home:
        return TurnResult(
            action,
            [f"{npc_id.title()} is not here. Try {home}."],
            False,
            costs_adventure_mana=False,
        )
    flags = character.quest_flags

    def reply(lines: list[str], changed: bool, *, memories: range = range(0)) -> TurnResult:
        # Keep the original event sequence intact. A client can fold background
        # recollections without guessing from a translated sentence or NPC name.
        return TurnResult(
            action,
            lines,
            changed,
            costs_adventure_mana=False,
            resolution={
                "intent_kind": "talk",
                "target_refs": [npc_id],
                "npc_line_roles": [
                    "memory" if index in memories else "reply" for index in range(len(lines))
                ],
            },
        )

    if npc_id == "caldus":
        from .waterway_silt_coda import try_seal_waterway_gossip_at_caldus

        gossip_seal = try_seal_waterway_gossip_at_caldus(
            character, action, level_up=level_up
        )
        if gossip_seal is not None:
            return gossip_seal

        heal_lines, healed = _try_caldus_respect_heal(character, flags, roll_heal)
        altar_tone = _caldus_altar_tone(flags)
        mercy_line = _caldus_bandit_mercy_line(flags)
        waterway_line = _caldus_waterway_line(flags)
        trail_line = _caldus_corridor_trail_line(flags)
        brass_moon_line = _caldus_brass_moon_line(flags)
        echo_line = _caldus_answering_echo_line(flags)
        tag_line = _caldus_vault_shrine_tag_line(flags)
        toll_lore_line = _caldus_pit_toll_lore_line(flags)
        crypt_line = _caldus_crypt_shard_line(character, flags)
        broken_moon_line = _caldus_broken_moon_wharf_line(flags)
        river_brass_line = _caldus_river_brass_line(flags)
        silt_echo_line = _caldus_silt_heart_echo_line(flags)
        coda_ready_line = _caldus_green_hand_coda_ready_line(flags)
        lasting_standing_line = _caldus_green_hand_lasting_standing_line(flags)
        echo_ward_line = _caldus_echo_ward_line(character, flags)
        prefix = (
            ([altar_tone] if altar_tone else [])
            + ([mercy_line] if mercy_line else [])
            + ([waterway_line] if waterway_line else [])
            + ([trail_line] if trail_line else [])
            + ([brass_moon_line] if brass_moon_line else [])
            + ([echo_line] if echo_line else [])
            + ([tag_line] if tag_line else [])
            + ([toll_lore_line] if toll_lore_line else [])
            + ([crypt_line] if crypt_line else [])
            + ([broken_moon_line] if broken_moon_line else [])
            + ([river_brass_line] if river_brass_line else [])
            + ([silt_echo_line] if silt_echo_line else [])
            + ([coda_ready_line] if coda_ready_line else [])
            + ([lasting_standing_line] if lasting_standing_line else [])
            + ([echo_ward_line] if echo_ward_line else [])
        )

        from .discoveries import (
            FLAG_GREEN_HAND_LORE,
            green_hand_action_intent,
            resolve_caldus_green_hand_talk,
            shrine_clue_logged,
        )

        folded_action = re.sub(r"\s+", " ", action.casefold())
        if shrine_clue_logged(flags) and (
            green_hand_action_intent(folded_action) is not None
            or (
                not flags.get(FLAG_GREEN_HAND_LORE)
                and any(token in folded_action for token in ("green", "fragment", "zelen", "map"))
            )
        ):
            green = resolve_caldus_green_hand_talk(character, action)
            if green is not None:
                lines = prefix + list(green.events) + heal_lines
                return reply(lines, green.state_changed or healed, memories=range(len(prefix)))

        if _caldus_bandit_ledger_talk(action):
            if flags.get(FLAG_VAULT_BRIEFED_BANDITS):
                repeat = (
                    _caldus_ledger_repeat_line(flags)
                    if _caldus_post_pit_campaign(flags)
                    else (
                        "Caldus nods at the ledger you already shared. He reminds you how the Bell Chorus "
                        "tests your will — hold to the rhythm he described when the Warden rings the bells."
                    )
                )
                lines = prefix + [repeat] + heal_lines
                return reply(lines, healed, memories=range(len(prefix)))
            if _caldus_post_pit_campaign(flags):
                flags[FLAG_VAULT_BRIEFED_BANDITS] = True
                from app.campaign_facts import record_fact_for_quest_flag

                record_fact_for_quest_flag(character, FLAG_VAULT_BRIEFED_BANDITS)
                lines = prefix + _caldus_ledger_first_share_lines(flags) + heal_lines
                return reply(lines, True, memories=range(len(prefix)))
            if _caldus_ledger_prep_eligible(flags):
                flags[FLAG_VAULT_BRIEFED_BANDITS] = True
                from app.campaign_facts import record_fact_for_quest_flag

                record_fact_for_quest_flag(character, FLAG_VAULT_BRIEFED_BANDITS)
                lines = prefix + [
                    "Caldus studies the Shrine goods ledger line by line.",
                    "He traces how stolen shrine brass was fenced through the Goblin Market and ties it to the Vault's bell-magic.",
                    "He warns that when the Bell Warden rings the chorus, the sound tries to overwhelm your focus — but its rhythm can be anticipated.",
                    "This should ease your first Wisdom save against the Bell Chorus; it will not guarantee success, only a fairer chance.",
                    "In the Vault of Echoes you may still choose optional aid — free the captive to blunt the Warden's first reaction, "
                    "or spend an Echo shard on the bells for advantage on your first strike. Neither is required.",
                ] + heal_lines
                return reply(lines, True, memories=range(len(prefix)))
            lines = prefix + [
                "Caldus will review the bandit records once the shrine bell is safe and the vault path is known.",
            ] + heal_lines
            return reply(lines, healed, memories=range(len(prefix)))

        if flags.get("chapter_one_complete"):
            path_echoes = _caldus_chapter_path_echoes(flags)
            if not flags.get(FLAG_CALDUS_WARDEN_REPORT):
                flags[FLAG_CALDUS_WARDEN_REPORT] = True
                from app.campaign_facts import record_fact_for_quest_flag

                record_fact_for_quest_flag(character, FLAG_CALDUS_WARDEN_REPORT)
                topical = _caldus_warden_report_talk(action)
                lead = (
                    "Caldus listens as you describe the Bell Warden's fall. Relief softens his face."
                    if topical
                    else "Caldus reads the quiet in your face before you finish speaking — he knows the Warden fell."
                )
                lines = (
                    prefix
                    + [lead]
                    + path_echoes
                    + [
                        "He says the shrine can finally breathe — yet false Green Hand tolls still ring "
                        "at the Moonbroken Landing beyond the Goblin Market.",
                        "Ask him about those tolls when you are ready — that road continues your campaign "
                        "with the same hero and the same debts.",
                    ]
                    + heal_lines
                )
                return reply(lines, True, memories=range(len(prefix)))
            if flags.get("green_hand_camp_fallout_complete"):
                if flags.get("green_hand_camp_fallout_deal"):
                    camp_line = (
                        "He heard you cut a quiet deal at the Bandit Camp — runners stop hunting Green Hand brass."
                    )
                elif flags.get("green_hand_camp_fallout_paid"):
                    camp_line = (
                        "He heard coin quieted the Bandit Camp after the pier closed — heat bought, not spilled."
                    )
                elif flags.get("green_hand_camp_fallout_fought"):
                    camp_line = (
                        "He heard steel settled the Bandit Camp's Green Hand heat — Nib will smell that blood on your purse."
                    )
                else:
                    camp_line = "He knows the Bandit Camp stopped chasing Green Hand brass — for now."
                follow_up = [
                    "Caldus tends the quiet shrine. Pier crate and camp heat are settled.",
                    camp_line,
                ]
            elif flags.get("broken_moon_wharf_complete"):
                if flags.get("broken_moon_sera_exposed"):
                    wharf_line = (
                        "He still holds the broken-moon crate seals you copied — the last pier ledger is closed."
                    )
                elif flags.get("broken_moon_sera_persuaded"):
                    wharf_line = (
                        "Word reached him that Sera released the last crate after your words — he prefers that quiet."
                    )
                elif flags.get("broken_moon_sera_bought"):
                    wharf_line = (
                        "He heard coin bought Sera's hush at the Broken Moon Wharf — the pier went dark."
                    )
                elif flags.get("broken_moon_sera_defeated"):
                    wharf_line = (
                        "He heard steel decided the Broken Moon Wharf — the crate is gone, and Nib will remember the heat."
                    )
                else:
                    wharf_line = "He knows the last Green Hand pier crate is settled."
                follow_up = [
                    "Caldus tends the quiet shrine. The north brass road broke; the broken-moon pier followed.",
                    wharf_line,
                    "Camp runners may still want a cut — the Bandit Camp remembers brass that moved through their tents.",
                ]
            elif flags.get("green_hand_adventure_complete"):
                if flags.get("green_hand_vex_exposed"):
                    path_line = (
                        "He still holds the brass manifests you copied — the shrine coffer already thanked you."
                    )
                elif flags.get("green_hand_vex_persuaded"):
                    path_line = (
                        "Word reached him that Vex stepped back after your words — quieter than steel, and he prefers it."
                    )
                elif flags.get("green_hand_vex_bought_off"):
                    path_line = (
                        "He heard coin bought Vex's hush — the wagons stopped; he does not ask how much."
                    )
                elif flags.get("green_hand_vex_defeated"):
                    path_line = (
                        "He heard steel decided the North Brass Yard — the racket ended, and Nib will remember the heat."
                    )
                else:
                    path_line = "He knows the north brass road is broken — the shrine breathes easier for it."
                follow_up = [
                    "Caldus tends the quiet shrine. The Green Hand's false tolls and north brass road are done.",
                    path_line,
                    "Soft Ledger scrap still names The Broken Moon Wharf — the last crate under a broken moon.",
                ]
            elif flags.get("green_hand_quest_complete"):
                follow_up = [
                    "Caldus tends the quiet shrine. He already knows you silenced the Green Hand's false tolls "
                    "at the Moonbroken Landing — seek the courier and Soft Ledger if the north brass still stirs.",
                ]
            elif flags.get("green_hand_quest_accepted"):
                follow_up = [
                    "Caldus tends the quiet shrine. The Moonbroken Landing still waits beyond the Goblin Market — "
                    "persuade Rell, pay the toll, or cut the rope.",
                ]
            else:
                follow_up = [
                    "Caldus tends the quiet shrine. He already knows the Warden fell — "
                    "ask him about the Green Hand tolls if you have not yet taken that road.",
                ]
            if path_echoes:
                follow_up.append(
                    "He still measures your path — the choices that shaped how you reached the Pit."
                )
                # Keep deed echoes (quiet vs noisy free, etc.) so later talks do not erase them.
                follow_up.extend(path_echoes)
            lines = prefix + follow_up + heal_lines
            return reply(lines, healed, memories=range(len(prefix)))

        if _caldus_warden_toll_talk(action) and (
            flags.get("pit_toll_carving_studied") or flags.get("sage_vault_toll_lore")
        ):
            if flags.get(FLAG_VAULT_BRIEFED_BANDITS):
                lines = prefix + [
                    "Caldus taps the rhythm he already taught from the Warden's toll lore — " +
                    ("you already used that coaching; it will not ease another save."
                     if flags.get(FLAG_VAULT_BRIEFED_BANDITS_SPENT) else
                     "hold to it when the Bell Chorus rings; your first Wisdom save stays DC 11."),
                ] + heal_lines
                return reply(lines, healed, memories=range(len(prefix)))
            flags[FLAG_VAULT_BRIEFED_BANDITS] = True
            from app.campaign_facts import record_fact_for_quest_flag

            record_fact_for_quest_flag(character, FLAG_VAULT_BRIEFED_BANDITS)
            lines = prefix + [
                "Caldus listens as you recount the pit carving — 'The Warden keeps tolls even in death.'",
                "He hums the Bell Chorus rhythm the Warden will force at half strength, tapping the beat until you can hold it.",
                "This should ease your first Wisdom save against the Bell Chorus; it will not guarantee success, only a fairer chance.",
                "In the Vault of Echoes you may still choose optional aid — free the captive to blunt the Warden's first reaction, "
                "or spend an Echo shard on the bells for advantage on your first strike. Neither is required.",
            ] + heal_lines
            return reply(lines, True, memories=range(len(prefix)))

        if flags.get("bell_found") or flags.get("bell_acquired"):
            if not flags.get("bell_quest_complete"):
                line = (
                    "Caldus brightens when he sees the shrine bell in your possession. "
                    "Return it to the altar when you are ready."
                )
                if flags.get("mc_took_altar_gold"):
                    line += " He adds quietly that the altar still feels lighter than it should."
                lines = prefix + [line] + heal_lines
                return reply(lines, healed, memories=range(len(prefix)))

        if flags.get("bell_quest_complete"):
            if flags.get("vault_hint_given"):
                lines = [
                    "Caldus smiles quietly. The vault route is open; the Bell Warden still waits in the pit.",
                ]
                if flags.get("mc_took_altar_gold"):
                    lines.append("He still watches the offering bowl when you turn to leave.")
                elif flags.get("mc_respected_altar"):
                    lines.append("The shrine feels steadier for your earlier respect.")
                if flags.get(FLAG_WARDEN_BELL_WEAKNESS) and not flags.get(FLAG_WARDEN_WEAKNESS_SPENT):
                    lines.append(
                        "He somehow already senses you mapped a flaw in the Vault bells — "
                        "spend that Echo insight on your first strike."
                    )
                elif flags.get(FLAG_WARDEN_WEAKNESS_SPENT):
                    lines.append(
                        "He nods at the spent Echo tone still clinging to you — the first strike already used that flaw."
                    )
                lines = prefix + lines + heal_lines
                return reply(lines, healed, memories=range(len(prefix)))
            lines = prefix + [
                "Caldus is ready to reveal the vault — ask him about the vault of echoes to hear the path.",
            ] + heal_lines
            return reply(lines, healed, memories=range(len(prefix)))
        if flags.get("bell_quest_accepted"):
            line = "Caldus nods toward the Goblin Market. Nib traded in stolen bells."
            if flags.get("bell_market_rumor"):
                line += (
                    " He knows you heard the market gossip — confront Nib with his blessing, not idle whispers."
                )
            if flags.get("mc_took_altar_gold"):
                line += " He says little about the altar, but his disappointment shows."
            elif flags.get("mc_respected_altar"):
                line += " He seems steadier knowing you left the pilgrims' offering."
            lines = prefix + [line] + heal_lines
            return reply(lines, healed, memories=range(len(prefix)))
        line = (
            "Caldus pleads softly: the shrine bell was stolen. Ask him about the bell to accept the recovery quest."
        )
        if flags.get("bell_market_rumor"):
            line += (
                " He warns that market rumors alone cannot replace the shrine's trust — "
                "ask him about the market brass rumor to sanction the recovery and cool Nib's heat."
            )
        if flags.get("mc_respected_altar"):
            line += " He seems to trust you a little more for leaving the pilgrims' gold."
        lines = prefix + [line] + heal_lines
        return reply(lines, healed, memories=range(len(prefix)))

    if npc_id == "nib":
        from .waterway_silt_coda import (
            try_collect_silt_market_hush_at_nib,
            try_hear_waterway_market_fence_line_at_nib,
        )
        from .nib_ledger_bargain import nib_ledger_talk_hint, try_nib_ledger_bargain

        hush_beat = try_collect_silt_market_hush_at_nib(
            character, action, level_up=level_up
        )
        if hush_beat is not None:
            return hush_beat
        fence_beat = try_hear_waterway_market_fence_line_at_nib(
            character, action, level_up=level_up
        )
        if fence_beat is not None:
            return fence_beat

        bargain = try_nib_ledger_bargain(character, action)
        if bargain is not None:
            return bargain
        if flags.get("chapter_one_complete"):
            return reply(_nib_chapter_coda_lines(flags), False)
        carries_ledger = any(
            "shrine goods ledger" in item.casefold() for item in character.inventory
        )
        evidence_hint = nib_ledger_talk_hint(flags, carries_ledger=carries_ledger)
        owed_note = ""
        if flags.get(FLAG_MC_BANDIT_OWED) and not flags.get("chapter_one_complete"):
            price = healing_potion_price_gp(flags)
            owed_note = (
                f" Nib mutters that helping bandits costs everyone — healing potions are {price} gp "
                f"while word of your mercy travels ({BANDIT_OWED_POTION_SURCHARGE_GP} gp above usual)."
            )
            if flags.get("mc_bandit_runner_cache_found") and not flags.get("mc_bandit_slip_pressed"):
                owed_note += " He keeps glancing at the loose fence board behind the stall."
        refuse_note = ""
        if (
            flags.get("mc_refused_bandit")
            and not flags.get("chapter_one_complete")
            and not flags.get(FLAG_MC_BANDIT_OWED)
        ):
            if flags.get("mc_bandit_refuse_iou_collected"):
                refuse_note = (
                    " He still flinches at the hush gold he paid for that bloodstained IOU."
                )
            elif bandit_refuse_heat_active(flags):
                price = healing_potion_price_gp(flags)
                refuse_note = (
                    f" He heard you refused a wounded runner — healing potions are {price} gp "
                    f"({BANDIT_REFUSE_POTION_SURCHARGE_GP} gp above usual) until the IOU trail closes."
                )
                if flags.get("mc_bandit_refuse_scrap_taken"):
                    refuse_note += " He smells the bloodstained paper you carry."
                if not flags.get(FLAG_NIB_SHOP_SHORTSWORD_PLUS_1_BOUGHT):
                    blade = shortsword_plus_one_price_gp(flags)
                    refuse_note += (
                        f" His enchanted shortsword is {blade} gp while that IOU trail stays open."
                    )
            else:
                refuse_note = (
                    " He has heard you refused a wounded runner; the market feels colder for it."
                )
        purchase_note = _nib_shop_purchase_recall_note(flags)
        altar_note = ""
        if flags.get("mc_respected_altar") and not flags.get("chapter_one_complete"):
            if flags.get("mc_altar_favor_claimed"):
                altar_note = " He already paid the pilgrim charity for leaving Caldus's offering alone."
            else:
                altar_note = (
                    " He eyes you like a shrine pilgrim — claim the pilgrim favor if you want the charity tin opened."
                )
        elif (
            flags.get("mc_took_altar_gold")
            and not flags.get("mc_altar_coins_washed")
            and not flags.get("chapter_one_complete")
        ):
            price = healing_potion_price_gp(flags)
            altar_note = (
                f" He sniffs pilgrim-marked coin on you — healing potions are {price} gp "
                f"(+{ALTAR_COIN_HEAT_SURCHARGE_GP} gp heat) until you pay him to wash them."
            )
        elif flags.get("mc_altar_coins_washed") and not flags.get("chapter_one_complete"):
            altar_note = " He already washed the pilgrim marks from your altar coins."
        captive_note = ""
        if vault_scribe_mercy_active(flags):
            price = healing_potion_price_gp(flags)
            captive_note = (
                f" Word of the quiet vault free reached him — healing potions are {price} gp "
                f"({VAULT_SCRIBE_MERCY_DISCOUNT_GP} gp softer while that mercy holds)."
            )
        elif flags.get("mc_freed_prisoner_noisy") and not flags.get("chapter_one_complete"):
            captive_note = (
                " He heard the vault rang when you yanked the scribe free — no mercy price from that noise."
            )
        elif vault_abandon_heat_active(flags):
            price = healing_potion_price_gp(flags)
            captive_note = (
                f" He heard vault chains still answer for a prisoner you left — healing potions are "
                f"{price} gp (+{VAULT_ABANDON_HEAT_SURCHARGE_GP} gp heat) while those scrapes travel."
            )
        waterway_note = ""
        if waterway_safe_route_active(flags):
            price = healing_potion_price_gp(flags)
            waterway_note = (
                f" Mara's secured ferry reached him — safer goods on the waterway, so healing potions "
                f"are {price} gp ({WATERWAY_SAFE_ROUTE_DISCOUNT_GP} gp softer while that route holds)."
            )
        green_hand_note = _nib_green_hand_lasting_standing_note(flags)
        if flags.get("green_hand_pressed_on_nib") and not flags.get("chapter_one_complete"):
            green_hand_note += (
                " He still flinches at the green hand brand you set against his counter."
            )
        elif flags.get("green_hand_lore") and not flags.get("chapter_one_complete"):
            green_hand_note += (
                " His eyes flick to the green hand brand you carry — the fence mark for shrine brass — "
                "and he swallows hard."
            )
        bounty_note = ""
        if flags.get("bandit_bounty_pressed_on_nib") and not flags.get("chapter_one_complete"):
            bounty_note = (
                " He still flinches at the camp bounty wording you slammed on his counter."
            )
        elif (
            flags.get("bandit_bounty_read")
            and not flags.get("bandit_bounty_pressed_on_nib")
            and not flags.get("chapter_one_complete")
        ):
            bounty_note = (
                " His eyes flick to your pack — he smells singed bounty parchment from the camp."
            )
        brass_moon_note = ""
        if flags.get("corridor_brass_moon_pressed_on_nib") and not flags.get("chapter_one_complete"):
            brass_moon_note = (
                " He still flinches at the broken-moon brass token you set on his counter."
            )
        elif (
            flags.get("disc_clue_sunken_corridor")
            and not flags.get("corridor_brass_moon_pressed_on_nib")
            and not flags.get("chapter_one_complete")
        ):
            brass_moon_note = (
                " His eyes flick to your pack — he smells the broken-moon stamp from the corridor silt."
            )
        if flags.get("bell_quest_complete") or flags.get("bell_acquired"):
            line = "Nib keeps his distance. The shrine bell affair is closed."
            if flags.get(FLAG_NIB_LEDGER_TRADED_FOR_BELL):
                line += " He kept the Shrine goods ledger for the bell; those pages never reached Caldus."
            elif flags.get(FLAG_NIB_BELL_DECEPTION_USED):
                line += " He remembers your bluff — the ledger deal between you is gone."
            elif flags.get(FLAG_NIB_BELL_INTIMIDATION_USED):
                line += " He remembers the threat — the ledger deal between you is gone."
            elif flags.get(FLAG_NIB_BELL_PERSUADED):
                line += " He remembers that you gave him room to hand over the bell."
            elif flags.get("corridor_brass_moon_pressed_on_nib"):
                line += " He still remembers the broken-moon token that proved where the bell passed."
            elif flags.get("green_hand_pressed_on_nib"):
                line += " He still remembers the green-hand mark that proved where the bell passed."
            elif flags.get("bandit_bounty_pressed_on_nib"):
                line += " He still remembers the Bandit Camp bounty you put on his counter."
            elif flags.get(FLAG_NIB_BELL_PERSUASION_FAILED):
                line += " Your first appeal failed, but another piece of proof changed his mind."
            line += green_hand_note
            line += bounty_note
            line += brass_moon_note
            line += altar_note
            line += captive_note
            line += waterway_note
            line += evidence_hint
            if owed_note:
                line += owed_note
            line += refuse_note
            line += purchase_note
            return reply([line], False)
        if not flags.get("bell_quest_accepted"):
            if flags.get("bell_market_rumor"):
                line = (
                    "Nib hisses that you already know the rumors. Caldus at the shrine must sanction "
                    "questions about the bell before Nib will name names."
                )
                if market_unsanctioned_rumor_heat_active(flags):
                    price = healing_potion_price_gp(flags)
                    line += (
                        f" Healing potions are {price} gp (+{MARKET_BRASS_RUMOR_SURCHARGE_GP} gp heat) "
                        "while that unsanctioned gossip hangs over the stall."
                    )
            else:
                line = (
                    "Nib sells charms and avoids your gaze. Without Caldus's sanction he won't discuss sacred theft."
                )
            line += green_hand_note
            line += bounty_note
            line += brass_moon_note
            line += altar_note
            line += captive_note
            line += waterway_note
            line += evidence_hint
            if owed_note:
                line += owed_note
            line += refuse_note
            line += purchase_note
            return reply([line], False)
        if flags.get(FLAG_NIB_BELL_PERSUASION_FAILED):
            if flags.get(FLAG_NIB_BELL_DECEPTION_USED) and flags.get(FLAG_NIB_BELL_INTIMIDATION_USED):
                line = (
                    "Nib turns the bell away. Your social approaches are spent; only proof from the corridor, "
                    "shrine, or Bandit Camp can change his mind."
                )
            elif flags.get(FLAG_NIB_BELL_DECEPTION_USED):
                line = (
                    "Nib turns the bell away. That honest appeal and your bluff are spent. You can threaten him "
                    "or show proof from the corridor, shrine, or Bandit Camp."
                )
            elif flags.get(FLAG_NIB_BELL_INTIMIDATION_USED):
                line = (
                    "Nib turns the bell away. That honest appeal and your threat are spent. You can bluff him "
                    "or show proof from the corridor, shrine, or Bandit Camp."
                )
            else:
                line = (
                    "Nib turns the bell away. That honest appeal is spent. You can still bluff him, threaten him, "
                    "or show proof from the corridor, shrine, or Bandit Camp."
                )
        elif flags.get("bell_market_rumor"):
            line = (
                "Nib sweats under your stare. You already heard the brass rumors — press him about the shrine bell "
                "to demand the truth."
            )
        else:
            line = "Nib sweats under your stare. Press him about the shrine bell to demand the truth."
        line += green_hand_note
        line += bounty_note
        line += brass_moon_note
        line += altar_note
        line += captive_note
        line += waterway_note
        line += evidence_hint
        if owed_note:
            line += owed_note
        line += refuse_note
        line += purchase_note
        return reply([line], False)

    if npc_id == "mara":
        folded = action.casefold()
        asking_pilgrim_pier = any(
            token in folded
            for token in (
                "pilgrim pier",
                "pilgrim-pier",
                "pilgrim hush",
                "hush-sign",
                "soft ledger",
                "měkký",
                "mekky",
                "poutnick",
                "pier tip",
                "ferry tip",
            )
        ) or (
            "pilgrim" in folded
            and any(token in folded for token in ("pier", "ferry", "hush", "ledger"))
        )
        if (
            asking_pilgrim_pier
            and flags.get("soft_ledger_pilgrim_door")
            and not flags.get("mara_pilgrim_pier_tip")
            and not character.in_combat
        ):
            flags["mara_pilgrim_pier_tip"] = True
            from app.campaign_facts import record_fact_for_quest_flag

            record_fact_for_quest_flag(character, "mara_pilgrim_pier_tip")
            return reply(
                [
                    "Mara studies the Soft Ledger hush-mark on your palm, then points downstream chalk.",
                    "Pilgrim pier tip: when brass rumors run hot, take the low chalk ferry approach — "
                    "the current fights you less than the open chain.",
                    "New discovery: Mara's pilgrim pier ferry tip.",
                ],
                True,
            )
        if flags.get("chapter_one_complete"):
            lines = _mara_chapter_coda_lines(flags)
            pulse_lines, pulse_changed = _mara_deep_pulse_after_echo(character, flags)
            lines.extend(pulse_lines)
            return reply(lines, pulse_changed)
        asking_memory = any(
            token in folded
            for token in ("remember", "recall", "pamatu", "vzpom")
        )
        asking_fear = any(
            token in folded
            for token in ("fear", "afraid", "bojím", "bojim", "obáv", "obav", "strach")
        )
        asking_tracks = any(
            token in folded
            for token in (
                "footprint",
                "track",
                "wet",
                "stopy",
                "stopách",
                "stopach",
                "stopu",
                "stoup",
            )
        ) and any(
            token in folded
            for token in ("ask", "mara", "about", "zeptej", "stopy", "footprint", "track")
        )
        asking_brass = any(
            token in folded
            for token in (
                "brass",
                "token",
                "moon",
                "žeton",
                "zeton",
                "měsíc",
                "mesic",
            )
        ) and any(
            token in folded
            for token in ("ask", "mara", "about", "zeptej", "brass", "token", "moon")
        )
        asking_answering = any(
            token in folded
            for token in (
                "answering",
                "chain",
                "scrap",
                "řetěz",
                "retez",
                "skříp",
                "skrip",
                "ozvěn",
                "ozven",
            )
        ) and any(
            token in folded
            for token in ("ask", "mara", "about", "zeptej", "chain", "answering")
        )
        topical_lines: list[str] = []
        if asking_fear:
            topical_lines.append(
                "Mara lowers her voice. She fears whatever tracks the current — "
                "keep the lantern between you and the water."
            )
        elif asking_answering and flags.get("corridor_answering_echo_studied"):
            topical_lines.append(
                "Mara answers the scrapes you logged — return to the Vault before the Pit, "
                "or face Nib's abandon heat while those chains still answer."
            )
        elif asking_brass and flags.get("disc_clue_sunken_corridor"):
            topical_lines.append(
                "Mara turns the broken-moon brass token in her palm — Goblin Market fence stamp. "
                "Press Nib with it before the mark cools."
            )
        elif asking_tracks and (
            flags.get("disc_track_sunken_corridor") or flags.get("shrine_trail_noted")
        ):
            topical_lines.append(
                "Mara nods at the wet trail you already logged — it climbs under the shrine doors "
                "while the waterway still pulls toward the river."
            )
        elif asking_answering:
            topical_lines.append(
                "Mara holds her lantern still. Listen to the answering scrapes before deciding what makes them."
            )
        elif asking_brass:
            topical_lines.append(
                "Mara points to the silt. Look for a brass token before asking me what its stamp means."
            )
        elif asking_tracks:
            topical_lines.append(
                "Mara lifts her lantern toward the wet footprints. Study them first; do not follow a trail you cannot read."
            )
        if flags.get("mara_warned") or flags.get("heard_waterway_danger"):
            # Keep Mara's established campaign echoes alongside the new
            # question-specific answer. A waterway reply must not replace the
            # altar, bandit, captive, Vault-prep, or Echo facts she already
            # knew from this campaign.
            memory_lines = _mara_followup_lines(flags)
            if asking_memory:
                return reply([*memory_lines, *_mara_waterway_outcome_lines(flags)], False)
            answer = [*topical_lines, *_mara_waterway_outcome_lines(flags)]
            lines = [*answer, *memory_lines]
            # A focused follow-up should not replay a warning the hero already heard.
            return reply(lines, False, memories=range(len(topical_lines or answer), len(lines)))
        flags["mara_warned"] = True
        flags["heard_waterway_danger"] = True
        from app.campaign_facts import record_fact_for_quest_flag

        record_fact_for_quest_flag(character, "mara_warned")
        first_lines = [
            *topical_lines,
            "Mara lowers her voice: something tracks the flooded corridor. "
            "Follow the current into the Underground River if you mean to see what dragged the ferry chain.",
            "New discovery: Danger follows the waterway.",
        ]
        answer_count = len(first_lines)
        first_lines.extend(_mara_followup_lines(flags))
        memories = range(0) if asking_memory else range(answer_count, len(first_lines))
        return reply(first_lines, True, memories=memories)

    return TurnResult(action, ["No one answers."], False, costs_adventure_mana=False)

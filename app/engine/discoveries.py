"""One-time exploration discoveries persisted in quest_flags."""

from __future__ import annotations

import re
from typing import TYPE_CHECKING, Literal

from .srd_chapter_one_facts import BANDIT_SHRINE_EVIDENCE_FLAG
from .locations import LOCATIONS
from .models import CharacterState, TurnResult

if TYPE_CHECKING:
    from .service import GameEngine

FLAG_RIVER_CHAIN_SECURED = "river_chain_secured"
FLAG_RIVER_CHAIN_SLIPPED = "river_chain_slipped"
FLAG_RIVER_CHAIN_GUIDANCE_RETRY_USED = "river_chain_guidance_retry_used"
RIVER_CHAIN_ATHLETICS_DC = 13

# Shrine map-fragment follow-up after the offering-bowl clue is logged.
FLAG_GREEN_HAND_LORE = "green_hand_lore"
FLAG_GREEN_HAND_SMUDGED = "green_hand_smudged"
GREEN_HAND_INVESTIGATION_DC = 13
SHRINE_CLUE_FLAG = "disc_clue_shrine_of_the_forgotten"

# Object nouns required when the player uses generic “search/hledej” wording.
_LOCATION_OBJECT_CUES: dict[str, tuple[str, ...]] = {
    "The Shrine of the Forgotten": ("bowl", "mísa", "misa", "altar", "oltář", "oltar"),
    "The Whispering Cellar": (
        "panel",
        "stone",
        "desku",
        "kamenn",
        "scratches",
        "škrab",
        "skrab",
        "prop",
        "brace",
        "support",
    ),
    "The Sunken Corridor": (
        "track",
        "footprint",
        "stop",
        "stopy",
        "stoup",
        "water",
        "vodu",
        "brass",
        "token",
        "moon",
        "silt",
        "žeton",
        "zeton",
        "měsíc",
        "mesic",
    ),
    "The Goblin Market": ("stall", "stánek", "stanek", "nib"),
    "The Bandit Camp": ("bounty", "notice", "poster", "plakát", "plakat"),
    "The Underground River": ("chain", "ferry", "řetěz", "retez", "převoz", "prevoz"),
    "The Forgotten Crypt": (
        "sarcophagus",
        "claw",
        "marks",
        "lid",
        "coffin",
        "relic",
        "rakev",
        "drápy",
        "drapy",
        "víko",
        "viko",
    ),
    "The Vault of Echoes": (
        "key",
        "keyring",
        "tag",
        "bell",
        "klíč",
        "klic",
        "štítek",
        "stitok",
        "zvon",
    ),
}


def _fold_action(action: str) -> str:
    return re.sub(r"\s+", " ", action.casefold())


def _focused_inspect_allowed(character: CharacterState, folded: str) -> bool:
    direct_verbs = (
        "inspect",
        "listen",
        "examine",
        "study",
        "prohléd",
        "prohlédn",
        "prohled",
        "prozkoumej",
        "studuj",
        "prostuduj",
        "poslouch",
        "naslouchej",
        "zaposlouch",
        "nastraž",
        "nastraz",
        "ucho",
        "uši",
        "ear to",
        "ear against",
        "ozýv",
        "ozyv",
    )
    if any(token in folded for token in direct_verbs):
        return True
    if any(token in folded for token in ("search", "hledej", "prohledej", "najdu")):
        cues = _LOCATION_OBJECT_CUES.get(character.location, ())
        return any(cue in folded for cue in cues)
    return False


def location_slug(location_name: str) -> str:
    trimmed = re.sub(r"^the\s+", "", location_name.casefold()).strip()
    return re.sub(r"[^a-z0-9]+", "_", trimmed).strip("_")


def track_flag(slug: str) -> str:
    return f"disc_track_{slug}"


def clue_flag(slug: str) -> str:
    return f"disc_clue_{slug}"


def next_primary_discovery_kind(
    character: CharacterState,
) -> Literal["track", "clue"] | None:
    """Next authored track/clue for this location, in fixed order."""
    location = LOCATIONS.get(character.location)
    if location is None:
        return None
    slug = location_slug(character.location)
    flags = character.quest_flags
    if not flags.get(track_flag(slug)):
        return "track"
    if not flags.get(clue_flag(slug)):
        return "clue"
    return None


def try_grant_primary_discovery_on_explore(
    character: CharacterState,
) -> tuple[str, bool] | None:
    """Deterministic discovery for generic explore — not gated on D6."""
    kind = next_primary_discovery_kind(character)
    if kind is None:
        return None
    return exploration_discovery_message(character, kind=kind)


def primary_discoveries_exhausted(character: CharacterState) -> bool:
    """True when this location's authored track and clue are both logged."""
    return next_primary_discovery_kind(character) is None and character.location in LOCATIONS


def location_exploration_atmosphere(character: CharacterState) -> str:
    """Short beat when all primary discoveries for this location are already logged."""
    location = LOCATIONS.get(character.location)
    if location is None:
        return "You explore the area but find no immediate threat."
    slug = location_slug(character.location)
    flags = character.quest_flags
    if not flags.get(track_flag(slug)):
        return f"You sweep {character.location} again; fresh tracks still wait to be logged."
    if not flags.get(clue_flag(slug)):
        return f"You sweep {character.location} again; a hidden clue still waits to be found."
    return exhausted_revisit_guidance(character)


def exhausted_revisit_guidance(character: CharacterState) -> str:
    """Authored next-step when primary discoveries are spent — not a fake new clue."""
    loc = character.location
    flags = character.quest_flags
    base = (
        f"You take another careful look around {loc}. "
        "Nothing new stands out beyond what you already logged."
    )
    # Completed story beats must not send a returning hero back to a defeated boss.
    if flags.get("chapter_one_complete") and loc in {
        "The Vault of Echoes", "The Bell Warden's Pit", "The Shrine of the Forgotten",
    }:
        if not flags.get("caldus_warden_victory_reported"):
            if loc == "The Shrine of the Forgotten":
                return base + " Caldus is here — tell him how the Bell Warden fell."
            return base + " The bells are silent. Return to Caldus at the shrine to tell him how the Warden fell."
        if flags.get("caldus_warden_victory_reported") and not flags.get(
            "green_hand_quest_complete"
        ):
            if not flags.get("green_hand_quest_accepted"):
                if loc == "The Shrine of the Forgotten":
                    return (
                        base
                        + " Caldus still has more to say — ask him about the Green Hand tolls "
                        "and the Moonbroken Landing beyond the market."
                    )
                return (
                    base
                    + " A deeper road waits: return to Caldus for the Green Hand toll quest, "
                    "then the Moonbroken Landing past the Goblin Market."
                )
            if loc == "The Moonbroken Landing":
                return (
                    base
                    + " The false toll rope still waits — persuade Rell, pay gold, or cut it in a fight."
                )
            return (
                base
                + " Travel to the Moonbroken Landing past the Goblin Market to silence the false tolls."
            )
        aftermath = {
            "The Vault of Echoes": " The bells hang silent above the corridor; the road back to the shrine remains open.",
            "The Bell Warden's Pit": " The chapter's toll is paid; the vault corridor remains open behind you.",
            "The Shrine of the Forgotten": (
                " Caldus knows of your victory. The Green Hand toll is settled — "
                "rest at the cellar or revisit the roads you opened."
                if flags.get("green_hand_quest_complete")
                else " Caldus knows of your victory. Rest at the cellar or revisit the roads you opened."
            ),
        }
        return base + aftermath[loc]
    hint = ""
    if loc == "The Whispering Cellar":
        if flags.get("cellar_panel_opened"):
            hint = " The open panel still leads to the Sunken Corridor — press onward."
        elif flags.get("cellar_panel_marked"):
            hint = " The stone panel still waits to be forced, worked, or opened by the tracks."
        else:
            hint = " Inspect the stone panel or travel to the Sunken Corridor when ready."
    elif loc == "The Sunken Corridor":
        if flags.get("echo_ward_complete") and not flags.get("waterway_silt_heart_named"):
            hint = " Mara can name the deeper pulse under the water — talk to her before you linger in the flood."
        elif flags.get("waterway_silt_heart_named") and flags.get(
            "river_brass_scavenge_known"
        ) and not flags.get("river_brass_scavenge_complete"):
            hint = (
                " The silt-heart still turns in the Underground River — bargain, pay, recover seals, "
                "or fight the scavengers there."
            )
        elif not (flags.get("mara_warned") or flags.get("heard_waterway_danger")):
            hint = " Mara still waits with a lantern — talk to her before the waterway claims another traveler."
        else:
            from .waterway_arc import river_crossing_complete, stalker_challenge_resolved

            if not stalker_challenge_resolved(flags):
                hint = " Listen for the waterway stalker, or follow the current to the Underground River."
            elif not river_crossing_complete(flags):
                hint = " Follow the waterway to the Underground River, or take the shrine trail ahead."
            else:
                hint = " The waterway work is done — the shrine, vault route, or river crossing await."
    elif loc == "The Shrine of the Forgotten":
        if flags.get(SHRINE_CLUE_FLAG) and not flags.get(FLAG_GREEN_HAND_LORE):
            if flags.get(FLAG_GREEN_HAND_SMUDGED):
                hint = (
                    " The smudged map fragment still waits — ask Caldus about the green hand "
                    "to finish reading the fence brand."
                )
            else:
                hint = (
                    " The map fragment's green hand still waits — ask Caldus what it means, "
                    "or study the mark yourself (Investigation)."
                )
        elif not flags.get("bell_quest_accepted") and not flags.get("bell_quest_complete"):
            hint = " Caldus still needs someone to recover the stolen shrine bell."
        elif flags.get("bell_acquired") and not flags.get("bell_quest_complete"):
            hint = " Return the shrine bell to Caldus to settle the quest."
        elif flags.get("bell_quest_complete") and not flags.get("vault_unlocked"):
            hint = " Speak with Caldus again — he can reveal the vault route."
        elif flags.get("vault_unlocked"):
            hint = " The vault route is open — travel toward the Vault of Echoes when ready."
        else:
            hint = " The Goblin Market lies ahead if you still need the bell from Nib."
    elif loc == "The Goblin Market":
        if flags.get("bell_quest_accepted") and not (
            flags.get("bell_acquired") or flags.get("bell_found")
        ):
            hint = " Ask Nib about the shrine bell, or trade at his stall."
        elif flags.get(BANDIT_SHRINE_EVIDENCE_FLAG) and not flags.get("vault_briefed_bandits"):
            carries_ledger = any(
                "shrine goods ledger" in item.casefold() for item in character.inventory
            )
            caldus_ready = flags.get("bell_quest_complete") and (
                flags.get("vault_hint_given") or flags.get("vault_unlocked")
            )
            if flags.get("nib_ledger_bargain_resolved") and carries_ledger and caldus_ready:
                hint = (
                    " Nib's bargain is settled — take the Shrine goods ledger to Caldus "
                    "at the Shrine of the Forgotten."
                )
            elif flags.get("nib_ledger_bargain_resolved") and carries_ledger:
                hint = (
                    " Keep the ledger ready for Caldus once the shrine bell and vault path are settled."
                )
            elif carries_ledger and not flags.get("nib_ledger_bargain_resolved"):
                hint = (
                    " Confront Nib with the Shrine goods ledger here, or carry it to Caldus "
                    "at the shrine when he will hear vault lore."
                )
            else:
                hint = " You already hold bandit evidence — Nib or Caldus may care, or press on."
        elif flags.get(BANDIT_SHRINE_EVIDENCE_FLAG):
            hint = " The market already knows you carried bandit proof; press on when ready."
        else:
            hint = " The Bandit Camp trails from this market if you want more proof."
    elif loc == "The Bandit Camp":
        if not flags.get(BANDIT_SHRINE_EVIDENCE_FLAG):
            hint = " The bounty, stealth, bluff, or a fight can still yield shrine-theft evidence."
        elif not flags.get("bandit_captain_stash_looted"):
            hint = (
                " The ledger is yours — but returning to this emptied yard can still yield "
                "the captain's abandoned stash before you press the Market."
            )
        else:
            hint = " You emptied the captain's stash — return to the Goblin Market with the ledger."
    elif loc == "The Vault of Echoes":
        from .chapter_one_prep import FLAG_WARDEN_BELL_WEAKNESS, vault_approach_prep_facts

        prep_bits = vault_approach_prep_facts(character)
        if not flags.get("vault_first_descent_story_awarded"):
            hint = " Survive the vault's first descent, then press toward the Bell Warden's Pit."
        elif character.level < 3:
            # Story XP budget should already put the hero at L3; surveying is not the intended path.
            hint = (
                " Surveying will not replace the adventure's story awards — "
                "rest or finish unfinished quests, then return when you are level 3."
            )
        else:
            open_bits: list[str] = []
            for line in prep_bits:
                if "Optional:" not in line:
                    continue
                folded_line = line.casefold()
                if "echo shard" in folded_line:
                    open_bits.append("Echo shard on the bells")
                elif "captive" in folded_line or "prisoner" in folded_line:
                    open_bits.append("the chained captive")
                elif "ledger" in folded_line:
                    open_bits.append("Caldus ledger briefing at the shrine")
            if (
                any(item.casefold() == "echo shard" for item in character.inventory)
                and not flags.get(FLAG_WARDEN_BELL_WEAKNESS)
                and "Echo shard on the bells" not in open_bits
            ):
                open_bits.insert(0, "Echo shard on the bells")
            if open_bits:
                if len(open_bits) == 1:
                    named = open_bits[0]
                else:
                    named = ", ".join(open_bits[:-1]) + ", or " + open_bits[-1]
                hint = (
                    f" Optional prep still waits here — {named} — "
                    "before you descend to the Bell Warden's Pit."
                )
            else:
                hint = " You are ready — travel to the Bell Warden's Pit when you choose."
    elif loc == "The Bell Warden's Pit":
        if not flags.get("chapter_one_complete"):
            from .chapter_one_prep import vault_pit_risk_summary

            hint = " " + vault_pit_risk_summary(character)
        else:
            hint = " The chapter's toll is paid; the vault corridor remains open behind you."
    elif loc == "The Forgotten Crypt":
        if flags.get("echo_ward_complete") and not flags.get("crypt_relic_claimed"):
            hint = " The haunt is spent — only the vault descent or the river crossing still pull forward."
        elif flags.get("crypt_relic_claimed"):
            hint = " The relic is claimed — the vault or river routes can take you onward."
        elif flags.get("crypt_sarcophagus_inspected"):
            if flags.get("crypt_echo_shadow_spawned"):
                hint = (
                    " The open niche is still warded — study the relic again after the shadow's lash, "
                    "or press on toward the vault."
                )
            else:
                hint = (
                    " The open sarcophagus still hums with wards — study the echo shard carefully "
                    "before claiming it."
                )
        else:
            hint = " The sarcophagus still waits for a careful investigation."
    elif loc == "The Underground River":
        from .waterway_arc import river_crossing_complete
        from .silt_heart_echo import silt_heart_echo_eligible

        if silt_heart_echo_eligible(flags):
            hint = (
                " The silt-heart churns under the ferry stones — listen to the pulse; "
                "your Echo Ward outcome shapes whether memory, stealth, or steel settles it."
            )
        elif flags.get("silt_heart_echo_settled"):
            if flags.get("soft_ledger_silt_crossing_hush"):
                hint = (
                    " The crossing is still — Nib's Soft Ledger cut cooled with your hush; "
                    "the Goblin Market should feel it on the next honest potion price."
                )
            else:
                hint = (
                    " The silt-heart is still — Caldus and Nib both heard how your Echo rite "
                    "closed the ferry stones; shrine or market loose ends remain if you want them."
                )
        elif not flags.get(clue_flag(location_slug(loc))):
            hint = " Inspect the broken ferry chain before you trust the crossing."
        elif not river_crossing_complete(flags):
            hint = (
                " Secure the chain (Athletics), balance it (Acrobatics), "
                "or spend an Echo shard if you carry one."
            )
        else:
            hint = " The crossing is open — the Forgotten Crypt or corridor await."
    return base + hint


def exploration_discovery_message(
    character: CharacterState,
    *,
    kind: str,
) -> tuple[str, bool]:
    """Return journal line and whether a new persistent flag was set (kind: track|clue)."""
    location = LOCATIONS.get(character.location)
    if location is None:
        return "You find nothing new here.", False
    slug = location_slug(character.location)
    flags = character.quest_flags
    key = track_flag(slug) if kind == "track" else clue_flag(slug)
    text = location.track_discovery if kind == "track" else location.clue_discovery
    if flags.get(key):
        label = "tracks" if kind == "track" else "clue"
        return f"You already logged these {label} here; nothing new stands out.", False
    flags[key] = True
    if kind == "clue" and character.location == "The Goblin Market":
        flags["bell_market_rumor"] = True
        from app.campaign_facts import record_fact_for_quest_flag

        record_fact_for_quest_flag(character, key)
    if kind == "clue" and character.location == "The Whispering Cellar":
        flags["cellar_panel_marked"] = True
    if kind == "clue" and character.location == "The Vault of Echoes":
        from app.campaign_facts import record_fact_for_quest_flag

        record_fact_for_quest_flag(character, key)
    if kind == "clue" and character.location == "The Sunken Corridor":
        from app.campaign_facts import record_fact_for_quest_flag

        record_fact_for_quest_flag(character, key)
    if kind == "clue" and character.location == "The Bell Warden's Pit":
        # Wall carving survey teaches the same Chorus warning Sage researchers already know.
        flags["pit_toll_carving_studied"] = True
        flags["sage_vault_toll_lore"] = True
        from app.campaign_facts import record_fact_for_quest_flag

        record_fact_for_quest_flag(character, "pit_toll_carving_studied")
        record_fact_for_quest_flag(character, "sage_vault_toll_lore")
    if kind == "clue" and character.location == "The Forgotten Crypt":
        # Claw marks on the sarcophagus lid are the inspect — open study/claim OPTIONS.
        from app.campaign_facts import record_fact_for_quest_flag
        from app.engine.crypt_relic import FLAG_CLAIMED, FLAG_SARCOPHAGUS_INSPECTED

        record_fact_for_quest_flag(character, key)
        if flags.get("echo_ward_complete") and not flags.get(FLAG_CLAIMED):
            return (
                "New discovery: Bone dust swirls in a draft from deeper niches — "
                "the Echo Ward's brass is gone, and nothing here still offers a relic hunt.",
                True,
            )
        if not flags.get(FLAG_CLAIMED) and not flags.get(FLAG_SARCOPHAGUS_INSPECTED):
            flags[FLAG_SARCOPHAGUS_INSPECTED] = True
            record_fact_for_quest_flag(character, FLAG_SARCOPHAGUS_INSPECTED)
            return (
                f"New discovery: {text} "
                "An echo shard glows behind brittle wards — study them (History, Investigation, "
                "Arcana, Religion, or Detect Magic) before you claim it.",
                True,
            )
    if kind == "clue" and character.location == "The Bandit Camp":
        # Survey finding the bounty is the read — open Market confront / follow OPTIONS.
        from app.campaign_facts import record_fact_for_quest_flag

        record_fact_for_quest_flag(character, key)
        if not flags.get("bandit_bounty_read"):
            flags["bandit_bounty_read"] = True
            record_fact_for_quest_flag(character, "bandit_bounty_read")
            return (
                f"New discovery: {text} "
                "The notice names the Goblin Market as the fence — confront Nib there before it cools.",
                True,
            )
    if kind == "track" and character.location == "The Sunken Corridor":
        flags["shrine_trail_noted"] = True
        from app.campaign_facts import record_fact_for_quest_flag

        record_fact_for_quest_flag(character, key)
    return f"New discovery: {text}", True


_MARKET = "The Goblin Market"
_CRYPT = "The Forgotten Crypt"
_MARKET_JUNK_FLAG = "market_junk_handaxe"
_CRYPT_BIER_FLAG = "crypt_bier_spear"
_MARKET_JUNK_RE = re.compile(
    r"\b(?:junk|copper\s+scales|harampád\w*|harampad\w*|veteš\w*|vetes\w*)\b",
    re.IGNORECASE,
)
_CRYPT_BIER_RE = re.compile(
    r"\b(?:biers?|már(?:y|ách|ami)|mar(?:y|ach|ami)|pohřební\s+lože|pohrebni\s+loze)\b",
    re.IGNORECASE,
)


def try_chapter_spare_finds(character: CharacterState, action: str) -> TurnResult | None:
    """One junk handaxe behind the market stalls, one spear on a crypt bier.

    Each is once per character. They are spare gear, not shards, and they do not
    touch the Echo shard or the sarcophagus relic.
    """
    if character.in_combat or not action.strip():
        return None
    folded = _fold_action(action)
    if character.location == _MARKET and _MARKET_JUNK_RE.search(folded):
        return _take_spare_once(
            character,
            action,
            flag=_MARKET_JUNK_FLAG,
            label="handaxe",
            found="Behind the shuttered stalls, under a drift of copper scales, you find a handaxe. It is spare gear — dismantle it, or keep it.",
            again="You already took the junk handaxe from behind the stalls.",
        )
    if character.location == _CRYPT and _CRYPT_BIER_RE.search(folded):
        return _take_spare_once(
            character,
            action,
            flag=_CRYPT_BIER_FLAG,
            label="spear",
            found="A spear lies across a collapsed bier, left with the dead. It is spare gear — dismantle it, or keep it.",
            again="You already took the spear from the collapsed bier.",
        )
    return None


def _take_spare_once(
    character: CharacterState,
    action: str,
    *,
    flag: str,
    label: str,
    found: str,
    again: str,
) -> TurnResult:
    if character.quest_flags.get(flag):
        return TurnResult(action, [again], False, costs_adventure_mana=False)
    character.quest_flags[flag] = True
    if any(str(item).casefold().strip() == label for item in character.inventory):
        return TurnResult(action, [again], False, costs_adventure_mana=False)
    from .equipment import add_carried_item

    add_carried_item(character, label)
    return TurnResult(action, [found], True, costs_adventure_mana=False)


def try_focused_inspect(character: CharacterState, action: str) -> TurnResult | None:
    """Targeted inspect/listen that can surface clues without a fresh explore roll."""
    if character.in_combat:
        return None
    folded = _fold_action(action)
    if not _focused_inspect_allowed(character, folded):
        return None

    flags = character.quest_flags
    loc = character.location

    if loc == "The Shrine of the Forgotten" and "bowl" in folded:
        slug = location_slug(loc)
        key = clue_flag(slug)
        if flags.get(key):
            if flags.get(FLAG_GREEN_HAND_LORE):
                line = (
                    "The offering bowl is empty. The green hand brand on the fragment is already clear to you — "
                    "a Goblin Market fence mark tied to stolen shrine brass."
                )
            elif flags.get(FLAG_GREEN_HAND_SMUDGED):
                line = (
                    "The offering bowl is empty. The smudged map fragment remains as evidence — "
                    "ask Caldus to finish naming the green hand brand."
                )
            else:
                line = (
                    "The offering bowl is empty now; you logged the map fragment as shrine evidence. "
                    "Ask Caldus about the green hand, or study the mark yourself."
                )
            return TurnResult(
                action,
                [line],
                False,
                costs_adventure_mana=False,
            )
        flags[key] = True
        return TurnResult(
            action,
            [
                "New discovery: An offering bowl hides a map fragment marked with a green hand.",
                "Caldus might know what the green hand symbol means — or you can study the charcoal mark yourself.",
            ],
            True,
            costs_adventure_mana=False,
        )

    if loc == "The Sunken Corridor" and ("listen" in folded or "water" in folded or "mara" in folded):
        # Defer to waterway_arc.try_corridor_stalker for the explicit stalker challenge phrasing.
        stalker_cue = any(
            token in folded
            for token in (
                "stalker",
                "disturbance",
                "waterway stalker",
                "flooded stalker",
                "something follows",
                "pronásledovatel",
                "pronasledovatel",
            )
        )
        if stalker_cue:
            return None
        if flags.get("mara_warned") or flags.get("heard_waterway_danger"):
            from .waterway_arc import river_crossing_complete

            if river_crossing_complete(flags):
                line = (
                    "The waterway still murmurs, but the crossing below is already open to you."
                )
            elif flags.get(FLAG_RIVER_CHAIN_SLIPPED):
                line = (
                    "The current still tugs downstream toward the Underground River. "
                    "The ferry chain slipped once; it still needs a secure knot."
                )
            else:
                line = (
                    "The waterway still murmurs; Mara has already warned you what follows it. "
                    "Listen for the stalker here, or follow the current to the Underground River."
                )
            return TurnResult(action, [line], False, costs_adventure_mana=False)
        flags["mara_warned"] = True
        flags["heard_waterway_danger"] = True
        from app.campaign_facts import record_fact_for_quest_flag

        record_fact_for_quest_flag(character, "mara_warned")
        return TurnResult(
            action,
            [
                "New discovery: Something heavy sloshes against the stones downstream.",
                "Mara's warning rings true — danger follows the waterway toward the Underground River.",
            ],
            True,
            costs_adventure_mana=False,
        )

    if loc == "The Bandit Camp" and ("bounty" in folded or "notice" in folded or "poster" in folded):
        if flags.get("bandit_bounty_read"):
            if flags.get(FLAG_GREEN_HAND_LORE):
                line = (
                    "The singed bounty still shows the green hand fence brand — "
                    "the same mark you already read from the shrine map fragment."
                )
            else:
                line = (
                    "The bounty notice is singed — you already memorized the reward for stolen shrine goods."
                )
            return TurnResult(action, [line], False, costs_adventure_mana=False)
        flags["bandit_bounty_read"] = True
        from app.campaign_facts import record_fact_for_quest_flag

        record_fact_for_quest_flag(character, "bandit_bounty_read")
        lines = [
            "New discovery: A singed bounty notice offers gold for proof that bandits fenced shrine goods to the Goblin Market.",
        ]
        if flags.get(FLAG_GREEN_HAND_LORE):
            lines.append(
                "The green hand brand on the notice matches the shrine map fragment — "
                "pressing the captain with that mark should be easier."
            )
        else:
            lines.append(
                "Try sneaking past sentries, bluffing the captain, or fighting your way to evidence."
            )
        lines.append(
            "The bounty names the Goblin Market as the fence — confront Nib there before the notice cools."
        )
        return TurnResult(action, lines, True, costs_adventure_mana=False)

    if loc == "The Whispering Cellar" and any(
        token in folded
        for token in (
            "panel",
            "stone",
            "desku",
            "kamenn",
            "scratches",
            "škrab",
            "skrab",
            "škvír",
            "skvir",
            "crack",
            "brace",
            "podep",
            "support",
        )
    ):
        listen = any(
            token in folded
            for token in (
                "listen",
                "poslouch",
                "naslouch",
                "zaposlouch",
                "nastraž",
                "nastraz",
                "ucho",
                "uši",
                "ear to",
                "ear against",
                "ozýv",
                "ozyv",
            )
        )
        find_support = any(
            token in folded
            for token in (
                "brace",
                "support",
                "prop",
                "podep",
                "crowbar",
                "páčidl",
                "pacidl",
                "najdu něco",
                "find something",
                "find a tool",
                "search for a brace",
                "search for a prop",
            )
        )

        if flags.get("cellar_panel_opened"):
            if listen:
                return TurnResult(
                    action,
                    [
                        "Through the open gap you hear the damp corridor beyond — "
                        "water drips somewhere ahead, and air moves freely now.",
                    ],
                    False,
                    costs_adventure_mana=False,
                )
            return TurnResult(
                action,
                [
                    "The stone panel stands open — a narrow passage leads toward the sunken corridor.",
                ],
                False,
                costs_adventure_mana=False,
            )

        if find_support:
            from .cellar_passage import try_cellar_find_support

            support = try_cellar_find_support(character, action)
            if support is not None:
                return support

        if listen:
            marked = bool(flags.get("cellar_panel_marked"))
            if not marked:
                flags["cellar_panel_marked"] = True
            return TurnResult(
                action,
                [
                    "You press an ear to the crack. Beyond the stone: hollow space, "
                    "a faint draft, and distant dripping — a narrow passage, not a solid wall.",
                    (
                        "The panel itself is already marked by the scratches around its edge."
                        if marked
                        else "Scratches around the panel confirm this is the cellar's hidden passage."
                    ),
                ],
                not marked,
                costs_adventure_mana=False,
            )

        if flags.get("cellar_panel_marked"):
            return TurnResult(
                action,
                [
                    "Scratches ring a heavy stone panel set into the wall. "
                    "You could force it, work its hidden pins, or recall how the cellar tracks line up.",
                ],
                False,
                costs_adventure_mana=False,
            )
        flags["cellar_panel_marked"] = True
        return TurnResult(
            action,
            [
                "New discovery: Scratches around a stone panel mark the cellar's hidden passage.",
                "Try forcing the panel, working its mechanism, or studying the tracks you logged here.",
            ],
            True,
            costs_adventure_mana=False,
        )

    if loc == "The Sunken Corridor" and any(
        token in folded
        for token in (
            "brass",
            "token",
            "moon",
            "silt",
            "žeton",
            "zeton",
            "měsíc",
            "mesic",
        )
    ):
        slug = location_slug(loc)
        key = clue_flag(slug)
        if flags.get(key):
            return TurnResult(
                action,
                [
                    "The broken-moon brass token still lies logged in your notes — "
                    "Ask Mara what the mark means, or take it to Nib at the Goblin Market.",
                ],
                False,
                costs_adventure_mana=False,
            )
        flags[key] = True
        from app.campaign_facts import record_fact_for_quest_flag

        record_fact_for_quest_flag(character, key)
        location = LOCATIONS[loc]
        return TurnResult(
            action,
            [
                f"New discovery: {location.clue_discovery}",
                "The broken moon is a Goblin Market fence mark — Mara knows the stamp, "
                "and Nib will flinch if you press him with it.",
                "Ask Mara about the brass token, or follow the mark toward the Goblin Market.",
            ],
            True,
            costs_adventure_mana=False,
        )

    if loc == "The Sunken Corridor" and any(
        token in folded for token in ("track", "footprint", "stop", "stopy", "stoup")
    ):
        slug = location_slug(loc)
        key = track_flag(slug)
        if flags.get(key):
            return TurnResult(
                action,
                [
                    "Wet footprints still lead toward the pale light beneath the shrine doors.",
                ],
                False,
                costs_adventure_mana=False,
            )
        flags[key] = True
        flags["shrine_trail_noted"] = True
        from app.campaign_facts import record_fact_for_quest_flag

        record_fact_for_quest_flag(character, key)
        location = LOCATIONS[loc]
        return TurnResult(
            action,
            [
                f"New discovery: {location.track_discovery}",
                "Mara's lantern catches the same trail toward the shrine.",
                "Ask Mara about those wet footprints, or follow them under the shrine doors before they dry.",
            ],
            True,
            costs_adventure_mana=False,
        )

    if loc == "The Underground River" and any(
        token in folded for token in ("chain", "ferry", "řetěz", "retez", "převoz", "prevoz")
    ):
        slug = location_slug(loc)
        key = clue_flag(slug)
        if not flags.get(key):
            flags[key] = True
            location = LOCATIONS[loc]
            return TurnResult(
                action,
                [
                    f"New discovery: {location.clue_discovery}",
                    "You could secure the chain's far end or study where it was dragged into the dark.",
                ],
                True,
                costs_adventure_mana=False,
            )
        from .waterway_arc import river_crossing_complete

        if river_crossing_complete(flags):
            if flags.get(FLAG_RIVER_CHAIN_SECURED):
                line = "The ferry chain is lashed tight to the stones — the current tugs but cannot pull it free."
            elif flags.get("river_shard_parted"):
                line = "The water still remembers the Echo shard's silence — the crypt side stays reachable."
            else:
                line = "You already crossed these links — the crypt side remains open to you."
            return TurnResult(action, [line], False, costs_adventure_mana=False)
        return TurnResult(
            action,
            [
                "The broken chain vanishes into the black water. "
                "You could secure the far end (Athletics), carefully balance along it (Acrobatics), "
                "or — if you carry an Echo shard — resonate it to part the current.",
            ],
            False,
            costs_adventure_mana=False,
        )

    if loc == "The Goblin Market" and ("stall" in folded or "nib" in folded):
        discovery, is_new = exploration_discovery_message(character, kind="clue")
        lines = [discovery]
        from app.engine.economy_balance import (
            MARKET_BRASS_RUMOR_SURCHARGE_GP,
            healing_potion_price_gp,
            market_unsanctioned_rumor_heat_active,
        )

        if is_new:
            lines.append(
                "Speak with Caldus at the shrine before pressing Nib about theft — "
                "take the brass rumor to him for sanction."
            )
        if market_unsanctioned_rumor_heat_active(flags):
            price = healing_potion_price_gp(flags)
            lines.append(
                f"Nib smells unsanctioned brass gossip — healing potions are {price} gp "
                f"(+{MARKET_BRASS_RUMOR_SURCHARGE_GP} gp heat) until Caldus trusts the recovery."
            )
        return TurnResult(
            action,
            lines,
            is_new,
            costs_adventure_mana=False,
        )

    if loc == "The Vault of Echoes" and any(
        token in folded
        for token in (
            "key",
            "keyring",
            "key ring",
            "tag",
            "shrine tag",
            "stolen",
            "klíč",
            "klic",
            "štítek",
            "stitok",
            "visačk",
            "visack",
        )
    ):
        vault_tag = try_vault_shrine_tag(character, action)
        if vault_tag is not None:
            return vault_tag

    return None


FLAG_VAULT_SHRINE_TAG_STUDIED = "disc_clue_vault_of_echoes"


def try_vault_shrine_tag(character: CharacterState, action: str) -> TurnResult | None:
    """Study the vault key ring's shrine tag — 'return what was stolen' becomes living OPTIONS."""
    if character.location != "The Vault of Echoes":
        return None
    if character.in_combat:
        return None
    folded = _fold_action(action)
    if not any(
        token in folded
        for token in (
            "key",
            "keyring",
            "tag",
            "stolen",
            "klíč",
            "klic",
            "štítek",
            "stitok",
            "visačk",
            "visack",
            "return what",
        )
    ):
        return None
    if any(token in folded for token in ("ask", "talk", "speak", "zeptej", "promluv", "caldus", "mara", "nib")):
        return None
    if not any(
        token in folded
        for token in (
            "inspect",
            "study",
            "read",
            "examine",
            "prohl",
            "zkoum",
            "čti",
            "cti",
            "přeč",
            "prec",
        )
    ):
        # Allow chip text "inspect the rusted key ring" already covered; bare "key ring" via survey OK.
        if "key" not in folded and "tag" not in folded and "klíč" not in folded and "klic" not in folded:
            return None

    flags = character.quest_flags
    key = FLAG_VAULT_SHRINE_TAG_STUDIED
    if flags.get(key):
        lines = [
            "The rusted key ring still holds the shrine tag — return what was stolen. "
            "Take that charge to Caldus, or return the bell if you already carry it.",
        ]
        if flags.get("bell_acquired") or flags.get("bell_found"):
            if not flags.get("bell_quest_complete"):
                lines.append("You already hold shrine brass — return the bell at the shrine.")
        return TurnResult(action, lines, False, costs_adventure_mana=False)

    flags[key] = True
    from app.campaign_facts import record_fact_for_quest_flag

    record_fact_for_quest_flag(character, key)
    lines = [
        "New discovery: A rusted key ring holds a shrine tag that reads 'return what was stolen'.",
    ]
    if flags.get("bell_quest_complete"):
        lines.append(
            "You already returned the shrine brass — Caldus will still recognize this vault tag as proof."
        )
    elif flags.get("bell_acquired") or flags.get("bell_found"):
        lines.append(
            "You already carry the stolen shrine brass — take the tag's charge to Caldus and return the bell."
        )
    elif flags.get("bell_quest_accepted"):
        lines.append(
            "Ask Caldus at the shrine about this tag, or keep hunting the stolen brass the tag demands."
        )
    else:
        lines.append(
            "Take the shrine tag's charge to Caldus — he can sanction the recovery of what was stolen."
        )
    return TurnResult(action, lines, True, costs_adventure_mana=False)


def shrine_clue_logged(flags: dict) -> bool:
    return bool(flags.get(SHRINE_CLUE_FLAG) or flags.get(clue_flag(location_slug("The Shrine of the Forgotten"))))


def green_hand_action_intent(folded: str) -> str | None:
    """Return 'caldus', 'study', or None for green-hand map follow-ups."""
    handish = any(
        token in folded
        for token in (
            "green hand",
            "zelen",
            "map fragment",
            "fragment",
            "útržek",
            "utrzek",
            "mapa",
            "mapu",
            "značk",
            "znack",
            "brand",
            "pečet",
            "pecet",
        )
    )
    if not handish:
        return None
    if any(
        token in folded
        for token in (
            "caldus",
            "ask",
            "show",
            "tell",
            "talk",
            "zeptej",
            "ukaž",
            "ukaz",
            "předlož",
            "predloz",
        )
    ):
        return "caldus"
    if any(
        token in folded
        for token in (
            "study",
            "decipher",
            "decode",
            "examine",
            "inspect",
            "read",
            "recall",
            "history",
            "prostud",
            "rozlušt",
            "rozlust",
            "prozkoum",
            "přečt",
            "prect",
            "histor",
            "připomeň",
            "pripomen",
        )
    ):
        return "study"
    # Bare "green hand" / fragment at the shrine defaults to study.
    return "study"


def preferred_green_hand_study_action(character: CharacterState) -> str:
    """Chip text that rolls a skill the hero is trained for when Investigation is not."""
    skills = {str(s) for s in (character.skill_proficiencies or [])}
    if "Investigation" in skills:
        return "study the map fragment"
    if "History" in skills:
        return "recall the map fragment's history"
    if "Religion" in skills:
        return "study the map fragment's sacred mark"
    return "study the map fragment"


def _green_hand_study_skill(folded: str) -> str:
    if any(token in folded for token in ("history", "recall", "histor", "připomeň", "pripomen")):
        return "History"
    if any(token in folded for token in ("religion", "sacred", "ritual", "posvát", "posvat")):
        return "Religion"
    return "Investigation"


def preferred_green_hand_study_skill(character: CharacterState) -> str:
    return _green_hand_study_skill(_fold_action(preferred_green_hand_study_action(character)))


def grant_green_hand_lore(character: CharacterState) -> None:
    character.quest_flags[FLAG_GREEN_HAND_LORE] = True
    character.quest_flags.pop(FLAG_GREEN_HAND_SMUDGED, None)
    from app.campaign_facts import (
        FACT_GREEN_HAND_SMUDGED,
        fulfill_campaign_fact,
        record_fact_for_quest_flag,
    )

    fulfill_campaign_fact(character, FACT_GREEN_HAND_SMUDGED)
    record_fact_for_quest_flag(character, FLAG_GREEN_HAND_LORE)


def green_hand_lore_known_lines() -> list[str]:
    return [
        "You already know the green hand: a Goblin Market fence brand for stolen shrine brass. "
        "Take the brand to Nib's stalls — confront him before the mark cools — "
        "and use it before you confront the bandit captain if you still can.",
    ]


def resolve_caldus_green_hand_talk(character: CharacterState, action: str) -> TurnResult | None:
    """Caldus names the green hand brand once the shrine bowl clue is logged."""
    flags = character.quest_flags
    if character.location != "The Shrine of the Forgotten":
        return None
    if not shrine_clue_logged(flags):
        return None
    if flags.get(FLAG_GREEN_HAND_LORE):
        return TurnResult(action, green_hand_lore_known_lines(), False, costs_adventure_mana=False)
    was_smudged = bool(flags.get(FLAG_GREEN_HAND_SMUDGED))
    grant_green_hand_lore(character)
    smudge_note = (
        " He reconstructs the charcoal you smudged earlier and names the brand cleanly."
        if was_smudged
        else ""
    )
    return TurnResult(
        action,
        [
            f"Caldus turns the map fragment toward the altar light.{smudge_note}",
            "He names the green hand as a fence brand used through the Goblin Market for stolen shrine brass.",
            "Learn this before you confront the bandit captain — bluffing or intimidating them "
            "will come easier once, while talk still matters.",
        ],
        True,
        costs_adventure_mana=False,
    )


def try_green_hand_map_action(
    engine: GameEngine,
    character: CharacterState,
    action: str,
) -> TurnResult | None:
    """Post-bowl follow-up: ask Caldus or one Investigation study of the green hand brand."""
    if character.in_combat:
        return None
    if character.location != "The Shrine of the Forgotten":
        return None
    flags = character.quest_flags
    if not shrine_clue_logged(flags):
        return None
    folded = _fold_action(action)
    intent = green_hand_action_intent(folded)
    if intent is None:
        return None

    if intent == "caldus":
        return resolve_caldus_green_hand_talk(character, action)

    if flags.get(FLAG_GREEN_HAND_LORE):
        return TurnResult(
            action,
            green_hand_lore_known_lines(),
            False,
            costs_adventure_mana=False,
        )

    # One study attempt only — further charcoal work would just destroy evidence.
    if flags.get(FLAG_GREEN_HAND_SMUDGED):
        return TurnResult(
            action,
            [
                "The charcoal is already smeared from your first attempt — another study would ruin what remains.",
                "Ask Caldus about the green hand to finish identifying the fence brand.",
            ],
            False,
            costs_adventure_mana=False,
        )

    # Single study attempt — Investigation by default; History/Religion when the action asks.
    skill = _green_hand_study_skill(folded)
    check, success, lucky = engine.skill_check(
        character, skill, GREEN_HAND_INVESTIGATION_DC
    )
    if success:
        grant_green_hand_lore(character)
        return TurnResult(
            action,
            [
                f"{skill} check: {check.total} vs DC {GREEN_HAND_INVESTIGATION_DC} — success.{lucky}",
                "Under the charcoal you find the same green hand used to brand crates bound for the Goblin Market.",
                "The mark also smells faintly of camp smoke — bandits fence shrine goods under this brand. "
                "Use that knowledge before you confront their captain; talk will come easier once.",
            ],
            True,
            costs_adventure_mana=False,
        )

    flags[FLAG_GREEN_HAND_SMUDGED] = True
    from app.campaign_facts import record_fact_for_quest_flag

    record_fact_for_quest_flag(character, FLAG_GREEN_HAND_SMUDGED)
    return TurnResult(
        action,
        [
            f"{skill} check: {check.total} vs DC {GREEN_HAND_INVESTIGATION_DC} — failure.{lucky}",
            "Your thumb smears the charcoal. You only make out that the mark belongs somewhere in the market — "
            "not which stall forged it.",
            "Ask Caldus about the green hand to finish the reading — further study would only destroy the evidence.",
        ],
        True,
        costs_adventure_mana=False,
    )


def try_river_chain_secure(
    engine: GameEngine,
    character: CharacterState,
    action: str,
) -> TurnResult | None:
    """Athletics check to lash the broken ferry chain — no surprise combat on failure."""
    if character.in_combat or character.location != "The Underground River":
        return None
    folded = _fold_action(action)
    securing = any(
        token in folded
        for token in (
            "secure",
            "lash",
            "tie",
            "far end",
            "druh",
            "konec",
            "zajist",
            "připev",
            "pripev",
        )
    )
    if not securing:
        return None
    from .intent import keyword_family_refused

    if keyword_family_refused(folded, "secure"):
        return None
    flags = character.quest_flags
    slug = location_slug("The Underground River")
    if not flags.get(clue_flag(slug)):
        return None
    from .waterway_arc import river_crossing_complete

    if flags.get(FLAG_RIVER_CHAIN_SECURED):
        return TurnResult(
            action,
            ["The ferry chain is already secured to the stone."],
            False,
            costs_adventure_mana=False,
        )
    if river_crossing_complete(flags):
        return TurnResult(
            action,
            ["The crossing is already open; lashing the ferry again will not change it."],
            False,
            costs_adventure_mana=False,
        )
    from .cellar_passage import knows_guidance
    from .concentration import EFFECT_GUIDANCE, start_concentration

    wants_guidance = any(
        token in folded for token in ("guidance", "vedení", "vedeni", "boží vedení", "bozi vedeni")
    )
    if wants_guidance and not knows_guidance(character):
        return TurnResult(action, ["You do not know Guidance — try crossing without the spell or use another approach."], False, costs_adventure_mana=False)

    guided_attempt = wants_guidance or character.concentration_effect == EFFECT_GUIDANCE
    guidance_retry_available = (
        bool(flags.get(FLAG_RIVER_CHAIN_SLIPPED))
        and knows_guidance(character)
        and not guided_attempt
        and not flags.get(FLAG_RIVER_CHAIN_GUIDANCE_RETRY_USED)
    )
    if flags.get(FLAG_RIVER_CHAIN_SLIPPED) and (
        flags.get(FLAG_RIVER_CHAIN_GUIDANCE_RETRY_USED) or not guided_attempt
    ):
        if guidance_retry_available:
            message = (
                "Another unassisted Athletics attempt will not hold the chain. "
                "Use Guidance once, balance across at 1d6 risk, or use an Echo shard if you carry one."
            )
        else:
            message = (
                "The Athletics approach is spent. Balance across at 1d6 risk "
                "or use an Echo shard if you carry one."
            )
        return TurnResult(action, [message], False, costs_adventure_mana=False)

    guidance_prelude: list[str] = []
    if wants_guidance:
        # Cast Guidance first so skill_check spends the existing cantrip die on this Athletics check.
        guidance_roll = engine.roll("1d4", 0).total
        guidance_prelude = start_concentration(
            character,
            spell_name="Guidance",
            effect=EFFECT_GUIDANCE,
            bless_roll=guidance_roll,
        )

    if guided_attempt:
        flags[FLAG_RIVER_CHAIN_GUIDANCE_RETRY_USED] = True

    from app.campaign_facts import record_fact_for_quest_flag
    from .waterway_arc import river_approach_dc

    river_dc = river_approach_dc(flags, RIVER_CHAIN_ATHLETICS_DC)
    hermit_note = (
        " (hermit insight — the broken chain's telltale grip)"
        if flags.get("hermit_river_revelation")
        else ""
    )
    pier_note = (
        " (Mara's pilgrim pier tip — low chalk grip)"
        if flags.get("mara_pilgrim_pier_tip")
        else ""
    )
    roll, success, detail = engine.skill_check(character, "Athletics", river_dc)
    if success:
        flags[FLAG_RIVER_CHAIN_SECURED] = True
        record_fact_for_quest_flag(character, FLAG_RIVER_CHAIN_SECURED)
        return TurnResult(
            action,
            [
                *guidance_prelude,
                f"Athletics check {roll.total} vs DC {river_dc} — success.{detail}{hermit_note}{pier_note}",
                "You lash the chain to a cracked pillar. The current still whispers, but the ferry line holds.",
                "The secured crossing opens a safer path toward the Forgotten Crypt — Mara will want to hear this.",
            ],
            True,
            costs_adventure_mana=False,
        )
    first_slip = not flags.get(FLAG_RIVER_CHAIN_SLIPPED)
    if first_slip:
        flags[FLAG_RIVER_CHAIN_SLIPPED] = True
        record_fact_for_quest_flag(character, FLAG_RIVER_CHAIN_SLIPPED)
    guided_retry_remaining = (
        knows_guidance(character)
        and not guided_attempt
        and not flags.get(FLAG_RIVER_CHAIN_GUIDANCE_RETRY_USED)
    )
    if guided_retry_remaining:
        recovery = (
            "The chain is still loose. One Athletics retry with Guidance remains; a miss spends that approach. "
            "Balance across at 1d6 risk or use an Echo shard if you carry one. Mara will remember the setback."
        )
    else:
        recovery = (
            "The chain is still loose. This Athletics approach is spent. "
            "Balance across at 1d6 risk or use an Echo shard if you carry one. Mara will remember the setback."
        )
    return TurnResult(
        action,
        [
            *guidance_prelude,
            f"Athletics check {roll.total} vs DC {river_dc} — failure.{detail}{hermit_note}",
            "Your knot slips in the wet dark. You pull back soaked and shaken — the chain is still loose in the current.",
            recovery,
        ],
        first_slip or guided_attempt,
        costs_adventure_mana=False,
    )


FLAG_BOUNTY_PRESSED = "bandit_bounty_pressed_on_nib"
FLAG_BRASS_MOON_PRESSED = "corridor_brass_moon_pressed_on_nib"
FLAG_CORRIDOR_BRASS_CLUE = "disc_clue_sunken_corridor"
FLAG_GREEN_HAND_PRESSED = "green_hand_pressed_on_nib"


def try_press_brass_moon_token(character: CharacterState, action: str) -> TurnResult | None:
    """Confront Nib with the corridor broken-moon brass token — living OPTIONS after silt inspect."""
    folded = _fold_action(action)
    if not any(
        token in folded
        for token in (
            "brass",
            "token",
            "moon",
            "žeton",
            "zeton",
            "měsíc",
            "mesic",
            "broken moon",
        )
    ):
        return None
    if not any(
        token in folded
        for token in (
            "confront",
            "press",
            "show",
            "ask nib",
            "ask him",
            "confront nib",
            "press nib",
            "ukáž",
            "ukaz",
            "konfront",
            "zeptej",
            "zmíň",
            "zmin",
        )
    ) and "broken moon" not in folded and "brass token" not in folded:
        if "nib" not in folded:
            return None

    if character.location != "The Goblin Market":
        if "nib" in folded or "brass" in folded or "token" in folded or "moon" in folded:
            return TurnResult(
                action,
                ["Nib and his stall are at the Goblin Market — take the broken-moon token there."],
                False,
                costs_adventure_mana=False,
            )
        return None

    flags = character.quest_flags
    if not flags.get(FLAG_CORRIDOR_BRASS_CLUE):
        return TurnResult(
            action,
            [
                "Nib shrugs — you have not logged the broken-moon brass token from the corridor silt yet."
            ],
            False,
            costs_adventure_mana=False,
        )
    if flags.get(FLAG_BRASS_MOON_PRESSED):
        return TurnResult(
            action,
            [
                "Nib already admitted the broken-moon stamp marks his fence route. "
                "The rumor still cools his greeting."
            ],
            False,
            costs_adventure_mana=False,
        )

    flags[FLAG_BRASS_MOON_PRESSED] = True
    from app.campaign_facts import record_fact_for_quest_flag

    record_fact_for_quest_flag(character, FLAG_BRASS_MOON_PRESSED)
    if not flags.get("bell_market_rumor"):
        flags["bell_market_rumor"] = True

    lines = [
        "You set the broken-moon brass token on Nib's counter. He goes pale.",
        "Nib admits the stamp marks shrine brass that moves through Goblin Market hands.",
    ]
    if flags.get("bell_quest_accepted") and not flags.get("bell_acquired") and not flags.get("bell_found"):
        lines.append(
            "He still won't hand over the shrine bell, but the rumor is hot — ask him about the shrine bell next."
        )
    elif not flags.get("bell_quest_accepted"):
        lines.append(
            "Without Caldus's sanction he still won't name the bell thief — but the fence admission sticks."
        )
    return TurnResult(action, lines, True, costs_adventure_mana=False)


def try_press_green_hand_brand(character: CharacterState, action: str) -> TurnResult | None:
    """Confront Nib with the shrine green-hand fence brand — living OPTIONS after Caldus/study."""
    folded = _fold_action(action)
    if not any(
        token in folded
        for token in (
            "green hand",
            "green-hand",
            "zelenou ruk",
            "zelena ruk",
            "zelená ruk",
            "brand",
            "fence brand",
            "znack",
            "značk",
        )
    ):
        return None
    if not any(
        token in folded
        for token in (
            "confront",
            "press",
            "show",
            "ask nib",
            "ask him",
            "confront nib",
            "press nib",
            "ukáž",
            "ukaz",
            "konfront",
            "zeptej",
            "zmíň",
            "zmin",
        )
    ) and "green hand brand" not in folded and "fence brand" not in folded:
        if "nib" not in folded:
            return None

    if character.location != "The Goblin Market":
        if "nib" in folded or "green hand" in folded or "brand" in folded:
            return TurnResult(
                action,
                ["Nib and his stall are at the Goblin Market — take the green hand brand there."],
                False,
                costs_adventure_mana=False,
            )
        return None

    flags = character.quest_flags
    if not flags.get(FLAG_GREEN_HAND_LORE):
        return TurnResult(
            action,
            [
                "Nib shrugs at empty accusations — you have not learned the green hand fence brand yet."
            ],
            False,
            costs_adventure_mana=False,
        )
    if flags.get(FLAG_GREEN_HAND_PRESSED):
        return TurnResult(
            action,
            [
                "Nib already admitted the green hand brands crates bound for his stalls. "
                "The rumor still cools his greeting."
            ],
            False,
            costs_adventure_mana=False,
        )

    flags[FLAG_GREEN_HAND_PRESSED] = True
    from app.campaign_facts import record_fact_for_quest_flag

    record_fact_for_quest_flag(character, FLAG_GREEN_HAND_PRESSED)
    if not flags.get("bell_market_rumor"):
        flags["bell_market_rumor"] = True

    lines = [
        "You set the green hand brand against Nib's counter. He goes pale.",
        "Nib admits the mark brands crates of stolen shrine brass bound for Goblin Market hands.",
    ]
    if flags.get("bell_quest_accepted") and not flags.get("bell_acquired") and not flags.get("bell_found"):
        lines.append(
            "He still won't hand over the shrine bell, but the rumor is hot — ask him about the shrine bell next."
        )
    elif not flags.get("bell_quest_accepted"):
        lines.append(
            "Without Caldus's sanction he still won't name the bell thief — but the fence admission sticks."
        )
    else:
        lines.append("The fence admission sticks even with the bell affair closed.")
    return TurnResult(action, lines, True, costs_adventure_mana=False)


def try_press_camp_bounty(character: CharacterState, action: str) -> TurnResult | None:
    """Confront Nib with the Bandit Camp bounty notice — living OPTIONS after environment inspect."""
    folded = _fold_action(action)
    if not any(
        token in folded
        for token in (
            "bounty",
            "odměn",
            "odmen",
            "notice",
            "plakát",
            "plakat",
            "fence",
            "překup",
            "prekup",
        )
    ):
        return None
    if not any(
        token in folded
        for token in (
            "confront",
            "press",
            "show",
            "ask nib",
            "ask him",
            "confront nib",
            "press nib",
            "ukáž",
            "ukaz",
            "konfront",
            "zeptej",
            "zmíň",
            "zmin",
        )
    ) and "camp bounty" not in folded and "bounty notice" not in folded:
        # Require Nib/confront wording, or the catalog phrase.
        if "nib" not in folded:
            return None

    if character.location != "The Goblin Market":
        if "nib" in folded or "bounty" in folded:
            return TurnResult(
                action,
                ["Nib and his stall are at the Goblin Market — take the bounty lead there."],
                False,
                costs_adventure_mana=False,
            )
        return None

    flags = character.quest_flags
    if not flags.get("bandit_bounty_read"):
        return TurnResult(
            action,
            [
                "Nib shrugs at empty accusations — you have not read the Bandit Camp bounty notice yet."
            ],
            False,
            costs_adventure_mana=False,
        )
    if flags.get(FLAG_BOUNTY_PRESSED):
        return TurnResult(
            action,
            [
                "Nib already admitted the camp bounty names his stalls as a shrine-goods fence. "
                "The rumor still cools his greeting."
            ],
            False,
            costs_adventure_mana=False,
        )

    flags[FLAG_BOUNTY_PRESSED] = True
    from app.campaign_facts import record_fact_for_quest_flag

    record_fact_for_quest_flag(character, FLAG_BOUNTY_PRESSED)
    # Soft living lead into the bell ask without auto-granting the bell.
    if not flags.get("bell_market_rumor"):
        flags["bell_market_rumor"] = True

    lines = [
        "You slam the singed bounty wording onto Nib's counter. He goes pale.",
        "Nib admits shrine brass moves through Goblin Market hands — the notice names his fence route.",
    ]
    if flags.get("bell_quest_accepted") and not flags.get("bell_acquired") and not flags.get("bell_found"):
        lines.append(
            "He still won't hand over the shrine bell, but the rumor is hot — ask him about the shrine bell next."
        )
    elif not flags.get("bell_quest_accepted"):
        lines.append(
            "Without Caldus's sanction he still won't name the bell thief — but the fence admission sticks."
        )
    else:
        lines.append("The fence admission sticks even with the bell affair closed.")
    return TurnResult(action, lines, True, costs_adventure_mana=False)


FLAG_ANSWERING_ECHO_STUDIED = "corridor_answering_echo_studied"


def try_corridor_answering_echo(character: CharacterState, action: str) -> TurnResult | None:
    """Study answering vault-chain scrapes in the corridor — abandon guilt becomes living OPTIONS."""
    folded = _fold_action(action)
    if character.location != "The Sunken Corridor":
        return None
    if not any(
        token in folded
        for token in (
            "answering",
            "scrap",
            "chain",
            "řetěz",
            "retez",
            "skříp",
            "skrip",
            "ozvěn",
            "ozven",
        )
    ):
        return None
    # Avoid stealing river ferry-chain inspect wording when the player is not naming the echo.
    if "ferry" in folded or "převoz" in folded or "prevoz" in folded:
        return None
    # Do not steal Mara/Nib talk about answering chains — inspect verbs only.
    if any(
        token in folded
        for token in ("ask", "talk", "speak", "zeptej", "promluv", "mara", "nib", "caldus")
    ):
        return None
    if not any(
        token in folded
        for token in (
            "inspect",
            "study",
            "listen",
            "hear",
            "prohl",
            "poslou",
            "slyš",
            "slys",
            "zkoum",
        )
    ):
        return None

    flags = character.quest_flags
    if not flags.get("mc_abandoned_prisoner"):
        return TurnResult(
            action,
            [
                "The flooded corridor is quiet — no answering chain scrapes pull from the Vault."
            ],
            False,
            costs_adventure_mana=False,
        )
    if flags.get(FLAG_ANSWERING_ECHO_STUDIED):
        return TurnResult(
            action,
            [
                "The answering scrapes still rise when the bells stir — you already logged that guilt. "
                "Return to the Vault, ask Mara, or face Nib's abandon heat."
            ],
            False,
            costs_adventure_mana=False,
        )

    flags[FLAG_ANSWERING_ECHO_STUDIED] = True
    from app.campaign_facts import record_fact_for_quest_flag
    from app.engine.economy_balance import (
        VAULT_ABANDON_HEAT_SURCHARGE_GP,
        healing_potion_price_gp,
        vault_abandon_heat_active,
    )

    record_fact_for_quest_flag(character, FLAG_ANSWERING_ECHO_STUDIED)
    lines = [
        "New discovery: Answering chain scrapes rise from the Vault when the bells stir — "
        "the prisoner you left still listens through the flooded stone.",
        "Ask Mara about those answering chains, return toward the Vault, or face Nib's abandon heat at the Market.",
    ]
    if vault_abandon_heat_active(flags):
        price = healing_potion_price_gp(flags)
        lines.append(
            f"Nib already charges for those scrapes — healing potions are {price} gp "
            f"(+{VAULT_ABANDON_HEAT_SURCHARGE_GP} gp heat) until the chapter ends."
        )
    return TurnResult(action, lines, True, costs_adventure_mana=False)


FLAG_PIT_RIM_STUDIED = "pit_rim_captive_echo_studied"


def try_pit_rim_captive_echo(character: CharacterState, action: str) -> TurnResult | None:
    """Pit rim chalk/chains were inspectable furniture with no lead — log last prep before the Warden."""
    if character.location != "The Bell Warden's Pit":
        return None
    if character.in_combat:
        return None
    folded = _fold_action(action)
    if any(token in folded for token in ("ask", "talk", "speak", "zeptej", "promluv", "mara", "nib", "caldus")):
        return None
    chalkish = any(
        token in folded
        for token in ("chalk", "rim", "scribe", "manacle", "kříd", "krid", "okraj", "písař", "pisar")
    )
    chainish = any(
        token in folded
        for token in (
            "answering",
            "chain",
            "scrap",
            "řetěz",
            "retez",
            "skříp",
            "skrip",
        )
    )
    if not chalkish and not chainish:
        return None
    if not any(
        token in folded
        for token in (
            "inspect",
            "study",
            "listen",
            "hear",
            "read",
            "prohl",
            "poslou",
            "zkoum",
            "slyš",
            "slys",
        )
    ):
        return None

    flags = character.quest_flags
    if not flags.get("vault_unlocked") or flags.get("chapter_one_complete"):
        return None

    from app.campaign_facts import record_fact_for_quest_flag
    from app.engine.chapter_one_prep import chorus_prep_active, vault_pit_risk_summary
    from app.engine.combat_effects import VAULT_GUILT_HAZARD_FLAG

    if flags.get("mc_freed_prisoner") and chalkish:
        if flags.get(FLAG_PIT_RIM_STUDIED):
            return TurnResult(
                action,
                [
                    "Chalk scrapes still mark the pit rim where the freed scribe fled. "
                    + vault_pit_risk_summary(character),
                ],
                False,
                costs_adventure_mana=False,
            )
        flags[FLAG_PIT_RIM_STUDIED] = True
        record_fact_for_quest_flag(character, FLAG_PIT_RIM_STUDIED)
        lines = [
            "New discovery: Chalk scrapes and a snapped manacle link mark where the freed vault scribe "
            "fled the rim — the Warden's bells still hunt a voice that is already gone.",
        ]
        if chorus_prep_active(flags):
            lines.append(
                "Your Bell Chorus tip still holds — Face the Bell Warden while that softer first save lasts."
            )
        elif flags.get("mc_freed_prisoner_noisy"):
            lines.append(
                "The noisy free left the Warden's round-one reaction intact — Face the Bell Warden carefully, "
                "or return to the Vault only if chalk study still waits."
            )
        else:
            lines.append(
                "Face the Bell Warden when ready — or return to the Vault if scribe chalk still waits unread."
            )
        return TurnResult(action, lines, True, costs_adventure_mana=False)

    if flags.get("mc_abandoned_prisoner") and chainish:
        if flags.get(FLAG_PIT_RIM_STUDIED):
            return TurnResult(
                action,
                [
                    "Answering chains still answer each toll from the vault behind you. "
                    + vault_pit_risk_summary(character),
                ],
                False,
                costs_adventure_mana=False,
            )
        flags[FLAG_PIT_RIM_STUDIED] = True
        record_fact_for_quest_flag(character, FLAG_PIT_RIM_STUDIED)
        lines = [
            "New discovery: An answering chain scrape answers each toll from the vault behind you — "
            "the prisoner you left still hears every bell.",
        ]
        if flags.get(VAULT_GUILT_HAZARD_FLAG) or flags.get("mc_abandoned_prisoner"):
            lines.append(
                "Guilt still hardens the stone — Face the Bell Warden knowing the next falling-stone "
                "save is harder, or return to the Vault only if unfinished prep remains."
            )
        else:
            lines.append("Face the Bell Warden when you choose — the answering scrapes will not quiet.")
        return TurnResult(action, lines, True, costs_adventure_mana=False)

    return None


FLAG_PIT_TOLL_CARVING = "pit_toll_carving_studied"
FLAG_WARDEN_TOLL_LORE = "sage_vault_toll_lore"


def try_pit_toll_carving(character: CharacterState, action: str) -> TurnResult | None:
    """Pit wall carving 'Warden keeps tolls' — place teaches Bell Chorus Wisdom warning + prep OPTIONS."""
    if character.location != "The Bell Warden's Pit":
        return None
    if character.in_combat:
        return None
    folded = _fold_action(action)
    if any(token in folded for token in ("ask", "talk", "speak", "zeptej", "promluv", "mara", "nib", "caldus")):
        return None
    carvingish = any(
        token in folded
        for token in (
            "toll",
            "carving",
            "carved",
            "wall",
            "inscription",
            "death",
            "mýt",
            "myt",
            "rytin",
            "nápis",
            "napis",
            "zeď",
            "zed",
        )
    )
    if not carvingish:
        return None
    if not any(
        token in folded
        for token in (
            "inspect",
            "study",
            "read",
            "examine",
            "prohl",
            "zkoum",
            "čti",
            "cti",
            "studuj",
        )
    ):
        return None

    flags = character.quest_flags
    if not flags.get("vault_unlocked") or flags.get("chapter_one_complete"):
        return None

    from app.campaign_facts import record_fact_for_quest_flag
    from app.engine.chapter_one_prep import vault_pit_risk_summary

    slug = location_slug(character.location)
    clue_key = clue_flag(slug)

    if flags.get(FLAG_PIT_TOLL_CARVING) and flags.get(FLAG_WARDEN_TOLL_LORE):
        return TurnResult(
            action,
            [
                "The carving still reads: 'The Warden keeps tolls even in death.' "
                + vault_pit_risk_summary(character),
            ],
            False,
            costs_adventure_mana=False,
        )

    flags[FLAG_PIT_TOLL_CARVING] = True
    flags[FLAG_WARDEN_TOLL_LORE] = True
    flags[clue_key] = True
    record_fact_for_quest_flag(character, FLAG_PIT_TOLL_CARVING)
    record_fact_for_quest_flag(character, FLAG_WARDEN_TOLL_LORE)

    summary = vault_pit_risk_summary(character)
    lines = [
        "New discovery: Carved into the wall: 'The Warden keeps tolls even in death.'",
        "The stone names the Bell Chorus — when the Warden's bells ring in unison at half strength, "
        "a Wisdom save decides whether the echo dazes you.",
        summary,
    ]
    if "Still optional" in summary:
        lines.append(
            "Return to the Vault for unfinished prep, or Face the Bell Warden with the toll lore already in mind."
        )
    else:
        lines.append("Face the Bell Warden when ready — the toll carving has already warned you of the Chorus.")
    return TurnResult(action, lines, True, costs_adventure_mana=False)

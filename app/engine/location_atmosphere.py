"""State-aware arrival atmosphere for Chapter One locations.

Static ``Location.arrival_beat`` remains the first-visit baseline catalog line.
When quest state changes the place, the player should hear and see that — on
return travel and in ScenePackage facts — without inventing mechanical outcomes.
"""

from __future__ import annotations

from .srd_chapter_one_facts import (
    BANDIT_SHRINE_EVIDENCE_FLAG,
    CHAPTER_ONE_BANDIT_CAMP_LOCATION,
    FLAG_BANDIT_SOCIAL_CHALLENGE_DONE,
    FLAG_BANDIT_STEALTH_CHALLENGE_DONE,
)
from .locations import LOCATIONS
from .models import CharacterState

BANDIT_CAMP = CHAPTER_ONE_BANDIT_CAMP_LOCATION
SHRINE = "The Shrine of the Forgotten"
MARKET = "The Goblin Market"
PIT = "The Bell Warden's Pit"
CELLAR = "The Whispering Cellar"
CORRIDOR = "The Sunken Corridor"
VAULT = "The Vault of Echoes"
CRYPT = "The Forgotten Crypt"
RIVER = "The Underground River"
LANDING = "The Moonbroken Landing"
SOFT_LEDGER = "The Soft Ledger Cut"
BRASS_YARD = "The North Brass Yard"
WHARF = "The Broken Moon Wharf"


def location_arrival_atmosphere(character: CharacterState) -> str:
    """Best single atmosphere line for the hero's current location and quest state."""
    location = character.location
    catalog = LOCATIONS.get(location)
    baseline = catalog.arrival_beat if catalog else ""
    flags = character.quest_flags

    if location == BANDIT_CAMP:
        if flags.get("chapter_one_complete"):
            if flags.get("mc_helped_bandit"):
                return (
                    "Ash cools in abandoned cookfires. The runner you spared is long gone — "
                    "only the empty drill-yard remembers that mercy after the Bell Warden fell."
                )
            if flags.get("mc_refused_bandit"):
                return (
                    "Ash cools where hard justice left a colder camp. The corner that held a wounded "
                    "runner stays empty under the quiet after the Vault."
                )
            if flags.get(BANDIT_SHRINE_EVIDENCE_FLAG):
                return (
                    "Cookfires are dead. The ledger is gone from this yard — the market and shrine "
                    "already felt that theft, and the Warden's silence seals the chapter."
                )
            return (
                "The bandit yard is quiet under the chapter's end. Wind picks at cold ash where "
                "drills once rattled."
            )
        if flags.get(BANDIT_SHRINE_EVIDENCE_FLAG):
            if not flags.get("bandit_captain_stash_looted"):
                return (
                    "Cookfires smolder untended. The captain's drill-yard is empty — "
                    "a false-bottom cot still waits if you returned for the abandoned stash."
                )
            return (
                "Cookfires smolder untended. The captain's drill-yard is empty — "
                "whoever held the shrine ledger is gone, and the camp knows it."
            )
        if flags.get("bandit_camp_alerted"):
            return (
                "Sentries pace with drawn steel. Rough laughter has thinned — "
                "the camp knows an outsider slipped through."
            )
        if flags.get(FLAG_BANDIT_STEALTH_CHALLENGE_DONE) and flags.get(
            FLAG_BANDIT_SOCIAL_CHALLENGE_DONE
        ):
            return (
                "The captain's tent is still watched. Soft approaches already failed — "
                "steel may be the only way left to the shrine goods ledger."
            )
        return baseline

    if location == SHRINE:
        if flags.get("echo_ward_complete"):
            if flags.get("echo_ward_bound"):
                return (
                    "Caldus keeps the returned bell near the altar — a faint brass hum still warns "
                    "pilgrims that shrine metal must not be fenced. He heard you bound the Echo Ward."
                )
            if flags.get("echo_ward_silenced"):
                return (
                    "Caldus tends the shrine in a silence that unsettles him — the Echo Ward went dark "
                    "in the crypt, and he will not pretend the missing warning costs nothing."
                )
            if flags.get("echo_ward_fought"):
                return (
                    "Caldus rubs a nick on the returned bell — he heard you ended the Echo Ward in steel. "
                    "Pilgrims are safe, but the warning died with the haunt."
                )
        if flags.get("green_hand_campaign_complete"):
            if flags.get("green_hand_lasting_steel_heat"):
                return (
                    "Caldus tends the shrine with a hard eye — he closed the Green Hand war counting your steel, "
                    "and Nib's heat still shadows pilgrim purses."
                )
            if flags.get("green_hand_lasting_quiet_favor"):
                return (
                    "Caldus keeps the returned bell steady — he named you a quiet hand after the brass war closed, "
                    "and the shrine favors word and coin over blood."
                )
            if flags.get("green_hand_lasting_mixed_standing"):
                return (
                    "Caldus weighs a mixed ledger by the altar — the Green Hand campaign is closed, "
                    "yet the market stays wary of your road."
                )
            return (
                "The shrine feels settled after Caldus closed the Green Hand brass war — "
                "false tolls and fenced shrine metal are done."
            )
        if flags.get("green_hand_coda_ready"):
            return (
                "Caldus waits by the cracked altar — the brass road from landing to river is broken, "
                "and he will close the Green Hand war when you report."
            )
        if flags.get("river_brass_scavenge_complete"):
            if flags.get("river_brass_scavenge_fought"):
                return (
                    "Caldus keeps the returned bell steady, yet river mud still ghosts the shrine steps — "
                    "steel ended Green Hand scavengers in the silt below."
                )
            if flags.get("river_brass_scavenge_recovered"):
                return (
                    "Caldus sorts silt-stained seals by the altar — he heard you hauled river-crate proof "
                    "from the Underground River without another pier brawl."
                )
            if flags.get("river_brass_scavenge_paid") or flags.get("river_brass_scavenge_deal"):
                return (
                    "Caldus tends the shrine in a calmer hush — word reached him the river scavengers "
                    "left their Green Hand crate for coin or bargain, not blood."
                )
            return (
                "The shrine air feels lighter — Caldus heard the Underground River silt no longer carries "
                "Green Hand brass in the current."
            )
        if flags.get("broken_moon_wharf_complete"):
            if flags.get("broken_moon_sera_defeated"):
                return (
                    "Caldus listens past the quiet bell — dock steel at the broken-moon pier still echoes "
                    "in pilgrim whispers."
                )
            if flags.get("broken_moon_sera_exposed"):
                return (
                    "Caldus weighs copied broken-moon seals by the altar — the last pier crate closed "
                    "before bandit runners chased the brass inland."
                )
            return (
                "Caldus tends the shrine knowing the Broken Moon Wharf went dark — "
                "the north brass road broke at the pier before the river mud stirred."
            )
        if flags.get("caldus_warden_victory_reported"):
            return (
                "The shrine feels settled. Caldus tends the returned bell, listening past the quiet "
                "for a deeper pulse that has not yet named itself."
            )
        if flags.get("chapter_one_complete"):
            return (
                "The shrine feels settled, yet Caldus watches the door — "
                "he still waits to hear how the Bell Warden fell."
            )
        if flags.get("bell_quest_complete"):
            return (
                "The shrine feels steadier with its brass returned; "
                "Caldus keeps a quieter vigil by the altar."
            )
        if flags.get("bell_quest_accepted"):
            return (
                "Caldus waits by the cracked altar, listening for news of the stolen shrine bell."
            )
        return baseline

    if location == MARKET:
        if flags.get("echo_ward_bound"):
            return (
                "Nib's stall still glitters, but pilgrims whisper about a warning charm — "
                "he heard you bound the crypt haunt and sends shrine brass talk back to Caldus."
            )
        if flags.get("echo_ward_silenced"):
            return (
                "Nib pretends not to listen, yet his claws still — "
                "market gossip says the crypt went mute, and muted brass dust is not his price chalk."
            )
        if flags.get("echo_ward_fought"):
            return (
                "Nib's stall still glitters, but scavengers whisper — "
                "you scraped muted brass from a haunt you broke in steel, not rite."
            )
        if flags.get("green_hand_campaign_complete"):
            if flags.get("green_hand_lasting_steel_heat"):
                return (
                    "Nib's claws tighten on his counter — Caldus closed the brass war counting your steel, "
                    "and Green Hand heat still warms every potion price chalk."
                )
            if flags.get("green_hand_lasting_quiet_favor"):
                return (
                    "Nib sells charms under a softer hush — Caldus named you a quiet hand, "
                    "and shrine favor cools his potion surcharges for now."
                )
            if flags.get("green_hand_lasting_mixed_standing"):
                return (
                    "Nib mutters over mixed Green Hand gossip — the campaign closed at the shrine, "
                    "but his stall still measures quiet against steel on your road."
                )
            return (
                "Market noise thins when shrine brass talk dies — Nib heard Caldus closed the Green Hand war."
            )
        if flags.get("green_hand_coda_ready"):
            return (
                "Nib keeps glancing toward the shrine road — word says Caldus waits to close the Green Hand brass war."
            )
        if flags.get("river_brass_scavenge_complete"):
            if flags.get("river_brass_scavenge_fought"):
                return (
                    "Nib's stall still glitters, but wet-boot gossip says steel took the river silt scavengers — "
                    "Green Hand crate dust still warms his price chalk."
                )
            if flags.get("river_brass_scavenge_paid") or flags.get("river_brass_scavenge_deal"):
                return (
                    "Nib minds his charms while travelers mutter — coin or bargain cleared the river brass crate, "
                    "and fences breathe easier for a day."
                )
            return (
                "Market noise thins when river mud tracks in — Nib heard the Underground River silt went quiet."
            )
        if flags.get("broken_moon_wharf_complete"):
            if flags.get("broken_moon_sera_defeated"):
                return (
                    "Nib's claws tighten on his counter — pier steel at the broken moon still heats every "
                    "shrine-brass rumor."
                )
            return (
                "Nib sells charms under pier gossip — the Broken Moon Wharf crate closed, and broken-moon brass "
                "stopped walking his fences."
            )
        if flags.get("chapter_one_complete"):
            if flags.get("nib_ledger_bargain_gold"):
                return (
                    "Nib's stall still glitters, but he flinches when you approach — "
                    "hush gold from the ledger silence still cools the counter."
                )
            if flags.get("nib_ledger_bargain_resolved"):
                return (
                    "Market noise goes on. Nib sells charms under the quiet after the Vault, "
                    "still measuring you for the ledger bargain he closed."
                )
            if flags.get("caldus_warden_victory_reported"):
                return (
                    "Market noise goes on; Nib hawks charms under the quiet after Caldus "
                    "heard the Bell Warden fell."
                )
            return (
                "Market noise goes on, but Nib keeps glancing toward the shrine — "
                "news of the Vault silence has reached him."
            )
        if flags.get("nib_ledger_bargain_resolved"):
            return (
                "Nib's stall still glitters with mismatched charms, "
                "but his eyes track you — the ledger confrontation is not forgotten."
            )
        if flags.get(BANDIT_SHRINE_EVIDENCE_FLAG):
            return (
                "Market noise continues, yet Nib glances at your pack — "
                "he can smell trouble when shrine goods proof walks into his stall."
            )
        if (
            flags.get("mc_freed_prisoner")
            and not flags.get("mc_freed_prisoner_noisy")
            and not flags.get("chapter_one_complete")
        ):
            return (
                "Market noise continues, yet Nib's claws ease when he sees you — "
                "word of the quiet vault free softens his potion prices."
            )
        if flags.get("mc_abandoned_prisoner") and not flags.get("chapter_one_complete"):
            return (
                "Market noise continues, yet Nib keeps one ear cocked as if vault chains "
                "still answer — abandoned prisoners heat his stall."
            )
        if flags.get("river_chain_secured") and not flags.get("chapter_one_complete"):
            return (
                "Market noise continues, yet Nib nods at news from the flooded road — "
                "Mara's secured ferry softens his potion prices while goods move safer."
            )
        if flags.get("bell_acquired") or flags.get("bell_quest_complete"):
            return (
                "Nib minds his stall of mismatched charms. The stolen shrine bell "
                "is no longer his problem to hawk."
            )
        return baseline

    if location == PIT:
        if flags.get("chapter_one_complete"):
            return (
                "The pit is quiet. Shackled bells hang still where the Bell Warden fell."
            )
        if flags.get("mc_freed_prisoner") and flags.get("vault_unlocked"):
            return (
                "Chalk scrapes mark a frantic route down the pit rim — the freed vault scribe "
                "passed this way. Below, the Bell Warden stirs, bells rattling as if searching "
                "for a voice that already escaped."
            )
        if flags.get("mc_abandoned_prisoner") and flags.get("vault_unlocked"):
            return (
                "A second set of chains scrapes somewhere above the pit — the vault prisoner "
                "you left behind still answers when the Bell Warden's bells toll. "
                "The Warden itself stirs in the ring of scorched stone."
            )
        if flags.get("vault_unlocked"):
            return baseline
        return baseline

    if location == CELLAR:
        if flags.get("chapter_one_complete"):
            return (
                "The cellar stairs feel familiar now — a safe refuge after the chapter's storm."
            )
        if flags.get("cellar_panel_opened"):
            return (
                "A cold draft curls around the old stone stairs; "
                "the opened panel still breathes toward the sunken corridor."
            )
        return baseline

    if location == CORRIDOR:
        if flags.get("mara_pilgrim_pier_tip"):
            return (
                "Wet chalk marks downstream still echo Mara's pilgrim pier tip — "
                "the low ferry approach fights the current less when brass rumors run hot."
            )
        if flags.get("soft_ledger_pilgrim_door") and flags.get("echo_charm_shrine_blessing"):
            return (
                "A spent Soft Ledger hush-sign still rides your palm — Mara waits downstream "
                "if you mean to name the quieter chalk crossing."
            )
        if flags.get("chapter_one_complete"):
            return (
                "Black water still whispers past the stone, but the corridor feels like a road "
                "already walked — the shrine light ahead no longer holds the chapter's question."
            )
        if flags.get("bell_acquired") or flags.get("bell_quest_complete"):
            return (
                "Wet stone remembers hurried boots. The shrine light ahead waits for brass "
                "that already changed hands."
            )
        if flags.get("cellar_panel_opened") or flags.get("bell_quest_accepted"):
            return (
                "Fresh draft from the cellar panel cools the flooded passage; "
                "wet footprints still trail toward the shrine light ahead."
            )
        return baseline

    if location == VAULT:
        if flags.get("chapter_one_complete"):
            return (
                "Hanging bells hang quieter now. The spiral pit remembers the Warden's fall, "
                "and every echo comes back thinner."
            )
        if flags.get("mc_freed_prisoner"):
            return (
                "Broken bells hang from rusted chains. Empty shackles mark where the captive "
                "scribe slipped free — the pit rim still waits below."
            )
        if flags.get("mc_abandoned_prisoner"):
            return (
                "Broken bells hang from rusted chains. A distant scrape answers from the "
                "prisoner you left — the Warden's pit still waits below."
            )
        if flags.get("vault_unlocked"):
            return (
                "Damp stone amplifies every footstep; the unlocked descent hums like a held breath."
            )
        return baseline

    if location == CRYPT:
        if flags.get("echo_ward_complete"):
            if flags.get("echo_ward_bound"):
                return (
                    "The crypt floor glyph is quiet under a bound brass hum — a pilgrim warning, "
                    "not a weapon. Bone dust settles where the haunt once pressed."
                )
            if flags.get("echo_ward_silenced"):
                return (
                    "The crypt is oddly mute. Where the Echo Ward sang, only cold stone answers — "
                    "the warning memory is gone."
                )
            if flags.get("echo_ward_fought"):
                return (
                    "Scraped brass dust glints where the haunt fell — steel stilled the Echo Ward, "
                    "not binding rope or hush-rite."
                )
            return (
                "Brass dust lies inert on the crypt floor. The Echo Ward's conflict is over."
            )
        if flags.get("echo_ward_quest_accepted") and not flags.get("echo_ward_complete"):
            if flags.get("echo_ward_trap_disarmed"):
                return (
                    "A disarmed pressure glyph waits under brass dust. The Echo Ward still hums — "
                    "bind the pain as warning, silence it, or call the haunt to steel."
                )
            if flags.get("echo_ward_studied"):
                return (
                    "You already mapped the brass-fed haunt: a pressure glyph mid-floor feeds the Echo Ward. "
                    "Disarm carefully, or the shadow will tear free."
                )
            return (
                "Brass-fed memory hums through the niches. An Echo Ward stirs here — "
                "study it, reveal it with Detect Magic if you know the spell, or risk the floor glyph blind."
            )
        if flags.get("crypt_relic_claimed"):
            from .crypt_relic import claimed_crypt_relic_description

            return claimed_crypt_relic_description(character)
        if flags.get("crypt_sarcophagus_inspected"):
            if flags.get("crypt_echo_shadow_spawned"):
                return (
                    "The cracked sarcophagus stands open on a humming niche. Wards already lashed once — "
                    "a shadow rose here, and the echo shard still waits behind brittle magic."
                )
            return (
                "The cracked sarcophagus stands open on a humming niche. An echo shard glows behind "
                "brittle wards — study them before you take it."
            )
        if flags.get("vault_unlocked"):
            return (
                "Collapsed biers lean toward the vault route. Cold draft from the unlocked "
                "echo chamber stirs bone dust across the floor."
            )
        return baseline

    if location == RIVER:
        from .silt_heart_echo import silt_heart_echo_eligible

        if flags.get("silt_heart_echo_settled"):
            if flags.get("soft_ledger_silt_crossing_hush"):
                return (
                    "The silt-heart lies still under the chain anchor — your crypt hush crossed Nib's Soft "
                    "Ledger cut, and even the black water stopped counting pilgrims aloud."
                )
            if flags.get("silt_heart_echo_memory"):
                return (
                    "The ferry stones carry a faint bell hum — bound warning memory sealed the silt-heart, "
                    "and Caldus's pilgrims already whisper about the current that listens back."
                )
            if flags.get("silt_heart_echo_steel"):
                return (
                    "Brass foam stains the slick stones where steel ended the echo-touched remnant — the "
                    "silt-heart is still, and Green Hand gossip drifts back toward Nib's stall."
                )
            if flags.get("silt_heart_echo_quiet"):
                return (
                    "Black water slaps the stones without waking another haunt — the silt-heart matched "
                    "the silence you bought in the crypt."
                )
            return (
                "The named silt-heart no longer turns below the crossing — only the open crypt route "
                "and shrine roads still pull travelers onward."
            )
        if silt_heart_echo_eligible(flags):
            if flags.get("silt_heart_echo_attuned") and not flags.get("silt_heart_echo_agitated"):
                return (
                    "The silt-heart keeps the rhythm you caught — foam gathers, and the echo-touched remnant "
                    "waits for memory, hush, or steel."
                )
            if flags.get("silt_heart_echo_agitated"):
                return (
                    "Brass foam boils at the chain anchor — the silt-heart doubled when your first listen slipped, "
                    "and something brass-eyed may climb if you hesitate."
                )
            if flags.get("echo_ward_bound"):
                return (
                    "The silt-heart drums under the ferry stones — bound crypt memory still rides the current, "
                    "and the pulse asks whether pilgrims hear it again."
                )
            if flags.get("echo_ward_silenced"):
                return (
                    "Black water slaps the stones in a jealous hush — the silt-heart turns where you erased "
                    "the crypt warning, hungry for a quiet answer."
                )
            if flags.get("echo_ward_fought"):
                return (
                    "Brass foam gathers at the chain anchor — steel already ended one haunt, and the silt-heart "
                    "tests whether blade-work is your only tongue here."
                )
            return (
                "The named silt-heart still turns below the crossing — something in the mud remembers your Echo rite."
            )
        # Echo Ward resolve echoes on the crypt crossing — same moral axes as shrine/Market.
        if flags.get("echo_ward_complete"):
            if flags.get("echo_ward_bound"):
                return (
                    "The current runs clearer — word already crossed that you bound the crypt haunt. "
                    "A faint brass hum still rides the water toward pilgrims who fear desecration."
                )
            if flags.get("echo_ward_silenced"):
                return (
                    "Black water slaps the stones in an odd hush — the Echo Ward went mute in the crypt, "
                    "and the crossing lost the warning hum pilgrims once feared."
                )
            if flags.get("echo_ward_fought"):
                return (
                    "Scraped brass dust ghosts the slick stones — steel ended the haunt below, "
                    "and the river carries that blade-work back toward Caldus."
                )
        if flags.get("echo_ward_quest_accepted") and not flags.get("echo_ward_complete"):
            if flags.get("echo_ward_studied"):
                return (
                    "The crossing murmurs toward the Forgotten Crypt — you already mapped the Echo Ward; "
                    "bind, silence, or steel still waits on the far bank."
                )
            return (
                "Black water tugs toward the crypt route. Caldus charged you with the Echo Ward — "
                "study the brass-fed haunt before you bind, silence, or call it out in steel."
            )
        if flags.get("mara_pilgrim_pier_tip") and not (
            flags.get("river_chain_secured") or flags.get("river_acrobatics_crossed")
        ):
            return (
                "Low chalk at the waterline marks Mara's pilgrim pier tip — "
                "the ferry approach here fights the current less when brass heat runs hot."
            )
        # The crossing is a visible physical consequence, not just a quest objective.
        if flags.get("river_chain_secured"):
            return (
                "The ferry chain you secured strains against the current. Water breaks "
                "against the anchor stone, but the way across holds."
            )
        if flags.get("river_acrobatics_crossed"):
            return (
                "Water beads on the slick stones where you found your footing. "
                "You recognize the narrow way across to the crypt."
            )
        if flags.get("river_shard_parted"):
            return (
                "Pale traces of the Echo shard mark the crossing you opened. "
                "The black current murmurs beside the path to the crypt."
            )
        if flags.get("river_chain_slipped") or flags.get("river_acrobatics_slipped"):
            return (
                "The current claws at the broken ferry chain. The stones are still slick "
                "where you slipped; the far bank remains out of reach."
            )
        if flags.get("chapter_one_complete"):
            return (
                "Black water still tugs at your boots, but the current no longer pulls toward "
                "an unanswered shrine theft."
            )
        if flags.get("bell_acquired") or flags.get("bell_quest_complete"):
            return (
                "The underground current slides past mossy stone — the shrine bell's trail "
                "has already left this waterway behind."
            )
        return baseline

    if location == LANDING:
        if flags.get("green_hand_campaign_complete"):
            return (
                "Broken moon tokens still glitter in the silt, but the toll rope is gone — "
                "Rell's booth stays shuttered after Caldus closed the brass war."
            )
        if flags.get("green_hand_toll_fought"):
            return (
                "Cracked shrine bells lie scattered in the mud where you cut Rell's rope. "
                "The crooked pier breathes easier without the false toll."
            )
        if flags.get("green_hand_toll_persuaded") or flags.get("green_hand_toll_paid"):
            return (
                "The toll rope sags slack — Rell let you pass, whether by words or gold. "
                "Green-hand chalk still marks crates bound for the ledger cut."
            )
        if flags.get("green_hand_toll_fled"):
            return (
                "The toll rope is still strung with cracked bells. Rell's hired blade "
                "already chased you once — pay, persuade, or steel still waits."
            )
        if flags.get("green_hand_toll_persuade_failed"):
            return (
                "Rell keeps one hand on the rope. Your last persuasion failed — "
                "only gold or steel will clear the Moonbroken pier now."
            )
        if flags.get("moonbroken_landing_surveyed"):
            return (
                "You mapped the crooked pier: green-hand chalk, broken moon tokens, "
                "and a toll rope ringing cracked shrine bells for the Green Hand."
            )
        if flags.get("green_hand_quest_accepted"):
            return (
                "Broken moon tokens glitter in the silt. Rell watches the toll rope — "
                "survey the pier, talk him down, pay, or cut the rope with steel."
            )
        return baseline

    if location == SOFT_LEDGER:
        if flags.get("green_hand_campaign_complete"):
            return (
                "The culvert air is damp but quiet — no fresh chalk marks the soft ledger "
                "since Caldus closed the brass war."
            )
        if flags.get("soft_ledger_cut_heat"):
            return (
                "Chalk arrows jerk toward ambush alcoves. The soft ledger left heat on you — "
                "the North Brass Yard will answer with steel if you linger."
            )
        if flags.get("soft_ledger_cut_read"):
            if flags.get("green_hand_north_yard_known"):
                return (
                    "The culvert still smells of ink and brass dust. The ledger named Vex's yard — "
                    "wagon ruts packed with green-hand chalk lead north."
                )
            return (
                "Soft-bound pages dried in the damp air. Shrine brass moves here without bells — "
                "the ledger hints at a north yard fence."
            )
        if flags.get("green_hand_courier_met"):
            return (
                "Damp culvert air; a courier's chalk still frames the narrow cut. "
                "The soft-bound ledger waits if you mean to read it."
            )
        return baseline

    if location == BRASS_YARD:
        if flags.get("green_hand_adventure_complete"):
            return (
                "Stacked shrine brass cools in the yard — Vex's racket is done, and chalk alarms "
                "no longer answer your boots."
            )
        if flags.get("green_hand_vex_exposed"):
            return (
                "Manifest scraps still flutter from your pack. Vex's yard smells of copper — "
                "Caldus still waits for proof if you have not reported."
            )
        if flags.get("green_hand_yard_alarm_disabled"):
            return (
                "Chalk trip-lines hang harmless. Thieves' work bought you a quieter yard — "
                "persuade, pay, investigate, or steel against Vex still waits."
            )
        if flags.get("green_hand_brass_yard_ambush_done"):
            return (
                "Scorched chalk marks where enforcers tried an ambush. Stacked brass still hums "
                "with fenced shrine metal — Vex is not finished."
            )
        if flags.get("green_hand_vex_persuade_failed"):
            return (
                "Vex's hobgoblin grin hardens. Persuasion already failed — pay hush gold, "
                "copy manifests for Caldus, or call steel."
            )
        if flags.get("green_hand_north_yard_known"):
            return (
                "Wagon ruts pack green-hand chalk around stacked shrine brass. "
                "Vex watches alarms and manifests — disable, deal, investigate, or fight."
            )
        return baseline

    if location == WHARF:
        if flags.get("broken_moon_wharf_complete"):
            return (
                "Black water slaps pilings under a faded broken-moon mark. Sera's crate is gone — "
                "the last Green Hand pier run closed."
            )
        if flags.get("broken_moon_sera_exposed"):
            return (
                "Wax seals match the Soft Ledger scrap in your notes. The warehouse crate waits "
                "for Caldus unless you already reported."
            )
        if flags.get("broken_moon_wharf_ambush_done"):
            return (
                "Wet boot prints circle the warehouse door. Ambush steel already met you — "
                "Sera still guards the last crate by pay, words, or proof."
            )
        if flags.get("broken_moon_sera_persuade_failed"):
            return (
                "Sera keeps her hand on the crate nails. Persuasion failed — pay pier gold, "
                "investigate seals, or fight for the broken-moon proof."
            )
        if flags.get("broken_moon_wharf_known"):
            return (
                "Broken-moon chalk marks a warehouse above black water. Sera guards shrine brass "
                "in a pier crate — bargain, buy, investigate, or steel."
            )
        return baseline

    return baseline

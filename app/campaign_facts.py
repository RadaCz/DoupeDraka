"""Structured canonical campaign memory — engine-authored facts with stable identity."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any

from .engine.models import CharacterState

MAX_CAMPAIGN_FACTS = 48
FACT_STATUS_ACTIVE = "active"
FACT_STATUS_FULFILLED = "fulfilled"


@dataclass(frozen=True)
class CampaignFact:
    fact_id: str
    kind: str
    subject_id: str
    predicate: str
    object_value: str = ""
    source_event_id: int | None = None
    created_turn: int = 0
    status: str = FACT_STATUS_ACTIVE
    scene_locations: tuple[str, ...] = ()

    def as_dict(self) -> dict[str, Any]:
        row = asdict(self)
        row["scene_locations"] = list(self.scene_locations)
        if row.get("source_event_id") is None:
            row.pop("source_event_id", None)
        return row

    @classmethod
    def from_dict(cls, raw: dict[str, Any]) -> CampaignFact:
        locs = raw.get("scene_locations") or ()
        if isinstance(locs, list):
            locs = tuple(str(x) for x in locs)
        return cls(
            fact_id=str(raw["fact_id"]),
            kind=str(raw.get("kind", "")),
            subject_id=str(raw.get("subject_id", "")),
            predicate=str(raw.get("predicate", "")),
            object_value=str(raw.get("object_value", "")),
            source_event_id=(
                int(raw["source_event_id"])
                if raw.get("source_event_id") not in (None, "", 0)
                else None
            ),
            created_turn=int(raw.get("created_turn") or 0),
            status=str(raw.get("status") or FACT_STATUS_ACTIVE),
            scene_locations=locs,
        )


# Read-only backfill for saves that predate campaign_facts but already have quest flags.
_LEGACY_FLAG_FACTS: tuple[tuple[str, CampaignFact], ...] = (
    (
        "mc_took_altar_gold",
        CampaignFact(
            fact_id="moral:caldus:stole_altar_offering",
            kind="moral_choice",
            subject_id="caldus",
            predicate="hero_stole_shrine_offering",
            object_value="shrine_altar_gold",
            scene_locations=(
                "The Shrine of the Forgotten",
                "The Goblin Market",
                "The Sunken Corridor",
            ),
        ),
    ),
    (
        "mc_respected_altar",
        CampaignFact(
            fact_id="moral:caldus:respected_altar",
            kind="moral_choice",
            subject_id="caldus",
            predicate="hero_respected_shrine_offering",
            object_value="shrine_altar_gold",
            scene_locations=(
                "The Shrine of the Forgotten",
                "The Goblin Market",
                "The Sunken Corridor",
            ),
        ),
    ),
    (
        "mc_altar_favor_claimed",
        CampaignFact(
            fact_id="bargain:nib:pilgrim_favor_charity",
            kind="bargain",
            subject_id="nib",
            predicate="paid_pilgrim_charity_for_altar_respect",
            object_value="8_gp",
            scene_locations=("The Goblin Market", "The Shrine of the Forgotten"),
        ),
    ),
    (
        "mc_altar_coins_washed",
        CampaignFact(
            fact_id="bargain:nib:washed_pilgrim_coins",
            kind="bargain",
            subject_id="nib",
            predicate="washed_pilgrim_marked_altar_coins",
            object_value="5_gp_fee",
            scene_locations=("The Goblin Market", "The Shrine of the Forgotten"),
        ),
    ),
    (
        "vault_briefed_bandits",
        CampaignFact(
            fact_id="evidence:caldus:bandit_ledger_shared",
            kind="shared_evidence",
            subject_id="caldus",
            predicate="hero_shared_bandit_ledger",
            object_value="shrine_goods_ledger",
            # Corridor Mara mid-chapter points the Chorus tip back toward the Vault.
            scene_locations=(
                "The Shrine of the Forgotten",
                "The Vault of Echoes",
                "The Sunken Corridor",
            ),
        ),
    ),
    (
        "vault_scribe_chorus_tip",
        CampaignFact(
            fact_id="prep:vault:scribe_chalk_chorus",
            kind="shared_evidence",
            subject_id="hero",
            predicate="studied_freed_scribe_chorus_chalk",
            object_value="bell_chorus_rhythm",
            scene_locations=(
                "The Vault of Echoes",
                "The Bell Warden's Pit",
                "The Sunken Corridor",
                "The Shrine of the Forgotten",
            ),
        ),
    ),
    (
        "vault_scribe_chalk_unreadable",
        CampaignFact(
            fact_id="prep:vault:scribe_chalk_ruined",
            kind="shared_evidence",
            subject_id="hero",
            predicate="lost_noisy_scribe_chorus_chalk",
            object_value="bell_chorus_rhythm",
            scene_locations=(
                "The Vault of Echoes",
                "The Sunken Corridor",
                "The Shrine of the Forgotten",
            ),
        ),
    ),
    (
        "vault_detect_magic_chorus_tip",
        CampaignFact(
            fact_id="prep:vault:detect_magic_chorus",
            kind="shared_evidence",
            subject_id="hero",
            predicate="mapped_bell_chorus_with_detect_magic",
            object_value="bell_chorus_rhythm",
            scene_locations=(
                "The Vault of Echoes",
                "The Bell Warden's Pit",
                "The Shrine of the Forgotten",
            ),
        ),
    ),
    (
        "bandit_captain_stash_looted",
        CampaignFact(
            fact_id="loot:bandit_camp:captain_abandoned_stash",
            kind="secured_evidence",
            subject_id="hero",
            predicate="looted_abandoned_captain_stash",
            object_value="5_gp",
            scene_locations=(
                "The Bandit Camp",
                "The Goblin Market",
                "The Sunken Corridor",
            ),
        ),
    ),
    (
        "bandit_captain_chorus_tip",
        CampaignFact(
            fact_id="prep:vault:camp_captain_chorus",
            kind="shared_evidence",
            subject_id="hero",
            predicate="found_captain_bell_chorus_scrap",
            object_value="bell_chorus_rhythm",
            scene_locations=(
                "The Bandit Camp",
                "The Vault of Echoes",
                "The Bell Warden's Pit",
                "The Shrine of the Forgotten",
            ),
        ),
    ),
    (
        "caldus_warden_victory_reported",
        CampaignFact(
            fact_id="story:caldus:warden_victory_reported",
            kind="story_report",
            subject_id="caldus",
            predicate="hero_reported_bell_warden_defeat",
            object_value="bell_warden",
            scene_locations=("The Shrine of the Forgotten", "The Whispering Cellar"),
        ),
    ),
    (
        "green_hand_quest_accepted",
        CampaignFact(
            fact_id="story:caldus:green_hand_toll_quest",
            kind="story_obligation",
            subject_id="caldus",
            predicate="asked_hero_to_silence_false_tolls",
            object_value="moonbroken_landing",
            scene_locations=(
                "The Shrine of the Forgotten",
                "The Goblin Market",
                "The Moonbroken Landing",
            ),
        ),
    ),
    (
        "green_hand_quest_complete",
        CampaignFact(
            fact_id="story:hero:green_hand_toll_silenced",
            kind="story_resolution",
            subject_id="hero",
            predicate="silenced_green_hand_false_tolls",
            object_value="moonbroken_landing",
            scene_locations=(
                "The Moonbroken Landing",
                "The Goblin Market",
                "The Shrine of the Forgotten",
            ),
        ),
    ),
    (
        "green_hand_toll_persuaded",
        CampaignFact(
            fact_id="story:hero:green_hand_toll_persuaded",
            kind="story_resolution",
            subject_id="hero",
            predicate="persuaded_rell_false_toll",
            object_value="moonbroken_landing",
            scene_locations=("The Moonbroken Landing", "The Goblin Market", "The Soft Ledger Cut"),
        ),
    ),
    (
        "green_hand_toll_paid",
        CampaignFact(
            fact_id="story:hero:green_hand_toll_paid",
            kind="story_resolution",
            subject_id="hero",
            predicate="paid_rell_false_toll",
            object_value="moonbroken_landing",
            scene_locations=("The Moonbroken Landing", "The Goblin Market", "The Soft Ledger Cut"),
        ),
    ),
    (
        "green_hand_toll_fought",
        CampaignFact(
            fact_id="story:hero:green_hand_toll_fought",
            kind="story_resolution",
            subject_id="hero",
            predicate="defeated_rell_hired_blade",
            object_value="moonbroken_landing",
            scene_locations=("The Moonbroken Landing", "The Goblin Market", "The Soft Ledger Cut"),
        ),
    ),
    (
        "green_hand_courier_met",
        CampaignFact(
            fact_id="story:hero:green_hand_courier_met",
            kind="story_obligation",
            subject_id="hero",
            predicate="met_green_hand_courier",
            object_value="soft_ledger_cut",
            scene_locations=("The Goblin Market", "The Soft Ledger Cut"),
        ),
    ),
    (
        "soft_ledger_cut_read",
        CampaignFact(
            fact_id="story:hero:soft_ledger_read",
            kind="story_resolution",
            subject_id="hero",
            predicate="read_soft_ledger_cut",
            object_value="soft_ledger_cut",
            scene_locations=("The Soft Ledger Cut", "The Goblin Market"),
        ),
    ),
    (
        "green_hand_adventure_complete",
        CampaignFact(
            fact_id="story:hero:green_hand_adventure_complete",
            kind="story_resolution",
            subject_id="hero",
            predicate="ended_green_hand_brass_racket",
            object_value="north_brass_yard",
            scene_locations=(
                "The North Brass Yard",
                "The Soft Ledger Cut",
                "The Goblin Market",
                "The Shrine of the Forgotten",
            ),
        ),
    ),
    (
        "green_hand_coda_ready",
        CampaignFact(
            fact_id="story:hero:green_hand_coda_ready",
            kind="story_resolution",
            subject_id="hero",
            predicate="ready_to_close_green_hand_war",
            object_value="shrine",
            scene_locations=("The Shrine of the Forgotten", "The Underground River"),
        ),
    ),
    (
        "green_hand_campaign_complete",
        CampaignFact(
            fact_id="story:hero:green_hand_campaign_complete",
            kind="story_resolution",
            subject_id="hero",
            predicate="closed_green_hand_campaign",
            object_value="shrine",
            scene_locations=("The Shrine of the Forgotten", "The Goblin Market"),
        ),
    ),
    (
        "echo_ward_quest_accepted",
        CampaignFact(
            fact_id="story:hero:echo_ward_quest_accepted",
            kind="story_resolution",
            subject_id="hero",
            predicate="accepted_echo_ward_quest",
            object_value="forgotten_crypt",
            scene_locations=(
                "The Forgotten Crypt",
                "The Shrine of the Forgotten",
                "The Underground River",
            ),
        ),
    ),
    (
        "echo_ward_complete",
        CampaignFact(
            fact_id="story:hero:echo_ward_complete",
            kind="story_resolution",
            subject_id="hero",
            predicate="resolved_echo_ward",
            object_value="forgotten_crypt",
            scene_locations=(
                "The Forgotten Crypt",
                "The Shrine of the Forgotten",
                "The Underground River",
            ),
        ),
    ),
    (
        "echo_ward_bound",
        CampaignFact(
            fact_id="story:hero:echo_ward_bound",
            kind="story_resolution",
            subject_id="hero",
            predicate="bound_echo_ward",
            object_value="forgotten_crypt",
            scene_locations=(
                "The Forgotten Crypt",
                "The Shrine of the Forgotten",
                "The Underground River",
            ),
        ),
    ),
    (
        "echo_ward_silenced",
        CampaignFact(
            fact_id="story:hero:echo_ward_silenced",
            kind="story_resolution",
            subject_id="hero",
            predicate="silenced_echo_ward",
            object_value="forgotten_crypt",
            scene_locations=(
                "The Forgotten Crypt",
                "The Shrine of the Forgotten",
                "The Underground River",
            ),
        ),
    ),
    (
        "echo_ward_fought",
        CampaignFact(
            fact_id="story:hero:echo_ward_fought",
            kind="story_resolution",
            subject_id="hero",
            predicate="fought_echo_ward",
            object_value="forgotten_crypt",
            scene_locations=(
                "The Forgotten Crypt",
                "The Shrine of the Forgotten",
                "The Goblin Market",
                "The Underground River",
            ),
        ),
    ),
    (
        "echo_charm_shrine_blessing",
        CampaignFact(
            fact_id="story:hero:echo_charm_shrine_blessing",
            kind="story_resolution",
            subject_id="hero",
            predicate="presented_echo_warning_charm",
            object_value="shrine",
            scene_locations=(
                "The Shrine of the Forgotten",
                "The Soft Ledger Cut",
                "The Sunken Corridor",
                "The Underground River",
            ),
        ),
    ),
    (
        "soft_ledger_pilgrim_door",
        CampaignFact(
            fact_id="story:hero:soft_ledger_pilgrim_door",
            kind="story_resolution",
            subject_id="hero",
            predicate="opened_soft_ledger_pilgrim_door",
            object_value="soft_ledger",
            scene_locations=(
                "The Soft Ledger Cut",
                "The Sunken Corridor",
                "The Underground River",
            ),
        ),
    ),
    (
        "mara_pilgrim_pier_tip",
        CampaignFact(
            fact_id="story:hero:mara_pilgrim_pier_tip",
            kind="story_resolution",
            subject_id="hero",
            predicate="learned_mara_pilgrim_pier_ferry_tip",
            object_value="underground_river",
            scene_locations=(
                "The Sunken Corridor",
                "The Underground River",
            ),
        ),
    ),
    (
        "waterway_silt_heart_named",
        CampaignFact(
            fact_id="story:hero:waterway_silt_heart_named",
            kind="story_resolution",
            subject_id="hero",
            predicate="learned_waterway_silt_heart_name",
            object_value="underground_river",
            scene_locations=(
                "The Sunken Corridor",
                "The Underground River",
            ),
        ),
    ),
    (
        "silt_heart_echo_settled",
        CampaignFact(
            fact_id="story:hero:silt_heart_echo_settled",
            kind="story_resolution",
            subject_id="hero",
            predicate="settled_silt_heart_echo",
            object_value="underground_river",
            scene_locations=("The Underground River",),
        ),
    ),
    (
        "silt_heart_echo_memory",
        CampaignFact(
            fact_id="story:hero:silt_heart_echo_memory",
            kind="story_resolution",
            subject_id="hero",
            predicate="calmed_silt_heart_with_memory",
            object_value="underground_river",
            scene_locations=("The Underground River",),
        ),
    ),
    (
        "silt_heart_echo_quiet",
        CampaignFact(
            fact_id="story:hero:silt_heart_echo_quiet",
            kind="story_resolution",
            subject_id="hero",
            predicate="hushed_silt_heart_echo",
            object_value="underground_river",
            scene_locations=("The Underground River",),
        ),
    ),
    (
        "silt_heart_echo_steel",
        CampaignFact(
            fact_id="story:hero:silt_heart_echo_steel",
            kind="story_resolution",
            subject_id="hero",
            predicate="cut_silt_heart_echo_with_steel",
            object_value="underground_river",
            scene_locations=("The Underground River",),
        ),
    ),
    (
        "waterway_river_ledger_closed",
        CampaignFact(
            fact_id="story:hero:waterway_river_ledger_closed",
            kind="story_resolution",
            subject_id="hero",
            predicate="closed_waterway_river_ledger",
            object_value="shrine_of_the_forgotten",
            scene_locations=("The Shrine of the Forgotten",),
        ),
    ),
    (
        "waterway_pilgrim_watch_named",
        CampaignFact(
            fact_id="story:hero:waterway_pilgrim_watch_named",
            kind="story_resolution",
            subject_id="hero",
            predicate="named_waterway_pilgrim_watch",
            object_value="sunken_corridor",
            scene_locations=("The Shrine of the Forgotten",),
        ),
    ),
    (
        "waterway_pilgrim_watch_complete",
        CampaignFact(
            fact_id="story:hero:waterway_pilgrim_watch_complete",
            kind="story_resolution",
            subject_id="hero",
            predicate="completed_waterway_pilgrim_watch",
            object_value="sunken_corridor",
            scene_locations=("The Sunken Corridor",),
        ),
    ),
    (
        "soft_ledger_silt_market_hush_collected",
        CampaignFact(
            fact_id="story:hero:soft_ledger_silt_market_hush_collected",
            kind="story_resolution",
            subject_id="hero",
            predicate="collected_soft_ledger_silt_market_hush",
            object_value="goblin_market",
            scene_locations=("The Goblin Market",),
        ),
    ),
    (
        "waterway_market_fence_line_heard",
        CampaignFact(
            fact_id="story:hero:waterway_market_fence_line_heard",
            kind="story_resolution",
            subject_id="hero",
            predicate="heard_waterway_market_fence_line",
            object_value="goblin_market",
            scene_locations=("The Goblin Market",),
        ),
    ),
    (
        "waterway_fence_chalk_secured",
        CampaignFact(
            fact_id="story:hero:waterway_fence_chalk_secured",
            kind="story_resolution",
            subject_id="hero",
            predicate="secured_waterway_fence_chalk",
            object_value="goblin_market",
            scene_locations=("The Goblin Market",),
        ),
    ),
    (
        "waterway_market_gossip_sealed",
        CampaignFact(
            fact_id="story:hero:waterway_market_gossip_sealed",
            kind="story_resolution",
            subject_id="hero",
            predicate="sealed_waterway_market_gossip",
            object_value="shrine_of_the_forgotten",
            scene_locations=("The Shrine of the Forgotten",),
        ),
    ),
    (
        "waterway_silt_breach_known",
        CampaignFact(
            fact_id="story:hero:waterway_silt_breach_known",
            kind="story_resolution",
            subject_id="hero",
            predicate="learned_waterway_silt_breach",
            object_value="underground_river",
            scene_locations=(
                "The Shrine of the Forgotten",
                "The Underground River",
            ),
        ),
    ),
    (
        "waterway_silt_breach_mara_briefed",
        CampaignFact(
            fact_id="story:hero:waterway_silt_breach_mara_briefed",
            kind="story_resolution",
            subject_id="hero",
            predicate="mara_briefed_silt_breach",
            object_value="sunken_corridor",
            scene_locations=("The Sunken Corridor",),
        ),
    ),
    (
        "waterway_silt_breach_complete",
        CampaignFact(
            fact_id="story:hero:waterway_silt_breach_complete",
            kind="story_resolution",
            subject_id="hero",
            predicate="quelled_waterway_silt_breach",
            object_value="underground_river",
            scene_locations=("The Underground River", "The Shrine of the Forgotten"),
        ),
    ),
    (
        "waterway_silt_breach_reported_caldus",
        CampaignFact(
            fact_id="story:hero:waterway_silt_breach_reported_caldus",
            kind="story_resolution",
            subject_id="hero",
            predicate="reported_silt_breach_quelled",
            object_value="shrine_of_the_forgotten",
            scene_locations=("The Shrine of the Forgotten",),
        ),
    ),
    (
        "waterway_ferry_quiet_standing_acknowledged",
        CampaignFact(
            fact_id="story:hero:waterway_ferry_quiet_standing_acknowledged",
            kind="story_resolution",
            subject_id="hero",
            predicate="stood_quiet_ferry_watch",
            object_value="underground_river",
            scene_locations=("The Underground River",),
        ),
    ),
    (
        "waterway_ferry_rumormonger_stung",
        CampaignFact(
            fact_id="story:hero:waterway_ferry_rumormonger_stung",
            kind="story_resolution",
            subject_id="hero",
            predicate="stung_ferry_rumormonger",
            object_value="goblin_market",
            scene_locations=("The Goblin Market", "The Underground River"),
        ),
    ),
    (
        "waterway_brass_invent_scheme_done",
        CampaignFact(
            fact_id="story:hero:waterway_brass_invent_scheme_done",
            kind="story_resolution",
            subject_id="hero",
            predicate="cased_brass_chalk_runners",
            object_value="goblin_market",
            scene_locations=("The Goblin Market", "The Shrine of the Forgotten"),
        ),
    ),
    (
        "river_brass_scavenge_known",
        CampaignFact(
            fact_id="story:hero:river_brass_scavenge_known",
            kind="story_resolution",
            subject_id="hero",
            predicate="learned_river_brass_scavenge",
            object_value="underground_river",
            scene_locations=("The Underground River", "The Bandit Camp", "The Shrine of the Forgotten"),
        ),
    ),
    (
        "river_brass_scavenge_complete",
        CampaignFact(
            fact_id="story:hero:river_brass_scavenge_complete",
            kind="story_resolution",
            subject_id="hero",
            predicate="cleared_river_brass_scavenge",
            object_value="underground_river",
            scene_locations=("The Underground River", "The Shrine of the Forgotten"),
        ),
    ),
    (
        "river_brass_scavenge_deal",
        CampaignFact(
            fact_id="story:hero:river_brass_scavenge_deal",
            kind="story_resolution",
            subject_id="hero",
            predicate="dealt_river_brass_scavengers",
            object_value="underground_river",
            scene_locations=(
                "The Underground River",
                "The Shrine of the Forgotten",
                "The Goblin Market",
            ),
        ),
    ),
    (
        "river_brass_scavenge_paid",
        CampaignFact(
            fact_id="story:hero:river_brass_scavenge_paid",
            kind="story_resolution",
            subject_id="hero",
            predicate="paid_river_brass_scavengers",
            object_value="underground_river",
            scene_locations=(
                "The Underground River",
                "The Shrine of the Forgotten",
                "The Goblin Market",
            ),
        ),
    ),
    (
        "river_brass_scavenge_fought",
        CampaignFact(
            fact_id="story:hero:river_brass_scavenge_fought",
            kind="story_resolution",
            subject_id="hero",
            predicate="fought_river_brass_scavengers",
            object_value="underground_river",
            scene_locations=(
                "The Underground River",
                "The Shrine of the Forgotten",
                "The Goblin Market",
            ),
        ),
    ),
    (
        "river_brass_scavenge_recovered",
        CampaignFact(
            fact_id="story:hero:river_brass_scavenge_recovered",
            kind="story_resolution",
            subject_id="hero",
            predicate="recovered_river_brass_seals",
            object_value="underground_river",
            scene_locations=("The Underground River", "The Shrine of the Forgotten"),
        ),
    ),
    (
        "green_hand_camp_fallout_known",
        CampaignFact(
            fact_id="story:hero:green_hand_camp_fallout_known",
            kind="story_resolution",
            subject_id="hero",
            predicate="learned_bandit_camp_green_hand_heat",
            object_value="bandit_camp",
            scene_locations=("The Bandit Camp", "The Goblin Market", "The Broken Moon Wharf"),
        ),
    ),
    (
        "green_hand_camp_fallout_complete",
        CampaignFact(
            fact_id="story:hero:green_hand_camp_fallout_complete",
            kind="story_resolution",
            subject_id="hero",
            predicate="settled_bandit_camp_green_hand_heat",
            object_value="bandit_camp",
            scene_locations=("The Bandit Camp", "The Goblin Market"),
        ),
    ),
    (
        "green_hand_camp_fallout_deal",
        CampaignFact(
            fact_id="story:hero:green_hand_camp_fallout_deal",
            kind="story_resolution",
            subject_id="hero",
            predicate="dealt_bandit_camp_green_hand_brass",
            object_value="bandit_camp",
            scene_locations=("The Bandit Camp", "The Goblin Market"),
        ),
    ),
    (
        "green_hand_camp_fallout_paid",
        CampaignFact(
            fact_id="story:hero:green_hand_camp_fallout_paid",
            kind="story_resolution",
            subject_id="hero",
            predicate="paid_bandit_camp_green_hand_heat",
            object_value="bandit_camp",
            scene_locations=("The Bandit Camp", "The Goblin Market"),
        ),
    ),
    (
        "green_hand_camp_fallout_fought",
        CampaignFact(
            fact_id="story:hero:green_hand_camp_fallout_fought",
            kind="story_resolution",
            subject_id="hero",
            predicate="fought_bandit_camp_green_hand_second",
            object_value="bandit_camp",
            scene_locations=("The Bandit Camp", "The Goblin Market"),
        ),
    ),
    (
        "broken_moon_wharf_known",
        CampaignFact(
            fact_id="story:hero:broken_moon_wharf_known",
            kind="story_resolution",
            subject_id="hero",
            predicate="learned_broken_moon_wharf",
            object_value="broken_moon_wharf",
            scene_locations=(
                "The Broken Moon Wharf",
                "The Moonbroken Landing",
                "The Goblin Market",
                "The Soft Ledger Cut",
                "The Shrine of the Forgotten",
            ),
        ),
    ),
    (
        "broken_moon_wharf_complete",
        CampaignFact(
            fact_id="story:hero:broken_moon_wharf_complete",
            kind="story_resolution",
            subject_id="hero",
            predicate="closed_broken_moon_wharf_crate",
            object_value="broken_moon_wharf",
            scene_locations=(
                "The Broken Moon Wharf",
                "The Moonbroken Landing",
                "The Goblin Market",
                "The Shrine of the Forgotten",
            ),
        ),
    ),
    (
        "broken_moon_sera_persuaded",
        CampaignFact(
            fact_id="story:hero:broken_moon_sera_persuaded",
            kind="story_resolution",
            subject_id="hero",
            predicate="persuaded_sera_release_crate",
            object_value="broken_moon_wharf",
            scene_locations=("The Broken Moon Wharf", "The Goblin Market", "The Shrine of the Forgotten"),
        ),
    ),
    (
        "broken_moon_sera_bought",
        CampaignFact(
            fact_id="story:hero:broken_moon_sera_bought",
            kind="story_resolution",
            subject_id="hero",
            predicate="bought_sera_crate_hush",
            object_value="broken_moon_wharf",
            scene_locations=("The Broken Moon Wharf", "The Goblin Market", "The Shrine of the Forgotten"),
        ),
    ),
    (
        "broken_moon_sera_defeated",
        CampaignFact(
            fact_id="story:hero:broken_moon_sera_defeated",
            kind="story_resolution",
            subject_id="hero",
            predicate="defeated_sera_at_wharf",
            object_value="broken_moon_wharf",
            scene_locations=("The Broken Moon Wharf", "The Goblin Market", "The Shrine of the Forgotten"),
        ),
    ),
    (
        "broken_moon_sera_exposed",
        CampaignFact(
            fact_id="story:hero:broken_moon_sera_exposed",
            kind="story_resolution",
            subject_id="hero",
            predicate="copied_broken_moon_crate_seals",
            object_value="broken_moon_wharf",
            scene_locations=("The Broken Moon Wharf", "The Shrine of the Forgotten"),
        ),
    ),
    (
        "green_hand_vex_persuaded",
        CampaignFact(
            fact_id="story:hero:green_hand_vex_persuaded",
            kind="story_resolution",
            subject_id="hero",
            predicate="persuaded_vex_stop_brass_wagons",
            object_value="north_brass_yard",
            scene_locations=("The North Brass Yard", "The Goblin Market", "The Shrine of the Forgotten"),
        ),
    ),
    (
        "green_hand_vex_bought_off",
        CampaignFact(
            fact_id="story:hero:green_hand_vex_bought_off",
            kind="story_resolution",
            subject_id="hero",
            predicate="bought_vex_hush_for_brass",
            object_value="north_brass_yard",
            scene_locations=("The North Brass Yard", "The Goblin Market", "The Shrine of the Forgotten"),
        ),
    ),
    (
        "green_hand_vex_defeated",
        CampaignFact(
            fact_id="story:hero:green_hand_vex_defeated",
            kind="story_resolution",
            subject_id="hero",
            predicate="defeated_vex_enforcers",
            object_value="north_brass_yard",
            scene_locations=("The North Brass Yard", "The Goblin Market", "The Shrine of the Forgotten"),
        ),
    ),
    (
        "green_hand_vex_exposed",
        CampaignFact(
            fact_id="story:hero:green_hand_vex_exposed",
            kind="evidence",
            subject_id="hero",
            predicate="copied_vex_brass_manifests",
            object_value="north_brass_yard",
            scene_locations=("The North Brass Yard", "The Shrine of the Forgotten"),
        ),
    ),
    (
        "green_hand_lore",
        CampaignFact(
            fact_id="evidence:hero:green_hand_fence_brand",
            kind="decoded_mark",
            subject_id="hero",
            predicate="identified_green_hand_fence_brand",
            object_value="goblin_market_fence_brand",
            scene_locations=(
                "The Shrine of the Forgotten",
                "The Goblin Market",
                "The Bandit Camp",
            ),
        ),
    ),
    (
        "green_hand_pressed_on_nib",
        CampaignFact(
            fact_id="bargain:nib:green_hand_brand_pressed",
            kind="bargain",
            subject_id="nib",
            predicate="confronted_with_green_hand_fence_brand",
            object_value="shrine_brass_fence_admission",
            scene_locations=(
                "The Goblin Market",
                "The Shrine of the Forgotten",
                "The Bandit Camp",
            ),
        ),
    ),
    (
        "green_hand_smudged",
        CampaignFact(
            fact_id="evidence:hero:green_hand_smudged",
            kind="decoded_mark",
            subject_id="hero",
            predicate="smudged_green_hand_fragment",
            object_value="map_fragment",
            scene_locations=("The Shrine of the Forgotten",),
        ),
    ),
    (
        "disc_clue_goblin_market",
        CampaignFact(
            fact_id="clue:market:nib_stall_brass_rumor",
            kind="discovery",
            subject_id="nib",
            predicate="inspected_nib_stall_for_stolen_brass",
            object_value="shrine_bell_market_rumor",
            scene_locations=("The Goblin Market", "The Shrine of the Forgotten"),
        ),
    ),
    (
        "disc_clue_vault_of_echoes",
        CampaignFact(
            fact_id="clue:vault:shrine_tag_keyring",
            kind="discovery",
            subject_id="hero",
            predicate="studied_vault_shrine_tag_keyring",
            object_value="return_what_was_stolen",
            scene_locations=(
                "The Vault of Echoes",
                "The Shrine of the Forgotten",
                "The Goblin Market",
            ),
        ),
    ),
    (
        "pit_rim_captive_echo_studied",
        CampaignFact(
            fact_id="clue:pit:captive_rim_echo",
            kind="discovery",
            subject_id="hero",
            predicate="studied_pit_rim_captive_echo",
            object_value="pre_warden_captive_consequence",
            scene_locations=("The Bell Warden's Pit", "The Vault of Echoes"),
        ),
    ),
    (
        "pit_toll_carving_studied",
        CampaignFact(
            fact_id="clue:pit:warden_toll_carving",
            kind="discovery",
            subject_id="hero",
            predicate="studied_pit_warden_toll_carving",
            object_value="bell_chorus_wisdom_warning",
            scene_locations=("The Bell Warden's Pit", "The Vault of Echoes", "The Shrine of the Forgotten"),
        ),
    ),
    (
        "sage_vault_toll_lore",
        CampaignFact(
            fact_id="lore:vault:warden_toll_chorus",
            kind="discovery",
            subject_id="hero",
            predicate="learned_warden_toll_and_bell_chorus",
            object_value="wisdom_save_warning",
            scene_locations=("The Vault of Echoes", "The Bell Warden's Pit", "The Shrine of the Forgotten"),
        ),
    ),
    (
        "disc_clue_forgotten_crypt",
        CampaignFact(
            fact_id="clue:crypt:claw_marks_lid",
            kind="discovery",
            subject_id="hero",
            predicate="studied_sarcophagus_claw_marks",
            object_value="echo_shard_wards",
            scene_locations=(
                "The Forgotten Crypt",
                "The Vault of Echoes",
                "The Shrine of the Forgotten",
            ),
        ),
    ),
    (
        "crypt_sarcophagus_inspected",
        CampaignFact(
            fact_id="clue:crypt:sarcophagus_opened",
            kind="discovery",
            subject_id="hero",
            predicate="opened_crypt_sarcophagus_wards",
            object_value="echo_shard_visible",
            scene_locations=(
                "The Forgotten Crypt",
                "The Vault of Echoes",
                "The Shrine of the Forgotten",
            ),
        ),
    ),
    (
        "crypt_relic_claimed",
        CampaignFact(
            fact_id="loot:crypt:echo_shard_claimed",
            kind="discovery",
            subject_id="hero",
            predicate="claimed_crypt_echo_shard",
            object_value="echo_shard",
            scene_locations=(
                "The Forgotten Crypt",
                "The Vault of Echoes",
                "The Shrine of the Forgotten",
                "The Underground River",
            ),
        ),
    ),
    (
        "bandit_bounty_read",
        CampaignFact(
            fact_id="clue:bandit:bounty_market_fence",
            kind="discovery",
            subject_id="bandit_camp",
            predicate="read_bounty_notice_for_fenced_shrine_goods",
            object_value="goblin_market_fence_route",
            scene_locations=("The Bandit Camp", "The Goblin Market", "The Shrine of the Forgotten"),
        ),
    ),
    (
        "bandit_bounty_pressed_on_nib",
        CampaignFact(
            fact_id="bargain:nib:camp_bounty_confronted",
            kind="bargain",
            subject_id="nib",
            predicate="confronted_with_camp_bounty_notice",
            object_value="shrine_goods_fence_admission",
            scene_locations=("The Goblin Market", "The Shrine of the Forgotten", "The Bandit Camp"),
        ),
    ),
    (
        "bandit_shrine_evidence",
        CampaignFact(
            fact_id="evidence:hero:bandit_ledger_secured",
            kind="secured_evidence",
            subject_id="hero",
            predicate="obtained_bandit_ledger",
            object_value="shrine_goods_ledger",
            scene_locations=("The Bandit Camp", "The Goblin Market", "The Sunken Corridor"),
        ),
    ),
    (
        "mc_helped_bandit",
        CampaignFact(
            fact_id="moral:bandit_camp:helped_wounded_bandit",
            kind="moral_choice",
            subject_id="bandit_camp",
            predicate="hero_helped_wounded_bandit",
            object_value="healing_potion",
            # Market (Nib) + Shrine (Caldus) + Corridor (Mara coda) reuse the same flag.
            scene_locations=(
                "The Bandit Camp",
                "The Goblin Market",
                "The Shrine of the Forgotten",
                "The Sunken Corridor",
            ),
        ),
    ),
    (
        "mc_refused_bandit",
        CampaignFact(
            fact_id="moral:bandit_camp:refused_wounded_bandit",
            kind="moral_choice",
            subject_id="bandit_camp",
            predicate="hero_refused_wounded_bandit",
            object_value="healing_potion",
            # Shrine omits bare refuse — Caldus learns after IOU hush (bargain fact), not camp cruelty.
            scene_locations=(
                "The Bandit Camp",
                "The Goblin Market",
                "The Sunken Corridor",
            ),
        ),
    ),
    (
        "mc_bandit_runner_cache_found",
        CampaignFact(
            fact_id="evidence:hero:bandit_runner_packing_slip",
            kind="secured_evidence",
            subject_id="hero",
            predicate="found_runner_packing_slip",
            object_value="green_hand_packing_slip",
            scene_locations=("The Goblin Market", "The Bandit Camp", "The Shrine of the Forgotten"),
        ),
    ),
    (
        "mc_bandit_slip_pressed",
        CampaignFact(
            fact_id="bargain:nib:runner_packing_slip_pressed",
            kind="bargain",
            subject_id="nib",
            predicate="pressed_with_runner_packing_slip",
            object_value="green_hand_admission",
            scene_locations=(
                "The Goblin Market",
                "The Shrine of the Forgotten",
                "The Sunken Corridor",
            ),
        ),
    ),
    (
        "mc_bandit_refuse_scrap_taken",
        CampaignFact(
            fact_id="evidence:hero:bandit_refuse_iou",
            kind="secured_evidence",
            subject_id="hero",
            predicate="took_refused_bandit_iou",
            object_value="bloodstained_iou",
            scene_locations=("The Bandit Camp", "The Goblin Market"),
        ),
    ),
    (
        "mc_bandit_refuse_iou_collected",
        CampaignFact(
            fact_id="bargain:nib:refuse_iou_hush",
            kind="bargain",
            subject_id="nib",
            predicate="paid_hush_for_refuse_iou",
            object_value="3_gp",
            scene_locations=(
                "The Goblin Market",
                "The Shrine of the Forgotten",
                "The Sunken Corridor",
            ),
        ),
    ),
    (
        "mc_freed_prisoner",
        CampaignFact(
            fact_id="moral:vault:freed_chained_scribe",
            kind="moral_choice",
            subject_id="hero",
            predicate="hero_freed_vault_scribe",
            object_value="chained_scribe",
            # Free text sends the scribe into the corridor — Mara/Nib/Caldus must see them.
            scene_locations=(
                "The Vault of Echoes",
                "The Sunken Corridor",
                "The Bell Warden's Pit",
                "The Shrine of the Forgotten",
                "The Goblin Market",
            ),
        ),
    ),
    (
        "mc_abandoned_prisoner",
        CampaignFact(
            fact_id="moral:vault:abandoned_chained_prisoner",
            kind="moral_choice",
            subject_id="hero",
            predicate="hero_abandoned_vault_prisoner",
            object_value="chained_prisoner",
            scene_locations=(
                "The Vault of Echoes",
                "The Sunken Corridor",
                "The Bell Warden's Pit",
                "The Shrine of the Forgotten",
                "The Goblin Market",
            ),
        ),
    ),
    (
        "corridor_answering_echo_studied",
        CampaignFact(
            fact_id="clue:corridor:answering_chain_echo",
            kind="discovery",
            subject_id="hero",
            predicate="studied_answering_vault_chain_echo",
            object_value="abandoned_prisoner_scrapes",
            scene_locations=(
                "The Sunken Corridor",
                "The Vault of Echoes",
                "The Shrine of the Forgotten",
                "The Goblin Market",
            ),
        ),
    ),
    (
        "nib_ledger_bargain_gold",
        CampaignFact(
            fact_id="bargain:nib:ledger_gold_buyout",
            kind="bargain",
            subject_id="nib",
            predicate="paid_hero_to_bury_ledger",
            object_value="5_gp",
            scene_locations=("The Goblin Market",),
        ),
    ),
    (
        "nib_ledger_bargain_discount",
        CampaignFact(
            fact_id="bargain:nib:ledger_potion_discount",
            kind="bargain",
            subject_id="nib",
            predicate="owed_potion_discount",
            object_value="5_gp_healing_potion",
            scene_locations=("The Goblin Market",),
        ),
    ),
    (
        "nib_shop_healing_potion_bought",
        CampaignFact(
            fact_id="trade:nib:healing_potion_purchased",
            kind="trade",
            subject_id="nib",
            predicate="sold_healing_potion_to_hero",
            object_value="healing_potion",
            scene_locations=("The Goblin Market", "The Sunken Corridor"),
        ),
    ),
    (
        "nib_shop_shortsword_plus_1_bought",
        CampaignFact(
            fact_id="trade:nib:shortsword_plus_1_purchased",
            kind="trade",
            subject_id="nib",
            predicate="sold_enchanted_shortsword_to_hero",
            object_value="shortsword_plus_1",
            scene_locations=("The Goblin Market", "The Sunken Corridor"),
        ),
    ),
    (
        "disc_track_sunken_corridor",
        CampaignFact(
            fact_id="clue:corridor:wet_tracks_to_shrine",
            kind="discovery",
            subject_id="hero",
            predicate="studied_wet_footprints_toward_shrine",
            object_value="shrine_door_trail",
            scene_locations=(
                "The Sunken Corridor",
                "The Shrine of the Forgotten",
                "The Underground River",
            ),
        ),
    ),
    (
        "disc_clue_sunken_corridor",
        CampaignFact(
            fact_id="clue:corridor:broken_moon_brass_token",
            kind="discovery",
            subject_id="hero",
            predicate="studied_broken_moon_brass_token",
            object_value="goblin_market_fence_mark",
            scene_locations=(
                "The Sunken Corridor",
                "The Goblin Market",
                "The Shrine of the Forgotten",
            ),
        ),
    ),
    (
        "corridor_brass_moon_pressed_on_nib",
        CampaignFact(
            fact_id="bargain:nib:broken_moon_token_pressed",
            kind="bargain",
            subject_id="nib",
            predicate="confronted_with_broken_moon_brass_token",
            object_value="shrine_brass_fence_admission",
            scene_locations=("The Goblin Market", "The Shrine of the Forgotten", "The Sunken Corridor"),
        ),
    ),
    (
        "nib_bell_persuasion_failed",
        CampaignFact(
            fact_id="challenge:nib:bell_persuasion_failed",
            kind="skill_challenge",
            subject_id="nib",
            predicate="resisted_the_hero_persuading_him_about_the_shrine_bell",
            object_value="persuasion_approach_spent",
            scene_locations=("The Goblin Market", "The Shrine of the Forgotten"),
        ),
    ),
    (
        "nib_bell_persuaded",
        CampaignFact(
            fact_id="bargain:nib:shrine_bell_persuaded",
            kind="bargain",
            subject_id="nib",
            predicate="released_the_shrine_bell_after_persuasion",
            object_value="persuasion",
            scene_locations=("The Goblin Market", "The Shrine of the Forgotten"),
        ),
    ),
    (
        "nib_bell_deception_used",
        CampaignFact(
            fact_id="bargain:nib:shrine_bell_bluff",
            kind="bargain",
            subject_id="nib",
            predicate="was_bluffed_over_the_shrine_bell",
            object_value="future_ledger_bargain_lost",
            scene_locations=("The Goblin Market", "The Shrine of the Forgotten"),
        ),
    ),
    (
        "nib_bell_intimidation_used",
        CampaignFact(
            fact_id="bargain:nib:shrine_bell_threat",
            kind="bargain",
            subject_id="nib",
            predicate="was_threatened_over_the_shrine_bell",
            object_value="future_ledger_bargain_lost",
            scene_locations=("The Goblin Market", "The Shrine of the Forgotten"),
        ),
    ),
    (
        "nib_ledger_traded_for_bell",
        CampaignFact(
            fact_id="bargain:nib:ledger_traded_for_shrine_bell",
            kind="bargain",
            subject_id="nib",
            predicate="kept_the_shrine_goods_ledger_in_exchange_for_the_bell",
            object_value="caldus_ledger_chorus_prep_lost",
            scene_locations=("The Goblin Market", "The Shrine of the Forgotten", "The Vault of Echoes"),
        ),
    ),
    (
        "mara_warned",
        CampaignFact(
            fact_id="warning:mara:waterway_danger",
            kind="npc_interaction",
            subject_id="mara",
            predicate="warned_hero_about_stalker",
            object_value="flooded_corridor",
            scene_locations=("The Sunken Corridor", "The Underground River"),
        ),
    ),
    (
        "river_chain_secured",
        CampaignFact(
            fact_id="challenge:river:ferry_chain_secured",
            kind="skill_challenge",
            subject_id="mara",
            predicate="hero_secured_ferry_chain",
            object_value="underground_river_crossing",
            scene_locations=(
                "The Sunken Corridor",
                "The Underground River",
                "The Forgotten Crypt",
                "The Shrine of the Forgotten",
                "The Goblin Market",
            ),
        ),
    ),
    (
        "river_chain_slipped",
        CampaignFact(
            fact_id="challenge:river:ferry_chain_slipped",
            kind="skill_challenge",
            subject_id="mara",
            predicate="hero_slipped_securing_ferry_chain",
            object_value="underground_river_crossing",
            scene_locations=("The Sunken Corridor", "The Underground River"),
        ),
    ),
    (
        "stalker_trail_found",
        CampaignFact(
            fact_id="challenge:corridor:stalker_trail_found",
            kind="skill_challenge",
            subject_id="mara",
            predicate="hero_marked_stalker_trail",
            object_value="flooded_corridor_stalker",
            scene_locations=("The Sunken Corridor", "The Shrine of the Forgotten"),
        ),
    ),
    (
        "corridor_stalker_spooked",
        CampaignFact(
            fact_id="challenge:corridor:stalker_spooked",
            kind="skill_challenge",
            subject_id="mara",
            predicate="hero_rattled_by_corridor_stalker",
            object_value="flooded_corridor_stalker",
            scene_locations=("The Sunken Corridor",),
        ),
    ),
    (
        "river_acrobatics_crossed",
        CampaignFact(
            fact_id="challenge:river:acrobatics_crossed",
            kind="skill_challenge",
            subject_id="mara",
            predicate="hero_balanced_ferry_crossing",
            object_value="underground_river_crossing",
            scene_locations=("The Sunken Corridor", "The Underground River", "The Forgotten Crypt"),
        ),
    ),
    (
        "river_acrobatics_slipped",
        CampaignFact(
            fact_id="challenge:river:acrobatics_slipped",
            kind="skill_challenge",
            subject_id="mara",
            predicate="hero_slipped_balancing_ferry",
            object_value="underground_river_crossing",
            scene_locations=("The Sunken Corridor", "The Underground River"),
        ),
    ),
    (
        "river_shard_parted",
        CampaignFact(
            fact_id="challenge:river:echo_shard_parted",
            kind="skill_challenge",
            subject_id="mara",
            predicate="hero_parted_river_with_echo_shard",
            object_value="underground_river_crossing",
            scene_locations=("The Sunken Corridor", "The Underground River", "The Forgotten Crypt"),
        ),
    ),
    (
        "warden_bell_weakness",
        CampaignFact(
            fact_id="prep:vault:echo_shard_bell_weakness",
            kind="preparation",
            subject_id="caldus",
            predicate="hero_mapped_warden_bells_with_echo_shard",
            object_value="bell_warden_first_strike_advantage",
            scene_locations=(
                "The Vault of Echoes",
                "The Shrine of the Forgotten",
                "The Sunken Corridor",
                "The Pit",
            ),
        ),
    ),
)

_NPC_HOME: dict[str, str] = {
    "caldus": "The Shrine of the Forgotten",
    "nib": "The Goblin Market",
    "mara": "The Sunken Corridor",
}

_RECALL_LINES: dict[str, str] = {
    "story:caldus:warden_victory_reported": (
        "Caldus remembers you brought word that the Bell Warden fell."
    ),
    "moral:caldus:stole_altar_offering": (
        "Caldus remembers you took gold from the cracked altar offering — pilgrim-marked coin draws heat at Nib's stall."
    ),
    "moral:caldus:respected_altar": (
        "Caldus remembers you left the pilgrims' altar offering untouched — that trust can buy charity at Nib's stall."
    ),
    "bargain:nib:pilgrim_favor_charity": (
        "Nib paid pilgrim charity gold after you reminded him Caldus trusts those who leave the altar offering."
    ),
    "bargain:nib:washed_pilgrim_coins": (
        "Nib washed the pilgrim marks from the altar coins you took — the market surcharge is gone."
    ),
    "evidence:caldus:bandit_ledger_shared": (
        "Caldus coached you on the Bell Chorus from the Shrine goods ledger — "
        "that easier first Wisdom save still waits in the Vault."
    ),
    "evidence:hero:bandit_ledger_secured": "You secured proof that bandits fenced stolen shrine goods.",
    "clue:market:nib_stall_brass_rumor": (
        "You inspected Nib's stall — stolen shrine brass gossip still heats his prices until "
        "Caldus sanctions the bell recovery."
    ),
    "clue:vault:shrine_tag_keyring": (
        "You studied a rusted vault key ring whose shrine tag reads 'return what was stolen' — "
        "Caldus at the shrine still waits on that charge."
    ),
    "clue:pit:captive_rim_echo": (
        "You studied the pit rim's captive echo — chalk from a freed scribe or answering chains "
        "from the prisoner you left — before facing the Bell Warden."
    ),
    "clue:pit:warden_toll_carving": (
        "You studied the pit wall carving — 'The Warden keeps tolls even in death' — "
        "and learned the Bell Chorus will force a Wisdom save at half strength."
    ),
    "lore:vault:warden_toll_chorus": (
        "You learned the Bell Warden's toll lore — when the bells ring in unison at half strength, "
        "a Wisdom save decides whether the chorus dazes you."
    ),
    "clue:crypt:claw_marks_lid": (
        "You logged claw marks under the Forgotten Crypt sarcophagus lid — something tried to get out, "
        "and the echo shard wards still wait to be studied."
    ),
    "clue:crypt:sarcophagus_opened": (
        "You opened the Forgotten Crypt sarcophagus — an echo shard glows behind brittle wards; "
        "study them before claiming it, then take it to the Vault bells."
    ),
    "loot:crypt:echo_shard_claimed": (
        "You claimed the Forgotten Crypt's echo shard — take it to the Vault bells before the Pit, "
        "or spend it on the river crossing if that still blocks you."
    ),
    "clue:bandit:bounty_market_fence": (
        "A singed Bandit Camp bounty notice offered gold for proof that shrine goods were fenced "
        "to the Goblin Market — Nib still owes an answer."
    ),
    "bargain:nib:camp_bounty_confronted": (
        "You confronted Nib with the camp bounty notice — he admitted shrine brass moves through "
        "his stalls and the rumor still cools his prices."
    ),
    "evidence:hero:green_hand_fence_brand": (
        "You identified the green hand as a Goblin Market fence brand for stolen shrine brass — "
        "confront Nib with it before the mark cools."
    ),
    "bargain:nib:green_hand_brand_pressed": (
        "You pressed Nib with the green hand fence brand — he admitted shrine brass crates "
        "move through his stalls and the rumor still cools his greeting."
    ),
    "evidence:hero:green_hand_smudged": (
        "You smudged the shrine map fragment — Caldus can still finish naming the green hand."
    ),
    "moral:bandit_camp:helped_wounded_bandit": (
        "You helped a wounded bandit at the camp — word of that mercy reaches Nib, Caldus, and Mara."
    ),
    "moral:bandit_camp:refused_wounded_bandit": (
        "You refused a wounded bandit — hard justice Mara still hears along the corridor."
    ),
    "evidence:hero:bandit_runner_packing_slip": (
        "You pulled a green-hand packing slip from the loose fence board behind Nib's stall."
    ),
    "bargain:nib:runner_packing_slip_pressed": (
        "You pressed Nib with the runner's packing slip — he admitted the green hand fence mark."
    ),
    "evidence:hero:bandit_refuse_iou": (
        "You took a bloodstained IOU from the bandit you refused — it names Nib."
    ),
    "bargain:nib:refuse_iou_hush": (
        "Nib paid hush gold for the bloodstained IOU after you refused the wounded runner."
    ),
    "story:hero:green_hand_coda_ready": (
        "The brass road from landing to river is broken — Caldus waits to close the Green Hand war."
    ),
    "story:hero:green_hand_campaign_complete": (
        "Caldus closed the Green Hand campaign with lasting standing and a pilgrim draught."
    ),
    "story:hero:echo_ward_quest_accepted": (
        "You accepted Caldus's charge to face the Echo Ward in the Forgotten Crypt."
    ),
    "story:hero:echo_ward_complete": (
        "You resolved the Echo Ward — brass-fed haunt answered by bind, silence, or steel."
    ),
    "story:hero:echo_ward_bound": (
        "You bound the Echo Ward so pilgrims still hear a warning in the brass hum — "
        "an Echo warning charm marks that mercy at shrine and market."
    ),
    "story:hero:echo_ward_silenced": (
        "You silenced the Echo Ward — the memory of desecrated brass went dark; "
        "Caldus mourns the missing warning while Nib smells opportunity."
    ),
    "story:hero:echo_ward_fought": (
        "You shattered the Echo Ward haunt in steel — muted brass dust marks the blade-work; "
        "Caldus feels the missing warning, and Nib smells scavenger luck."
    ),
    "story:hero:echo_charm_shrine_blessing": (
        "You presented the Echo warning charm at the shrine — Caldus sealed its hum into a pilgrim "
        "blessing and taught the Soft Ledger hush-sign."
    ),
    "story:hero:soft_ledger_read": (
        "You read the courier's soft ledger cut — Green Hand brass routes opened from the market culvert."
    ),
    "story:hero:soft_ledger_pilgrim_door": (
        "You spent Caldus's pilgrim hush-sign at the Soft Ledger Cut — a chalk side door opened "
        "toward quieter river folk after Green Hand brass cooled."
    ),
    "story:hero:mara_pilgrim_pier_tip": (
        "Mara named the low chalk ferry approach — pilgrim pier tip when brass rumors run hot."
    ),
    "story:hero:waterway_silt_heart_named": (
        "Mara named the deeper pulse under the waterway — the silt-heart where Green Hand brass still turns."
    ),
    "story:hero:silt_heart_echo_settled": (
        "You answered the silt-heart pulse after the Echo Ward — the Underground River finally matched your crypt rite."
    ),
    "story:hero:silt_heart_echo_memory": (
        "You calmed the silt-heart with bound warning memory — the black water hummed like a pilgrim bell."
    ),
    "story:hero:silt_heart_echo_quiet": (
        "You hushed the silt-heart without waking another haunt — crypt silence bought the ferry stones."
    ),
    "story:hero:silt_heart_echo_steel": (
        "Steel ended the echo-touched remnant in the silt-heart — the river foamed once, then still."
    ),
    "story:hero:waterway_river_ledger_closed": (
        "Caldus closed the Underground River ledger after the silt-heart stilled — shrine brass stopped moving through the mud."
    ),
    "story:hero:waterway_pilgrim_watch_named": (
        "Caldus named a pilgrim watch in the Sunken Corridor — smugglers are not the only risk after the river ledger closed."
    ),
    "story:hero:waterway_pilgrim_watch_complete": (
        "You walked Caldus's pilgrim watch and read wet chalk where runners still cross the flood."
    ),
    "story:hero:soft_ledger_silt_market_hush_collected": (
        "Nib honored the Soft Ledger crossing hush on his potion counter at the Goblin Market."
    ),
    "story:hero:waterway_market_fence_line_heard": (
        "You heard Nib's fence-line gossip after the river ledger closed — runners still trade rumors behind his boards."
    ),
    "story:hero:waterway_fence_chalk_secured": (
        "You recovered wet brass chalk from the loose fence board behind Nib's stall — rumor that shrine brass died in the silt."
    ),
    "story:hero:waterway_market_gossip_sealed": (
        "Caldus burned the wet brass chalk rumor in the shrine ledger — pilgrims stop paying Nib's post-war fence tax."
    ),
    "story:hero:river_brass_scavenge_known": (
        "You learned Green Hand brass still washes The Underground River where scavengers pick the silt."
    ),
    "story:hero:river_brass_scavenge_complete": (
        "You settled the river brass scavengers and cleared the silt crate."
    ),
    "story:hero:river_brass_scavenge_deal": (
        "You bargained river scavengers off the Green Hand silt crate."
    ),
    "story:hero:river_brass_scavenge_paid": (
        "You bought river scavengers off the Green Hand silt crate with gold."
    ),
    "story:hero:river_brass_scavenge_fought": (
        "You defeated river scavengers over the Green Hand silt crate."
    ),
    "story:hero:river_brass_scavenge_recovered": (
        "You recovered silt-stained seals from the river brass crate for Caldus."
    ),
    "story:hero:green_hand_camp_fallout_known": (
        "You learned the Bandit Camp wants a cut after the Green Hand pier went quiet."
    ),
    "story:hero:green_hand_camp_fallout_complete": (
        "You settled the Bandit Camp's Green Hand brass heat."
    ),
    "story:hero:green_hand_camp_fallout_deal": (
        "You cut a quiet deal with the Bandit Camp over leftover Green Hand brass."
    ),
    "story:hero:green_hand_camp_fallout_paid": (
        "You paid camp heat gold to quiet the Bandit Camp after the pier closed."
    ),
    "story:hero:green_hand_camp_fallout_fought": (
        "You defeated the captain's second in the Bandit Camp Green Hand fallout."
    ),
    "story:hero:broken_moon_wharf_known": (
        "You learned Soft Ledger scrap still names The Broken Moon Wharf — the last shrine-brass crate."
    ),
    "story:hero:broken_moon_wharf_complete": (
        "You closed the last Green Hand crate at the Broken Moon Wharf."
    ),
    "story:hero:broken_moon_sera_persuaded": (
        "You persuaded Sera to release the broken-moon crate without a fight."
    ),
    "story:hero:broken_moon_sera_bought": (
        "You bought Sera's hush and unlocked the broken-moon crate with gold."
    ),
    "story:hero:broken_moon_sera_defeated": (
        "You defeated Sera's dock toughs and took the pier cache."
    ),
    "story:hero:broken_moon_sera_exposed": (
        "You copied the broken-moon crate seals for Caldus."
    ),
    "story:hero:green_hand_adventure_complete": (
        "You ended the Green Hand's north brass racket at the North Brass Yard."
    ),
    "story:hero:green_hand_vex_persuaded": (
        "You persuaded Vex to stop the shrine-brass wagons — Nib's stall cools for quieter coin."
    ),
    "story:hero:green_hand_vex_bought_off": (
        "You bought Vex's hush for the north brass road — Nib softens potions while the wagons stay quiet."
    ),
    "story:hero:green_hand_vex_defeated": (
        "You cut down Vex's enforcers at the brass yard — Nib heats prices; word of steel travels."
    ),
    "story:hero:green_hand_vex_exposed": (
        "You copied Vex's brass manifests and brought proof to Caldus — the shrine coffer answered."
    ),
    "moral:vault:freed_chained_scribe": (
        "You freed the chained vault scribe — chalk arrows, Mara's lantern, and Nib's softer potions "
        "still mark that quiet mercy (noisy frees buy no market discount)."
    ),
    "prep:vault:scribe_chalk_chorus": (
        "You studied the freed scribe's chalk — their Bell Chorus rhythm tip still steadies the pit."
    ),
    "prep:vault:scribe_chalk_ruined": (
        "The noisy free ruined the scribe's chalk — their Bell Chorus tip is gone for this chapter."
    ),
    "prep:vault:detect_magic_chorus": (
        "Detect Magic mapped the vault bells — their Bell Chorus rhythm tip still steadies the pit."
    ),
    "loot:bandit_camp:captain_abandoned_stash": (
        "You returned to the emptied Bandit Camp and looted the captain's abandoned stash."
    ),
    "prep:vault:camp_captain_chorus": (
        "A Bell Chorus scrap from the captain's stash still steadies the first pit save."
    ),
    "moral:vault:abandoned_chained_prisoner": (
        "You left the vault prisoner chained — answering scrapes still reach the corridor, "
        "Caldus withholds shrine healing, and Nib charges potion heat."
    ),
    "clue:corridor:answering_chain_echo": (
        "You studied the answering chain scrapes in the Sunken Corridor — the abandoned prisoner "
        "still listens from the Vault, and Mara and Nib already know the cost."
    ),
    "bargain:nib:ledger_gold_buyout": "Nib paid you hush money after you confronted him with the bandit ledger.",
    "bargain:nib:ledger_potion_discount": "Nib owes you a one-time healing potion discount from the ledger bargain.",
    "challenge:nib:bell_persuasion_failed": (
        "Nib resisted your appeal for the shrine bell — that Persuasion approach is spent, but proof and other approaches remain."
    ),
    "bargain:nib:shrine_bell_persuaded": (
        "You won the shrine bell by reasoning with Nib — he remembers that you gave him room to hand it over."
    ),
    "bargain:nib:shrine_bell_bluff": (
        "You used a bluff over the shrine bell — Nib will not bargain with you over the Bandit Camp ledger."
    ),
    "bargain:nib:shrine_bell_threat": (
        "You threatened Nib over the shrine bell — he will not bargain with you over the Bandit Camp ledger."
    ),
    "bargain:nib:ledger_traded_for_shrine_bell": (
        "You traded the Shrine goods ledger to Nib for the bell — Caldus cannot use those pages to prepare you for the Bell Chorus."
    ),
    "trade:nib:healing_potion_purchased": (
        "Nib remembers you bought a healing potion at his stall — repeat fence talk stays wary."
    ),
    "trade:nib:shortsword_plus_1_purchased": (
        "Nib remembers the enchanted shortsword left his counter — no second blade while that sale still names you."
    ),
    "clue:corridor:wet_tracks_to_shrine": (
        "You studied wet footprints in the Sunken Corridor — they lead under the shrine doors, "
        "and Mara's lantern already caught the same trail."
    ),
    "clue:corridor:broken_moon_brass_token": (
        "You logged a brass token stamped with a broken moon in the corridor silt — "
        "a Goblin Market fence mark Mara and Nib both recognize."
    ),
    "bargain:nib:broken_moon_token_pressed": (
        "You pressed Nib with the broken-moon brass token — he admitted shrine brass moves "
        "through his stalls and the rumor still cools his greeting."
    ),
    "warning:mara:waterway_danger": "Mara already warned you about something stalking the waterway.",
    "challenge:river:ferry_chain_secured": (
        "You secured the Underground River ferry chain — Mara knows the crossing holds, "
        "and Nib softens potions while that safer goods route lasts."
    ),
    "challenge:river:ferry_chain_slipped": (
        "The ferry chain slipped when you tried to secure it — Mara noticed your wet boots."
    ),
    "challenge:corridor:stalker_trail_found": (
        "You marked the flooded stalker's trail toward the shrine — Mara knows you faced it."
    ),
    "challenge:corridor:stalker_spooked": (
        "The corridor stalker rattled you once — Mara can read that tension."
    ),
    "challenge:river:acrobatics_crossed": (
        "You balanced across the Underground River ferry chain without lashing it down."
    ),
    "challenge:river:acrobatics_slipped": (
        "You slipped while balancing the ferry chain — the current still waits."
    ),
    "challenge:river:echo_shard_parted": (
        "You spent an Echo shard parting the Underground River — Mara knows that cost."
    ),
    "prep:vault:echo_shard_bell_weakness": (
        "You spent an Echo shard mapping a flaw in the Vault bells — Caldus and Mara can sense that spent insight."
    ),
}


def _fact_rows(character: CharacterState) -> list[dict[str, Any]]:
    rows = getattr(character, "campaign_facts", None)
    if not isinstance(rows, list):
        character.campaign_facts = []
        return character.campaign_facts
    return rows


def _retention_sort_key(row: dict[str, Any]) -> tuple[int, str]:
    """Older journal turns drop first; legacy/backfill (turn 0) kept until cap forces trim."""
    turn = int(row.get("created_turn") or 0)
    age = turn if turn > 0 else 2_147_483_647
    return (age, str(row.get("fact_id", "")))


def _trim_facts(rows: list[dict[str, Any]]) -> None:
    if len(rows) <= MAX_CAMPAIGN_FACTS:
        return
    active = [r for r in rows if r.get("status") == FACT_STATUS_ACTIVE]
    kept = sorted(active, key=_retention_sort_key)[-MAX_CAMPAIGN_FACTS:]
    kept_ids = {r["fact_id"] for r in kept}
    character_ids = [r for r in rows if r.get("fact_id") in kept_ids]
    rows[:] = sorted(
        character_ids,
        key=lambda r: (int(r.get("created_turn") or 0), str(r.get("fact_id", ""))),
    )


def record_campaign_fact(
    character: CharacterState,
    fact: CampaignFact,
    *,
    created_turn: int | None = None,
) -> bool:
    """Insert or refresh a fact idempotently. Returns True if storage changed."""
    rows = _fact_rows(character)
    turn = character.turn_count if created_turn is None else created_turn
    payload = fact.as_dict()
    payload["created_turn"] = turn if not payload.get("created_turn") else payload["created_turn"]
    if payload.get("source_event_id") in (None, "", 0) and created_turn is None:
        # Pending provenance for facts authored during this engine turn. This
        # disambiguates them from legacy backfill rows that also use turn 0.
        payload["source_event_id"] = -1
    existing = next((r for r in rows if r.get("fact_id") == fact.fact_id), None)
    if existing:
        if existing.get("status") == payload["status"] and existing.get("predicate") == payload["predicate"]:
            return False
        rows.remove(existing)
    rows.append(payload)
    rows.sort(key=lambda r: (int(r.get("created_turn") or 0), str(r.get("fact_id", ""))))
    _trim_facts(rows)
    return True


def fulfill_campaign_fact(character: CharacterState, fact_id: str) -> bool:
    """Mark an existing fact fulfilled without deleting provenance. Returns True if changed."""
    rows = _fact_rows(character)
    existing = next((r for r in rows if r.get("fact_id") == fact_id), None)
    if not existing:
        return False
    if existing.get("status") == FACT_STATUS_FULFILLED:
        return False
    existing["status"] = FACT_STATUS_FULFILLED
    return True


FACT_GREEN_HAND_SMUDGED = "evidence:hero:green_hand_smudged"
FACT_GREEN_HAND_LORE = "evidence:hero:green_hand_fence_brand"


def reconcile_legacy_campaign_facts(character: CharacterState) -> None:
    """Idempotent backfill from quest flags for older saves (persists into campaign_facts)."""
    flags = character.quest_flags
    for flag_name, template in _LEGACY_FLAG_FACTS:
        if not flags.get(flag_name):
            continue
        # Lore supersedes the smudged intermediate — do not re-activate it from flags.
        if flag_name == "green_hand_smudged" and flags.get("green_hand_lore"):
            continue
        spec = CampaignFact(
            fact_id=template.fact_id,
            kind=template.kind,
            subject_id=template.subject_id,
            predicate=template.predicate,
            object_value=template.object_value,
            created_turn=0,
            status=FACT_STATUS_ACTIVE,
            scene_locations=template.scene_locations,
        )
        record_campaign_fact(character, spec, created_turn=0)
    if flags.get("green_hand_lore"):
        fulfill_campaign_fact(character, FACT_GREEN_HAND_SMUDGED)


def record_fact_for_quest_flag(character: CharacterState, flag_name: str) -> bool:
    """Record the canonical fact tied to a quest flag (if any)."""
    for required_flag, template in _LEGACY_FLAG_FACTS:
        if required_flag != flag_name:
            continue
        return record_campaign_fact(character, template)
    return False


def _coerce_fact_row(raw: Any) -> dict[str, Any] | None:
    if not isinstance(raw, dict):
        return None
    fact_id = raw.get("fact_id")
    if not fact_id or not str(fact_id).strip():
        return None
    row = dict(raw)
    src = row.get("source_event_id")
    if src in ("", 0, "0", -1, "-1"):
        row.pop("source_event_id", None)
    return row


def reconcile_quest_flags_from_campaign_facts(character: CharacterState) -> None:
    """Restore authoritative quest flags from persisted campaign facts (reload safety)."""
    active_ids: set[str] = set()
    for raw in _fact_rows(character):
        row = _coerce_fact_row(raw)
        if not row or row.get("status", FACT_STATUS_ACTIVE) != FACT_STATUS_ACTIVE:
            continue
        active_ids.add(str(row["fact_id"]))
    if not active_ids:
        return
    flags = character.quest_flags
    for flag_name, template in _LEGACY_FLAG_FACTS:
        if flag_name == "green_hand_smudged" and flags.get("green_hand_lore"):
            continue
        if template.fact_id in active_ids:
            flags[flag_name] = True


def _effective_fact_rows(character: CharacterState) -> list[dict[str, Any]]:
    """Stored facts plus legacy flag-derived facts for read-only recall (no mutation)."""
    rows: list[dict[str, Any]] = []
    for raw in _fact_rows(character):
        if raw.get("status") != FACT_STATUS_ACTIVE:
            continue
        coerced = _coerce_fact_row(raw)
        if coerced:
            rows.append(coerced)
    # A fulfilled persisted fact is still authoritative: legacy flags must
    # not resurrect it in read-only recall.
    known_ids = {
        str(row["fact_id"])
        for raw in _fact_rows(character)
        if (row := _coerce_fact_row(raw)) is not None
    }
    flags = character.quest_flags
    for flag_name, template in _LEGACY_FLAG_FACTS:
        if not flags.get(flag_name) or template.fact_id in known_ids:
            continue
        if flag_name == "green_hand_smudged" and flags.get("green_hand_lore"):
            continue
        rows.append(template.as_dict())
        known_ids.add(template.fact_id)
    rows.sort(key=lambda r: (int(r.get("created_turn") or 0), str(r.get("fact_id", ""))))
    return rows


def fact_recall_line(fact_row: dict[str, Any]) -> str:
    fact_id = str(fact_row.get("fact_id", ""))
    if fact_id in _RECALL_LINES:
        return _RECALL_LINES[fact_id]
    subject = str(fact_row.get("subject_id", "someone"))
    predicate = fact_row.get("predicate", "acted")
    pred_text = str(predicate).replace("_", " ")
    if subject == "hero":
        return f"You {pred_text}."
    return f"{subject} recalls that the hero {pred_text}."


def _fact_relevant_to_npc(fact_row: dict[str, Any], npc_id: str) -> bool:
    subject = str(fact_row.get("subject_id", ""))
    fact_id = str(fact_row.get("fact_id", ""))
    if subject == npc_id:
        return True
    # Bandit moral axes: mercy reaches all three homes; bare refuse stays off Caldus until IOU hush.
    if fact_id == "moral:bandit_camp:helped_wounded_bandit":
        return npc_id in ("nib", "caldus", "mara")
    if fact_id == "moral:bandit_camp:refused_wounded_bandit":
        return npc_id in ("nib", "mara")
    if fact_id == "evidence:hero:bandit_refuse_iou":
        return npc_id in ("nib", "mara")
    if fact_id == "bargain:nib:refuse_iou_hush":
        return npc_id in ("nib", "mara", "caldus")
    if fact_id == "bargain:nib:runner_packing_slip_pressed":
        return npc_id in ("nib", "caldus", "mara")
    if subject == "hero" and npc_id in ("caldus", "nib", "mara"):
        return fact_row.get("kind") in ("secured_evidence", "moral_choice", "bargain")
    if fact_id in (
        "moral:vault:freed_chained_scribe",
        "moral:vault:abandoned_chained_prisoner",
        "prep:vault:scribe_chalk_chorus",
        "prep:vault:scribe_chalk_ruined",
        "prep:vault:detect_magic_chorus",
        "evidence:caldus:bandit_ledger_shared",
        "moral:caldus:respected_altar",
        "moral:caldus:stole_altar_offering",
    ) and npc_id in (
        "nib",
        "caldus",
        "mara",
    ):
        return True
    # Market altar bargains are paid at Nib's stall but Caldus at the shrine already knows.
    if fact_row.get("fact_id") in (
        "bargain:nib:pilgrim_favor_charity",
        "bargain:nib:washed_pilgrim_coins",
    ) and npc_id == "caldus":
        return True
    if fact_row.get("fact_id") == "prep:vault:echo_shard_bell_weakness" and npc_id in (
        "caldus",
        "mara",
    ):
        return True
    return False


def _fact_relevant_to_location(fact_row: dict[str, Any], location: str) -> bool:
    locs = fact_row.get("scene_locations") or []
    if locs and location in locs:
        return True
    subject = str(fact_row.get("subject_id", ""))
    home = _NPC_HOME.get(subject)
    if home and home == location:
        return True
    if subject == "hero" and location in ("The Goblin Market", "The Shrine of the Forgotten"):
        return fact_row.get("kind") in ("secured_evidence", "shared_evidence", "bargain")
    if subject == "bandit_camp" and location == "The Bandit Camp":
        return True
    if location == "The Shrine of the Forgotten" and fact_row.get("fact_id") in (
        "moral:bandit_camp:refused_wounded_bandit",
        "evidence:hero:bandit_refuse_iou",
    ):
        return False
    # Corridor Mara: bandit moral/IOU hush + Caldus Chorus briefing (covers older saves).
    if location == "The Sunken Corridor" and fact_row.get("fact_id") in (
        "moral:bandit_camp:helped_wounded_bandit",
        "moral:bandit_camp:refused_wounded_bandit",
        "bargain:nib:runner_packing_slip_pressed",
        "bargain:nib:refuse_iou_hush",
        "evidence:caldus:bandit_ledger_shared",
        "moral:vault:freed_chained_scribe",
        "moral:vault:abandoned_chained_prisoner",
        "prep:vault:scribe_chalk_chorus",
        "prep:vault:scribe_chalk_ruined",
        "prep:vault:detect_magic_chorus",
        "moral:caldus:respected_altar",
        "moral:caldus:stole_altar_offering",
    ):
        return True
    return False


def recall_campaign_facts(
    character: CharacterState,
    *,
    location: str | None = None,
    npc_id: str | None = None,
    limit: int = 12,
) -> list[dict[str, Any]]:
    """Relevant canonical facts for narration / ScenePackage (read-only)."""
    rows = _effective_fact_rows(character)
    filtered: list[dict[str, Any]] = []
    for row in rows:
        if npc_id and not _fact_relevant_to_npc(row, npc_id):
            continue
        if location and not _fact_relevant_to_location(row, location):
            continue
        filtered.append(dict(row))
    if limit > 0:
        filtered = filtered[-limit:]
    return filtered


def recall_lines_for_context(
    character: CharacterState,
    *,
    location: str | None = None,
    npc_id: str | None = None,
    limit: int = 8,
) -> list[str]:
    return [
        fact_recall_line(row)
        for row in recall_campaign_facts(
            character,
            location=location,
            npc_id=npc_id,
            limit=limit,
        )
    ]


def hydrate_campaign_facts_on_load(character: CharacterState) -> None:
    """Ensure list field exists; backfill legacy saves once per load."""
    rows = _fact_rows(character)
    cleaned = [r for r in rows if _coerce_fact_row(r)]
    if len(cleaned) != len(rows):
        rows[:] = cleaned
    reconcile_quest_flags_from_campaign_facts(character)
    reconcile_legacy_campaign_facts(character)
    from app.engine.silt_heart_echo import reconcile_silt_heart_ledger_hush
    from app.engine.story_beat_common import reconcile_story_combat_on_load

    reconcile_story_combat_on_load(character)
    reconcile_silt_heart_ledger_hush(character)


def stamp_campaign_fact_provenance(character: CharacterState, event_id: int) -> None:
    """After EventRecord flush: link facts created this commit to the journal row."""
    if event_id <= 0:
        return
    anchor_turn = character.turn_count - 1
    if anchor_turn < 0:
        return
    for row in _fact_rows(character):
        try:
            src = int(row.get("source_event_id"))
        except (TypeError, ValueError):
            src = None
        if src != -1:
            continue
        raw_turn = row.get("created_turn")
        try:
            row_turn = int(raw_turn) if raw_turn is not None else -1
        except (TypeError, ValueError):
            row_turn = -1
        if row_turn != anchor_turn:
            continue
        row["source_event_id"] = event_id

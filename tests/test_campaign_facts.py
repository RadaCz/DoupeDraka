"""DM-3 — structured campaign memory and consequence recall."""

from __future__ import annotations

import copy

from app.campaign_facts import (
    MAX_CAMPAIGN_FACTS,
    CampaignFact,
    fact_recall_line,
    recall_campaign_facts,
    record_campaign_fact,
    record_fact_for_quest_flag,
    stamp_campaign_fact_provenance,
)
from app.narrator import Narrator
from app.campaign_memory import effective_long_term_memory, structured_campaign_recall
from app.db import decode_character_state, encode_character_state
from app.director.scene_package import build_scene_package
from app.engine.chapter_one_prep import FLAG_VAULT_BRIEFED_BANDITS
from app.engine.economy_balance import healing_potion_price_gp
from app.engine.models import CharacterState
from app.engine.service import GameEngine
from app.memory_summarizer import merge_long_term_memory
from app.narration_dossier import scene_dossier_for_character

SHRINE = "The Shrine of the Forgotten"
MARKET = "The Goblin Market"
CELLAR = "The Whispering Cellar"


def _fighter() -> CharacterState:
    game = GameEngine()
    return game.create_character(1, "Hero", "human", "fighter")


def test_record_fact_idempotent_dedup():
    hero = _fighter()
    fact = CampaignFact(
        fact_id="test:hero:demo",
        kind="test",
        subject_id="hero",
        predicate="demo_predicate",
        object_value="x",
    )
    assert record_campaign_fact(hero, fact) is True
    assert record_campaign_fact(hero, fact) is False
    assert len(hero.campaign_facts) == 1


def test_no_fact_on_rejected_moral_choice_without_potion():
    game = GameEngine()
    hero = game.create_character(1, "Rogue", "halfling", "rogue")
    hero.location = "The Bandit Camp"
    hero.quest_flags["mc_wounded_bandit_seen"] = False
    result, _ = game.resolve_action(hero, "help the bandit", None)
    assert not result.state_changed
    assert not hero.quest_flags.get("mc_helped_bandit")
    assert not hero.campaign_facts


def test_moral_choice_records_canonical_fact():
    game = GameEngine()
    hero = game.create_character(1, "Fighter", "human", "fighter")
    hero.location = SHRINE
    hero.quest_flags["mc_altar_seen"] = False
    result, _ = game.resolve_action(hero, "respect the altar", None)
    assert result.state_changed
    ids = {row["fact_id"] for row in hero.campaign_facts}
    assert "moral:caldus:respected_altar" in ids


def test_persistence_encode_decode_reload():
    from dataclasses import asdict

    hero = _fighter()
    record_fact_for_quest_flag(hero, "mc_respected_altar")
    hero.quest_flags["mc_respected_altar"] = True
    payload = encode_character_state(asdict(hero))
    reloaded = decode_character_state(payload)
    from app.engine.equipment import load_character_state

    character = load_character_state(reloaded)
    assert any(f.get("fact_id") == "moral:caldus:respected_altar" for f in character.campaign_facts)


def test_backward_compat_old_payload_without_campaign_facts_field():
    from dataclasses import asdict

    hero = _fighter()
    raw = asdict(hero)
    raw.pop("campaign_facts", None)
    raw["quest_flags"] = {"mc_respected_altar": True}
    from app.engine.equipment import load_character_state

    loaded = load_character_state(raw)
    recall = recall_campaign_facts(loaded, location=SHRINE, npc_id="caldus")
    assert any(r["fact_id"] == "moral:caldus:respected_altar" for r in recall)


def test_soft_ledger_read_recall_uses_player_voice_not_double_hero():
    fact = {
        "fact_id": "story:hero:soft_ledger_read",
        "kind": "story_resolution",
        "subject_id": "hero",
        "predicate": "read_soft_ledger_cut",
        "object_value": "soft_ledger_cut",
        "status": "active",
    }
    line = fact_recall_line(fact)
    assert "hero recalls that the hero" not in line.casefold()
    assert "soft ledger" in line.casefold()


def test_warden_report_recall_localization_keeps_legacy_identity_and_npc_scope():
    from dataclasses import asdict

    raw = asdict(_fighter())
    raw.pop("campaign_facts", None)
    raw["location"] = SHRINE
    raw["quest_flags"] = {"caldus_warden_victory_reported": True}
    from app.engine.equipment import load_character_state

    hero = load_character_state(raw)

    caldus_recall = recall_campaign_facts(hero, location=SHRINE, npc_id="caldus")
    warden_report = next(
        row for row in caldus_recall if row["fact_id"] == "story:caldus:warden_victory_reported"
    )
    assert warden_report["kind"] == "story_report"
    assert warden_report["subject_id"] == "caldus"
    assert warden_report["predicate"] == "hero_reported_bell_warden_defeat"
    assert warden_report["object_value"] == "bell_warden"
    assert fact_recall_line(warden_report) == "Caldus remembers you brought word that the Bell Warden fell."
    # This fixture predates campaign_facts: legacy-flag recall keeps the stable
    # identity and must not broaden who knows.
    assert "source_event_id" not in warden_report
    nib_recall = recall_campaign_facts(hero, location=MARKET, npc_id="nib")
    assert not any(row["fact_id"] == warden_report["fact_id"] for row in nib_recall)


def test_irrelevant_memory_not_leaked_across_scenes():
    hero = _fighter()
    hero.quest_flags[FLAG_VAULT_BRIEFED_BANDITS] = True
    hero.location = CELLAR
    recall = recall_campaign_facts(hero, location=CELLAR)
    assert not any("bandit ledger" in fact_recall_line(r).casefold() for r in recall)
    shrine_recall = recall_campaign_facts(hero, location=SHRINE, npc_id="caldus")
    assert any(r["fact_id"] == "evidence:caldus:bandit_ledger_shared" for r in shrine_recall)


def test_scene_dossier_and_scene_package_share_facts():
    hero = _fighter()
    hero.location = SHRINE
    hero.quest_flags["vault_briefed_bandits"] = True
    dossier = scene_dossier_for_character(hero)
    pkg = build_scene_package(copy.deepcopy(hero))
    assert pkg is not None
    dossier_ids = {f["fact_id"] for f in dossier["campaign_facts"]}
    pkg_ids = {f["fact_id"] for f in pkg["campaign_recall"]}
    assert "evidence:caldus:bandit_ledger_shared" in dossier_ids
    assert dossier_ids == pkg_ids


def test_lite_and_normal_same_structured_recall():
    hero = _fighter()
    hero.location = MARKET
    hero.quest_flags["nib_ledger_bargain_discount"] = True
    record_fact_for_quest_flag(hero, "nib_ledger_bargain_discount")
    recall = structured_campaign_recall(hero, location=MARKET, npc_id="nib")
    fact_ids = {row["fact_id"] for row in recall}
    assert "bargain:nib:ledger_potion_discount" in fact_ids
    duplicate = structured_campaign_recall(copy.deepcopy(hero), location=MARKET, npc_id="nib")
    assert recall == duplicate


def test_journal_archive_unchanged():
    hero = _fighter()
    hero.long_term_memory = "Existing arc."
    merged = merge_long_term_memory(hero.long_term_memory, "New beat from journal.")
    assert "Existing arc." in merged
    assert effective_long_term_memory(hero) == "Existing arc."


def test_ledger_journey_persisted_and_recalled_after_leave_and_return():
    """Share bandit ledger with Caldus, leave shrine, return — memory + NPC acknowledgement."""
    game = GameEngine()
    hero = game.create_character(1, "Walker", "human", "fighter")
    hero.location = SHRINE
    hero.quest_flags.update(
        {
            "bandit_shrine_evidence": True,
            "bell_quest_complete": True,
            "vault_hint_given": True,
        }
    )
    hero.inventory.append("Shrine goods ledger")

    first, _ = game.resolve_action(hero, "talk to Caldus about the bandit ledger", None)
    assert first.state_changed
    assert hero.quest_flags.get(FLAG_VAULT_BRIEFED_BANDITS)
    assert any(f.get("fact_id") == "evidence:caldus:bandit_ledger_shared" for f in hero.campaign_facts)

    hero.location = MARKET
    at_market = recall_campaign_facts(hero, location=MARKET, npc_id="nib")
    assert not any(r["fact_id"] == "evidence:caldus:bandit_ledger_shared" for r in at_market)

    hero.location = SHRINE
    recall = recall_campaign_facts(hero, location=SHRINE, npc_id="caldus")
    assert any(r["fact_id"] == "evidence:caldus:bandit_ledger_shared" for r in recall)

    second, _ = game.resolve_action(hero, "talk to Caldus about the bandit ledger", None)
    assert not second.state_changed
    assert any("ledger" in e.casefold() for e in second.events)
    assert "Bell Chorus" in " ".join(second.events)


def test_stamp_provenance_after_committed_turn():
    hero = _fighter()
    hero.turn_count = 3
    record_campaign_fact(
        hero,
        CampaignFact(
            fact_id="test:stamp:one",
            kind="test",
            subject_id="caldus",
            predicate="demo",
        ),
    )
    row = next(r for r in hero.campaign_facts if r["fact_id"] == "test:stamp:one")
    assert row["source_event_id"] == -1
    hero.turn_count = 4
    stamp_campaign_fact_provenance(hero, 90210)
    row = next(r for r in hero.campaign_facts if r["fact_id"] == "test:stamp:one")
    assert row["source_event_id"] == 90210
    assert row.get("source_event_id") != 0


def test_legacy_backfill_facts_survive_trim_before_recent_noise():
    hero = _fighter()
    hero.quest_flags["vault_briefed_bandits"] = True
    record_fact_for_quest_flag(hero, "vault_briefed_bandits")
    for i in range(MAX_CAMPAIGN_FACTS + 5):
        record_campaign_fact(
            hero,
            CampaignFact(
                fact_id=f"noise:{i}",
                kind="test",
                subject_id="hero",
                predicate="noop",
            ),
            created_turn=i + 1,
        )
    ids = {r["fact_id"] for r in hero.campaign_facts}
    assert "evidence:caldus:bandit_ledger_shared" in ids


def test_malformed_fact_rows_skipped_on_recall():
    hero = _fighter()
    hero.campaign_facts = [
        {"kind": "broken"},
        {
            "fact_id": "ok:1",
            "status": "active",
            "predicate": "x",
            "subject_id": "caldus",
            "scene_locations": [SHRINE],
        },
    ]
    recall = recall_campaign_facts(hero, location=SHRINE)
    assert len(recall) == 1
    assert recall[0]["fact_id"] == "ok:1"


def test_narrator_system_prompt_includes_campaign_recall():
    hero = _fighter()
    hero.location = SHRINE
    hero.quest_flags["vault_briefed_bandits"] = True
    from app.api import build_narration_context

    context = build_narration_context(hero, "talk to Caldus", ("Caldus nods.",), [])
    prompt = Narrator.system_prompt(context)
    assert "Canonical campaign memories" in prompt
    assert "ledger" in prompt.casefold()


def test_narration_context_uses_resolved_npc_target_for_czech_open_intent():
    hero = _fighter()
    hero.location = SHRINE
    hero.quest_flags["mc_respected_altar"] = True
    hero.quest_flags["river_chain_secured"] = True
    record_fact_for_quest_flag(hero, "mc_respected_altar")
    record_fact_for_quest_flag(hero, "river_chain_secured")
    from app.api import build_narration_context

    context = build_narration_context(
        hero,
        "Promluvím si s Caldusem o chrámovém zvonu",
        ("Caldus listens.",),
        [],
        resolution={"target_refs": ["caldus"]},
    )

    recall_ids = {row["fact_id"] for row in context.scene_dossier["campaign_facts"]}
    assert "moral:caldus:respected_altar" in recall_ids
    assert "challenge:river:ferry_chain_secured" not in recall_ids
    from app.narrator import Narrator

    assert "ferry" not in Narrator.system_prompt(context).casefold()


def test_english_talk_action_uses_existing_npc_action_resolver_for_recall():
    hero = _fighter()
    hero.location = SHRINE
    hero.quest_flags["vault_briefed_bandits"] = True
    from app.api import build_narration_context

    context = build_narration_context(hero, "talk to Caldus", ("Caldus nods.",), [])

    assert any(
        row["fact_id"] == "evidence:caldus:bandit_ledger_shared"
        for row in context.scene_dossier["campaign_facts"]
    )


def test_dm2b_mara_talk_unchanged_without_extra_memory():
    game = GameEngine()
    hero = game.create_character(1, "Walker", "human", "fighter")
    hero.location = "The Sunken Corridor"
    first, _ = game.resolve_action(hero, "talk to Mara", None)
    assert first.state_changed
    assert hero.quest_flags.get("mara_warned")
    hero.quest_flags["bandit_shrine_evidence"] = True
    second, _ = game.resolve_action(hero, "talk to Mara", None)
    assert any("bandit" in e.casefold() for e in second.events)


REFUSE_FACT = "moral:bandit_camp:refused_wounded_bandit"
MERCY_FACT = "moral:bandit_camp:helped_wounded_bandit"


def test_bandit_moral_recall_paired_positive_and_negative_by_npc():
    """Mercy reaches Caldus; bare refuse does not — IOU hush reopens Caldus recall."""
    game = GameEngine()
    helped = game.create_character(1, "Mercy", "human", "fighter")
    helped.location = MARKET
    helped.quest_flags["mc_helped_bandit"] = True
    record_fact_for_quest_flag(helped, "mc_helped_bandit")
    assert any(
        r["fact_id"] == MERCY_FACT for r in recall_campaign_facts(helped, npc_id="caldus")
    )
    assert not any(
        r["fact_id"] == REFUSE_FACT for r in recall_campaign_facts(helped, npc_id="caldus")
    )

    refused = game.create_character(2, "Hard", "human", "fighter")
    refused.location = MARKET
    refused.quest_flags["mc_refused_bandit"] = True
    record_fact_for_quest_flag(refused, "mc_refused_bandit")
    assert any(
        r["fact_id"] == REFUSE_FACT for r in recall_campaign_facts(refused, npc_id="mara")
    )
    assert any(
        r["fact_id"] == REFUSE_FACT for r in recall_campaign_facts(refused, npc_id="nib")
    )
    assert not any(
        r["fact_id"] == REFUSE_FACT for r in recall_campaign_facts(refused, npc_id="caldus")
    )
    assert not any(
        r["fact_id"] == MERCY_FACT for r in recall_campaign_facts(refused, npc_id="mara")
    )
    refused.location = SHRINE
    assert not any(
        r["fact_id"] == REFUSE_FACT
        for r in recall_campaign_facts(refused, location=SHRINE, npc_id="caldus")
    )

    refused.quest_flags["mc_bandit_refuse_iou_collected"] = True
    record_fact_for_quest_flag(refused, "mc_bandit_refuse_iou_collected")
    assert any(
        r["fact_id"] == "bargain:nib:refuse_iou_hush"
        for r in recall_campaign_facts(refused, location=SHRINE, npc_id="caldus")
    )


def test_superseded_green_hand_clue_is_not_recalled_from_legacy_flags():
    from app.campaign_facts import (
        FACT_GREEN_HAND_LORE,
        FACT_GREEN_HAND_SMUDGED,
        hydrate_campaign_facts_on_load,
    )

    hero = _fighter()
    hero.quest_flags["green_hand_smudged"] = True
    record_fact_for_quest_flag(hero, "green_hand_smudged")
    hero.quest_flags["green_hand_lore"] = True
    hydrate_campaign_facts_on_load(hero)
    ids = {row["fact_id"] for row in recall_campaign_facts(hero, limit=0)}
    assert FACT_GREEN_HAND_LORE in ids
    assert FACT_GREEN_HAND_SMUDGED not in ids

    # Legacy saves may contain only the flags, including both stages.
    hero.campaign_facts = []
    ids = {row["fact_id"] for row in recall_campaign_facts(hero, limit=0)}
    assert FACT_GREEN_HAND_LORE in ids
    assert FACT_GREEN_HAND_SMUDGED not in ids


def _green_hand_mid_campaign_hero() -> CharacterState:
    game = GameEngine()
    hero = game.create_character(1, "Walker", "human", "fighter")
    hero.quest_flags.update(
        {
            "chapter_one_complete": True,
            "caldus_warden_victory_reported": True,
            "bell_quest_complete": True,
        }
    )
    return hero


def test_river_brass_fought_aftermath_at_shrine_and_market():
    hero = _green_hand_mid_campaign_hero()
    hero.quest_flags["river_brass_scavenge_known"] = True
    hero.quest_flags["river_brass_scavenge_complete"] = True
    hero.quest_flags["river_brass_scavenge_fought"] = True
    record_fact_for_quest_flag(hero, "river_brass_scavenge_complete")
    record_fact_for_quest_flag(hero, "river_brass_scavenge_fought")

    hero.location = SHRINE
    pkg = build_scene_package(hero)
    shrine_text = " ".join(pkg["description_facts"]).casefold()
    assert "river" in shrine_text or "silt" in shrine_text or "steel" in shrine_text
    recall_ids = {row["fact_id"] for row in pkg["campaign_recall"]}
    assert "story:hero:river_brass_scavenge_fought" in recall_ids

    game = GameEngine()
    talk, _ = game.resolve_action(hero, "talk to Caldus", None)
    caldus = " ".join(talk.events).casefold()
    assert "river" in caldus and ("steel" in caldus or "scavenger" in caldus)

    hero.location = MARKET
    pkg_m = build_scene_package(hero)
    market_text = " ".join(pkg_m["description_facts"]).casefold()
    assert "river" in market_text or "silt" in market_text or "steel" in market_text
    nib, _ = game.resolve_action(hero, "talk to Nib", None)
    nib_text = " ".join(nib.events).casefold()
    assert "river" in nib_text and ("steel" in nib_text or "silt" in nib_text or "scavenger" in nib_text)


def test_green_hand_coda_ready_standing_at_shrine_and_market():
    hero = _green_hand_mid_campaign_hero()
    hero.quest_flags["river_brass_scavenge_complete"] = True
    hero.quest_flags["green_hand_coda_ready"] = True
    record_fact_for_quest_flag(hero, "river_brass_scavenge_complete")
    record_fact_for_quest_flag(hero, "green_hand_coda_ready")

    hero.location = SHRINE
    pkg = build_scene_package(hero)
    shrine_text = " ".join(pkg["description_facts"]).casefold()
    assert "caldus" in shrine_text and ("close" in shrine_text or "report" in shrine_text)
    recall_ids = {row["fact_id"] for row in pkg["campaign_recall"]}
    assert "story:hero:green_hand_coda_ready" in recall_ids

    game = GameEngine()
    talk, _ = game.resolve_action(hero, "talk to Caldus", None)
    caldus = " ".join(talk.events).casefold()
    assert "close" in caldus or "report" in caldus or "quiet" in caldus

    hero.location = MARKET
    pkg_m = build_scene_package(hero)
    market_text = " ".join(pkg_m["description_facts"]).casefold()
    assert "caldus" in market_text or "shrine" in market_text
    nib, _ = game.resolve_action(hero, "talk to Nib", None)
    nib_text = " ".join(nib.events).casefold()
    assert "caldus" in nib_text or "close" in nib_text or "green hand" in nib_text


def test_green_hand_quiet_standing_after_campaign_at_shrine_and_market():
    hero = _green_hand_mid_campaign_hero()
    hero.quest_flags.update(
        {
            "river_brass_scavenge_complete": True,
            "green_hand_coda_ready": True,
            "green_hand_campaign_complete": True,
            "green_hand_lasting_quiet_favor": True,
            "bell_quest_complete": True,
        }
    )
    record_fact_for_quest_flag(hero, "green_hand_campaign_complete")
    record_fact_for_quest_flag(hero, "green_hand_coda_ready")

    hero.location = SHRINE
    pkg = build_scene_package(hero)
    shrine_text = " ".join(pkg["description_facts"]).casefold()
    assert "quiet" in shrine_text or "caldus" in shrine_text
    recall_ids = {row["fact_id"] for row in pkg["campaign_recall"]}
    assert "story:hero:green_hand_campaign_complete" in recall_ids

    game = GameEngine()
    talk, _ = game.resolve_action(hero, "talk to Caldus", None)
    caldus = " ".join(talk.events).casefold()
    assert "quiet" in caldus

    hero.location = MARKET
    pkg_m = build_scene_package(hero)
    market_text = " ".join(pkg_m["description_facts"]).casefold()
    assert "quiet" in market_text or "caldus" in market_text
    nib, _ = game.resolve_action(hero, "talk to Nib", None)
    nib_text = " ".join(nib.events).casefold()
    assert "quiet" in nib_text or str(healing_potion_price_gp(hero.quest_flags)) in nib_text


def test_broken_moon_wharf_bought_aftermath_at_shrine_and_market():
    hero = _green_hand_mid_campaign_hero()
    hero.quest_flags["broken_moon_wharf_known"] = True
    hero.quest_flags["broken_moon_wharf_complete"] = True
    hero.quest_flags["broken_moon_sera_bought"] = True
    record_fact_for_quest_flag(hero, "broken_moon_wharf_complete")
    record_fact_for_quest_flag(hero, "broken_moon_sera_bought")

    hero.location = SHRINE
    pkg = build_scene_package(hero)
    shrine_text = " ".join(pkg["description_facts"]).casefold()
    assert "broken" in shrine_text or "moon" in shrine_text or "pier" in shrine_text or "wharf" in shrine_text
    recall_ids = {row["fact_id"] for row in pkg["campaign_recall"]}
    assert "story:hero:broken_moon_sera_bought" in recall_ids

    game = GameEngine()
    talk, _ = game.resolve_action(hero, "talk to Caldus", None)
    caldus = " ".join(talk.events).casefold()
    assert "sera" in caldus or "broken-moon" in caldus or "pier" in caldus

    hero.location = MARKET
    pkg_m = build_scene_package(hero)
    market_text = " ".join(pkg_m["description_facts"]).casefold()
    assert "broken" in market_text or "moon" in market_text or "pier" in market_text
    nib, _ = game.resolve_action(hero, "talk to Nib", None)
    nib_text = " ".join(nib.events).casefold()
    assert "sera" in nib_text or "broken" in nib_text or "pier" in nib_text


def test_echo_charm_payoff_chain_campaign_facts_recall_at_corridor_and_river():
    """Echo bound → charm blessing → ledger door → Mara pier tip — journal recall on corridor/river."""
    from app.director.chapter_one_catalog import CORRIDOR, RIVER
    from app.engine.green_hand_arc import SOFT_LEDGER

    hero = _green_hand_mid_campaign_hero()
    hero.quest_flags.update(
        {
            "echo_ward_bound": True,
            "echo_ward_complete": True,
            "green_hand_campaign_complete": True,
            "echo_charm_shrine_blessing": True,
            "soft_ledger_pilgrim_door": True,
            "mara_pilgrim_pier_tip": True,
        }
    )
    for flag in (
        "echo_ward_bound",
        "echo_ward_complete",
        "echo_charm_shrine_blessing",
        "soft_ledger_pilgrim_door",
        "mara_pilgrim_pier_tip",
    ):
        record_fact_for_quest_flag(hero, flag)

    hero.location = CORRIDOR
    pkg = build_scene_package(hero)
    corridor_text = " ".join(pkg["description_facts"]).casefold()
    assert "pilgrim" in corridor_text or "mara" in corridor_text or "ferry" in corridor_text
    recall_ids = {row["fact_id"] for row in pkg["campaign_recall"]}
    assert "story:hero:mara_pilgrim_pier_tip" in recall_ids
    assert "story:hero:soft_ledger_pilgrim_door" in recall_ids

    hero.location = RIVER
    pkg_r = build_scene_package(hero)
    river_text = " ".join(pkg_r["description_facts"]).casefold()
    assert "pilgrim" in river_text or "chalk" in river_text or "ferry" in river_text
    river_recall = {row["fact_id"] for row in pkg_r["campaign_recall"]}
    assert "story:hero:mara_pilgrim_pier_tip" in river_recall

    hero.location = SOFT_LEDGER
    ledger_recall = {row["fact_id"] for row in recall_campaign_facts(hero, location=SOFT_LEDGER)}
    assert "story:hero:soft_ledger_pilgrim_door" in ledger_recall

    game = GameEngine()
    hero.location = CORRIDOR
    hero.quest_flags["mara_warned"] = True
    talk, _ = game.resolve_action(hero, "talk to Mara", None)
    mara = " ".join(talk.events).casefold()
    assert "pilgrim" in mara or "ferry" in mara or "chalk" in mara

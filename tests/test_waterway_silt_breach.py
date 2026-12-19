"""Ferry silt breach — linked adventure after market gossip is sealed."""

from app.engine.quests import chapter_one_objective_overlay
from app.engine.service import GameEngine
from app.engine.waterway_silt_breach import (
    FLAG_BREACH_COMPLETE,
    FLAG_BREACH_FIGHT_ENGAGED,
    FLAG_BREACH_FOUGHT,
    FLAG_BREACH_HUSHED,
    FLAG_BREACH_KNOWN,
    FLAG_BREACH_REPORTED,
    FLAG_BREACH_SCOUTED,
    FLAG_FERRY_STANDING,
    FLAG_GOSSIP_SEALED,
    FLAG_INVENT_SCHEME_DONE,
    FLAG_RUMORMONGER_STUNG,
    try_hush_silt_breach,
    INVENT_SCHEME_GP,
    STING_GP,
    try_invent_post_brass_scheme,
    try_mara_brief_silt_breach,
    try_name_silt_breach_at_caldus,
    try_quiet_ferry_standing,
    try_report_silt_breach_at_caldus,
    try_sting_ferry_rumormonger,
    try_scout_silt_breach,
    try_waterway_silt_breach_arc,
)
from app.engine.waterway_silt_coda import try_seal_waterway_gossip_at_caldus
from app.engine.waterway_silt_coda import (
    FLAG_CHALK_SECURED,
    try_search_waterway_fence_chalk,
)


def _post_gossip_hero(**extra):
    game = GameEngine()
    hero = game.create_character(1, "Vela", "halfling", "rogue")
    hero.quest_flags.update(
        {
            "green_hand_campaign_complete": True,
            "echo_ward_complete": True,
            "echo_ward_silenced": True,
            "silt_heart_echo_settled": True,
            "waterway_river_ledger_closed": True,
            "waterway_pilgrim_watch_complete": True,
            "soft_ledger_silt_market_hush_collected": True,
            "waterway_market_fence_line_heard": True,
            FLAG_CHALK_SECURED: True,
            FLAG_GOSSIP_SEALED: True,
        }
    )
    hero.quest_flags.update(extra)
    return game, hero


def test_seal_sets_breach_known_and_objective(monkeypatch):
    from app.engine.waterway_silt_coda import FLAG_GOSSIP_SEALED as SEALED

    game, hero = _post_gossip_hero()
    hero.quest_flags.pop(FLAG_GOSSIP_SEALED, None)
    hero.quest_flags.pop(FLAG_BREACH_KNOWN, None)
    hero.location = "The Shrine of the Forgotten"
    seal = try_seal_waterway_gossip_at_caldus(
        hero,
        "tell Caldus to seal the market gossip with the wet brass chalk",
        engine=game,
    )
    assert seal is not None and hero.quest_flags.get(SEALED)
    assert hero.quest_flags.get(FLAG_BREACH_KNOWN)
    overlay = chapter_one_objective_overlay(hero)
    assert overlay["objective_label"] == "Scout the ferry silt breach"


def test_retroactive_caldus_naming_for_legacy_saves():
    _game, hero = _post_gossip_hero()
    hero.location = "The Shrine of the Forgotten"
    named = try_name_silt_breach_at_caldus(
        hero, "ask Caldus about the kobold threat under the ferry"
    )
    assert named is not None and hero.quest_flags.get(FLAG_BREACH_KNOWN)
    overlay = chapter_one_objective_overlay(hero)
    assert overlay["objective_label"] == "Scout the ferry silt breach"


def test_bargain_chip_hidden_after_silt_deal_failed():
    from app.director.green_hand_catalog import river_brass_interactions
    from app.director.preconditions import preconditions_met

    def _survey_ix(loc, exhausted=False):
        return {
            "interaction_id": f"explore.survey.{loc}",
            "label": "Survey the area",
            "category": "explore_survey",
            "suggested_action_text": f"search {loc}",
        }

    game, hero = _post_gossip_hero(
        waterway_silt_breach_known=True,
        waterway_silt_breach_scouted=True,
        waterway_silt_breach_deal_failed=True,
        river_brass_scavenge_known=True,
        river_brass_scavenge_complete=True,
    )
    hero.location = "The Underground River"
    interactions = river_brass_interactions(hero, survey_ix=_survey_ix)
    visible = [
        row
        for row in interactions
        if preconditions_met(hero, row.get("preconditions") or {})
    ]
    ids = {row["interaction_id"] for row in visible}
    assert "river.bargain_silt_breach" not in ids
    assert "river.pay_silt_breach" in ids


def test_stealth_hush_not_misrouted_as_pay_quote(monkeypatch):
    game, hero = _post_gossip_hero(
        waterway_silt_breach_known=True,
        waterway_silt_breach_scouted=True,
    )

    def _always_pass(self, character, skill, dc):
        from types import SimpleNamespace

        return SimpleNamespace(total=20), True, ""

    monkeypatch.setattr(game, "skill_check", _always_pass.__get__(game, GameEngine))

    hero.location = "The Underground River"
    result, _ = try_waterway_silt_breach_arc(
        game,
        hero,
        "hush the kobold tunnel with stealth at the silt breach",
        None,
    )
    assert result is not None
    assert hero.quest_flags.get(FLAG_BREACH_HUSHED) or hero.quest_flags.get(FLAG_BREACH_COMPLETE)
    assert not any("want" in line and "gp" in line for line in result.events)


def test_fight_chip_opens_story_combat_and_quells_on_victory():
    """Mini App fight chip (attack intent) must not one-shot a stray kobold without breach flags."""
    game, hero = _post_gossip_hero(
        waterway_silt_breach_known=True,
        waterway_silt_breach_scouted=True,
    )
    hero.location = "The Underground River"
    chip_text = "attack the kobolds at the silt breach"
    result, monster = game.resolve_action(hero, chip_text, None)
    assert monster is not None
    assert hero.in_combat
    assert result.state_changed
    assert hero.quest_flags.get(FLAG_BREACH_FIGHT_ENGAGED)
    joined = " ".join(result.events).casefold()
    assert "no enemy is in front of you" not in joined
    assert monster is not None
    monster.hp = 0
    events: list[str] = []
    game._on_monster_killed_in_combat(hero, monster, events)
    assert hero.quest_flags.get(FLAG_BREACH_COMPLETE)
    assert hero.quest_flags.get(FLAG_BREACH_FOUGHT)
    assert not hero.quest_flags.get(FLAG_BREACH_FIGHT_ENGAGED)


def test_scout_hush_completes_breach(monkeypatch):
    game, hero = _post_gossip_hero(
        waterway_silt_breach_known=True,
    )
    hero.location = "The Underground River"

    def _always_pass(self, character, skill, dc):
        from types import SimpleNamespace

        return SimpleNamespace(total=20), True, ""

    monkeypatch.setattr(game, "skill_check", _always_pass.__get__(game, GameEngine))

    hero.location = "The Sunken Corridor"
    mara = try_mara_brief_silt_breach(hero, "ask Mara about the kobold claws on the ferry chain")
    assert mara is not None and hero.quest_flags.get("waterway_silt_breach_mara_briefed")

    hero.location = "The Underground River"
    scout = try_scout_silt_breach(game, hero, "scout the ferry silt breach under the chain")
    assert scout is not None and hero.quest_flags.get(FLAG_BREACH_SCOUTED)
    overlay = chapter_one_objective_overlay(hero)
    assert overlay["objective_label"] == "Quell the ferry silt breach"

    hush = try_hush_silt_breach(
        game, hero, "hush the kobold tunnel with stealth at the silt breach"
    )
    assert hush is not None and hero.quest_flags.get(FLAG_BREACH_COMPLETE)
    overlay = chapter_one_objective_overlay(hero)
    assert overlay["objective_label"] == "Tell Caldus the ferry is quiet"

    hero.location = "The Shrine of the Forgotten"
    report = try_report_silt_breach_at_caldus(
        game,
        hero,
        "tell Caldus how you quelled the ferry silt breach with stealth",
    )
    assert report is not None and hero.quest_flags.get(FLAG_BREACH_REPORTED)
    overlay = chapter_one_objective_overlay(hero)
    assert overlay["objective_label"] == "Stand watch at the quiet ferry"

    hero.location = "The Underground River"
    watch = try_quiet_ferry_standing(game, hero, "stand watch at the quiet ferry crossing")
    assert watch is not None and hero.quest_flags.get(FLAG_FERRY_STANDING)
    overlay = chapter_one_objective_overlay(hero)
    assert overlay["objective_label"] == "Sting the ferry rumormonger"

    hero.level = 5
    hero.location = "The Goblin Market"
    sting = try_sting_ferry_rumormonger(
        game,
        hero,
        "sting the rumormonger with the claw grease scrape from the ferry chain",
    )
    assert sting is not None and hero.quest_flags.get(FLAG_RUMORMONGER_STUNG)
    overlay = chapter_one_objective_overlay(hero)
    assert overlay["objective_label"] == "Invent your next move"
    assert "scheme" in overlay["objective_hint"].casefold()
    assert "nib" in overlay["objective_hint"].casefold()
    assert overlay["objective_location"] == "The Goblin Market"

    from app.director.chapter_one_catalog import build_available_interactions

    chip_ids = {ix["interaction_id"] for ix in build_available_interactions(hero)}
    assert "market.invent_brass_scheme" in chip_ids
    assert "market.sting_ferry_rumormonger" not in chip_ids

    invent = try_invent_post_brass_scheme(
        game,
        hero,
        "trace the brass chalk smugglers at Nib's fence using my ferry grease read",
    )
    assert invent is not None and hero.quest_flags.get(FLAG_INVENT_SCHEME_DONE)
    assert hero.gold >= STING_GP + INVENT_SCHEME_GP - 5
    overlay = chapter_one_objective_overlay(hero)
    assert overlay["objective_label"] == "The brass road is closed"
    assert "Mara" in overlay["objective_hint"]


def test_market_routes_toward_river_when_ferry_breach_needs_scout():
    from app.director.chapter_one_catalog import build_available_interactions

    _game, hero = _post_gossip_hero(**{FLAG_BREACH_KNOWN: True})
    hero.location = "The Goblin Market"
    ids = {ix["interaction_id"] for ix in build_available_interactions(hero)}
    assert "waterway.travel_ferry_breach_route" in ids
    route = next(
        ix for ix in build_available_interactions(hero) if ix["interaction_id"] == "waterway.travel_ferry_breach_route"
    )
    assert route["suggested_action_text"] == "travel to The Shrine of the Forgotten"


def test_post_brass_market_read_defers_until_invent_one_shot_done():
    """Repeatable market reads must not swallow the one-shot invent scheme beat."""
    from app.engine.waterway_silt_breach import try_post_brass_creative_intent

    game, hero = _post_gossip_hero(
        **{
            FLAG_BREACH_COMPLETE: True,
            FLAG_BREACH_REPORTED: True,
            FLAG_FERRY_STANDING: True,
            FLAG_RUMORMONGER_STUNG: True,
        },
    )
    hero.character_class = "wizard"
    hero.level = 5
    hero.location = "The Goblin Market"
    assert try_post_brass_creative_intent(
        game,
        hero,
        "trace the brass chalk smugglers at Nib's fence using my ferry grease read",
    ) is None


def test_invent_scheme_class_skill_wizard(monkeypatch):
    """Non-rogue invent path must hit Investigation, not a narration dead end."""
    game, hero = _post_gossip_hero(
        **{
            FLAG_BREACH_COMPLETE: True,
            FLAG_BREACH_REPORTED: True,
            FLAG_FERRY_STANDING: True,
            FLAG_RUMORMONGER_STUNG: True,
        },
    )
    hero.character_class = "wizard"
    hero.level = 5
    hero.location = "The Goblin Market"
    captured: list[str] = []

    def _capture(self, character, skill, dc):
        captured.append(skill)
        from types import SimpleNamespace

        return SimpleNamespace(total=18), True, ""

    monkeypatch.setattr(game, "skill_check", _capture.__get__(game, GameEngine))
    result = try_invent_post_brass_scheme(
        game,
        hero,
        "trace the brass chalk smugglers at Nib's fence with arcane study",
    )
    assert result is not None and captured == ["Investigation"]
    assert hero.quest_flags.get(FLAG_INVENT_SCHEME_DONE)


def test_river_brass_intent_wrong_location_fail_forwards():
    """River buyer reads at Market must clarify travel — not offline variety filler."""
    from app.engine.waterway_silt_breach import try_post_brass_creative_intent

    game, hero = _post_gossip_hero(
        **{
            FLAG_BREACH_COMPLETE: True,
            FLAG_BREACH_REPORTED: True,
            FLAG_FERRY_STANDING: True,
            FLAG_RUMORMONGER_STUNG: True,
            FLAG_INVENT_SCHEME_DONE: True,
        },
    )
    hero.location = "The Goblin Market"
    result = try_post_brass_creative_intent(
        game,
        hero,
        "search the river crossing for leftover brass buyers",
    )
    assert result is not None
    assert not result.state_changed
    joined = "\n".join(result.events)
    assert "Underground River" in joined
    assert "Travel to the Underground River" in joined
    assert " check:" not in joined.casefold()


def test_post_brass_creative_intent_after_invent_one_shot(monkeypatch):
    """Second free-text intents still resolve mechanically once the invent scheme flag is set."""
    from app.engine.waterway_silt_breach import try_post_brass_creative_intent

    game, hero = _post_gossip_hero(
        waterway_silt_breach_known=True,
        waterway_silt_breach_scouted=True,
        **{
            FLAG_BREACH_COMPLETE: True,
            FLAG_BREACH_REPORTED: True,
            FLAG_FERRY_STANDING: True,
            FLAG_RUMORMONGER_STUNG: True,
            FLAG_INVENT_SCHEME_DONE: True,
        },
    )
    hero.level = 5

    def _always_pass(self, character, skill, dc):
        from types import SimpleNamespace

        return SimpleNamespace(total=20), True, ""

    monkeypatch.setattr(game, "skill_check", _always_pass.__get__(game, GameEngine))

    hero.location = "The Underground River"
    river = try_post_brass_creative_intent(
        game, hero, "search the river for leftover brass buyers"
    )
    assert river is not None and river.state_changed
    assert any(" check:" in line.casefold() for line in river.events)

    hero.location = "The Goblin Market"
    market = try_post_brass_creative_intent(
        game, hero, "case Nib's fence for another runner angle"
    )
    assert market is not None and market.state_changed
    assert not any("bounty notice" in line for line in market.events)

    overlay = chapter_one_objective_overlay(hero)
    assert overlay["objective_label"] == "The brass road is closed"
    assert "Mara" in overlay["objective_hint"]


def test_shrine_hides_stale_warden_report_while_breach_report_pending():
    """Post-warden coda chips must not compete with the living ferry report beat."""
    from app.director.chapter_one_catalog import build_available_interactions

    _game, hero = _post_gossip_hero(
        chapter_one_complete=True,
        **{FLAG_BREACH_COMPLETE: True},
    )
    hero.location = "The Shrine of the Forgotten"
    ids = {ix["interaction_id"] for ix in build_available_interactions(hero)}
    assert "shrine.report_silt_breach_quelled" in ids
    assert "shrine.report_warden_victory" not in ids


def test_shrine_hides_stale_warden_report_while_rumormonger_pending():
    """Warden coda must not outrank the living ferry rumormonger beat."""
    from app.director.chapter_one_catalog import build_available_interactions

    _game, hero = _post_gossip_hero(
        chapter_one_complete=True,
        **{
            FLAG_BREACH_COMPLETE: True,
            FLAG_BREACH_REPORTED: True,
            FLAG_FERRY_STANDING: True,
        },
    )
    hero.location = "The Shrine of the Forgotten"
    ids = {ix["interaction_id"] for ix in build_available_interactions(hero)}
    assert "shrine.report_warden_victory" not in ids


def test_shrine_hides_stale_warden_report_while_ferry_standing_pending():
    """Warden coda must not compete with the living ferry watch beat at the shrine."""
    from app.director.chapter_one_catalog import build_available_interactions

    _game, hero = _post_gossip_hero(
        chapter_one_complete=True,
        **{
            FLAG_BREACH_COMPLETE: True,
            FLAG_BREACH_REPORTED: True,
        },
    )
    hero.location = "The Shrine of the Forgotten"
    ids = {ix["interaction_id"] for ix in build_available_interactions(hero)}
    assert "shrine.report_warden_victory" not in ids


def test_shrine_hides_stale_warden_during_brass_invent_retention():
    """Invent-your-next-move retention must keep travel chips ahead of the Warden coda."""
    from app.director.chapter_one_catalog import build_available_interactions

    _game, hero = _post_gossip_hero(
        chapter_one_complete=True,
        **{
            FLAG_BREACH_COMPLETE: True,
            FLAG_BREACH_REPORTED: True,
            FLAG_FERRY_STANDING: True,
            FLAG_RUMORMONGER_STUNG: True,
            FLAG_INVENT_SCHEME_DONE: True,
        },
    )
    hero.location = "The Shrine of the Forgotten"
    ids = {ix["interaction_id"] for ix in build_available_interactions(hero)}
    assert "shrine.report_warden_victory" not in ids
    assert any(ix.startswith("travel.") for ix in ids)


def test_corridor_surfaces_mara_pilgrims_fear_chip_post_brass(monkeypatch):
    from app.director.chapter_one_catalog import build_available_interactions

    game, hero = _post_gossip_hero(
        chapter_one_complete=True,
        **{
            FLAG_BREACH_COMPLETE: True,
            FLAG_BREACH_REPORTED: True,
            FLAG_FERRY_STANDING: True,
            FLAG_RUMORMONGER_STUNG: True,
            FLAG_INVENT_SCHEME_DONE: True,
        },
    )
    hero.location = "The Sunken Corridor"
    rows = build_available_interactions(hero)
    by_id = {ix["interaction_id"]: ix for ix in rows}
    assert "corridor.ask_mara_pilgrims_fear" in by_id
    assert "pilgrim" in by_id["corridor.ask_mara_pilgrims_fear"]["suggested_action_text"].casefold()

    from types import SimpleNamespace

    from app.engine.waterway_silt_breach import try_post_brass_creative_intent

    def _always_pass(self, character, skill, dc):
        return SimpleNamespace(total=20), True, ""

    chip_text = by_id["corridor.ask_mara_pilgrims_fear"]["suggested_action_text"]
    result = try_post_brass_creative_intent(game, hero, chip_text)
    assert result is not None and result.state_changed
    assert any("Mara names what pilgrims still fear" in line for line in result.events)
    assert not any(" check:" in line.casefold() for line in result.events)

    monkeypatch.setattr(game, "skill_check", _always_pass.__get__(game, GameEngine))
    result_free = try_post_brass_creative_intent(
        game, hero, "ask Mara what still frightens pilgrims near the ferry"
    )
    assert result_free is not None and any(" check:" in line.casefold() for line in result_free.events)


def test_cleric_rumormonger_chip_uses_persuasion(monkeypatch):
    """Authored cleric sting action mentions pilgrims — must not fall through to Insight."""
    from types import SimpleNamespace

    game, hero = _post_gossip_hero(
        **{
            FLAG_BREACH_COMPLETE: True,
            FLAG_BREACH_REPORTED: True,
            FLAG_FERRY_STANDING: True,
        },
    )
    hero.character_class = "cleric"
    hero.level = 5
    hero.location = "The Goblin Market"
    captured: dict[str, str] = {}

    def _capture(self, _character, skill, _dc):
        captured["skill"] = skill
        return SimpleNamespace(total=20), True, ""

    monkeypatch.setattr(game, "skill_check", _capture.__get__(game, GameEngine))
    sting = try_sting_ferry_rumormonger(
        game,
        hero,
        "expose the claw rumor hawker to pilgrims at Nib's stall",
    )
    assert sting is not None and captured.get("skill") == "Persuasion"
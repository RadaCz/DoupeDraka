"""Open Intent Milestone 1 — Whispering Cellar panel approaches."""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from app.ai.base import NarrationContext
from app.ai.offline import narrate_offline
from app.api import app
from app.director.cellar_open_intent import cellar_open_intent_proposal, classify_cellar_panel_approach
from app.director.interpret import interpret_player_text
from app.director.lite_interpreter import lite_interpret
from app.director.normal_interpreter import _proposal_from_llm_content
from app.director.scene_package import build_scene_package
from app.engine.cellar_passage import FLAG_NOISE, FLAG_OPENED, try_cellar_panel_action
from app.engine.discoveries import try_focused_inspect
from app.engine.models import CharacterState
from app.engine.service import GameEngine
from app.settings import get_settings

client = TestClient(app)


@pytest.fixture
def auth():
    client.post("/auth/register", json={"username": "open_intent_user", "password": "password123"})
    token = client.post(
        "/auth/login", json={"username": "open_intent_user", "password": "password123"}
    ).json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def _hero(*, marked: bool = True, dagger: bool = True) -> tuple[GameEngine, CharacterState]:
    game = GameEngine()
    hero = game.create_character(1, "Open Intent", "human", "rogue")
    hero.location = "The Whispering Cellar"
    if marked:
        hero.quest_flags["cellar_panel_marked"] = True
    if dagger and not any("dagger" in str(i).casefold() for i in hero.inventory):
        hero.inventory.append("dagger")
    if not dagger:
        hero.inventory = [i for i in hero.inventory if not any(t in str(i).casefold() for t in ("dagger", "dýk", "knife", "crowbar", "thieves"))]
    return game, hero


@pytest.mark.parametrize(
    "phrase,approach",
    [
        ("Prohlédnu si škrábance kolem desky.", "inspect"),
        ("I examine the scratches around the panel.", "inspect"),
        ("Přiložím ucho ke škvíře.", "listen"),
        ("I press my ear to the crack by the panel.", "listen"),
        ("Zkusím ji vypáčit dýkou.", "pry"),
        ("I'll pry the stone panel with my dagger.", "pry"),
        ("Vypáčím desku páčidlem.", "pry"),
        ("I pry the stone panel with a crowbar.", "pry"),
        ("I'll look for a crowbar to brace the panel.", "find_support"),
        ("I have a crowbar in my pack.", None),
        ("Zkusím desku vypáčit.", "force"),
        ("I try to pry the panel open", "force"),
        ("Zatlačím na desku celou vahou.", "force"),
        ("I push the panel with all my weight.", "force"),
        ("Najdu něco, čím bych ji mohl podepřít.", "find_support"),
        ("I'll find something to brace the panel.", "find_support"),
        ("Nechci desku otevřít, jen se podívám, jestli je bezpečná.", "inspect"),
        ("I don't want to open the panel — just check if it's safe.", "inspect"),
        ("Nechci otevřít panel", "refuse_open"),
        ("What's behind the stone panel?", "inspect"),
        ("I want to figure out what's behind the panel.", "inspect"),
        ("Zjistit, co je za deskou.", "inspect"),
        # M1.3 — natural Czech listen / force without requiring panel/deska wording.
        ("Zaposlouchám se.", "listen"),
        ("Na chvíli zadržím dech a poslouchám.", "listen"),
        ("Zkusím zjistit, co se ozývá za kamenem.", "listen"),
        ("Přiložím ucho blíž.", "listen"),
        ("Nastražím uši a poslouchám.", "listen"),
        ("Zapřu se do kamene ramenem.", "force"),
        ("Zkusím desku odsunout silou.", "force"),
        ("Opřu se o ni a zatlačím.", "force"),
        ("Zkusím s ní pohnout vlastní vahou.", "force"),
        ("Zatlačím oběma rukama.", "force"),
        ("Za škvírou je nějaký prostor.", "observe"),
        ("Zkusím s kamenem něco udělat.", "ambiguous"),
        # Ambient / room-wide phrasing must not steal the panel open-intent path.
        ("listen for movement", None),
        ("inspect the room", None),
        # Spare-gear dismantle names the dagger. It is not a pry.
        ("dismantle the dagger", None),
        ("rozeber dýku", None),
        ("break down the dagger", None),
        ("break down the stone panel", "force"),
    ],
)
def test_classify_cellar_approaches_cs_en(phrase, approach):
    assert classify_cellar_panel_approach(phrase, in_cellar=True) == approach


def test_cellar_dismantle_stays_craft():
    _, hero = _hero()
    pkg = build_scene_package(hero)
    proposal = lite_interpret(
        "dismantle the dagger",
        pkg,
        language="en",
        inventory=list(hero.inventory),
    )
    assert proposal is not None
    assert proposal.intent_kind == "craft"
    assert proposal.approach is None
    assert proposal.interaction_id is None


@pytest.mark.parametrize(
    "phrase,expected_approach",
    [
        ("Prohlédnu si škrábance kolem desky.", "inspect"),
        ("Přiložím ucho ke škvíře u desky.", "listen"),
        ("Zkusím ji vypáčit dýkou.", "pry"),
        ("Zatlačím na desku celou vahou.", "force"),
        ("Najdu něco, čím bych ji mohl podepřít.", "find_support"),
    ],
)
def test_lite_maps_czech_approaches(phrase, expected_approach):
    _, hero = _hero()
    pkg = build_scene_package(hero)
    proposal = lite_interpret(phrase, pkg, language="cs", inventory=list(hero.inventory))
    assert proposal is not None
    assert proposal.approach == expected_approach
    assert not proposal.narrative_only
    if expected_approach == "pry":
        assert proposal.item_reference
        assert proposal.interaction_id == "cellar.panel_dex"
    if expected_approach == "force":
        assert proposal.interaction_id == "cellar.panel_force"


@pytest.mark.asyncio
async def test_pry_without_tool_is_unsupported_no_state_change():
    _, hero = _hero(dagger=False)
    before = dict(hero.quest_flags)
    result = await interpret_player_text(
        "Zkusím ji vypáčit dýkou.",
        hero,
        narration_tier="lite",
        settings=get_settings(),
        language="cs",
    )
    assert result.kind == "unsupported"
    assert "nástroj" in result.player_message.casefold() or "tool" in result.player_message.casefold()
    assert hero.quest_flags == before


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("action", "language", "requested_name"),
    [
        ("I pry the stone panel with a crowbar.", "en", "crowbar"),
        ("Vypáčím desku páčidlem.", "cs", "páčidlo"),
    ],
)
async def test_named_missing_pry_tool_does_not_substitute_another_item(action, language, requested_name):
    game, hero = _hero()
    hero.inventory = ["dagger"]
    flags_before = dict(hero.quest_flags)
    rng_before = game.rng.getstate()

    result = await interpret_player_text(
        action,
        hero,
        narration_tier="lite",
        settings=get_settings(),
        language=language,
    )

    assert result.kind == "clarification"
    assert result.proposal is not None
    assert result.proposal.item_reference is None
    assert requested_name in result.player_message.casefold()
    assert "dagger" in result.player_message.casefold()
    assert hero.inventory == ["dagger"]
    assert hero.quest_flags == flags_before
    assert game.rng.getstate() == rng_before


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("action", "language", "tool", "tool_word", "expected_approach"),
    [
        ("I pry the stone panel with my dagger.", "en", "dagger", "dagger", "pry"),
        ("I open the stone panel using a crowbar.", "en", "crowbar", "crowbar", "pry"),
        ("Vypáčím desku páčidlem.", "cs", "páčidlo", "páčidlem", "pry"),
        (
            "Pick the stone panel with thieves' tools.",
            "en",
            "thieves' tools",
            "thieves' tools",
            "thieves_tools",
        ),
    ],
)
async def test_owned_named_pry_tool_reaches_existing_engine_resolver(
    action, language, tool, tool_word, expected_approach
):
    game, hero = _hero()
    hero.inventory = [tool]

    result = await interpret_player_text(
        action,
        hero,
        narration_tier="lite",
        settings=get_settings(),
        language=language,
    )

    assert result.kind == "normalized"
    assert result.proposal is not None
    assert result.proposal.approach == expected_approach
    assert result.proposal.item_reference == tool
    assert tool_word in result.action_text.casefold()
    turn, _ = game.resolve_action(hero, result.action_text, None)
    assert f"using {tool}" in turn.action.casefold()


@pytest.mark.asyncio
async def test_dexterity_intent_never_falls_back_to_force_interaction(monkeypatch):
    game, hero = _hero()
    package = build_scene_package(hero)
    package["interactions"] = [
        row
        for row in package.get("interactions") or []
        if row.get("interaction_id") == "cellar.panel_force"
    ]
    monkeypatch.setattr("app.director.interpret.build_scene_package", lambda _hero: package)
    flags_before = dict(hero.quest_flags)
    rng_before = game.rng.getstate()

    result = await interpret_player_text(
        "I carefully release the mechanism pins with my fingers.",
        hero,
        narration_tier="lite",
        settings=get_settings(),
        language="en",
    )

    assert result.kind == "normalized"
    assert result.proposal is not None
    assert result.proposal.approach == "dex"
    assert result.proposal.interaction_id is None
    assert result.proposal.ability == "Dexterity"
    assert "force" not in result.action_text.casefold()
    assert hero.quest_flags == flags_before
    assert game.rng.getstate() == rng_before
    turn, _ = game.resolve_action(hero, result.action_text, None)
    assert "Dexterity check" in " ".join(turn.events)
    assert "Athletics check" not in " ".join(turn.events)


@pytest.mark.asyncio
async def test_ambiguous_panel_asks_concrete_clarification():
    _, hero = _hero()
    result = await interpret_player_text(
        "ta kamenná deska",
        hero,
        narration_tier="lite",
        settings=get_settings(),
        language="cs",
    )
    assert result.kind == "clarification"
    assert "prohlédnout" in result.player_message.casefold() or "inspect" in result.player_message.casefold()


@pytest.mark.asyncio
async def test_czech_inspect_reaches_engine_and_marks_panel():
    game, hero = _hero(marked=False, dagger=False)
    result = await interpret_player_text(
        "Prohlédnu si škrábance kolem desky.",
        hero,
        narration_tier="lite",
        settings=get_settings(),
        language="cs",
    )
    assert result.kind == "normalized"
    turn, _ = game.resolve_action(hero, result.action_text, None)
    assert hero.quest_flags.get("cellar_panel_marked")
    joined = " ".join(turn.events).casefold()
    assert "panel" in joined or "scratch" in joined


@pytest.mark.asyncio
async def test_czech_listen_gives_passage_info():
    game, hero = _hero()
    result = await interpret_player_text(
        "Přiložím ucho ke škvíře.",
        hero,
        narration_tier="lite",
        settings=get_settings(),
        language="cs",
    )
    assert result.kind == "normalized"
    assert result.proposal and result.proposal.approach == "listen"
    turn, _ = game.resolve_action(hero, result.action_text, None)
    joined = " ".join(turn.events).casefold()
    assert "draft" in joined or "passage" in joined or "drip" in joined
    assert not hero.quest_flags.get(FLAG_OPENED)


@pytest.mark.asyncio
async def test_czech_listen_without_panel_word():
    """M1.3: natural listen phrasing binds without saying panel/deska."""
    game, hero = _hero()
    result = await interpret_player_text(
        "Zaposlouchám se.",
        hero,
        narration_tier="lite",
        settings=get_settings(),
        language="cs",
    )
    assert result.kind == "normalized"
    assert result.proposal and result.proposal.approach == "listen"
    turn, _ = game.resolve_action(hero, result.action_text, None)
    joined = " ".join(turn.events).casefold()
    assert "draft" in joined or "passage" in joined or "drip" in joined
    assert not hero.quest_flags.get(FLAG_OPENED)


@pytest.mark.asyncio
async def test_czech_force_without_panel_word():
    """M1.3: natural force phrasing binds Athletics path without panel/deska."""
    game, hero = _hero()
    hero.abilities["strength"] = 20
    result = await interpret_player_text(
        "Zapřu se do kamene ramenem.",
        hero,
        narration_tier="lite",
        settings=get_settings(),
        language="cs",
    )
    assert result.kind == "normalized"
    assert result.proposal and result.proposal.approach == "force"
    assert result.proposal.ability == "Athletics"
    turn, _ = game.resolve_action(hero, result.action_text, None)
    assert turn.state_changed or "Athletics" in " ".join(turn.events)


@pytest.mark.asyncio
async def test_crack_observation_asks_listen_or_peek():
    """M1.3: describing space behind the crack clarifies — does not open."""
    game, hero = _hero()
    before = dict(hero.quest_flags)
    result = await interpret_player_text(
        "Za škvírou je nějaký prostor.",
        hero,
        narration_tier="lite",
        settings=get_settings(),
        language="cs",
    )
    assert result.kind == "clarification"
    assert result.proposal and result.proposal.approach == "observe"
    msg = result.player_message.casefold()
    assert "poslouch" in msg or "listen" in msg
    assert "nahléd" in msg or "peer" in msg or "nahled" in msg
    assert not hero.quest_flags.get(FLAG_OPENED)
    assert hero.quest_flags == before


@pytest.mark.asyncio
async def test_english_force_can_open_and_set_noise():
    game, hero = _hero()
    # Seed RNG path: skill_check uses engine seed; force success depends on roll.
    # Retry a few seeds by resolving through panel action with high athletics.
    hero.abilities["strength"] = 20
    result = await interpret_player_text(
        "I push the panel with all my weight.",
        hero,
        narration_tier="lite",
        settings=get_settings(),
        language="en",
    )
    assert result.kind == "normalized"
    assert result.proposal and result.proposal.approach == "force"
    turn, _ = game.resolve_action(hero, result.action_text, None)
    assert turn.state_changed or "Athletics" in " ".join(turn.events)
    if hero.quest_flags.get(FLAG_OPENED):
        assert hero.quest_flags.get(FLAG_NOISE)


@pytest.mark.asyncio
async def test_find_support_does_not_invent_item():
    game, hero = _hero(dagger=False)
    before_inv = list(hero.inventory)
    result = await interpret_player_text(
        "Najdu něco, čím bych ji mohl podepřít.",
        hero,
        narration_tier="lite",
        settings=get_settings(),
        language="cs",
    )
    assert result.kind == "normalized"
    turn, _ = game.resolve_action(hero, result.action_text, None)
    assert hero.inventory == before_inv
    joined = " ".join(turn.events).casefold()
    assert "nothing" in joined or "crumble" in joined or "tool" in joined


@pytest.mark.asyncio
async def test_negation_does_not_open_panel():
    game, hero = _hero()
    result = await interpret_player_text(
        "Nechci otevřít panel",
        hero,
        narration_tier="lite",
        settings=get_settings(),
        language="cs",
    )
    assert result.kind == "clarification"
    turn, _ = game.resolve_action(hero, "Nechci otevřít panel", None)
    assert not hero.quest_flags.get(FLAG_OPENED)
    assert not turn.state_changed


@pytest.mark.asyncio
async def test_full_pipeline_inspect_reload_scene_package():
    """Player text → proposal → engine → flags → ScenePackage reflects change."""
    game, hero = _hero(marked=False)
    result = await interpret_player_text(
        "I examine the scratches around the stone panel.",
        hero,
        narration_tier="lite",
        settings=get_settings(),
        language="en",
    )
    assert result.kind == "normalized"
    assert result.proposal
    assert result.proposal.approach == "inspect"

    turn, _ = game.resolve_action(hero, result.action_text, None)
    assert hero.quest_flags.get("cellar_panel_marked")
    assert turn.state_changed

    # Simulate reload: rebuild package from persisted character state.
    pkg = build_scene_package(hero)
    assert pkg
    assert any(o.get("object_id") == "cellar_stone_panel" for o in pkg.get("objects") or [])
    ids = {row["interaction_id"] for row in pkg.get("interactions") or []}
    assert "cellar.panel_force" in ids
    assert "cellar.panel_dex" in ids
    # After mark, a follow-up open-intent binds the real package object.
    follow = cellar_open_intent_proposal(
        "I examine the scratches around the stone panel.",
        pkg,
        language="en",
        inventory=list(hero.inventory),
    )
    assert follow and "cellar_stone_panel" in follow.target_refs


def test_engine_pry_without_tool_honest():
    game, hero = _hero(dagger=False)
    turn = try_cellar_panel_action(game, hero, "pry the stone panel with a dagger", game._level_up)
    assert turn is not None
    assert not hero.quest_flags.get(FLAG_OPENED)
    assert "tool" in " ".join(turn.events).casefold()


def test_engine_pry_with_dagger_uses_dex_path():
    game, hero = _hero(dagger=True)
    turn = try_cellar_panel_action(game, hero, "pry the stone panel with my dagger", game._level_up)
    assert turn is not None
    joined = " ".join(turn.events)
    assert "Dexterity" in joined or hero.quest_flags.get(FLAG_OPENED) or "pins" in joined.casefold()


def test_listen_via_focused_inspect():
    _, hero = _hero()
    turn = try_focused_inspect(hero, "listen at the stone panel crack")
    assert turn is not None
    assert "draft" in " ".join(turn.events).casefold() or "passage" in " ".join(turn.events).casefold()


def test_normal_llm_json_preserves_approach():
    _, hero = _hero()
    pkg = build_scene_package(hero)
    allowed = {row["interaction_id"] for row in pkg["interactions"]}
    assert "cellar.panel_force" in allowed
    proposal = _proposal_from_llm_content(
        "I carefully force the panel",
        '{"interaction_id":"cellar.panel_force","confidence":0.8,"needs_clarification":false,"approach":"force"}',
        allowed=allowed,
        package=pkg,
    )
    assert proposal is not None
    assert proposal.interaction_id == "cellar.panel_force"
    assert proposal.approach == "force"


def test_api_inspect_stamps_approach_on_resolution(auth):
    created = client.post("/characters/presets/tank", headers=auth).json()
    cid = created["id"]
    assert "Whispering Cellar" in created["location"]
    resp = client.post(
        f"/characters/{cid}/actions",
        headers=auth,
        json={"action": "What's behind the stone panel?"},
    )
    assert resp.status_code == 200
    body = resp.json()
    resolution = body.get("resolution") or {}
    assert resolution.get("dm_interpretation") == "normalized"
    assert resolution.get("approach") == "inspect"
    assert resolution.get("interaction_id") == "cellar.inspect_panel"
    after = client.get(f"/characters/{cid}", headers=auth).json()
    assert after.get("quest_flags", {}).get("cellar_panel_marked")
    # Reload-shaped package now exposes the panel object for later approaches.
    pkg = after.get("scene_package") or {}
    assert any(o.get("object_id") == "cellar_stone_panel" for o in (pkg.get("objects") or []))


def test_api_pry_without_tool_rejected_free(auth):
    import asyncio

    from app.db import CharacterRecord, Session, decode_character_state, encode_character_state
    from app.engine.equipment import default_item_instances

    created = client.post(
        "/characters",
        headers=auth,
        json={
            "name": "Pry Free",
            "race": "human",
            "character_class": "fighter",
            "language": "en",
        },
    )
    assert created.status_code == 201
    cid = created.json()["id"]
    # Mark panel so pry is a known approach.
    client.post(
        f"/characters/{cid}/actions",
        headers=auth,
        json={"action": "I examine the scratches around the stone panel."},
    )

    pry_tokens = ("dagger", "dýk", "knife", "crowbar", "thieves")

    async def strip_pry_tools():
        async with Session() as session:
            record = await session.get(CharacterRecord, cid)
            state = decode_character_state(record.payload)
            state["inventory"] = [
                item
                for item in (state.get("inventory") or [])
                if not any(token in str(item).casefold() for token in pry_tokens)
            ]
            state["item_instances"] = default_item_instances(state["inventory"])
            record.payload = encode_character_state(state)
            await session.commit()

    asyncio.run(strip_pry_tools())

    before = client.get(f"/characters/{cid}", headers=auth).json()
    flags_before = dict(before.get("quest_flags") or {})
    inv = " ".join(str(i).casefold() for i in (before.get("inventory") or []))
    assert not any(token in inv for token in pry_tokens)
    energy_before = before.get("energy_tenths")
    resp = client.post(
        f"/characters/{cid}/actions",
        headers=auth,
        json={"action": "I'll pry the stone panel with my dagger."},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body.get("resolution", {}).get("dm_interpretation") == "unsupported"
    assert body.get("resolution", {}).get("approach") == "pry"
    after = client.get(f"/characters/{cid}", headers=auth).json()
    assert after.get("quest_flags") == flags_before
    if energy_before is not None:
        assert after.get("energy_tenths") == energy_before


def test_api_rejects_missing_named_tool_and_persists_real_dexterity_path(auth):
    created = client.post(
        "/characters",
        headers=auth,
        json={
            "name": "Cellar Agency",
            "race": "human",
            "character_class": "wizard",
            "language": "en",
        },
    )
    assert created.status_code == 201
    character_id = created.json()["id"]
    before = client.get(f"/characters/{character_id}", headers=auth).json()
    assert before["location"] == "The Whispering Cellar"
    assert any("dagger" in str(item).casefold() for item in before["inventory"])
    assert not any("crowbar" in str(item).casefold() for item in before["inventory"])

    rejected = client.post(
        f"/characters/{character_id}/actions",
        headers=auth,
        json={"action": "I pry the stone panel with a crowbar."},
    )
    assert rejected.status_code == 200
    rejection = rejected.json()
    assert rejection["resolution"]["dm_interpretation"] == "clarification"
    assert rejection["resolution"]["approach"] == "pry"
    after_rejection = client.get(f"/characters/{character_id}", headers=auth).json()
    for field in ("quest_flags", "inventory", "turn_count", "energy_tenths", "rng_state", "hp"):
        assert after_rejection.get(field) == before.get(field)

    careful = client.post(
        f"/characters/{character_id}/actions",
        headers=auth,
        json={"action": "I carefully release the mechanism pins with my fingers."},
    )
    assert careful.status_code == 200
    resolved = careful.json()
    assert resolved["resolution"]["dm_interpretation"] == "normalized"
    assert resolved["resolution"]["approach"] == "dex"
    assert resolved["resolution"]["ability"] == "Dexterity"
    assert resolved["resolution"]["interaction_id"] == "cellar.panel_dex"
    assert "Dexterity check" in " ".join(resolved.get("events") or [])
    persisted = client.get(f"/characters/{character_id}", headers=auth).json()
    assert persisted["quest_flags"].get("cellar_panel_marked")
    assert persisted["turn_count"] > before["turn_count"]


def test_lite_check_narration_cs_has_no_english_prefix():
    """M1.3: Czech offline skill-check prose must not splice EN 'You try to…'."""
    context = NarrationContext(
        action="Zapřu se do kamene ramenem.",
        events=("Athletics check: 8 vs DC 14 — failure.",),
        location="The Whispering Cellar",
        memories=(),
        language="cs",
    )
    text = narrate_offline(context)
    lowered = text.lower()
    assert "you try" not in lowered
    assert "your attempt" not in lowered
    assert "zkusím" not in lowered  # raw player verb not pasted into template
    assert any(w in lowered for w in ("zkouška", "selže", "úsilí", "nepoved", "neúspěš"))


def test_lite_check_narration_en_stays_english():
    """M1.3: English offline skill-check prose stays English and ignores CS action."""
    context = NarrationContext(
        action="Zapřu se do kamene ramenem.",
        events=("Athletics check: 8 vs DC 14 — failure.",),
        location="The Whispering Cellar",
        memories=(),
        language="en",
    )
    text = narrate_offline(context)
    lowered = text.lower()
    assert "you try to zkus" not in lowered
    assert "zapřu" not in lowered and "zapru" not in lowered
    assert any(w in lowered for w in ("check", "attempt", "effort", "fails", "falls short"))


def test_api_czech_listen_and_force_roundtrip(auth):
    """M1.3 integration: real API listen → force; reload keeps engine flags."""
    created = client.post(
        "/characters/presets/tank",
        headers=auth,
        params={"language": "cs"},
    ).json()
    cid = created["id"]
    assert "Whispering Cellar" in created["location"]
    settings = client.patch(
        f"/characters/{cid}/settings",
        headers=auth,
        json={"language": "cs"},
    )
    assert settings.status_code == 200

    client.post(
        f"/characters/{cid}/actions",
        headers=auth,
        json={"action": "Prohlédnu si škrábance kolem desky."},
    )
    listen = client.post(
        f"/characters/{cid}/actions",
        headers=auth,
        json={"action": "Zaposlouchám se."},
    )
    assert listen.status_code == 200
    listen_body = listen.json()
    assert listen_body.get("resolution", {}).get("approach") == "listen"
    assert listen_body.get("resolution", {}).get("dm_interpretation") == "normalized"
    narration = (listen_body.get("narration") or "").lower()
    assert "you try to" not in narration

    force = client.post(
        f"/characters/{cid}/actions",
        headers=auth,
        json={"action": "Zatlačím oběma rukama."},
    )
    assert force.status_code == 200
    force_body = force.json()
    assert force_body.get("resolution", {}).get("approach") == "force"
    assert "Athletics" in " ".join(force_body.get("events") or []) or force_body.get(
        "resolution", {}
    ).get("status")

    after = client.get(f"/characters/{cid}", headers=auth).json()
    pkg = after.get("scene_package") or {}
    assert any(o.get("object_id") == "cellar_stone_panel" for o in (pkg.get("objects") or []))
    assert after.get("quest_flags", {}).get("cellar_panel_marked")

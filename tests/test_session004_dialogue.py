"""Focused replies must not manufacture clues or confuse stop with footprints."""
from copy import deepcopy
from app.engine.service import GameEngine
from app.engine.npc_interactions import resolve_npc_talk


def test_unknown_echo_is_guidance_not_discovery():
    hero = GameEngine().create_character(1, 'Scout', 'human', 'rogue')
    hero.location = 'The Sunken Corridor'
    hero.quest_flags['mara_warned'] = True
    before = deepcopy(hero.quest_flags)
    result = resolve_npc_talk(hero, 'ask Mara about the answering chain', 'mara')
    assert 'Listen to the answering scrapes' in result.events[0]
    assert result.resolution['npc_line_roles'][0] == 'reply'
    assert not result.state_changed and hero.quest_flags == before


def test_stop_is_not_a_footprint_question():
    hero = GameEngine().create_character(1, 'Scout', 'human', 'rogue')
    hero.location = 'The Sunken Corridor'
    hero.quest_flags['mara_warned'] = True
    result = resolve_npc_talk(hero, 'ask Mara where to stop', 'mara')
    assert not any('Study them first' in line for line in result.events)

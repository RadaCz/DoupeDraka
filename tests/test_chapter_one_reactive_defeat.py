"""Master 21 — reactive Bell Warden defeat copy from persisted pit prep (no false memory)."""

import random

from app.engine.chapter_one_prep import (
    FLAG_VAULT_BRIEFED_BANDITS_SPENT,
    FLAG_WARDEN_BELL_WEAKNESS,
    FLAG_WARDEN_WEAKNESS_SPENT,
)
from app.engine.economy_balance import CHAPTER_BOSS_GOLD_GP
from app.engine.npc_interactions import bell_warden_defeat_echo_lines
from app.engine.service import GameEngine


def _ready_for_boss_rewards(**extra_flags):
    game = GameEngine(random.Random(21))
    hero = game.create_character(1, "Hero", "human", "fighter")
    hero.location = "The Bell Warden's Pit"
    hero.quest_flags = {"vault_unlocked": True, **extra_flags}
    for _ in range(3):
        game._grant_xp(hero, 100)
    hero.gold = 0
    return game, hero


def test_boss_reward_defeat_echo_quiet_free_prisoner():
    game, hero = _ready_for_boss_rewards(mc_freed_prisoner=True)
    lines = game._chapter_one_boss_rewards(hero, "bell_warden")
    joined = " ".join(lines).casefold()
    assert "first reaction" in joined
    assert "quiet mercy" in joined
    assert hero.quest_flags.get("chapter_one_complete")
    assert hero.gold == CHAPTER_BOSS_GOLD_GP


def test_boss_reward_defeat_echo_no_false_scribe_when_abandoned():
    game, hero = _ready_for_boss_rewards(mc_abandoned_prisoner=True)
    lines = game._chapter_one_boss_rewards(hero, "bell_warden")
    joined = " ".join(lines).casefold()
    assert "never walked free" in joined or "guilt" in joined
    assert "quiet mercy" not in joined
    assert "scribe's chalk rhythm" not in joined
    assert "freed the scribe" not in joined


def test_boss_reward_defeat_echo_echo_shard_when_weakness_spent():
    game, hero = _ready_for_boss_rewards(
        mc_freed_prisoner=True,
        **{
            FLAG_WARDEN_BELL_WEAKNESS: True,
            FLAG_WARDEN_WEAKNESS_SPENT: True,
        },
    )
    lines = game._chapter_one_boss_rewards(hero, "bell_warden")
    joined = " ".join(lines).casefold()
    assert "echo shard" in joined
    assert "first reaction" in joined


def test_boss_reward_defeat_echo_chorus_only_when_spent():
    flags = {"mc_freed_prisoner": True, FLAG_VAULT_BRIEFED_BANDITS_SPENT: True}
    echo_only = bell_warden_defeat_echo_lines(flags)
    assert any("chorus" in line.casefold() for line in echo_only)

    prep_not_spent = bell_warden_defeat_echo_lines(
        {"mc_freed_prisoner": True, "vault_briefed_bandits": True}
    )
    chorus_claim = " ".join(prep_not_spent).casefold()
    assert "caldus's chorus warning" not in chorus_claim


def test_boss_reward_defeat_idempotent_no_duplicate_echo():
    game, hero = _ready_for_boss_rewards(mc_freed_prisoner=True)
    first = game._chapter_one_boss_rewards(hero, "bell_warden")
    second = game._chapter_one_boss_rewards(hero, "bell_warden")
    assert first and not second
    assert hero.gold == CHAPTER_BOSS_GOLD_GP


def test_boss_reward_defeat_fallback_without_prep():
    game, hero = _ready_for_boss_rewards()
    lines = game._chapter_one_boss_rewards(hero, "bell_warden")
    joined = " ".join(lines).casefold()
    assert "no vault mercy" in joined or "only your victory" in joined
    assert "scribe" not in joined
    assert "echo shard" not in joined
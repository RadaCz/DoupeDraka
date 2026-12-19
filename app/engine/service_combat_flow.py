"""Combat turn flow, defeat recovery, and kill aftermath for GameEngine."""

from __future__ import annotations

from typing import TYPE_CHECKING

from .conditions import player_action_blocked, tick_condition_durations, try_player_repeat_saves
from .encounters import monster_template_key
from .models import CharacterState, MonsterState, SAFE_RESPAWN_LOCATION, TurnResult, combat_action_denied

if TYPE_CHECKING:
    from .service import GameEngine


class CombatFlowSurface:
    __slots__ = ("_engine",)

    def __init__(self, engine: GameEngine) -> None:
        self._engine = engine

    @staticmethod
    def recover_from_combat_defeat(character: CharacterState) -> list[str]:
        """MVP defeat: combat ends, hero wakes at the safe hub with 1 HP."""
        from .combat_positioning import clear_combat_positioning

        if getattr(character, "hardcore_mode", False):
            character.hp = 0
            character.in_combat = False
            character.death_state = "fallen"
            clear_combat_positioning(character)
            character.combat_turn = "player"
            character.combat_round = 0
            character.dodging = False
            character.invisible = False
            from .combat_action_economy import clear_economy_on_combat_end

            clear_economy_on_combat_end(character)
            return [
                "You fall in combat. In Hardcore mode there is no return — your story ends here.",
            ]

        character.hp = 1
        character.location = SAFE_RESPAWN_LOCATION
        character.in_combat = False
        clear_combat_positioning(character)
        character.combat_turn = "player"
        character.combat_round = 0
        character.dodging = False
        character.invisible = False
        character.death_state = "alive"
        character.exploration_cooldown = 1
        from .combat_continuity import mark_combat_exit_won
        from .combat_action_economy import clear_economy_on_combat_end

        mark_combat_exit_won(character)
        clear_economy_on_combat_end(character)
        from .story_beat_common import note_all_story_fight_defeated

        # Ensure Green Hand / continuation hooks are registered once.
        from . import bandit_camp_fallout as _bandit_camp_fallout  # noqa: F401
        from . import broken_moon_wharf as _broken_moon_wharf  # noqa: F401
        from . import echo_ward as _echo_ward  # noqa: F401
        from . import green_hand_arc as _green_hand_arc  # noqa: F401
        from . import green_hand_brass_yard as _green_hand_brass_yard  # noqa: F401
        from . import river_brass_scavenge as _river_brass_scavenge  # noqa: F401

        lines = [
            "Defeated in combat. You black out and wake at "
            f"{SAFE_RESPAWN_LOCATION} with 1 HP ({character.hp}/{character.max_hp}).",
        ]
        lines.extend(note_all_story_fight_defeated(character))
        return lines

    def require_player_combat_turn(self, character: CharacterState, action: str) -> TurnResult | None:
        if character.in_combat and character.combat_turn != "player":
            return combat_action_denied(
                action,
                "It is not your turn yet — wait until initiative returns to you.",
            )
        return None

    def begin_player_combat_action(
        self, character: CharacterState, action: str,
    ) -> tuple[list[str], TurnResult | None]:
        if player_action_blocked(character):
            return (
                [],
                combat_action_denied(action, "You are paralyzed and cannot act."),
            )
        return [], None

    def exit_combat(self, character: CharacterState) -> None:
        character.in_combat = False
        character.dodging = False
        from .combat_reactions import sync_monster_to_combatant

        sync_monster_to_combatant(character, None)
        from .combat_positioning import clear_combat_positioning
        from .reactive_spells import clear_combat_reaction_pending, clear_shield_buff

        clear_combat_positioning(character)
        clear_combat_reaction_pending(character)
        clear_shield_buff(character)
        from .bell_warden_boss import clear_bell_warden_combat_state

        clear_bell_warden_combat_state(character)
        from .combat_action_economy import clear_economy_on_combat_end

        clear_economy_on_combat_end(character)

    def close_player_combat_turn(self, character: CharacterState) -> list[str]:
        if not character.in_combat:
            return []
        events = try_player_repeat_saves(self._engine, character)
        tick_condition_durations(character)
        return events

    def maybe_advance_enemy_after_player_action(
        self,
        character: CharacterState,
        monster: MonsterState | None,
        events: list[str],
    ) -> tuple[list[str], dict]:
        from .combat_action_economy import should_advance_enemy_after_player_activity

        save_payload: dict = {}
        game = self._engine
        if monster and character.in_combat and should_advance_enemy_after_player_activity(character):
            events.extend(self.close_player_combat_turn(character))
            enemy_events, enemy_save = game._enemy_turn(character, monster)
            events.extend(enemy_events)
            if enemy_save:
                save_payload = enemy_save
        return events, save_payload

    def resolve_end_combat_turn(
        self,
        character: CharacterState,
        action: str,
        monster: MonsterState | None,
    ) -> tuple[TurnResult, MonsterState | None]:
        if not character.in_combat or monster is None:
            return TurnResult(action, ["You are not in an active fight."], False, costs_adventure_mana=False), monster
        blocked = self.require_player_combat_turn(character, action)
        if blocked:
            return blocked, monster
        events = ["You end your turn."]
        events.extend(self.close_player_combat_turn(character))
        enemy_events, enemy_save = self._engine._enemy_turn(
            character, monster,
        )
        events.extend(enemy_events)
        return (
            TurnResult(action, events, True, save_facts=enemy_save or {}, costs_adventure_mana=False),
            monster if character.in_combat else None,
        )

    def finish_paralyzed_player_turn(
        self,
        character: CharacterState,
        action: str,
        monster: MonsterState | None,
        *,
        prefix_events: list[str] | None = None,
    ) -> tuple[TurnResult, MonsterState | None]:
        events = list(prefix_events or [])
        if not any("paralyzed" in line.casefold() for line in events):
            events.append("You are paralyzed and cannot act.")
        events.extend(self.close_player_combat_turn(character))
        if monster is not None and character.in_combat and character.hp > 0:
            enemy_events, enemy_save = self._engine._enemy_turn(character, monster)
            events.extend(enemy_events)
            return (
                TurnResult(action, events, True, save_facts=enemy_save),
                monster if character.in_combat else None,
            )
        return TurnResult(action, events, True), monster

    @staticmethod
    def finish_player_combat_round(character: CharacterState) -> None:
        if character.in_combat:
            character.combat_turn = "player"
            character.combat_round += 1
            from .class_features import mark_player_turn_start

            mark_player_turn_start(character)

    @staticmethod
    def post_combat_recovery_hint(character: CharacterState) -> list[str]:
        if character.hp <= 0 or character.hp >= character.max_hp:
            return []
        from .economy_balance import long_rest_allowed, short_rest_allowed

        if short_rest_allowed(character):
            return [
                "You are hurt — take a short rest here, or a long rest at the Cellar, shrine, or market."
            ]
        if long_rest_allowed(character):
            return ["You are hurt — take a long rest here to recover fully."]
        return [
            "You are hurt — retreat to the Cellar, shrine, or market for a long rest "
            "before pressing deeper."
        ]

    def on_monster_killed_in_combat(
        self,
        character: CharacterState,
        monster: MonsterState,
        events: list[str],
    ) -> dict:
        """Shared defeat resolution (attacks, opportunity attacks)."""
        game = self._engine
        self.exit_combat(character)
        from .combat_continuity import mark_combat_exit_won

        mark_combat_exit_won(character)
        defeated_key = monster_template_key(monster)
        character.exploration_cooldown = 1
        level_events, level_up_facts = game._grant_xp(character, monster.reward_xp)
        events.append(f"{monster.name} is defeated. You gain {monster.reward_xp} XP.")
        events.extend(game._chapter_one_boss_rewards(character, defeated_key))
        from .skill_challenges import bandit_captain_defeat_rewards, road_bandit_spare_crossbow

        events.extend(bandit_captain_defeat_rewards(character, defeated_key))
        events.extend(road_bandit_spare_crossbow(character, defeated_key))
        from .skill_challenges import shadow_spark_residue

        events.extend(shadow_spark_residue(character, defeated_key))
        from .chapter_one_progression import (
            award_bandit_evidence_story_xp,
            award_vault_first_descent_story_xp,
            on_vault_descent_victory,
        )

        evidence_events, evidence_facts, _ = award_bandit_evidence_story_xp(
            character, game._level_up,
        )
        events.extend(evidence_events)
        if evidence_facts:
            level_up_facts = {**level_up_facts, **evidence_facts}
        on_vault_descent_victory(character, defeated_key)
        story_events, story_facts, _ = award_vault_first_descent_story_xp(
            character, game._level_up,
        )
        events.extend(story_events)
        if story_facts:
            level_up_facts = {**level_up_facts, **story_facts}
        from .story_beat_common import note_all_story_fight_victory

        from . import bandit_camp_fallout as _bandit_camp_fallout  # noqa: F401
        from . import broken_moon_wharf as _broken_moon_wharf  # noqa: F401
        from . import echo_ward as _echo_ward  # noqa: F401
        from . import green_hand_arc as _green_hand_arc  # noqa: F401
        from . import green_hand_brass_yard as _green_hand_brass_yard  # noqa: F401
        from . import river_brass_scavenge as _river_brass_scavenge  # noqa: F401
        from . import silt_heart_echo as _silt_heart_echo  # noqa: F401
        from . import waterway_silt_breach as _waterway_silt_breach  # noqa: F401

        events.extend(note_all_story_fight_victory(character, defeated_key, game._level_up))
        events.extend(level_events)
        events.extend(self.post_combat_recovery_hint(character))
        return level_up_facts

    def player_opportunity_attack_on_enemy(
        self,
        character: CharacterState,
        monster: MonsterState,
    ) -> tuple[list[str], dict]:
        from .combat_action_economy import spend_reaction
        from .combat_reactions import opportunity_attack_preamble, sync_monster_to_combatant

        if monster.hp <= 0 or not character.in_combat:
            return [], {}
        ok, reason = spend_reaction(character)
        if not ok:
            return [reason], {}
        events = [
            opportunity_attack_preamble(attacker_is_player=True, defender_name=monster.name),
        ]
        attack_events, class_facts = self._engine.attack(character, monster, opportunity=True)
        events.extend(attack_events)
        sync_monster_to_combatant(character, monster)
        level_facts: dict = {}
        if monster.hp == 0:
            level_facts = self.on_monster_killed_in_combat(character, monster, events)
        return events, level_facts

    def maybe_opportunity_after_player_move(
        self,
        character: CharacterState,
        monster: MonsterState,
        *,
        before_ft: int,
        delta_ft: int,
    ) -> list[str]:
        from .combat_reactions import is_disengaged, movement_left_melee_reach

        if delta_ft <= 0:
            return []
        if not movement_left_melee_reach(before_ft, max(0, int(character.combat_distance_ft or 0))):
            return []
        if is_disengaged(character):
            return ["You slip away — Disengage prevents an opportunity attack."]
        if character.hp <= 0 or not character.in_combat:
            return []
        if monster.hp <= 0:
            return []
        return self._engine._enemy_opportunity_attack_on_player(character, monster)

"""Player combat movement — disengage, dash, reposition."""

from __future__ import annotations

from typing import TYPE_CHECKING

from .models import CharacterState, MonsterState, TurnResult, combat_action_denied

if TYPE_CHECKING:
    from .service import GameEngine


class CombatMovementSurface:
    """Disengage/Dash/combat move — owned by GameEngine."""

    __slots__ = ("_engine",)

    def __init__(self, engine: GameEngine) -> None:
        self._engine = engine

    def resolve_disengage(
        self,
        character: CharacterState,
        action: str,
        monster: MonsterState | None,
    ) -> tuple[TurnResult, MonsterState | None]:
        from .combat_action_economy import reserve_combat_cost
        from .combat_reactions import set_disengaged

        game = self._engine
        if not character.in_combat or monster is None:
            return TurnResult(action, ["You can only Disengage during a fight."], False, costs_adventure_mana=False), monster
        from .combat_action_economy import FLAG_ACTION_USED, FLAG_BONUS_USED, _flag
        from .class_features import use_cunning_disengage

        if character.character_class == "rogue" and character.level >= 2 and not _flag(character, FLAG_BONUS_USED):
            ok, lines, class_facts = use_cunning_disengage(character)
            if ok:
                from .turn_resolution import beat_disengage

                game._record_resolution_beat(
                    beat_disengage(character=character, monster=monster, bonus_action=True)
                )
                return (
                    TurnResult(action, lines, True, class_facts=class_facts, costs_adventure_mana=False),
                    monster,
                )
            if _flag(character, FLAG_ACTION_USED):
                return combat_action_denied(action, lines), monster
        blocked = game._require_player_combat_turn(character, action)
        if blocked:
            return blocked, monster
        blocked_turn = game._begin_player_combat_action(character, action)[1]
        if blocked_turn:
            return game._finish_paralyzed_player_turn(character, action, monster)
        ok, reason = reserve_combat_cost(character, "action")
        if not ok:
            return combat_action_denied(action, reason), monster
        set_disengaged(character, True)
        from .turn_resolution import beat_disengage

        game._record_resolution_beat(beat_disengage(character=character, monster=monster))
        return (
            TurnResult(
                action,
                [
                    "You take the Disengage action — movement this turn will not provoke opportunity attacks.",
                ],
                True,
                costs_adventure_mana=False,
            ),
            monster,
        )

    def resolve_sprint(
        self,
        character: CharacterState,
        action: str,
        monster: MonsterState | None,
    ) -> tuple[TurnResult, MonsterState | None]:
        from .class_features import use_dash_action

        game = self._engine
        if not character.in_combat or monster is None:
            return combat_action_denied(action, "You can only Dash during a fight."), monster
        blocked = game._require_player_combat_turn(character, action)
        if blocked:
            return blocked, monster
        blocked_turn = game._begin_player_combat_action(character, action)[1]
        if blocked_turn:
            return blocked_turn, monster

        ok, lines, class_facts = use_dash_action(character)
        if ok:
            return (
                TurnResult(action, lines, True, class_facts=class_facts, costs_adventure_mana=False),
                monster,
            )
        return combat_action_denied(action, lines), monster

    def resolve_dash(
        self,
        character: CharacterState,
        action: str,
        monster: MonsterState | None,
    ) -> tuple[TurnResult, MonsterState | None]:
        from .class_features import use_cunning_dash, use_dash_action
        from .combat_action_economy import FLAG_ACTION_USED, FLAG_BONUS_USED, _flag

        game = self._engine
        if not character.in_combat or monster is None:
            return combat_action_denied(action, "You can only Dash during a fight."), monster

        if character.character_class == "rogue" and character.level >= 2 and not _flag(character, FLAG_BONUS_USED):
            ok, lines, class_facts = use_cunning_dash(character)
            if ok:
                return (
                    TurnResult(action, lines, True, class_facts=class_facts, costs_adventure_mana=False),
                    monster,
                )
            if _flag(character, FLAG_ACTION_USED):
                return combat_action_denied(action, lines), monster

        blocked = game._require_player_combat_turn(character, action)
        if blocked:
            return blocked, monster
        blocked_turn = game._begin_player_combat_action(character, action)[1]
        if blocked_turn:
            return blocked_turn, monster

        ok, lines, class_facts = use_dash_action(character)
        if ok:
            return (
                TurnResult(action, lines, True, class_facts=class_facts, costs_adventure_mana=False),
                monster,
            )
        return combat_action_denied(action, lines), monster

    def resolve_combat_move(
        self,
        character: CharacterState,
        action: str,
        monster: MonsterState | None,
        delta_ft: int,
    ) -> tuple[TurnResult, MonsterState | None]:
        from .combat_positioning import apply_player_movement

        game = self._engine
        if not character.in_combat or monster is None:
            return TurnResult(action, ["You can only reposition during an active fight."], False, costs_adventure_mana=False), monster
        blocked = game._require_player_combat_turn(character, action)
        if blocked:
            return blocked, monster
        blocked_turn = game._begin_player_combat_action(character, action)[1]
        if blocked_turn:
            return game._finish_paralyzed_player_turn(character, action, monster)
        if delta_ft == 0:
            return combat_action_denied(action, "Specify a positive distance in feet."), monster
        before_ft = max(0, int(character.combat_distance_ft or 0))
        ok, lines = apply_player_movement(character, delta_ft)
        if not ok:
            return combat_action_denied(action, lines), monster
        after_ft = max(0, int(character.combat_distance_ft or 0))
        from .turn_resolution import beat_movement, beat_reaction_opportunity

        game._record_resolution_beat(
            beat_movement(
                actor="hero",
                distance_ft={"from": before_ft, "to": after_ft},
                character=character,
                monster=monster,
            )
        )
        oa_events = game._maybe_opportunity_after_player_move(
            character, monster, before_ft=before_ft, delta_ft=delta_ft,
        )
        if oa_events and any("opportunity" in line.casefold() for line in oa_events):
            game._record_resolution_beat(
                beat_reaction_opportunity(actor="enemy", character=character, monster=monster)
            )
        lines.extend(oa_events)
        save_payload: dict = {}
        combat_over = character.hp <= 0 or not character.in_combat
        if not combat_over:
            lines, save_payload = game._maybe_advance_enemy_after_player_action(
                character,
                monster,
                lines,
            )
            combat_over = character.hp <= 0 or not character.in_combat
        return (
            TurnResult(
                action,
                lines,
                True,
                combat_over,
                save_facts=save_payload,
                costs_adventure_mana=False,
            ),
            None if combat_over else monster,
        )

import random
import re

from .engine_constants import MANA_REGEN, XP_THRESHOLD
from .models import CharacterState, MonsterState, RollResult, TurnResult
from .service_intent_lexicon import (
    ACTION_ABILITIES,
    ENCOUNTER_TRIGGER,
    attack_target_phrase,
)
from .service_player_text import NARRATION_LANGUAGES  # re-export for apply_settings callers

__all__ = [
    "ACTION_ABILITIES",
    "ENCOUNTER_TRIGGER",
    "GameEngine",
    "NARRATION_LANGUAGES",
    "XP_THRESHOLD",
]


class GameEngine:
    """Rules only — no database, Telegram, or LLM calls here."""

    def __init__(self, rng: random.Random | None = None):
        self.rng = rng or random.Random()
        from .service_character import CharacterCreationSurface
        from .service_class_features import ClassFeatureSurface
        from .service_combat_flow import CombatFlowSurface
        from .service_combat_turn import CombatEnemyTurn
        from .service_checks import EngineChecks
        from .service_combat_movement import CombatMovementSurface
        from .service_exploration import ExplorationSurface
        from .service_inventory import InventorySurface
        from .service_progression import ProgressionSurface
        from .service_shop import ShopSurface
        from .service_spellcasting import SpellcastingPipeline
        from .turn_resolution import TurnResolutionSession

        self._turn_resolution = TurnResolutionSession()
        self._combat_enemy_turn = CombatEnemyTurn(self)
        self._spellcasting = SpellcastingPipeline(self)
        self._inventory = InventorySurface(self)
        self._progression = ProgressionSurface(self)
        self._exploration = ExplorationSurface(self)
        self._shop_surface = ShopSurface(self)
        self._combat_movement = CombatMovementSurface(self)
        self._checks = EngineChecks(self)
        from .service_player_combat import PlayerCombatSurface
        from .service_action_router import ActionRouter

        self._player_combat = PlayerCombatSurface(self)
        self._action_router = ActionRouter(self)
        self._character = CharacterCreationSurface(self)
        self._combat_flow = CombatFlowSurface(self)
        self._class_features = ClassFeatureSurface(self)

    @property
    def _resolution_beats(self) -> list[dict]:
        """Tests and legacy callers inspect in-flight beats before finalize."""
        return self._turn_resolution.beats

    @_resolution_beats.setter
    def _resolution_beats(self, value: list[dict]) -> None:
        self._turn_resolution.beats = value

    def _begin_turn_resolution(self) -> None:
        self._turn_resolution.begin()

    def _record_resolution_beat(self, beat: dict) -> None:
        self._turn_resolution.record(beat)

    def _commit_spell_effect(
        self,
        character: CharacterState,
        monster: MonsterState | None,
        spell_name: str,
        fields: dict,
    ) -> None:
        self._turn_resolution.commit_spell_effect(
            character, monster, spell_name, fields
        )

    def _finalize_turn_result(
        self,
        result: TurnResult,
        *,
        character: CharacterState | None = None,
        monster: MonsterState | None = None,
    ) -> TurnResult:
        return self._turn_resolution.finalize(
            result, character=character, monster=monster
        )

    @staticmethod
    def modifier(score: int) -> int:
        return (score - 10) // 2

    def create_character(
        self,
        owner_id: int,
        name: str,
        race: str,
        character_class: str,
        abilities: dict[str, int] | None = None,
        *,
        background: str | None = None,
        class_skills: list[str] | None = None,
        equipment_package: str | None = None,
        cantrips: list[str] | None = None,
        level_one_spells: list[str] | None = None,
        personality=None,
        fighting_style: str | None = None,
        expertise_skills: list[str] | None = None,
        divine_domain: str | None = None,
    ) -> CharacterState:
        return self._character.create_character(
            owner_id,
            name,
            race,
            character_class,
            abilities,
            background=background,
            class_skills=class_skills,
            equipment_package=equipment_package,
            cantrips=cantrips,
            level_one_spells=level_one_spells,
            personality=personality,
            fighting_style=fighting_style,
            expertise_skills=expertise_skills,
            divine_domain=divine_domain,
        )

    def roll(self, dice: str, modifier: int = 0, critical: bool = False) -> RollResult:
        match = re.fullmatch(r"(\d+)d(\d+)", dice)
        if not match:
            raise ValueError("Dice must use NdM format")
        count, sides = map(int, match.groups())
        if not (1 <= count <= 20 and 2 <= sides <= 100):
            raise ValueError("Unsupported dice")
        values = tuple(self.rng.randint(1, sides) for _ in range(count * (2 if critical else 1)))
        return RollResult(dice, values, modifier, sum(values) + modifier, critical)

    def _level_up(self, character: CharacterState) -> tuple[list[str], dict]:
        return self._progression.level_up(character)

    def _resolve_ability_score_improvement(
        self,
        character: CharacterState,
        action: str,
        changes: tuple[tuple[str, int], ...],
    ) -> TurnResult:
        return self._progression.choose_ability_score_improvement(character, action, changes)

    def _grant_xp(self, character: CharacterState, amount: int) -> tuple[list[str], dict]:
        return self._progression.grant_xp(character, amount)

    @staticmethod
    def _spellcasting_modifier(character: CharacterState) -> int:
        from .service_spellcasting import SpellcastingPipeline

        return SpellcastingPipeline.spellcasting_modifier(character)

    @staticmethod
    def _spell_attack_bonus(character: CharacterState) -> int:
        from .service_spellcasting import SpellcastingPipeline

        return SpellcastingPipeline.spell_attack_bonus(character)

    @staticmethod
    def _cantrip_dice_count(level: int) -> int:
        from .service_spellcasting import SpellcastingPipeline

        return SpellcastingPipeline.cantrip_dice_count(level)

    @staticmethod
    def _spell_action_parts(text: str) -> tuple[str, str | None]:
        from .service_spellcasting import SpellcastingPipeline

        return SpellcastingPipeline.spell_action_parts(text)

    @staticmethod
    def _enemy_matches_target(monster: MonsterState, target: str) -> bool:
        from .service_spellcasting import SpellcastingPipeline

        return SpellcastingPipeline.enemy_matches_target(monster, target)

    def _named_spell_target(self, character: CharacterState, target: str) -> MonsterState | None:
        return self._spellcasting.named_spell_target(character, target)

    @staticmethod
    def _attack_target_phrase(action: str) -> str | None:
        return attack_target_phrase(action)

    @staticmethod
    def _chapter_one_boss_rewards(character: CharacterState, monster_key: str) -> list[str]:
        from .service_progression import ProgressionSurface

        return ProgressionSurface.chapter_one_boss_rewards(character, monster_key)

    @staticmethod
    def _roll_facts(result: RollResult) -> dict:
        from .turn_resolution import roll_facts

        return roll_facts(result)

    @staticmethod
    def _recover_from_combat_defeat(character: CharacterState) -> list[str]:
        from .service_combat_flow import CombatFlowSurface

        return CombatFlowSurface.recover_from_combat_defeat(character)

    def _require_player_combat_turn(self, character: CharacterState, action: str) -> TurnResult | None:
        return self._combat_flow.require_player_combat_turn(character, action)

    def _begin_player_combat_action(
        self, character: CharacterState, action: str,
    ) -> tuple[list[str], TurnResult | None]:
        return self._combat_flow.begin_player_combat_action(character, action)

    def _exit_combat(self, character: CharacterState) -> None:
        self._combat_flow.exit_combat(character)

    def _close_player_combat_turn(self, character: CharacterState) -> list[str]:
        return self._combat_flow.close_player_combat_turn(character)

    def _maybe_advance_enemy_after_player_action(
        self,
        character: CharacterState,
        monster: MonsterState | None,
        events: list[str],
        *,
        enemy_disadvantage: bool = False,
    ) -> tuple[list[str], dict]:
        return self._combat_flow.maybe_advance_enemy_after_player_action(
            character, monster, events, enemy_disadvantage=enemy_disadvantage
        )

    def _resolve_end_combat_turn(
        self,
        character: CharacterState,
        action: str,
        monster: MonsterState | None,
    ) -> tuple[TurnResult, MonsterState | None]:
        return self._combat_flow.resolve_end_combat_turn(character, action, monster)

    def _finish_paralyzed_player_turn(
        self,
        character: CharacterState,
        action: str,
        monster: MonsterState | None,
        *,
        prefix_events: list[str] | None = None,
    ) -> tuple[TurnResult, MonsterState | None]:
        return self._combat_flow.finish_paralyzed_player_turn(
            character, action, monster, prefix_events=prefix_events
        )

    @staticmethod
    def _finish_player_combat_round(character: CharacterState) -> None:
        from .service_combat_flow import CombatFlowSurface

        CombatFlowSurface.finish_player_combat_round(character)

    def _enemy_strike_roll(
        self,
        monster: MonsterState,
        *,
        attack_advantage: bool,
        attack_disadvantage: bool,
    ) -> tuple[int, int]:
        return self._combat_enemy_turn.enemy_strike_roll(
            monster,
            attack_advantage=attack_advantage,
            attack_disadvantage=attack_disadvantage,
        )

    def _resolve_enemy_hit_on_player(
        self,
        character: CharacterState,
        monster: MonsterState,
        key: str,
        *,
        label: str,
        melee: bool,
        natural: int,
        attack_total: int,
        attack_advantage: bool,
        attack_disadvantage: bool,
        range_disadv: bool = False,
    ) -> list[str]:
        return self._combat_enemy_turn.resolve_enemy_hit_on_player(
            character,
            monster,
            key,
            label=label,
            melee=melee,
            natural=natural,
            attack_total=attack_total,
            attack_advantage=attack_advantage,
            attack_disadvantage=attack_disadvantage,
            range_disadv=range_disadv,
        )

    def _enemy_ranged_strike(
        self,
        character: CharacterState,
        monster: MonsterState,
        profile,
        *,
        attack_advantage: bool,
        attack_disadvantage: bool,
    ) -> list[str]:
        return self._combat_enemy_turn.enemy_ranged_strike(
            character,
            monster,
            profile,
            attack_advantage=attack_advantage,
            attack_disadvantage=attack_disadvantage,
        )

    def _enemy_melee_strike(
        self,
        character: CharacterState,
        monster: MonsterState,
        key: str,
        *,
        attack_advantage: bool,
        attack_disadvantage: bool,
    ) -> list[str]:
        return self._combat_enemy_turn.enemy_melee_strike(
            character,
            monster,
            key,
            attack_advantage=attack_advantage,
            attack_disadvantage=attack_disadvantage,
        )

    def _complete_enemy_turn_after_strike(
        self,
        character: CharacterState,
        monster: MonsterState,
        key: str,
        events: list[str],
        save_facts: dict,
    ) -> tuple[list[str], dict]:
        return self._combat_enemy_turn.complete_enemy_turn_after_strike(
            character, monster, key, events, save_facts,
        )

    def _resolve_decline_reaction(
        self,
        character: CharacterState,
        action: str,
        monster: MonsterState | None,
    ) -> tuple[TurnResult, MonsterState | None]:
        return self._combat_enemy_turn.resolve_decline_reaction(character, action, monster)

    def _resolve_uncanny_dodge_reaction(
        self,
        character: CharacterState,
        action: str,
        monster: MonsterState | None,
    ) -> tuple[TurnResult, MonsterState | None]:
        return self._combat_enemy_turn.resolve_uncanny_dodge_reaction(character, action, monster)

    def _resolve_shield_reaction_cast(
        self,
        character: CharacterState,
        action: str,
        monster: MonsterState | None,
    ) -> tuple[TurnResult, MonsterState | None]:
        return self._combat_enemy_turn.resolve_shield_reaction_cast(character, action, monster)

    def _enemy_turn(
        self,
        character: CharacterState,
        monster: MonsterState,
        disadvantage: bool = False,
    ) -> tuple[list[str], dict]:
        return self._combat_enemy_turn.enemy_turn(character, monster, disadvantage=disadvantage)

    @staticmethod
    def _post_combat_recovery_hint(character: CharacterState) -> list[str]:
        from .service_combat_flow import CombatFlowSurface

        return CombatFlowSurface.post_combat_recovery_hint(character)

    def _on_monster_killed_in_combat(
        self,
        character: CharacterState,
        monster: MonsterState,
        events: list[str],
    ) -> dict:
        return self._combat_flow.on_monster_killed_in_combat(character, monster, events)

    def _enemy_opportunity_attack_on_player(
        self,
        character: CharacterState,
        monster: MonsterState,
    ) -> list[str]:
        return self._combat_enemy_turn.enemy_opportunity_attack_on_player(character, monster)

    def _player_opportunity_attack_on_enemy(
        self,
        character: CharacterState,
        monster: MonsterState,
    ) -> tuple[list[str], dict]:
        return self._combat_flow.player_opportunity_attack_on_enemy(character, monster)

    def _maybe_opportunity_after_player_move(
        self,
        character: CharacterState,
        monster: MonsterState,
        *,
        before_ft: int,
        delta_ft: int,
    ) -> list[str]:
        return self._combat_flow.maybe_opportunity_after_player_move(
            character, monster, before_ft=before_ft, delta_ft=delta_ft
        )

    def _resolve_disengage(self, character, action, monster):
        return self._combat_movement.resolve_disengage(character, action, monster)

    def _resolve_sprint(self, character, action, monster):
        return self._combat_movement.resolve_sprint(character, action, monster)

    def _resolve_dash(self, character, action, monster):
        return self._combat_movement.resolve_dash(character, action, monster)

    def _resolve_combat_move(self, character, action, monster, delta_ft):
        return self._combat_movement.resolve_combat_move(character, action, monster, delta_ft)

    def _use_item(
        self, character: CharacterState, action: str, monster: MonsterState | None
    ) -> tuple[TurnResult, MonsterState | None]:
        return self._inventory.use_item(character, action, monster)

    def _craft_shards(self, character: CharacterState, action: str) -> TurnResult:
        return self._inventory.craft_shards(character, action)

    def _imbue_gear(self, character: CharacterState, action: str) -> TurnResult:
        return self._inventory.imbue_gear(character, action)

    def _equip_item(
        self, character: CharacterState, action: str, monster: MonsterState | None
    ) -> tuple[TurnResult, MonsterState | None]:
        return self._inventory.equip_item(character, action, monster)

    def _shop(self, character, action):
        return self._shop_surface.shop(character, action)

    def _cast_spell(
        self, character: CharacterState, action: str, monster: MonsterState | None
    ) -> tuple[TurnResult, MonsterState | None]:
        return self._spellcasting.cast_spell(character, action, monster)

    def _regenerate_mana(self, character: CharacterState) -> None:
        if character.max_mana and character.mana < character.max_mana:
            character.mana = min(character.max_mana, character.mana + MANA_REGEN)

    def _random_encounter(self, character: CharacterState) -> MonsterState:
        return self._exploration.random_encounter(character)

    def _travel(self, character: CharacterState, action: str) -> tuple[TurnResult, MonsterState | None]:
        return self._exploration.travel(character, action)

    def _resolve_quest_action(self, character: CharacterState, action: str, step: str) -> TurnResult | None:
        from .quests import resolve_main_quest_step

        return resolve_main_quest_step(character, action, step, self._level_up)

    def _explore(self, character: CharacterState, action: str) -> tuple[TurnResult, MonsterState | None]:
        return self._exploration.explore(character, action)

    def apply_settings(
        self,
        character: CharacterState,
        difficulty: str | None = None,
        tone: str | None = None,
        humor: str | None = None,
        verbose: bool | None = None,
        language: str | None = None,
        hardcore_mode: bool | None = None,
        run_seed: int | None = None,
    ) -> CharacterState:
        from .service_settings import CampaignSettingsSurface

        return CampaignSettingsSurface.apply_settings(
            character,
            difficulty=difficulty,
            tone=tone,
            humor=humor,
            verbose=verbose,
            language=language,
            hardcore_mode=hardcore_mode,
            run_seed=run_seed,
        )

    def _d20_check(self, character, modifier):
        return self._checks.d20_check(character, modifier)

    def _d20_check_with_advantage(self, character, modifier, advantage):
        return self._checks.d20_check_with_advantage(character, modifier, advantage)

    def ability_check(self, character, ability, dc):
        return self._checks.ability_check(character, ability, dc)

    def resolve_saving_throw(self, character, request):
        return self._checks.resolve_saving_throw(character, request)

    def saving_throw(self, character, ability, dc):
        return self._checks.saving_throw(character, ability, dc)

    def _enemy_save_ability(self, character, monster_key, trigger):
        return self._checks.enemy_save_ability(character, monster_key, trigger)

    def skill_modifier(self, character, skill):
        return self._checks.skill_modifier(character, skill)

    def skill_check(self, character, skill, dc, *, stonework=False):
        return self._checks.skill_check(character, skill, dc, stonework=stonework)

    @staticmethod
    def _explore_skill_for_text(text: str) -> str | None:
        from .service_exploration import ExplorationSurface

        return ExplorationSurface.explore_skill_for_text(text)

    @staticmethod
    def _ability_for_action(text: str) -> str:
        from .service_exploration import ExplorationSurface

        return ExplorationSurface.ability_for_action(text)

    def _open_combat_encounter(self, character, monster):
        return self._player_combat.open_combat_encounter(character, monster)

    def _roll_initiative(self, character, monster):
        return self._player_combat.roll_initiative(character, monster)

    def attack(self, character, monster, *, thrown=False, opportunity=False):
        return self._player_combat.attack(character, monster, thrown=thrown, opportunity=opportunity)

    def _resolve_class_feature(
        self,
        character: CharacterState,
        action: str,
        feature: str,
        monster: MonsterState | None,
    ) -> tuple[TurnResult, MonsterState | None]:
        return self._class_features.resolve_class_feature(character, action, feature, monster)

    def _resolve_attack_turn(self, character, action, monster):
        return self._player_combat.resolve_attack_turn(character, action, monster)

    def resolve_action(self, character: CharacterState, action: str, monster: MonsterState | None) -> tuple[TurnResult, MonsterState | None]:
        self._begin_turn_resolution()
        result, out_monster = self._resolve_action_core(character, action, monster)
        if result.state_changed:
            character.total_turns = getattr(character, "total_turns", 0) + 1
        result = self._finalize_turn_result(result, character=character, monster=out_monster)
        return result, out_monster

    def _resolve_action_core(self, character, action, monster):
        return self._action_router.resolve_core(character, action, monster)

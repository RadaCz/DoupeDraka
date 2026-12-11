import random, re, uuid
from . import catalog
from .catalog import ABILITY_ORDER, CLASSES, RACES, standard_abilities
from .encounters import (
    MONSTERS,
    build_monster,
    enemy_attack_is_melee,
    filter_encounter_pool,
    monster_allowed_for_character,
    monster_key_from_phrase,
    monster_template_key,
)
from .chapter_one_srd_data import HEALING_POTION_ITEM_KEY
from .srd_chapter_one_facts import (
    BANDIT_CAPTAIN_FULL_TEMPLATE_KEY,
    BANDIT_CAPTAIN_UNDERLEVEL_TEMPLATE_KEY,
)
from .equipment import (
    STARTING_INVENTORY_BY_CLASS,
    apply_starting_equipment,
    attack_modifier,
    damage_modifier,
    default_item_instances,
    equip_item_from_query,
    equipped_weapon,
    item_attack_bonus,
    item_damage_bonus,
    migrate_item_instances,
    refresh_armor_class,
    set_equipped_weapon,
    sync_item_instances,
    unequip_item,
    equipped_weapon_enchantment,
)
from .character_creation import (
    CreationChoices,
    EXPLORE_SKILL_CUES,
    SKILL_ABILITIES,
    assemble_skill_proficiencies,
    racial_speed,
    resolve_creation_options,
    saving_throw_proficiencies,
)
from .combat_effects import ENEMY_SAVE_ABILITIES, try_vault_hazard, resolve_save_effect
from .saving_throws import SavingThrowRequest, perform_saving_throw, roll_result_compat, spell_save_dc
from .spell_saves import resolve_spell_save_damage
from .conditions import (
    consume_monster_disadvantage,
    player_action_blocked,
    player_paralyzed,
    strike_modifiers_against_player,
    tick_condition_durations,
    try_player_repeat_saves,
)
from .ruleset_v1 import MAX_MVP_LEVEL
from .intent import (
    AMBIGUOUS,
    ATTACK,
    CAST,
    CLASS_FEATURE,
    DECLINE_REACTION,
    DEFEND,
    END_TURN,
    COMBAT_MOVE,
    DISENGAGE,
    EXPLORE,
    FLEE,
    QUEST,
    REJECTED,
    REST,
    SHOP,
    TALK,
    TRAVEL,
    UNKNOWN,
    USE_ITEM,
    EQUIP,
    CRAFT,
    IMBUE,
    keyword_handler_gate,
    parse_action_intent,
)
from .locations import LOCATIONS, is_travel_action, travel_allowed, travel_destination, visible_connections
from .shop import (
    SHOP_LOCATION,
    listing_price_for_character,
    listing_sellback_gp,
    match_sell_listing,
    match_shop_listing,
    shop_catalog_message,
)
from .models import (
    DIFFICULTIES,
    HUMORS,
    SAFE_RESPAWN_LOCATION,
    TONES,
    CharacterState,
    MonsterState,
    RollResult,
    TurnResult,
    combat_action_denied,
)
from .spells import (
    CASTER_CLASSES,
    CLASS_SPELL_LISTS,
    resolve_modeled_spell_effect,
    SPELLCASTING_ABILITIES,
    advance_spellcasting,
    apply_creation_spell_choices,
    ensure_spellcasting,
    initialize_spellcasting,
    learn_level_up_spells,
    spell_level,
)
from .engine_constants import MANA_REGEN, XP_THRESHOLD

# Verbs the engine understands. Free text is mapped onto this closed set so a
# model can suggest an intent but can never invent a new mechanic.
ATTACK_VERBS = ("attack", "strike", "hit", "útok", "zaútoč")
ATTACK_TARGET_PATTERN = re.compile(
    r"\b(?:attack|strike|hit|útok|zaútoč\w*)\b\s*(?:the\s+)?(.+)$",
    re.IGNORECASE,
)
CAST_VERBS = ("cast", "kouzl")
REST_VERBS = ("rest", "sleep", "odpočiň", "odpočívat")
SHORT_REST_VERBS = (
    "short rest",
    "take a short rest",
    "take a breather",
    "brief rest",
    "kratky odpocinek",
    "kratky oddech",
)
HIT_DIE_VERBS = (
    "spend another hit die",
    "spend a hit die",
    "spend another hit dice",
    "spend hit die",
    "dalsi kostka zivotu",
    "další kostka životů",
)
DEFEND_VERBS = ("dodge", "defend", "brace", "uhni", "bran", "on guard", "guard up")
ITEM_VERBS = ("use potion", "drink potion", "use item", "pouzij lektvar", "vypij lektvar")
SHOP_VERBS = ("buy", "purchase", "kup", "nakup")
FLEE_VERBS = ("flee", "retreat", "run away", "utek", "útěk")
EXPLORE_PHRASES = (
    "look around", "look for", "explore", "search", "investigate",
    "scout", "travel", "go to", "head to", "move to", "journey", "prowl",
    "jdi do", "vydej se", "průzkum", "prozkoumej",
    "rozhléd", "hledej", "prohledej", "cestuj", "putuj",
)
FLEE_DC = 10
ENCOUNTER_TRIGGER = 1
from .service_player_text import NARRATION_LANGUAGES  # re-export for apply_settings callers

ACTION_ABILITIES = (
    ("strength", ("lift", "push", "pull", "break", "force", "shove", "climb", "grapple", "zved", "zatlac", "rozbij", "rozlom", "vypac")),
    ("dexterity", ("sneak", "hide", "dodge", "pick lock", "lockpick", "steal", "balance", "jump", "pliz", "schovej", "uhni", "zamek", "skoc")),
    ("constitution", ("endure", "resist", "hold breath", "withstand", "survive", "vydrz", "prezij", "odol")),
    ("intelligence", ("inspect", "investigate", "recall", "remember", "decipher", "solve", "analyze", "study", "examine", "prozkoumej", "prohliz", "prohled", "zanalyz")),
    ("wisdom", ("notice", "listen", "spot", "perceive", "track", "sense", "watch", "observe", "vsim", "poslouch", "naslouchej", "sleduj", "pozor")),
    ("charisma", ("talk", "persuade", "convince", "deceive", "lie", "intimidate", "perform", "negotiate", "mluv", "presved", "domluv", "lzi", "zastras", "vyjedn", "zazpivej")),
)


class GameEngine:
    """Rules only — no database, Telegram, or LLM calls here."""
    def __init__(self, rng: random.Random | None = None):
        self.rng = rng or random.Random()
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
        """The only recorder for migrated spells. One shape, one moment."""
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
    def modifier(score: int) -> int: return (score - 10) // 2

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
        personality: CreationChoices | None = None,
        fighting_style: str | None = None,
        expertise_skills: list[str] | None = None,
        divine_domain: str | None = None,
    ) -> CharacterState:
        if race not in RACES or character_class not in CLASSES:
            raise ValueError("Unknown race or class")

        from .character_creation import default_creation_choices

        defaults = default_creation_choices(character_class)
        if personality is None and any(x is not None for x in (fighting_style, expertise_skills, divine_domain)):
            personality = CreationChoices(
                background=background or defaults.background,
                fighting_style=fighting_style or defaults.fighting_style,
                expertise_skills=expertise_skills or defaults.expertise_skills,
                divine_domain=divine_domain or defaults.divine_domain,
            )

        base_scores, choices, inventory, gold = resolve_creation_options(
            race,
            character_class,
            abilities,
            background=background,
            class_skills=class_skills,
            equipment_package=equipment_package,
            cantrips=cantrips,
            level_one_spells=level_one_spells,
            personality=personality,
        )
        scores = catalog.apply_racial_ability_increases(race, base_scores)
        spec = CLASSES[character_class]
        from .ruleset_v1 import MVP_CHAPTER_ONE_L1_HP_BONUS

        hp = max(1, spec.hit_die + self.modifier(scores["constitution"]))
        hp += MVP_CHAPTER_ONE_L1_HP_BONUS.get(character_class, 0)
        mana = spec.mana + max(0, self.modifier(scores[spec.primary])) if spec.mana else 0
        if not inventory:
            inventory = list(STARTING_INVENTORY_BY_CLASS.get(character_class, ["traveler's clothes"]))

        character = CharacterState(
            str(uuid.uuid4()),
            owner_id,
            name.strip()[:48],
            race,
            character_class,
            abilities=scores,
            max_hp=hp,
            hp=hp,
            armor_class=10,
            mana=mana,
            max_mana=mana,
            inventory=inventory,
            gold=gold,
            background=choices.background,
            equipment_package=choices.equipment_package,
            skill_proficiencies=assemble_skill_proficiencies(
                race, character_class, choices.background, choices.class_skills
            ),
            saving_throw_proficiencies=saving_throw_proficiencies(character_class),
            speed=racial_speed(race),
            alignment=choices.alignment[:48],
            ideal=choices.ideal[:256],
            bond=choices.bond[:256],
            flaw=choices.flaw[:256],
            backstory=choices.backstory[:2048],
        )
        character.visited_locations = [character.location]
        apply_starting_equipment(character)
        initialize_spellcasting(character)
        apply_creation_spell_choices(character, choices.cantrips, choices.level_one_spells)
        from .class_features import (
            apply_life_domain_prepared_spells,
            rebuild_wizard_spellbook,
        )

        character.fighting_style = choices.fighting_style
        character.expertise_skills = list(choices.expertise_skills)
        character.divine_domain = choices.divine_domain
        character.second_wind_available = character.character_class == "fighter"
        character.arcane_recovery_available = character.character_class == "wizard"
        if character.character_class == "wizard":
            rebuild_wizard_spellbook(character, choices.level_one_spells)
        if character.character_class == "cleric":
            apply_life_domain_prepared_spells(character)
        # Stamp Sprint-21 identity so reload does not re-grant spent Second Wind / Arcane Recovery.
        character.quest_flags["s21_class_identity_v1"] = True
        refresh_armor_class(character)
        from .race_features import hydrate_race_on_load

        hydrate_race_on_load(character)
        return character

    def roll(self, dice: str, modifier: int = 0, critical: bool = False) -> RollResult:
        match = re.fullmatch(r"(\d+)d(\d+)", dice)
        if not match: raise ValueError("Dice must use NdM format")
        count, sides = map(int, match.groups())
        if not (1 <= count <= 20 and 2 <= sides <= 100): raise ValueError("Unsupported dice")
        values = tuple(self.rng.randint(1, sides) for _ in range(count * (2 if critical else 1)))
        return RollResult(dice, values, modifier, sum(values) + modifier, critical)

    def _level_up(self, character: CharacterState) -> tuple[list[str], dict]:
        return self._progression.level_up(character)

    def _grant_xp(self, character: CharacterState, amount: int) -> tuple[list[str], dict]:
        return self._progression.grant_xp(character, amount)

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
        match = ATTACK_TARGET_PATTERN.search(action.strip())
        if not match:
            return None
        phrase = match.group(1).strip().rstrip(".!?")
        if not phrase:
            return None
        return phrase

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
        """MVP defeat: combat ends, hero wakes at the safe hub with 1 HP."""
        from .combat_positioning import clear_combat_positioning

        # Hardcore / permadeath mode: defeat is permanent — no auto-revive.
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

        # Normal mode: auto-revive at safe hub.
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
        return [
            "Defeated in combat. You black out and wake at "
            f"{SAFE_RESPAWN_LOCATION} with 1 HP ({character.hp}/{character.max_hp}).",
        ]

    def _require_player_combat_turn(self, character: CharacterState, action: str) -> TurnResult | None:
        if character.in_combat and character.combat_turn != "player":
            return combat_action_denied(
                action,
                "It is not your turn yet — wait until initiative returns to you.",
            )
        return None

    def _begin_player_combat_action(
        self, character: CharacterState, action: str,
    ) -> tuple[list[str], TurnResult | None]:
        if player_action_blocked(character):
            return (
                [],
                combat_action_denied(action, "You are paralyzed and cannot act."),
            )
        return [], None

    def _exit_combat(self, character: CharacterState) -> None:
        character.in_combat = False
        from .combat_reactions import sync_monster_to_combatant

        sync_monster_to_combatant(character, None)
        from .combat_positioning import clear_combat_positioning
        from .reactive_spells import clear_combat_reaction_pending, clear_shield_buff

        clear_combat_positioning(character)
        clear_combat_reaction_pending(character)
        clear_shield_buff(character)
        from .bell_warden_boss import clear_bell_warden_combat_state

        clear_bell_warden_combat_state(character)
        # Encounter-scoped Action/Bonus/Reaction must not leak into the next fight.
        from .combat_action_economy import clear_economy_on_combat_end

        clear_economy_on_combat_end(character)

    def _close_player_combat_turn(self, character: CharacterState) -> list[str]:
        if not character.in_combat:
            return []
        events = try_player_repeat_saves(self, character)
        tick_condition_durations(character)
        return events

    def _maybe_advance_enemy_after_player_action(
        self,
        character: CharacterState,
        monster: MonsterState | None,
        events: list[str],
        *,
        enemy_disadvantage: bool = False,
    ) -> tuple[list[str], dict]:
        from .combat_action_economy import should_advance_enemy_after_player_activity

        save_payload: dict = {}
        if monster and character.in_combat and should_advance_enemy_after_player_activity(character):
            events.extend(self._close_player_combat_turn(character))
            enemy_events, enemy_save = self._enemy_turn(character, monster, disadvantage=enemy_disadvantage)
            events.extend(enemy_events)
            if enemy_save:
                save_payload = enemy_save
        return events, save_payload

    def _resolve_end_combat_turn(
        self,
        character: CharacterState,
        action: str,
        monster: MonsterState | None,
    ) -> tuple[TurnResult, MonsterState | None]:
        if not character.in_combat or monster is None:
            return TurnResult(action, ["You are not in an active fight."], False, costs_adventure_mana=False), monster
        blocked = self._require_player_combat_turn(character, action)
        if blocked:
            return blocked, monster
        events = ["You end your turn."]
        events.extend(self._close_player_combat_turn(character))
        enemy_events, enemy_save = self._enemy_turn(character, monster)
        events.extend(enemy_events)
        return (
            TurnResult(action, events, True, save_facts=enemy_save or {}, costs_adventure_mana=False),
            monster if character.in_combat else None,
        )

    def _finish_paralyzed_player_turn(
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
        events.extend(self._close_player_combat_turn(character))
        if monster is not None and character.in_combat and character.hp > 0:
            enemy_events, enemy_save = self._enemy_turn(character, monster)
            events.extend(enemy_events)
            return (
                TurnResult(action, events, True, save_facts=enemy_save),
                monster if character.in_combat else None,
            )
        return TurnResult(action, events, True), monster

    @staticmethod
    def _finish_player_combat_round(character: CharacterState) -> None:
        if character.in_combat:
            character.combat_turn = "player"
            character.combat_round += 1
            from .class_features import mark_player_turn_start

            mark_player_turn_start(character)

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
        """Player-facing guidance after a fight — never invents healing."""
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

    def _on_monster_killed_in_combat(
        self,
        character: CharacterState,
        monster: MonsterState,
        events: list[str],
    ) -> dict:
        """Shared defeat resolution (attacks, opportunity attacks)."""
        self._exit_combat(character)
        from .combat_continuity import mark_combat_exit_won

        mark_combat_exit_won(character)
        defeated_key = monster_template_key(monster)
        character.exploration_cooldown = 1
        level_events, level_up_facts = self._grant_xp(character, monster.reward_xp)
        events.append(f"{monster.name} is defeated. You gain {monster.reward_xp} XP.")
        events.extend(self._chapter_one_boss_rewards(character, defeated_key))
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
            character, self._level_up,
        )
        events.extend(evidence_events)
        if evidence_facts:
            level_up_facts = {**level_up_facts, **evidence_facts}
        on_vault_descent_victory(character)
        story_events, story_facts, _ = award_vault_first_descent_story_xp(
            character, self._level_up,
        )
        events.extend(story_events)
        if story_facts:
            level_up_facts = {**level_up_facts, **story_facts}
        events.extend(level_events)
        events.extend(self._post_combat_recovery_hint(character))
        return level_up_facts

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
        attack_events, class_facts = self.attack(character, monster, opportunity=True)
        events.extend(attack_events)
        sync_monster_to_combatant(character, monster)
        level_facts: dict = {}
        if monster.hp == 0:
            level_facts = self._on_monster_killed_in_combat(character, monster, events)
        return events, level_facts

    def _maybe_opportunity_after_player_move(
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
        return self._enemy_opportunity_attack_on_player(character, monster)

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
        """Restore a little mana so spellcasting is not a one-way resource."""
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
        """Validate campaign settings. Unknown values raise so the API can answer 422."""
        for value, allowed, label in (
            (difficulty, DIFFICULTIES, "difficulty"),
            (tone, TONES, "tone"),
            (humor, HUMORS, "humor"),
            (language, NARRATION_LANGUAGES, "language"),
        ):
            if value is not None and value not in allowed:
                raise ValueError(f"Unknown {label}: {value}. Expected one of {', '.join(allowed)}.")
        if difficulty is not None: character.difficulty = difficulty
        if tone is not None: character.tone = tone
        if humor is not None: character.humor = humor
        if verbose is not None: character.verbose = bool(verbose)
        if language is not None:
            character.narration_language = language
        if hardcore_mode is not None:
            character.hardcore_mode = bool(hardcore_mode)
        if run_seed is not None:
            character.run_seed = int(run_seed)
        return character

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
        from .class_features import (
            try_hide_in_combat,
            use_action_surge,
            use_arcane_recovery,
            use_preserve_life,
            use_second_wind,
            use_turn_undead,
        )
        from .combat_action_economy import reserve_combat_cost
        from .intent import (
            ACTION_SURGE_PATTERN,
            ARCANE_RECOVERY_PATTERN,
            DASH_COMBAT_PATTERN,
            SPRINT_COMBAT_PATTERN,
            HIDE_COMBAT_PATTERN,
            PRESERVE_LIFE_PATTERN,
            SECOND_WIND_PATTERN,
            TURN_UNDEAD_PATTERN,
            UNCANNY_DODGE_PATTERN,
        )

        text = action.casefold()
        if feature == "uncanny_dodge" or UNCANNY_DODGE_PATTERN.search(text):
            return self._resolve_uncanny_dodge_reaction(character, action, monster)
        if feature == "dash_action" or SPRINT_COMBAT_PATTERN.search(text):
            return self._resolve_sprint(character, action, monster)
        if feature == "cunning_dash" or DASH_COMBAT_PATTERN.search(text):
            return self._resolve_dash(character, action, monster)

        if monster and character.in_combat:
            blocked = self._require_player_combat_turn(character, action)
            if blocked:
                return blocked, monster
            blocked_turn = self._begin_player_combat_action(character, action)[1]
            if blocked_turn:
                return self._finish_paralyzed_player_turn(character, action, monster)

        class_facts: dict = {}
        events: list[str] = []
        changed = False

        if feature == "second_wind" or SECOND_WIND_PATTERN.search(text):
            ok, lines, class_facts = use_second_wind(self, character)
            events.extend(lines)
            if not ok:
                return TurnResult(
                    action,
                    events,
                    False,
                    class_facts=class_facts,
                    costs_adventure_mana=False,
                    action_rejected=True,
                ), monster
            if monster and character.in_combat:
                events, enemy_save = self._maybe_advance_enemy_after_player_action(
                    character, monster, events
                )
                if enemy_save:
                    return TurnResult(
                        action,
                        events,
                        True,
                        class_facts=class_facts,
                        save_facts=enemy_save,
                        costs_adventure_mana=False,
                    ), monster if character.in_combat else None
            return TurnResult(
                action, events, True, class_facts=class_facts, costs_adventure_mana=False
            ), monster

        if feature == "arcane_recovery" or ARCANE_RECOVERY_PATTERN.search(text):
            ok, lines, class_facts = use_arcane_recovery(character)
            events.extend(lines)
            changed = ok
            return TurnResult(action, events, changed, class_facts=class_facts, costs_adventure_mana=False), monster

        if feature == "action_surge" or ACTION_SURGE_PATTERN.search(text):
            ok, lines, class_facts = use_action_surge(character)
            events.extend(lines)
            changed = ok
            if ok:
                return TurnResult(action, events, changed, class_facts=class_facts, costs_adventure_mana=False), monster

        channel_feature = feature in ("preserve_life", "turn_undead") or (
            PRESERVE_LIFE_PATTERN.search(text) and feature != "turn_undead"
        ) or TURN_UNDEAD_PATTERN.search(text)
        if channel_feature:
            if character.in_combat and monster:
                cost_ok, cost_reason = reserve_combat_cost(character, "action")
                if not cost_ok:
                    return combat_action_denied(action, cost_reason), monster
            if feature == "turn_undead" or TURN_UNDEAD_PATTERN.search(text):
                ok, lines, class_facts = use_turn_undead(self, character, monster)
            else:
                ok, lines, class_facts = use_preserve_life(self, character)
            events.extend(lines)
            changed = ok
            if ok and monster and character.in_combat:
                if monster.hp <= 0:
                    level_facts = self._on_monster_killed_in_combat(character, monster, events)
                    return TurnResult(
                        action, events, True, True, level_up_facts=level_facts, class_facts=class_facts,
                    ), None
                events, enemy_save = self._maybe_advance_enemy_after_player_action(character, monster, events)
                if enemy_save:
                    return TurnResult(
                        action, events, changed, class_facts=class_facts, save_facts=enemy_save,
                    ), monster if character.in_combat else None
            return TurnResult(
                action,
                events,
                changed,
                class_facts=class_facts,
                costs_adventure_mana=False,
                action_rejected=character.in_combat and not changed,
            ), (
                None if not character.in_combat or (monster and monster.hp <= 0) else monster
            )

        if feature == "hide" or HIDE_COMBAT_PATTERN.search(text):
            ok, lines, class_facts = try_hide_in_combat(self, character)
            events.extend(lines)
            changed = ok
            if ok and character.in_combat and monster:
                events, enemy_save = self._maybe_advance_enemy_after_player_action(character, monster, events)
                if enemy_save:
                    return TurnResult(
                        action,
                        events,
                        changed,
                        class_facts=class_facts,
                        save_facts=enemy_save,
                    ), monster if character.in_combat else None
            return TurnResult(
                action,
                events,
                changed,
                class_facts=class_facts,
                action_rejected=character.in_combat and not changed,
            ), monster

        return TurnResult(action, ["That class feature cannot be used here."], False), monster

    def _resolve_attack_turn(self, character, action, monster):
        return self._player_combat.resolve_attack_turn(character, action, monster)

    def resolve_action(self, character: CharacterState, action: str, monster: MonsterState | None) -> tuple[TurnResult, MonsterState | None]:
        self._begin_turn_resolution()
        result, out_monster = self._resolve_action_core(character, action, monster)
        if result.state_changed:
            character.total_turns = getattr(character, "total_turns", 0) + 1
        # Combat V2 UI chips / enemy HP outcomes depend on structured beats recorded
        # during the turn — always attach them on the public resolve path.
        result = self._finalize_turn_result(result, character=character, monster=out_monster)
        return result, out_monster

    def _resolve_action_core(self, character, action, monster):
        return self._action_router.resolve_core(character, action, monster)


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
NARRATION_LANGUAGES = ("en", "cs")

_UNRESOLVED_QUEST_EN = "That quest step cannot be resolved here."
_UNRESOLVED_QUEST_CS = "Tento úkol tady právě teď nejde dokončit."
_UNKNOWN_COMMAND_EN = (
    "The game does not understand that command yet. "
    "Try travel, explore, attack, an NPC chip, or a suggested action."
)
_UNKNOWN_COMMAND_CS = (
    "Tenhle příkaz hra zatím nezná. "
    "Zkus cestování, průzkum, útok, čip u NPC nebo navrhovanou akci."
)
_UNRESOLVED_ACTION_EN = "That action cannot be resolved here. Try a clearer command or a UI chip."
_UNRESOLVED_ACTION_CS = "Tuto akci tady nelze vyhodnotit. Zkus jasnější příkaz nebo čip v rozhraní."


def _player_lang(character: CharacterState) -> str:
    lang = getattr(character, "narration_language", None) or "en"
    return "cs" if lang == "cs" else "en"


def _mentions_token(text: str, tokens: tuple[str, ...]) -> bool:
    return any(re.search(rf"\b{re.escape(token)}\b", text) for token in tokens)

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
        from .service_spellcasting import SpellcastingPipeline
        from .turn_resolution import TurnResolutionSession

        self._turn_resolution = TurnResolutionSession()
        self._combat_enemy_turn = CombatEnemyTurn(self)
        self._spellcasting = SpellcastingPipeline(self)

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
        from .class_features import apply_level_up_class_features
        from .level_progression import hp_gain_on_level_up

        if character.level >= MAX_MVP_LEVEL or character.xp < XP_THRESHOLD:
            if character.level >= MAX_MVP_LEVEL:
                character.xp = min(character.xp, XP_THRESHOLD - 1)
            return [], {}
        if character.hp <= 0:
            return [], {}
        ensure_spellcasting(character)
        character.xp -= XP_THRESHOLD
        character.level += 1
        spec = CLASSES[character.character_class]
        hp_gained = hp_gain_on_level_up(character)
        character.max_hp += hp_gained
        character.hp = min(character.max_hp, character.hp + hp_gained)
        character.mana += spec.mana
        character.max_mana = character.mana
        advance_spellcasting(character)
        new_spells = learn_level_up_spells(character, self.rng)
        class_features_gained, class_features_deferred = apply_level_up_class_features(character)
        facts = {
            "new_level": character.level,
            "hp_gained": hp_gained,
            "current_hp": character.hp,
            "max_hp": character.max_hp,
            "spell_slots": dict(character.spell_slots),
            "max_spell_slots": dict(character.max_spell_slots),
            "new_spells": new_spells,
            "class_features_gained": class_features_gained,
            "class_features_deferred": class_features_deferred,
        }
        events = [
            f"LEVEL UP! You are now level {character.level}. Your maximum and current HP increase by {hp_gained}."
        ]
        if class_features_gained:
            events.append(f"New class features: {', '.join(class_features_gained)}.")
        if class_features_deferred:
            events.append(
                "Future progression (not yet available in combat): "
                + ", ".join(class_features_deferred)
                + "."
            )
        if new_spells:
            events.append(f"New spells learned or prepared: {', '.join(new_spells)}.")
        return events, facts

    def _grant_xp(self, character: CharacterState, amount: int) -> tuple[list[str], dict]:
        from .chapter_one_progression import apply_xp_with_level_ups

        return apply_xp_with_level_ups(character, amount, self._level_up)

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
        match = ATTACK_TARGET_PATTERN.search(action.strip())
        if not match:
            return None
        phrase = match.group(1).strip().rstrip(".!?")
        if not phrase:
            return None
        return phrase

    @staticmethod
    def _chapter_one_boss_rewards(character: CharacterState, monster_key: str) -> list[str]:
        from .economy_balance import CHAPTER_BOSS_GOLD_GP

        if monster_key != "bell_warden":
            return []
        if not monster_allowed_for_character(character, "bell_warden"):
            return []
        if character.quest_flags.get("chapter_one_complete"):
            return []
        character.quest_flags["chapter_one_complete"] = True
        character.gold += CHAPTER_BOSS_GOLD_GP
        from .npc_interactions import bell_warden_defeat_echo_lines

        lines = [
            "Chapter complete: the shrine's bells fall silent. "
            f"You claim {CHAPTER_BOSS_GOLD_GP} gold from the vault and earn a clear route back to the surface.",
            "Return to Caldus at the Shrine of the Forgotten — he will want to hear how the Warden fell, "
            "and what still stirs beneath the quiet.",
        ]
        lines.extend(bell_warden_defeat_echo_lines(character.quest_flags))
        return lines

    @staticmethod
    def _roll_facts(result: RollResult) -> dict:
        return {
            "dice": result.dice,
            "rolls": list(result.values),
            "modifier": result.modifier,
            "total": result.total,
        }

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

    def _resolve_disengage(
        self,
        character: CharacterState,
        action: str,
        monster: MonsterState | None,
    ) -> tuple[TurnResult, MonsterState | None]:
        from .combat_action_economy import reserve_combat_cost
        from .combat_reactions import set_disengaged

        if not character.in_combat or monster is None:
            return TurnResult(action, ["You can only Disengage during a fight."], False, costs_adventure_mana=False), monster
        from .combat_action_economy import FLAG_ACTION_USED, FLAG_BONUS_USED, _flag
        from .class_features import use_cunning_disengage

        if character.character_class == "rogue" and character.level >= 2 and not _flag(character, FLAG_BONUS_USED):
            ok, lines, class_facts = use_cunning_disengage(character)
            if ok:
                from .turn_resolution import beat_disengage

                self._record_resolution_beat(
                    beat_disengage(character=character, monster=monster, bonus_action=True)
                )
                return (
                    TurnResult(action, lines, True, class_facts=class_facts, costs_adventure_mana=False),
                    monster,
                )
            if _flag(character, FLAG_ACTION_USED):
                return combat_action_denied(action, lines), monster
        blocked = self._require_player_combat_turn(character, action)
        if blocked:
            return blocked, monster
        blocked_turn = self._begin_player_combat_action(character, action)[1]
        if blocked_turn:
            return self._finish_paralyzed_player_turn(character, action, monster)
        ok, reason = reserve_combat_cost(character, "action")
        if not ok:
            return combat_action_denied(action, reason), monster
        set_disengaged(character, True)
        from .turn_resolution import beat_disengage

        self._record_resolution_beat(beat_disengage(character=character, monster=monster))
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

    def _resolve_sprint(
        self,
        character: CharacterState,
        action: str,
        monster: MonsterState | None,
    ) -> tuple[TurnResult, MonsterState | None]:
        from .class_features import use_dash_action

        if not character.in_combat or monster is None:
            return combat_action_denied(action, "You can only Dash during a fight."), monster
        blocked = self._require_player_combat_turn(character, action)
        if blocked:
            return blocked, monster
        blocked_turn = self._begin_player_combat_action(character, action)[1]
        if blocked_turn:
            return blocked_turn, monster

        ok, lines, class_facts = use_dash_action(character)
        if ok:
            return (
                TurnResult(action, lines, True, class_facts=class_facts, costs_adventure_mana=False),
                monster,
            )
        return combat_action_denied(action, lines), monster

    def _resolve_dash(
        self,
        character: CharacterState,
        action: str,
        monster: MonsterState | None,
    ) -> tuple[TurnResult, MonsterState | None]:
        from .class_features import use_cunning_dash, use_dash_action
        from .combat_action_economy import FLAG_ACTION_USED, FLAG_BONUS_USED, _flag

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

        blocked = self._require_player_combat_turn(character, action)
        if blocked:
            return blocked, monster
        blocked_turn = self._begin_player_combat_action(character, action)[1]
        if blocked_turn:
            return blocked_turn, monster

        ok, lines, class_facts = use_dash_action(character)
        if ok:
            return (
                TurnResult(action, lines, True, class_facts=class_facts, costs_adventure_mana=False),
                monster,
            )
        return combat_action_denied(action, lines), monster

    def _resolve_combat_move(
        self,
        character: CharacterState,
        action: str,
        monster: MonsterState | None,
        delta_ft: int,
    ) -> tuple[TurnResult, MonsterState | None]:
        from .combat_positioning import apply_player_movement

        if not character.in_combat or monster is None:
            return TurnResult(action, ["You can only reposition during an active fight."], False, costs_adventure_mana=False), monster
        blocked = self._require_player_combat_turn(character, action)
        if blocked:
            return blocked, monster
        blocked_turn = self._begin_player_combat_action(character, action)[1]
        if blocked_turn:
            return self._finish_paralyzed_player_turn(character, action, monster)
        if delta_ft == 0:
            return combat_action_denied(action, "Specify a positive distance in feet."), monster
        before_ft = max(0, int(character.combat_distance_ft or 0))
        ok, lines = apply_player_movement(character, delta_ft)
        if not ok:
            return combat_action_denied(action, lines), monster
        after_ft = max(0, int(character.combat_distance_ft or 0))
        from .turn_resolution import beat_movement, beat_reaction_opportunity

        self._record_resolution_beat(
            beat_movement(
                actor="hero",
                distance_ft={"from": before_ft, "to": after_ft},
                character=character,
                monster=monster,
            )
        )
        oa_events = self._maybe_opportunity_after_player_move(
            character, monster, before_ft=before_ft, delta_ft=delta_ft,
        )
        if oa_events and any("opportunity" in line.casefold() for line in oa_events):
            self._record_resolution_beat(
                beat_reaction_opportunity(actor="enemy", character=character, monster=monster)
            )
        lines.extend(oa_events)
        combat_over = character.hp <= 0 or not character.in_combat
        return TurnResult(action, lines, True, combat_over, costs_adventure_mana=False), (
            None if combat_over else monster
        )

    def _use_item(self, character: CharacterState, action: str, monster: MonsterState | None) -> tuple[TurnResult, MonsterState | None]:
        if monster is not None and character.in_combat:
            blocked = self._require_player_combat_turn(character, action)
            if blocked:
                return blocked, monster
            blocked_turn = self._begin_player_combat_action(character, action)[1]
            if blocked_turn:
                return self._finish_paralyzed_player_turn(character, action, monster)
            from .combat_action_economy import reserve_combat_cost

            ok, reason = reserve_combat_cost(character, "action")
            if not ok:
                return combat_action_denied(action, reason), monster
        potion = next((item for item in character.inventory if "potion" in item.casefold()), None)
        if potion is None:
            return TurnResult(action, ["You have no usable potion."], False), monster
        if character.hp >= character.max_hp:
            return TurnResult(action, ["You are already at full health."], False), monster
        healing = self.roll("2d4", 2)
        amount = min(character.max_hp - character.hp, max(1, healing.total))
        character.hp += amount
        character.inventory.remove(potion)
        sync_item_instances(character)
        from .turn_resolution import beat_healing

        self._record_resolution_beat(
            beat_healing(actor="hero", amount=amount, character=character, monster=monster)
        )
        events = [
            f"You drink a healing potion and recover {amount} HP. Your HP: {character.hp}/{character.max_hp}.",
        ]
        save_payload: dict = {}
        if monster and character.in_combat:
            events, save_payload = self._maybe_advance_enemy_after_player_action(character, monster, events)
        return TurnResult(action, events, True, save_facts=save_payload), None if not character.in_combat else monster

    def _craft_shards(
        self, character: CharacterState, action: str
    ) -> TurnResult:
        from .item_crafting import (
            craft_green_shards,
            craft_white_shards,
            dismantle_spare_gear,
            mentions_dismantle,
            mentions_white_shards,
        )

        if mentions_dismantle(action):
            ok, message = dismantle_spare_gear(
                character, action, in_combat=bool(character.in_combat)
            )
        elif mentions_white_shards(action):
            ok, message = craft_white_shards(character, in_combat=bool(character.in_combat))
        else:
            ok, message = craft_green_shards(character, self.rng, in_combat=bool(character.in_combat))
        return TurnResult(action, [message], ok, costs_adventure_mana=False)

    def _imbue_gear(self, character: CharacterState, action: str) -> TurnResult:
        from .item_crafting import imbue_crafted_gear

        ok, message = imbue_crafted_gear(character, action, in_combat=bool(character.in_combat))
        return TurnResult(action, [message], ok, costs_adventure_mana=False)

    def _equip_item(
        self, character: CharacterState, action: str, monster: MonsterState | None
    ) -> tuple[TurnResult, MonsterState | None]:
        if monster is not None and character.in_combat:
            blocked = self._require_player_combat_turn(character, action)
            if blocked:
                return blocked, monster
        from .intent import EQUIP_PATTERN, UNEQUIP_PATTERN

        unequip_match = UNEQUIP_PATTERN.search(action)
        if unequip_match:
            ok, message = unequip_item(character, unequip_match.group(1).strip())
        else:
            match = EQUIP_PATTERN.search(action)
            query = match.group(1).strip() if match else action
            ok, message = equip_item_from_query(character, query)
        if not ok:
            return TurnResult(action, [message], False, costs_adventure_mana=False), monster
        return TurnResult(action, [message], True, costs_adventure_mana=False), monster

    def _shop(self, character: CharacterState, action: str) -> TurnResult:
        if character.location != SHOP_LOCATION:
            return TurnResult(action, ["There is no shop here."], False)
        sell_listing = match_sell_listing(action)
        if sell_listing is not None:
            sell_gp = listing_sellback_gp(sell_listing)
            if sell_gp is None:
                return TurnResult(
                    action,
                    [f"Nib will not buy back {sell_listing.shelf_name}."],
                    False,
                )
            inv_by_key = {item.casefold(): item for item in character.inventory}
            stocked = inv_by_key.get(sell_listing.inventory_label.casefold())
            if stocked is None:
                return TurnResult(action, [shop_catalog_message(character)], False)
            character.inventory.remove(stocked)
            sync_item_instances(character)
            character.gold += sell_gp
            return TurnResult(
                action,
                [f"Nib buys back {sell_listing.shelf_name} for {sell_gp} gp."],
                True,
                purchase_facts={
                    "item_name": sell_listing.shelf_name,
                    "gold_received": sell_gp,
                    "transaction": "sell_back",
                },
            )
        listing = match_shop_listing(action)
        if listing is None:
            return TurnResult(action, [shop_catalog_message(character)], False)
        price_gp = listing_price_for_character(character, listing)
        if listing.inventory_label.casefold() in {item.casefold() for item in character.inventory}:
            return TurnResult(action, [f"You already carry {listing.shelf_name}."], False)
        if character.gold < price_gp:
            return TurnResult(
                action,
                [f"{listing.shelf_name} costs {price_gp} gp. You cannot afford it (you have {character.gold} gp)."],
                False,
            )
        character.gold -= price_gp
        character.inventory.append(listing.inventory_label)
        sync_item_instances(character)
        if listing.key == HEALING_POTION_ITEM_KEY:
            from .nib_ledger_bargain import (
                FLAG_NIB_LEDGER_DISCOUNT_AVAILABLE,
                FLAG_NIB_LEDGER_DISCOUNT_CONSUMED,
            )

            if character.quest_flags.pop(FLAG_NIB_LEDGER_DISCOUNT_AVAILABLE, None):
                character.quest_flags[FLAG_NIB_LEDGER_DISCOUNT_CONSUMED] = True
        from .shop import record_nib_shop_purchase

        recorded = record_nib_shop_purchase(character, listing.key, price_gp)
        return TurnResult(
            action,
            [f"You buy {listing.shelf_name} from Nib for {price_gp} gp."],
            True,
            purchase_facts={
                "item_name": listing.shelf_name,
                "gold_spent": price_gp,
                "purchase_recorded": recorded,
            },
        )

    def _cast_spell(
        self, character: CharacterState, action: str, monster: MonsterState | None
    ) -> tuple[TurnResult, MonsterState | None]:
        return self._spellcasting.cast_spell(character, action, monster)

    def _regenerate_mana(self, character: CharacterState) -> None:
        """Restore a little mana so spellcasting is not a one-way resource."""
        if character.max_mana and character.mana < character.max_mana:
            character.mana = min(character.max_mana, character.mana + MANA_REGEN)

    def _random_encounter(self, character: CharacterState) -> MonsterState:
        """Pick a threat suitable for the character's current tier."""
        location = LOCATIONS.get(character.location)
        pool = list(location.encounter_pool) if location else ["kobold", "goblin", "wolf", "bandit"]
        eligible = filter_encounter_pool(pool, character.level)
        return build_monster(character.difficulty, self.rng.choice(eligible))

    def _travel(self, character: CharacterState, action: str) -> tuple[TurnResult, MonsterState | None]:
        destination = travel_destination(character.location, action)
        current = LOCATIONS.get(character.location)
        if destination is None:
            open_routes = visible_connections(character.location, character.quest_flags)
            if current is None or not open_routes:
                message = "You cannot find a known route from here."
            else:
                message = f"That route is not open. Nearby destinations: {', '.join(open_routes)}."
            return TurnResult(action, [message], False), None
        if not travel_allowed(destination, character.quest_flags):
            return TurnResult(
                action,
                ["That path is still sealed. Caldus must reveal the vault route before you can enter."],
                False,
            ), None

        if character.location not in character.visited_locations:
            character.visited_locations.append(character.location)
        character.location = destination
        first_visit = destination not in character.visited_locations
        if first_visit:
            character.visited_locations.append(destination)
        events = [f"You travel to {destination}."]
        from .location_atmosphere import location_arrival_atmosphere

        # Always narrate current atmosphere so returns reflect quest consequences.
        atmosphere = location_arrival_atmosphere(character)
        if atmosphere:
            events.append(atmosphere)

        from .chapter_one_progression import begin_vault_first_descent

        descent_events, descent_monster = begin_vault_first_descent(
            character, difficulty=character.difficulty,
        )
        if descent_events:
            events.extend(descent_events)
        if destination == "The Bell Warden's Pit":
            from .equipment import pit_arrival_names_worn_craft

            notice = pit_arrival_names_worn_craft(character)
            if notice:
                events.append(notice)
        return TurnResult(action, events, True), descent_monster

    def _resolve_quest_action(self, character: CharacterState, action: str, step: str) -> TurnResult | None:
        from .quests import resolve_main_quest_step

        return resolve_main_quest_step(character, action, step, self._level_up)

    def _explore(self, character: CharacterState, action: str) -> tuple[TurnResult, MonsterState | None]:
        def _append_vault_survey_craft(hero: CharacterState, lines: list[str]) -> None:
            if hero.location != "The Vault of Echoes":
                return
            if not hero.quest_flags.get("vault_falling_stones_triggered"):
                return
            from .equipment import vault_survey_names_worn_craft

            notice = vault_survey_names_worn_craft(hero)
            if notice:
                lines.append(notice)

        from .crypt_relic import try_crypt_relic_action

        crypt = try_crypt_relic_action(self, character, action, self._level_up)
        if crypt is not None:
            return crypt

        hazard = try_vault_hazard(self, character, action)
        if hazard is not None:
            hazard_events, save_facts = hazard
            return TurnResult(
                action,
                hazard_events,
                True,
                save_facts=save_facts,
                costs_adventure_mana=False,
            ), None

        if character.exploration_cooldown:
            from .combat_continuity import tick_exploration_cooldown

            tick_exploration_cooldown(character)
            pause_lines = [
                "You pause to watch and listen. Searching again so soon reveals nothing new."
            ]
            _append_vault_survey_craft(character, pause_lines)
            return TurnResult(
                action,
                pause_lines,
                True,
            ), None

        from .discoveries import (
            location_exploration_atmosphere,
            try_focused_inspect,
            try_grant_primary_discovery_on_explore,
        )

        focused = try_focused_inspect(character, action)
        if focused is not None:
            return focused, None

        primary_discovery: tuple[str, bool] | None = try_grant_primary_discovery_on_explore(
            character,
        )

        from .cellar_passage import consume_cellar_noise_before_explore_roll

        noise_prelude = consume_cellar_noise_before_explore_roll(character)
        force_encounter = bool(noise_prelude)
        encounter_roll = self.roll("1d6")
        if force_encounter or encounter_roll.total == ENCOUNTER_TRIGGER:
            monster = self._random_encounter(character)
            from .combat_continuity import clear_post_combat_continuity

            clear_post_combat_continuity(character)
            character.in_combat = True
            character.combat_turn = "player"
            character.combat_round = 0
            character.exploration_cooldown = 1
            from .class_features import mark_player_turn_start
            from .combat_positioning import ensure_encounter_distance

            mark_player_turn_start(character)
            open_lines = ensure_encounter_distance(character, monster_template_key(monster))
            encounter_lines: list[str] = []
            if primary_discovery:
                encounter_lines.append(primary_discovery[0])
            if noise_prelude:
                encounter_lines.append(noise_prelude)
            if force_encounter and encounter_roll.total != ENCOUNTER_TRIGGER:
                encounter_lines.append(
                    "Something answers the noise you made at the panel — a threat springs out!"
                )
            else:
                encounter_lines.append(
                    f"Exploration roll: {encounter_roll.total} on a six-sided die."
                )
            from .waterway_arc import consume_corridor_stalker_spook_on_encounter

            spook_line = consume_corridor_stalker_spook_on_encounter(character)
            encounter_lines.extend(
                [
                    f"An enemy appears: {monster.name} ({monster.hp} HP).",
                    "The creature has not attacked yet. Choose your next action.",
                    *open_lines,
                ]
            )
            if spook_line:
                encounter_lines.append(spook_line)
            _append_vault_survey_craft(character, encounter_lines)
            return TurnResult(
                action,
                encounter_lines,
                True,
            ), monster

        state_changed = False
        events: list[str] = [
            f"Exploration roll: {encounter_roll.total} on a six-sided die.",
        ]
        if primary_discovery:
            events.append(primary_discovery[0])
            state_changed = primary_discovery[1]
        elif encounter_roll.total == 3:
            from .economy_balance import roll_exploration_gold

            gold = self.roll("1d4").total
            discovery, state_changed = roll_exploration_gold(character, gold)
            events.append(discovery)
        else:
            events.append(location_exploration_atmosphere(character))

        from .moral_choices import moral_choice_prompt

        pending_choice = moral_choice_prompt(character)
        if pending_choice and encounter_roll.total not in {ENCOUNTER_TRIGGER, 3}:
            events.append(pending_choice)
            state_changed = True
        self._regenerate_mana(character)
        _append_vault_survey_craft(character, events)
        return TurnResult(
            action,
            events,
            state_changed,
        ), None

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

    def _d20_check(self, character: CharacterState, modifier: int) -> tuple[RollResult, str]:
        from .race_features import halfling_lucky_reroll

        roll = self.roll("1d20", modifier)
        natural, note = halfling_lucky_reroll(
            character,
            roll.values[0],
            lambda: self.rng.randint(1, 20),
        )
        if natural != roll.values[0]:
            total = natural + modifier
            roll = RollResult(roll.dice, (natural,), modifier, total)
        return roll, note

    def _d20_check_with_advantage(
        self, character: CharacterState, modifier: int, advantage: bool
    ) -> tuple[RollResult, str]:
        if not advantage:
            return self._d20_check(character, modifier)
        first, note_a = self._d20_check(character, modifier)
        second, note_b = self._d20_check(character, modifier)
        chosen = first if first.total >= second.total else second
        return chosen, (note_a + note_b).strip()

    def ability_check(self, character: CharacterState, ability: str, dc: int) -> tuple[RollResult, bool, str]:
        from .concentration import consume_guidance_bonus

        bonus, guidance_note = consume_guidance_bonus(character)
        result, note = self._d20_check(
            character, self.modifier(character.abilities[ability]) + bonus
        )
        return result, result.total >= dc, note + guidance_note

    def resolve_saving_throw(
        self,
        character: CharacterState,
        request: SavingThrowRequest,
    ):
        from .saving_throws import SavingThrowResult

        return perform_saving_throw(self, character, request)

    def saving_throw(self, character: CharacterState, ability: str, dc: int) -> tuple[RollResult, bool, str]:
        request = SavingThrowRequest(
            ability=ability,
            dc=dc,
            source="action",
            source_id="explicit_save",
        )
        outcome = perform_saving_throw(self, character, request)
        return roll_result_compat(outcome), outcome.success, outcome.lucky_note

    def _enemy_save_ability(
        self,
        character: CharacterState,
        monster_key: str,
        trigger: str,
    ) -> tuple[list[str], dict]:
        ability_def = ENEMY_SAVE_ABILITIES.get(monster_key)
        if ability_def is None or ability_def.trigger != trigger:
            return [], {}
        from .combat_effects import ONCE_PER_COMBAT_SAVE_IDS, _combat_save_flag

        if ability_def.source_id in ONCE_PER_COMBAT_SAVE_IDS:
            flag = _combat_save_flag(ability_def)
            if character.quest_flags.get(flag):
                return [], {}
            character.quest_flags[flag] = True
        result, damage, events = resolve_save_effect(self, character, ability_def)
        from .conditions import condition_labels

        return events, {
            "save": result.to_facts(),
            "damage": damage,
            "ability_id": ability_def.source_id,
            "conditions": condition_labels(character),
        }

    def skill_modifier(self, character: CharacterState, skill: str) -> int:
        from .class_features import skill_proficiency_multiplier

        ability = SKILL_ABILITIES.get(skill, "dexterity")
        base = self.modifier(character.abilities.get(ability, 10))
        return base + skill_proficiency_multiplier(character, skill)

    def skill_check(
        self,
        character: CharacterState,
        skill: str,
        dc: int,
        *,
        stonework: bool = False,
    ) -> tuple[RollResult, bool, str]:
        from .concentration import consume_guidance_bonus
        from .race_features import stonecunning_bonus

        modifier = self.skill_modifier(character, skill) + stonecunning_bonus(character, skill, stonework=stonework)
        guidance_bonus, guidance_note = consume_guidance_bonus(character)
        modifier += guidance_bonus
        extra = ""
        if stonecunning_bonus(character, skill, stonework=stonework):
            extra = " (Stonecunning)"
        skill_key = skill.casefold()
        advantage = False
        if skill_key == "perception" and character.quest_flags.pop("light_perception_ready", None):
            advantage = True
            extra += " (Light — advantage)"
        if skill_key in {"dexterity", "sleight of hand"} and character.quest_flags.pop("mage_hand_ready", None):
            advantage = True
            extra += " (Mage Hand — advantage)"
        result, note = self._d20_check_with_advantage(character, modifier, advantage)
        return result, result.total >= dc, note + extra + guidance_note

    @staticmethod
    def _explore_skill_for_text(text: str) -> str | None:
        lowered = text.casefold()
        for skill, cues in EXPLORE_SKILL_CUES.items():
            if any(cue in lowered for cue in cues):
                return skill
        return None

    @staticmethod
    def _ability_for_action(text: str) -> str:
        for ability, cues in ACTION_ABILITIES:
            if any(re.search(rf"\b{re.escape(cue)}", text) for cue in cues):
                return ability
        return "dexterity"

    def _open_combat_encounter(
        self,
        character: CharacterState,
        monster: MonsterState,
    ) -> list[str]:
        """Start combat with initiative when an attack spell (or similar) opens a fight."""
        if character.in_combat:
            return []
        from .combat_continuity import clear_post_combat_continuity

        clear_post_combat_continuity(character)
        character.in_combat = True
        from .combat_positioning import ensure_encounter_distance
        from .encounters import monster_template_key

        lines = list(ensure_encounter_distance(character, monster_template_key(monster)))
        lines.extend(self._roll_initiative(character, monster))
        if character.combat_turn == "enemy" and character.in_combat and monster.hp > 0:
            enemy_events, _ = self._enemy_turn(character, monster)
            lines.extend(enemy_events)
            if not character.in_combat:
                return lines
        return lines

    def _roll_initiative(self, character: CharacterState, monster: MonsterState) -> list[str]:
        player = self.roll("1d20", self.modifier(character.abilities.get("dexterity", 10)))
        enemy_initiative = monster.saving_throws.get("dexterity", 0)
        enemy = self.roll("1d20", enemy_initiative)
        character.combat_round = 1
        if enemy.total > player.total:
            character.combat_turn = "enemy"
            order = f"{monster.name} acts first"
        else:
            character.combat_turn = "player"
            order = "You act first"
            from .class_features import mark_player_turn_start

            mark_player_turn_start(character)
        return [
            f"Initiative: you {player.total} (DEX), {monster.name} {enemy.total} (DEX). {order}.",
        ]

    def attack(
        self,
        character: CharacterState,
        monster: MonsterState,
        *,
        thrown: bool = False,
        opportunity: bool = False,
    ) -> tuple[list[str], dict]:
        from .class_features import (
            apply_sneak_attack,
            attack_advantage_roll,
            dueling_style_damage_bonus,
            sneak_attack_eligible,
        )

        from .combat_range import (
            consume_ammunition,
            evaluate_player_attack_range,
            weapon_melee_ranged_disadvantage,
        )
        from .chapter_one_prep import apply_bell_warden_weakness_advantage, consume_bell_warden_weakness
        from .encounters import monster_template_key

        monster_key = monster_template_key(monster)
        weakness_prep = apply_bell_warden_weakness_advantage(character, monster_key)

        weapon = equipped_weapon(character)
        range_ctx = evaluate_player_attack_range(character, weapon, thrown=thrown)
        if opportunity:
            if thrown or weapon.weapon_type != "melee":
                return ["Opportunity attacks require a melee weapon in reach."], {}
        elif not range_ctx.allowed:
            return [range_ctx.denial], {}
        from .concentration import bless_attack_bonus

        weapon_bonus = item_attack_bonus(character)
        weapon_damage_bonus = item_damage_bonus(character)
        bonus = attack_modifier(character, weapon) + weapon_bonus + bless_attack_bonus(character)
        ammo_note = ""
        if weapon.weapon_type == "ranged" or (thrown and weapon.ammunition):
            spent, ammo_note = consume_ammunition(character, weapon)
            if not spent:
                return [f"You have no ammunition for {weapon.name}."], {}
        range_disadvantage = weapon_melee_ranged_disadvantage(character, monster, range_ctx)
        from .conditions import (
            consume_monster_advantage,
            monster_grants_advantage_to_attackers,
            monster_next_attack_advantage,
        )

        guiding_adv = monster_next_attack_advantage(monster)
        attack_roll, natural, lucky_note = attack_advantage_roll(
            self,
            character,
            bonus,
            range_disadvantage=range_disadvantage,
            target_advantage=guiding_adv or monster_grants_advantage_to_attackers(monster),
            monster=monster,
        )
        if guiding_adv:
            consume_monster_advantage(monster)
            if "(advantage)" not in lucky_note:
                lucky_note = (lucky_note + " (advantage — guiding light)").strip()
        if weakness_prep:
            lucky_note += " (bell weakness — advantage)"
        consume_bell_warden_weakness(character, monster_key)
        weapon_label = weapon.name
        if thrown:
            weapon_label = f"thrown {weapon_label}"
        class_facts: dict = {}
        from .concentration import clear_concentration, concentration_active

        invis_end: list[str] = []
        if concentration_active(character) and character.concentration_effect == "invisible":
            invis_end = clear_concentration(character, reason="you attacked")
        from .turn_resolution import (
            attack_outcome,
            beat_attack,
            beat_bonus_damage,
            beat_reaction_opportunity,
        )

        roll_values = tuple(getattr(attack_roll, "values", ()) or ())
        second_d20: int | None = None
        if len(roll_values) >= 2:
            if roll_values[0] == natural:
                second_d20 = int(roll_values[1])
            elif roll_values[1] == natural:
                second_d20 = int(roll_values[0])
            else:
                second_d20 = int(roll_values[1])
        # 2d20 rolls always append an advantage/disadvantage note (incl. guiding/stalker variants).
        note_fold = lucky_note.casefold()
        roll_disadvantage = len(roll_values) >= 2 and "disadvantage" in note_fold
        roll_advantage = len(roll_values) >= 2 and "advantage" in note_fold and not roll_disadvantage
        advantage_sources: list[str] = []
        if weakness_prep and roll_advantage:
            advantage_sources.append("bell_weakness")
        if guiding_adv and roll_advantage:
            advantage_sources.append("guiding_bolt")
        attack_roll_meta = {
            "second_d20": second_d20,
            "advantage": roll_advantage,
            "disadvantage": roll_disadvantage,
            "advantage_sources": advantage_sources or None,
        }

        if natural == 1:
            character.combat_flags["hidden"] = False
            character.combat_flags["attack_advantage"] = False
            self._record_resolution_beat(
                beat_attack(
                    actor="hero",
                    actor_name=character.name,
                    natural=natural,
                    attack_modifier=bonus,
                    attack_total=attack_roll.total,
                    target_ac=monster.armor_class,
                    outcome=attack_outcome(natural=natural, hit=False),
                    character=character,
                    monster=monster,
                    weapon=weapon_label,
                    opportunity=opportunity,
                    item_bonus=weapon_bonus,
                    **attack_roll_meta,
                )
            )
            return invis_end + [
                f"Attack with {weapon_label}: {attack_roll.total} (d20 +{bonus}) — critical miss.{lucky_note}{ammo_note}"
            ], class_facts
        hit = natural == 20 or attack_roll.total >= monster.armor_class
        if not hit:
            character.combat_flags["hidden"] = False
            character.combat_flags["attack_advantage"] = False
            self._record_resolution_beat(
                beat_attack(
                    actor="hero",
                    actor_name=character.name,
                    natural=natural,
                    attack_modifier=bonus,
                    attack_total=attack_roll.total,
                    target_ac=monster.armor_class,
                    outcome=attack_outcome(natural=natural, hit=False),
                    character=character,
                    monster=monster,
                    weapon=weapon_label,
                    opportunity=opportunity,
                    item_bonus=weapon_bonus,
                    **attack_roll_meta,
                )
            )
            return invis_end + [
                f"Attack with {weapon_label}: {attack_roll.total} (d20 +{bonus}) vs AC {monster.armor_class} — miss.{lucky_note}",
            ], class_facts
        dueling_bonus = dueling_style_damage_bonus(character, weapon, thrown=thrown)
        dmg_mod = damage_modifier(character, weapon) + dueling_bonus + weapon_damage_bonus
        if dueling_bonus:
            class_facts["dueling_bonus"] = dueling_bonus
        from .equipment import weapon_damage_dice

        dice = weapon_damage_dice(weapon)
        damage = self.roll(dice, dmg_mod, natural == 20)
        monster.hp = max(0, monster.hp - max(1, damage.total))
        ench = equipped_weapon_enchantment(character)
        self._record_resolution_beat(
            beat_attack(
                actor="hero",
                actor_name=character.name,
                natural=natural,
                attack_modifier=bonus,
                attack_total=attack_roll.total,
                target_ac=monster.armor_class,
                outcome=attack_outcome(natural=natural, hit=True),
                character=character,
                monster=monster,
                weapon=weapon_label,
                damage=damage,
                damage_dice=dice,
                damage_type=getattr(weapon, "damage_type", None),
                opportunity=opportunity,
                item_bonus=weapon_bonus,
                item_damage_bonus=weapon_damage_bonus,
                item_damage_name=str((ench or {}).get("spell") or "") if weapon_damage_bonus else None,
                dueling_bonus=dueling_bonus,
                **attack_roll_meta,
            )
        )
        if opportunity:
            self._record_resolution_beat(
                beat_reaction_opportunity(actor="hero", character=character, monster=monster)
            )
        events = [
            f"Attack with {weapon_label}: {attack_roll.total} (d20 +{bonus}) — hit.{lucky_note}{ammo_note}",
            f"Damage {damage.total} ({dice} + modifier); {monster.name} has {monster.hp}/{monster.max_hp} HP.",
        ]
        if dueling_bonus:
            events.append(f"Dueling (+{dueling_bonus} damage).")
        extra_dice = str((ench or {}).get("damage_dice") or "").strip()
        if extra_dice:
            extra = self.roll(extra_dice, 0, natural == 20)
            dealt = max(0, int(extra.total))
            if dealt:
                monster.hp = max(0, monster.hp - dealt)
                dtype = str((ench or {}).get("damage_type") or "force")
                spell_name = str((ench or {}).get("spell") or "spell")
                self._record_resolution_beat(
                    beat_bonus_damage(
                        source="weapon_enchantment",
                        roll=extra,
                        applied=dealt,
                        character=character,
                        monster=monster,
                        spell_name=spell_name,
                        damage_type=dtype,
                    )
                )
                events.append(
                    f"Imbued {spell_name} deals {dealt} {dtype} damage; "
                    f"{monster.name} has {monster.hp}/{monster.max_hp} HP."
                )
        eligible, reason = sneak_attack_eligible(character, weapon, hit=True)
        if eligible:
            extra, sneak_facts = apply_sneak_attack(self, character, weapon, critical=natural == 20)
            monster.hp = max(0, monster.hp - extra)
            class_facts["sneak_attack"] = sneak_facts
            self._record_resolution_beat(
                beat_bonus_damage(
                    source="sneak_attack",
                    roll=sneak_facts["roll"],
                    applied=extra,
                    dice=sneak_facts["dice"],
                    character=character,
                    monster=monster,
                )
            )
            events.append(
                f"Sneak Attack +{extra} ({sneak_facts['dice']}). {monster.name} has {monster.hp}/{monster.max_hp} HP."
            )
        elif reason == "no_advantage" and character.character_class == "rogue":
            events.append("Sneak Attack unavailable — you need advantage on the attack (try Hide first).")
        if monster:
            from .bell_warden_boss import maybe_bell_warden_phase_transition
            from .combat_reactions import sync_monster_to_combatant

            phase_events, phase_facts = maybe_bell_warden_phase_transition(self, character, monster)
            events.extend(phase_events)
            if phase_facts:
                class_facts = {**class_facts, **phase_facts}
            sync_monster_to_combatant(character, monster)
        character.combat_flags["hidden"] = False
        character.combat_flags["attack_advantage"] = False
        return invis_end + events, class_facts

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

    def _resolve_attack_turn(
        self,
        character: CharacterState,
        action: str,
        monster: MonsterState | None,
    ) -> tuple[TurnResult, MonsterState | None]:
        character.invisible = False
        fresh_combat = monster is None and not character.in_combat
        events: list[str] = []
        if fresh_combat:
            phrase = self._attack_target_phrase(action)
            target_key = monster_key_from_phrase(phrase) if phrase else None
            if target_key is None:
                return (
                    TurnResult(
                        action,
                        ["No enemy is in front of you. Explore the area or wait for a threat to appear."],
                        False,
                    ),
                    None,
                )
            if not monster_allowed_for_character(character, target_key):
                from .encounters import attack_block_message

                return (
                    TurnResult(
                        action,
                        [attack_block_message(character, target_key)],
                        False,
                    ),
                    None,
                )
            if target_key == BANDIT_CAPTAIN_FULL_TEMPLATE_KEY:
                from .encounters import resolve_bandit_captain_encounter_key

                target_key = resolve_bandit_captain_encounter_key(character)
            monster = build_monster(character.difficulty, target_key)
            from .combat_positioning import ensure_encounter_distance

            events.extend(ensure_encounter_distance(character, monster_template_key(monster)))
            if target_key == BANDIT_CAPTAIN_UNDERLEVEL_TEMPLATE_KEY:
                from .encounters import bandit_camp_captain_fail_forward

                if bandit_camp_captain_fail_forward(character):
                    events.append(
                        "The captain is already rattled from the failed infiltration — "
                        "he fights without his full guard."
                    )
                else:
                    events.append(
                        "You force the fight before soft approaches — "
                        "the captain meets steel without his full guard."
                    )
        elif monster is None:
            return (
                TurnResult(action, ["No enemy is in front of you."], False),
                None,
            )
        if fresh_combat or not character.in_combat:
            from .combat_continuity import clear_post_combat_continuity

            clear_post_combat_continuity(character)
            character.in_combat = True
            events.extend(self._roll_initiative(character, monster))
            if character.combat_turn == "enemy":
                enemy_events, enemy_save = self._enemy_turn(character, monster)
                events.extend(enemy_events)
                if not character.in_combat:
                    return TurnResult(action, events, True, True, save_facts=enemy_save), None
        blocked = self._require_player_combat_turn(character, action)
        if blocked:
            return blocked, monster
        blocked_turn = self._begin_player_combat_action(character, action)[1]
        if blocked_turn:
            return self._finish_paralyzed_player_turn(character, action, monster)
        from .combat_range import attack_is_thrown, evaluate_player_attack_range, has_ammunition
        from .equipment import equipped_weapon

        weapon = equipped_weapon(character)
        thrown = attack_is_thrown(action, weapon)
        range_ctx = evaluate_player_attack_range(character, weapon, thrown=thrown)
        if not range_ctx.allowed:
            return (
                combat_action_denied(action, range_ctx.denial),
                monster,
            )
        if weapon.weapon_type == "ranged" and not has_ammunition(character, weapon):
            return (
                combat_action_denied(
                    action,
                    f"You have no ammunition for {weapon.name}.",
                ),
                monster,
            )
        from .combat_action_economy import reserve_combat_cost

        ok, reason = reserve_combat_cost(character, "action")
        if not ok:
            return combat_action_denied(action, reason), monster
        attack_events, attack_facts = self.attack(character, monster, thrown=thrown)
        events.extend(attack_events)
        attack_class_facts = attack_facts
        if (
            monster is not None
            and monster.hp > 0
            and character.in_combat
            and character.character_class == "fighter"
            and character.level >= 5
            and getattr(character, "extra_attack_available", False)
        ):
            extra_events, extra_class_facts = self.attack(character, monster, thrown=thrown)
            events.extend(extra_events)
            attack_class_facts = {**attack_class_facts, **extra_class_facts}
            if monster.hp == 0:
                level_up_facts = self._on_monster_killed_in_combat(character, monster, events)
                return TurnResult(
                    action,
                    events,
                    True,
                    True,
                    class_facts={"extra_attack": True, **attack_class_facts},
                    level_up_facts=level_up_facts,
                ), None
        if monster.hp == 0:
            level_up_facts = self._on_monster_killed_in_combat(character, monster, events)
            return TurnResult(
                action,
                events,
                True,
                True,
                level_up_facts=level_up_facts,
                class_facts=attack_class_facts,
            ), None
        save_payload: dict = {}
        events, save_payload = self._maybe_advance_enemy_after_player_action(character, monster, events)
        self._regenerate_mana(character)
        return (
            TurnResult(
                action,
                events,
                True,
                save_facts=save_payload,
                class_facts=attack_class_facts,
            ),
            None if not character.in_combat else monster,
        )

    def resolve_action(self, character: CharacterState, action: str, monster: MonsterState | None) -> tuple[TurnResult, MonsterState | None]:
        self._begin_turn_resolution()
        result, out_monster = self._resolve_action_core(character, action, monster)
        if result.state_changed:
            character.total_turns = getattr(character, "total_turns", 0) + 1
        # Combat V2 UI chips / enemy HP outcomes depend on structured beats recorded
        # during the turn — always attach them on the public resolve path.
        result = self._finalize_turn_result(result, character=character, monster=out_monster)
        return result, out_monster

    def _resolve_action_core(
        self, character: CharacterState, action: str, monster: MonsterState | None
    ) -> tuple[TurnResult, MonsterState | None]:
        if character.hp <= 0 and "spare the dying" not in action.casefold():
            return TurnResult(action, [f"{character.name} has fallen and can no longer act."], False), monster
        text = action.lower().strip()
        if not text:
            return TurnResult(action, ["Say what your character attempts."], False), monster
        intent = parse_action_intent(action)
        from .reactive_spells import pending_blocks_unrelated_action

        uncanny_reaction = intent.kind == CLASS_FEATURE and intent.class_feature == "uncanny_dodge"
        if intent.kind not in (CAST, DECLINE_REACTION) and not uncanny_reaction:
            blocked, msg = pending_blocks_unrelated_action(character)
            if blocked:
                return combat_action_denied(action, msg), monster

        if intent.kind == DECLINE_REACTION:
            return self._resolve_decline_reaction(character, action, monster)

        if intent.kind == AMBIGUOUS:
            return TurnResult(
                action,
                ["Your command mixes conflicting goals — choose attack, talk, movement, or magic clearly."],
                False,
                costs_adventure_mana=False,
            ), monster
        if intent.kind == REJECTED:
            return TurnResult(
                action,
                ["You hold back and do nothing — the game state is unchanged."],
                False,
                costs_adventure_mana=False,
            ), monster

        # Before story handlers. "fuse" contains "use", and the vault echo check
        # would otherwise consume the Echo shard on a craft phrase.
        if intent.kind == CRAFT:
            return self._craft_shards(character, action), monster
        if intent.kind == IMBUE:
            return self._imbue_gear(character, action), monster

        if monster is None and not character.in_combat:
            from .moral_choices import try_moral_choice

            choice_result = try_moral_choice(
                character, action, level_up=self._level_up, engine=self
            )
            if choice_result is not None:
                _accepted, message, changed = choice_result
                return TurnResult(action, [message], changed, costs_adventure_mana=False), None

            from .bandit_moral_aftermath import try_bandit_moral_aftermath

            aftermath = try_bandit_moral_aftermath(self, character, action)
            if aftermath is not None:
                return aftermath, None

            from .skill_challenges import try_bandit_captain_stash

            captain_stash = try_bandit_captain_stash(character, action)
            if captain_stash is not None:
                return captain_stash, None

            from .altar_moral_aftermath import try_altar_moral_aftermath

            altar_aftermath = try_altar_moral_aftermath(self, character, action)
            if altar_aftermath is not None:
                return altar_aftermath, None

        if monster is None and not character.in_combat:
            from .nib_ledger_bargain import try_nib_ledger_bargain

            ledger_bargain = try_nib_ledger_bargain(character, action)
            if ledger_bargain is not None:
                return ledger_bargain, monster

            from .chapter_one_prep import (
                try_detect_magic_vault_bells,
                try_echo_shard_vault,
                try_study_scribe_chalk,
            )

            chalk_study = try_study_scribe_chalk(self, character, action)
            if chalk_study is not None:
                return chalk_study, monster

            detect_bells = try_detect_magic_vault_bells(character, action)
            if detect_bells is not None:
                return detect_bells, monster

            shard_use = try_echo_shard_vault(character, action)
            if shard_use is not None:
                return shard_use, None

            from .discoveries import try_chapter_spare_finds

            spare_find = try_chapter_spare_finds(character, action)
            if spare_find is not None:
                return spare_find, None

            from .crypt_relic import try_crypt_relic_action

            crypt = try_crypt_relic_action(self, character, action, self._level_up)
            if crypt is not None:
                return crypt

        if intent.kind == QUEST:
            quest_result = self._resolve_quest_action(character, action, intent.quest_step)
            if quest_result is not None:
                return quest_result, monster
            msg = _UNRESOLVED_QUEST_CS if _player_lang(character) == "cs" else _UNRESOLVED_QUEST_EN
            return TurnResult(action, [msg], False, costs_adventure_mana=False), monster

        if intent.kind == SHOP:
            return self._shop(character, action), monster
        if intent.kind == USE_ITEM:
            return self._use_item(character, action, monster)

        if intent.kind == EQUIP:
            return self._equip_item(character, action, monster)

        if intent.kind == CLASS_FEATURE:
            return self._resolve_class_feature(
                character,
                action,
                intent.class_feature,
                monster,
            )

        if intent.kind == END_TURN:
            return self._resolve_end_combat_turn(character, action, monster)

        if intent.kind == COMBAT_MOVE:
            return self._resolve_combat_move(character, action, monster, intent.move_delta_ft)

        if intent.kind == DISENGAGE:
            return self._resolve_disengage(character, action, monster)

        if intent.kind == DEFEND:
            if monster is None or not character.in_combat:
                return TurnResult(action, ["You take a guarded stance, but there is no active enemy."], False), monster
            blocked = self._require_player_combat_turn(character, action)
            if blocked:
                return blocked, monster
            blocked_turn = self._begin_player_combat_action(character, action)[1]
            if blocked_turn:
                return self._finish_paralyzed_player_turn(character, action, monster)
            from .combat_action_economy import reserve_combat_cost

            ok, reason = reserve_combat_cost(character, "action")
            if not ok:
                return combat_action_denied(action, reason), monster
            character.dodging = True
            events = ["You dodge and gain disadvantage protection against the next enemy attack."]
            from .turn_resolution import beat_defend

            self._record_resolution_beat(beat_defend(character=character, monster=monster, action="dodge"))
            events, save_payload = self._maybe_advance_enemy_after_player_action(
                character,
                monster,
                events,
                enemy_disadvantage=True,
            )
            character.dodging = False
            return (
                TurnResult(action, events, True, save_facts=save_payload),
                monster if character.in_combat else None,
            )

        if intent.kind == REST:
            from .economy_balance import (
                clear_short_rest_gate,
                long_rest_allowed,
                mark_short_rest,
                short_rest_allowed,
            )

            if any(phrase in text for phrase in HIT_DIE_VERBS):
                if monster is not None or character.in_combat:
                    return TurnResult(action, ["You cannot spend a Hit Die while a fight is raging."], False), monster
                from .class_hit_dice import (
                    class_hit_die,
                    hit_dice_maximum,
                    hit_dice_remaining,
                    hit_die_journal,
                    mark_hit_die_spent,
                )
                from .economy_balance import SHORT_REST_FLAG

                if not character.quest_flags.get(SHORT_REST_FLAG):
                    return TurnResult(
                        action,
                        ["You can spend another Hit Die only at the end of a short rest."],
                        False,
                        costs_adventure_mana=False,
                    ), monster
                if hit_dice_remaining(character) <= 0:
                    maximum = hit_dice_maximum(character.level)
                    return TurnResult(
                        action,
                        [f"No Hit Dice left (0 of {maximum})."],
                        False,
                        costs_adventure_mana=False,
                    ), monster
                if character.hp >= character.max_hp:
                    return TurnResult(
                        action,
                        ["You have no wounds for another Hit Die."],
                        False,
                        costs_adventure_mana=False,
                    ), monster
                hit_die = class_hit_die(character.character_class)
                healing = self.roll(
                    f"1d{hit_die}",
                    self.modifier(character.abilities.get("constitution", 10)),
                )
                restored = min(character.max_hp - character.hp, max(0, healing.total))
                character.hp += restored
                mark_hit_die_spent(character)
                lines = [
                    f"You spend another Hit Die and recover {restored} HP. "
                    f"Your HP: {character.hp}/{character.max_hp}."
                ]
                lines.extend(hit_die_journal(character, hit_die))
                return TurnResult(
                    action,
                    lines,
                    True,
                    costs_adventure_mana=False,
                    rest_facts={"kind": "hit_die", "hp_restored": restored, "hit_die": hit_die},
                ), monster

            if any(phrase in text for phrase in SHORT_REST_VERBS):
                if monster is not None or character.in_combat:
                    return TurnResult(action, ["You cannot take a short rest while a fight is raging."], False), monster
                if not short_rest_allowed(character):
                    return TurnResult(
                        action,
                        [
                            "You already took a short rest. Take a long rest at the Cellar, shrine, "
                            "or market before another short rest."
                        ],
                        False,
                        costs_adventure_mana=False,
                    ), monster
                from .class_hit_dice import class_hit_die, hit_die_journal, mark_hit_die_spent

                hit_die = class_hit_die(character.character_class)
                healing = self.roll(
                    f"1d{hit_die}",
                    self.modifier(character.abilities.get("constitution", 10)),
                )
                restored = min(character.max_hp - character.hp, max(0, healing.total))
                if restored <= 0:
                    from .class_features import on_short_rest_class_features
                    from .combat_effects import has_ability_drain, restore_ability_drain

                    feature_notes = on_short_rest_class_features(character)
                    if feature_notes or has_ability_drain(character):
                        mark_short_rest(character)
                        mark_hit_die_spent(character)
                        from .concentration import clear_resting_cantrip_benefits

                        cantrip_notes = clear_resting_cantrip_benefits(character)
                        drain_notes = restore_ability_drain(character)
                        lines = (
                            ["You finish a short rest. " + " ".join(feature_notes)]
                            if feature_notes
                            else ["You finish a short rest."]
                        )
                        lines.extend(hit_die_journal(character, hit_die))
                        lines.extend(drain_notes)
                        lines.extend(cantrip_notes)
                        return TurnResult(
                            action,
                            lines,
                            True,
                            costs_adventure_mana=False,
                            rest_facts={"kind": "short", "hp_restored": 0, "hit_die": hit_die},
                        ), monster
                    return TurnResult(
                        action,
                        ["You are already at full health — a short rest changes nothing."],
                        False,
                        costs_adventure_mana=False,
                    ), monster
                character.hp += restored
                mark_short_rest(character)
                mark_hit_die_spent(character)
                from .class_features import on_short_rest_class_features

                feature_notes = on_short_rest_class_features(character)
                from .concentration import clear_resting_cantrip_benefits

                cantrip_notes = clear_resting_cantrip_benefits(character)
                lines = [
                    f"You take a short rest and recover {restored} HP. Your HP: {character.hp}/{character.max_hp}.",
                ]
                lines.extend(hit_die_journal(character, hit_die))
                lines.extend(feature_notes)
                lines.extend(cantrip_notes)
                from .combat_effects import restore_ability_drain

                lines.extend(restore_ability_drain(character))
                return TurnResult(
                    action,
                    lines,
                    True,
                    costs_adventure_mana=False,
                    rest_facts={"kind": "short", "hp_restored": restored, "hit_die": hit_die},
                ), monster
            if monster is not None or character.in_combat:
                return TurnResult(action, ["You cannot rest while a fight is still raging."], False), monster
            if not long_rest_allowed(character):
                return TurnResult(
                    action,
                    [
                        "You cannot take a long rest here — the ruins are too exposed. "
                        "Take a short rest if you still can, or retreat to the Whispering Cellar, "
                        "the shrine, or Nib's market for a long rest.",
                    ],
                    False,
                    costs_adventure_mana=False,
                ), monster
            character.spell_slots = {int(level): int(count) for level, count in character.spell_slots.items()}
            character.max_spell_slots = {int(level): int(count) for level, count in character.max_spell_slots.items()}
            hp_restored = character.max_hp - character.hp
            slots_restored = {
                int(level): max(0, count - character.spell_slots.get(int(level), 0))
                for level, count in character.max_spell_slots.items()
                if count > character.spell_slots.get(int(level), 0)
            }
            from .class_hit_dice import restore_hit_dice, spent_hit_dice
            from .combat_effects import has_ability_drain, restore_ability_drain

            dice_spent = spent_hit_dice(character) > 0
            from .class_features import on_long_rest_class_features
            from .concentration import on_long_rest_spell_state

            if not hp_restored and not slots_restored and not has_ability_drain(character) and not dice_spent:
                # Full HP / full slots must still restore spent class features
                # (Action Surge, Second Wind, Channel Divinity, Arcane Recovery).
                feature_notes = on_long_rest_class_features(character)
                spell_notes = on_long_rest_spell_state(character)
                if feature_notes or spell_notes:
                    clear_short_rest_gate(character)
                    dice_notes = restore_hit_dice(character)
                    lines = (
                        ["You finish a long rest. " + " ".join(feature_notes)]
                        if feature_notes
                        else ["You finish a long rest."]
                    )
                    lines.extend(dice_notes)
                    lines.extend(spell_notes)
                    return TurnResult(
                        action,
                        lines,
                        True,
                        costs_adventure_mana=False,
                        rest_facts={
                            "hp_restored": 0,
                            "slots_restored": {},
                            "slots_restored_total": 0,
                            "class_features_restored": True,
                        },
                    ), monster
                return TurnResult(
                    action,
                    ["You are already at full health and all spell slots are restored."],
                    False,
                    costs_adventure_mana=False,
                ), monster
            character.hp = character.max_hp
            character.spell_slots = {
                int(level): count for level, count in character.max_spell_slots.items() if count > 0
            }
            clear_short_rest_gate(character)
            dice_notes = restore_hit_dice(character)

            slot_total = sum(slots_restored.values())
            events = [
                f"You take a long rest and recover {hp_restored} HP; all spell slots are restored."
                if slot_total
                else f"You take a long rest and recover {hp_restored} HP."
            ]
            events.extend(dice_notes)
            events.extend(on_long_rest_class_features(character))
            events.extend(on_long_rest_spell_state(character))
            events.extend(restore_ability_drain(character))
            return TurnResult(
                action,
                events,
                True,
                rest_facts={
                    "hp_restored": hp_restored,
                    "slots_restored": slots_restored,
                    "slots_restored_total": slot_total,
                },
                costs_adventure_mana=False,
            ), monster

        if intent.kind == CAST:
            original_spell_state = (
                character.spell_slots,
                character.max_spell_slots,
                character.known_spells,
                character.prepared_spells,
                character.spellcasting_ability,
            )
            ensure_spellcasting(character)
            result, monster = self._cast_spell(character, action, monster)
            if not result.state_changed:
                (
                    character.spell_slots,
                    character.max_spell_slots,
                    character.known_spells,
                    character.prepared_spells,
                    character.spellcasting_ability,
                ) = original_spell_state
            return result, monster

        if intent.kind == ATTACK:
            return self._resolve_attack_turn(character, action, monster)

        if intent.kind == FLEE:
            if character.in_combat:
                blocked = self._require_player_combat_turn(character, action)
                if blocked:
                    return blocked, monster
                from .combat_action_economy import reserve_combat_cost

                ok, reason = reserve_combat_cost(character, "action")
                if not ok:
                    return combat_action_denied(action, reason), monster
            check, success, lucky = self.ability_check(character, "dexterity", FLEE_DC)
            from .turn_resolution import beat_flee

            if not success:
                self._record_resolution_beat(
                    beat_flee(
                        success=False,
                        ability="dexterity",
                        dc=FLEE_DC,
                        check=check,
                        character=character,
                        monster=monster,
                    )
                )
                return TurnResult(action, [f"Dexterity check: {check.total} vs DC {FLEE_DC} — you fail to break away.{lucky}"], True), monster
            self._record_resolution_beat(
                beat_flee(
                    success=True,
                    ability="dexterity",
                    dc=FLEE_DC,
                    check=check,
                    character=character,
                    monster=monster,
                )
            )
            self._exit_combat(character)
            character.exploration_cooldown = 1
            from .combat_continuity import mark_combat_exit_fled

            mark_combat_exit_fled(character)
            from .combat_action_economy import clear_economy_on_combat_end

            clear_economy_on_combat_end(character)
            flee_events = [
                f"Dexterity check: {check.total} vs DC {FLEE_DC} — you break away and escape the fight.{lucky}"
            ]
            flee_events.extend(self._post_combat_recovery_hint(character))
            return TurnResult(action, flee_events, True, True), None

        if intent.kind in (TRAVEL, EXPLORE):
            if monster is not None or character.in_combat:
                return TurnResult(action, ["You cannot explore safely while a fight is still raging."], False), monster
            if intent.kind == TRAVEL or is_travel_action(action):
                travel_result, travel_monster = self._travel(character, action)
                return travel_result, travel_monster if travel_monster is not None else monster
            return self._explore(character, action)

        if intent.kind == TALK:
            from .npc_interactions import npc_id_from_action, resolve_npc_talk

            npc_id = npc_id_from_action(action)
            if npc_id:
                roll_heal = lambda: self.roll("1d4").total
                return resolve_npc_talk(character, action, npc_id, roll_heal=roll_heal), monster
            return TurnResult(
                action,
                [
                    "No one here answers to that. Name an NPC (Caldus, Nib) or use a suggested conversation chip.",
                ],
                False,
                costs_adventure_mana=False,
            ), monster

        gate = keyword_handler_gate(action)
        if gate is not None and gate.kind == AMBIGUOUS:
            return TurnResult(
                action,
                [
                    "That mixes a refusal with another request. "
                    "Say one clear action — for example inspect the chain, or use the shard — not both."
                ],
                False,
                costs_adventure_mana=False,
                action_rejected=True,
            ), monster
        if gate is not None and gate.kind == REJECTED:
            return TurnResult(
                action,
                ["You decide not to do that."],
                False,
                costs_adventure_mana=False,
                action_rejected=True,
            ), monster

        from .discoveries import (
            try_corridor_answering_echo,
            try_focused_inspect,
            try_green_hand_map_action,
            try_press_brass_moon_token,
            try_press_camp_bounty,
            try_press_green_hand_brand,
        )

        focused = try_focused_inspect(character, action)
        if focused is not None:
            return focused, monster

        green_hand = try_green_hand_map_action(self, character, action)
        if green_hand is not None:
            return green_hand, monster

        brass_moon = try_press_brass_moon_token(character, action)
        if brass_moon is not None:
            return brass_moon, monster

        bounty_press = try_press_camp_bounty(character, action)
        if bounty_press is not None:
            return bounty_press, monster

        green_hand_press = try_press_green_hand_brand(character, action)
        if green_hand_press is not None:
            return green_hand_press, monster

        answering_echo = try_corridor_answering_echo(character, action)
        if answering_echo is not None:
            return answering_echo, monster

        from .discoveries import try_vault_shrine_tag

        vault_tag = try_vault_shrine_tag(character, action)
        if vault_tag is not None:
            return vault_tag, monster

        from .discoveries import try_pit_rim_captive_echo, try_pit_toll_carving

        pit_rim = try_pit_rim_captive_echo(character, action)
        if pit_rim is not None:
            return pit_rim, monster

        pit_toll = try_pit_toll_carving(character, action)
        if pit_toll is not None:
            return pit_toll, monster

        from .cellar_passage import try_cellar_panel_action

        cellar_panel = try_cellar_panel_action(self, character, action, self._level_up)
        if cellar_panel is not None:
            return cellar_panel, monster

        from .discoveries import try_river_chain_secure

        river_chain = try_river_chain_secure(self, character, action)
        if river_chain is not None:
            return river_chain, monster

        from .waterway_arc import (
            try_corridor_stalker,
            try_river_acrobatics_cross,
            try_river_echo_shard,
        )

        river_acro = try_river_acrobatics_cross(self, character, action)
        if river_acro is not None:
            return river_acro, monster

        river_shard = try_river_echo_shard(character, action)
        if river_shard is not None:
            return river_shard, monster

        stalker = try_corridor_stalker(self, character, action)
        if stalker is not None:
            return stalker, monster

        from .skill_challenges import try_skill_challenge

        challenge = try_skill_challenge(self, character, action)
        if challenge is not None:
            return challenge, monster

        from .background_features import try_background_feature

        background_outcome = try_background_feature(character, action)
        if background_outcome is not None:
            return background_outcome, monster

        if intent.kind == UNKNOWN:
            unknown_msg = (
                _UNKNOWN_COMMAND_CS
                if _player_lang(character) == "cs"
                else _UNKNOWN_COMMAND_EN
            )
            return TurnResult(
                action,
                [unknown_msg],
                False,
                costs_adventure_mana=False,
                resolution={
                    "reason_code": "unknown_command",
                    "player_message": unknown_msg,
                    "intent_kind": "unknown",
                },
            ), monster

        unresolved_msg = (
            _UNRESOLVED_ACTION_CS
            if _player_lang(character) == "cs"
            else _UNRESOLVED_ACTION_EN
        )
        return TurnResult(
            action,
            [unresolved_msg],
            False,
            costs_adventure_mana=False,
            resolution={
                "reason_code": "unresolved_action",
                "player_message": unresolved_msg,
                "intent_kind": intent.kind,
            },
        ), monster

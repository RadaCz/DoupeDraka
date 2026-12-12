"""Character creation for GameEngine."""

from __future__ import annotations

import uuid
from typing import TYPE_CHECKING

from . import catalog
from .catalog import CLASSES, RACES
from .character_creation import (
    CreationChoices,
    assemble_skill_proficiencies,
    racial_speed,
    resolve_creation_options,
    saving_throw_proficiencies,
)
from .equipment import STARTING_INVENTORY_BY_CLASS, apply_starting_equipment, refresh_armor_class
from .models import CharacterState
from .spells import apply_creation_spell_choices, initialize_spellcasting

if TYPE_CHECKING:
    from .service import GameEngine


class CharacterCreationSurface:
    __slots__ = ("_engine",)

    def __init__(self, engine: GameEngine) -> None:
        self._engine = engine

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

        hp = max(1, spec.hit_die + self._engine.modifier(scores["constitution"]))
        hp += MVP_CHAPTER_ONE_L1_HP_BONUS.get(character_class, 0)
        mana = spec.mana + max(0, self._engine.modifier(scores[spec.primary])) if spec.mana else 0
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
        character.quest_flags["s21_class_identity_v1"] = True
        refresh_armor_class(character)
        from .race_features import hydrate_race_on_load

        hydrate_race_on_load(character)
        return character
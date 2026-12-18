"""Travel, exploration rolls, and random encounters for GameEngine."""

from __future__ import annotations

import re
from typing import TYPE_CHECKING

from .character_creation import EXPLORE_SKILL_CUES
from .combat_effects import try_vault_hazard
from .encounters import build_monster, filter_encounter_pool, monster_template_key
from .locations import (
    LOCATIONS,
    travel_allowed,
    travel_destination_or_first_hop,
    travel_lock_reason,
    travel_targets_current_location,
    visible_connections,
)
from .models import CharacterState, MonsterState, TurnResult

if TYPE_CHECKING:
    from .service import GameEngine


class ExplorationSurface:
    """Explore/travel/encounter helpers — owned by GameEngine."""

    __slots__ = ("_engine",)

    def __init__(self, engine: GameEngine) -> None:
        self._engine = engine

    def random_encounter(self, character: CharacterState) -> MonsterState:
        location = LOCATIONS.get(character.location)
        pool = list(location.encounter_pool) if location else ["kobold", "goblin", "wolf", "bandit"]
        eligible = filter_encounter_pool(pool, character.level)
        return build_monster(character.difficulty, self._engine.rng.choice(eligible))

    def travel(
        self, character: CharacterState, action: str
    ) -> tuple[TurnResult, MonsterState | None]:
        if travel_targets_current_location(character.location, action):
            return TurnResult(action, ["You are already here."], False), None

        destination = travel_destination_or_first_hop(
            character.location, action, character.quest_flags or {}
        )
        current = LOCATIONS.get(character.location)
        if destination is None:
            open_routes = visible_connections(character.location, character.quest_flags)
            if current is None or not open_routes:
                message = "You cannot find a known route from here."
            else:
                message = f"That route is not open. Nearby destinations: {', '.join(open_routes)}."
            return TurnResult(action, [message], False), None
        if not travel_allowed(destination, character.quest_flags):
            reason = travel_lock_reason(destination, character.quest_flags)
            return TurnResult(
                action,
                [reason or "That path is still sealed."],
                False,
            ), None

        if character.location not in character.visited_locations:
            character.visited_locations.append(character.location)
        character.location = destination
        # Leaving the fight scene — post-combat survey pause is location-bound.
        if character.exploration_cooldown:
            from .combat_continuity import clear_post_combat_continuity

            character.exploration_cooldown = 0
            clear_post_combat_continuity(character)
        first_visit = destination not in character.visited_locations
        if first_visit:
            character.visited_locations.append(destination)
        events = [f"You travel to {destination}."]
        from .location_atmosphere import location_arrival_atmosphere

        atmosphere = location_arrival_atmosphere(character)
        if atmosphere:
            events.append(atmosphere)

        from .chapter_one_progression import begin_vault_first_descent

        game = self._engine
        descent_events, descent_monster = begin_vault_first_descent(
            character, difficulty=character.difficulty, engine=game,
        )
        if descent_events:
            events.extend(descent_events)
        if destination == "The Bell Warden's Pit":
            from .equipment import pit_arrival_names_worn_craft

            notice = pit_arrival_names_worn_craft(character)
            if notice:
                events.append(notice)
        if destination == "The North Brass Yard":
            from .green_hand_brass_yard import try_arrive_brass_yard_ambush

            ambush = try_arrive_brass_yard_ambush(character, engine=game)
            if ambush is not None:
                ambush_result, ambush_monster = ambush
                events.extend(ambush_result.events)
                return TurnResult(action, events, True), ambush_monster
        if destination == "The Broken Moon Wharf":
            from .broken_moon_wharf import try_arrive_wharf_ambush

            ambush = try_arrive_wharf_ambush(character, engine=game)
            if ambush is not None:
                ambush_result, ambush_monster = ambush
                events.extend(ambush_result.events)
                return TurnResult(action, events, True), ambush_monster
        if destination == "The Bandit Camp":
            from .bandit_camp_fallout import try_arrive_camp_fallout_ambush

            ambush = try_arrive_camp_fallout_ambush(character, engine=game)
            if ambush is not None:
                ambush_result, ambush_monster = ambush
                events.extend(ambush_result.events)
                return TurnResult(action, events, True), ambush_monster
        if destination == "The Underground River":
            from .river_brass_scavenge import try_arrive_river_ambush

            ambush = try_arrive_river_ambush(character, engine=game)
            if ambush is not None:
                ambush_result, ambush_monster = ambush
                events.extend(ambush_result.events)
                return TurnResult(action, events, True), ambush_monster
        return TurnResult(action, events, True), descent_monster

    def explore(
        self, character: CharacterState, action: str
    ) -> tuple[TurnResult, MonsterState | None]:
        from .service_intent_lexicon import ENCOUNTER_TRIGGER

        game = self._engine

        def _append_vault_survey_craft(hero: CharacterState, lines: list[str]) -> None:
            if hero.location != "The Vault of Echoes":
                return
            if not hero.quest_flags.get("vault_falling_stones_triggered"):
                return
            from .equipment import vault_survey_names_worn_craft

            notice = vault_survey_names_worn_craft(hero)
            if notice:
                lines.append(notice)

        from .broken_moon_wharf import try_investigate_wharf
        from .echo_ward import try_disarm_echo_trap, try_study_echo_ward
        from .green_hand_brass_yard import try_investigate_brass_yard
        from .river_brass_scavenge import try_recover_river_seals
        from .silt_heart_echo import try_silt_heart_echo

        # Echo Ward before crypt relic gate — study/disarm must not be swallowed by sarcophagus prompts.
        echo_study = try_study_echo_ward(game, character, action)
        if echo_study is not None:
            return echo_study, None
        echo_disarm = try_disarm_echo_trap(game, character, action)
        if echo_disarm is not None:
            if isinstance(echo_disarm, tuple):
                return echo_disarm
            return echo_disarm, None

        from .crypt_relic import try_crypt_relic_action

        crypt = try_crypt_relic_action(game, character, action, game._level_up)
        if crypt is not None:
            return crypt

        brass_inv = try_investigate_brass_yard(game, character, action)
        if brass_inv is not None:
            return brass_inv, None
        wharf_inv = try_investigate_wharf(game, character, action)
        if wharf_inv is not None:
            return wharf_inv, None
        river_inv = try_recover_river_seals(game, character, action)
        if river_inv is not None:
            return river_inv, None

        silt_echo = try_silt_heart_echo(game, character, action, None)
        if silt_echo is not None:
            return silt_echo

        hazard = try_vault_hazard(game, character, action)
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
        encounter_roll = game.roll("1d6")
        if force_encounter or encounter_roll.total == ENCOUNTER_TRIGGER:
            monster = self.random_encounter(character)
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

            gold = game.roll("1d4").total
            discovery, state_changed = roll_exploration_gold(character, gold)
            events.append(discovery)
        else:
            events.append(location_exploration_atmosphere(character))

        from .moral_choices import moral_choice_prompt

        pending_choice = moral_choice_prompt(character)
        if pending_choice and encounter_roll.total not in {ENCOUNTER_TRIGGER, 3}:
            events.append(pending_choice)
            state_changed = True
        game._regenerate_mana(character)
        _append_vault_survey_craft(character, events)
        return TurnResult(
            action,
            events,
            state_changed,
        ), None

    @staticmethod
    def explore_skill_for_text(text: str) -> str | None:
        lowered = text.casefold()
        for skill, cues in EXPLORE_SKILL_CUES.items():
            if any(cue in lowered for cue in cues):
                return skill
        return None

    @staticmethod
    def ability_for_action(text: str) -> str:
        from .service_intent_lexicon import ACTION_ABILITIES

        for ability, cues in ACTION_ABILITIES:
            if any(re.search(rf"\b{re.escape(cue)}", text) for cue in cues):
                return ability
        return "dexterity"
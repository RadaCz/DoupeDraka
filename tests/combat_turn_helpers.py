"""Close player combat turns the way MVP UI does (explicit end turn when needed)."""

from dataclasses import asdict

from app.engine.catalog import ABILITY_ORDER, CLASSES
from app.engine.combat_positioning import MELEE_REACH_FT, movement_remaining
from app.engine.combat_range import evaluate_player_attack_range
from app.engine.equipment import equipped_weapon
from app.engine.models import CharacterState, MonsterState
from app.engine.reactive_spells import has_pending_reaction
from app.engine.service import GameEngine


def monster_from_hero(hero: CharacterState) -> MonsterState | None:
    if not hero.combatant:
        return None
    return MonsterState(**hero.combatant)


def resolve_pending_reaction_for_simulation(
    game: GameEngine,
    hero: CharacterState,
    monster: MonsterState | None = None,
):
    """Test-only: auto-decline Shield window so automated loops are not stuck on reaction turn."""
    active = monster if monster is not None else monster_from_hero(hero)
    if not has_pending_reaction(hero):
        return active
    _, active = game.resolve_action(hero, "decline reaction", active)
    sync_combatant(hero, active)
    return active


def resolve_combat_action(
    game: GameEngine,
    hero: CharacterState,
    action: str,
    monster: MonsterState | None = None,
):
    active = monster if monster is not None else monster_from_hero(hero)
    result, active = game.resolve_action(hero, action, active)
    sync_combatant(hero, active)
    active = resolve_pending_reaction_for_simulation(game, hero, active)
    return result, active


def _attack_in_range(hero: CharacterState, *, thrown: bool = False) -> bool:
    weapon = equipped_weapon(hero)
    return evaluate_player_attack_range(hero, weapon, thrown=thrown).allowed


def _advance_via_engine(game: GameEngine, hero: CharacterState, monster: MonsterState | None) -> None:
    """Use COMBAT_MOVE intent — same path as the UI chips."""
    monster = resolve_pending_reaction_for_simulation(game, hero, monster)
    if not hero.in_combat or hero.combat_turn != "player":
        return
    weapon = equipped_weapon(hero)
    if weapon.weapon_type != "melee" and _attack_in_range(hero):
        return
    while movement_remaining(hero) > 0 and not _attack_in_range(hero):
        distance = max(0, int(hero.combat_distance_ft or 0))
        if distance <= MELEE_REACH_FT:
            break
        step = min(movement_remaining(hero), distance - MELEE_REACH_FT)
        if step <= 0:
            break
        _, monster = resolve_combat_action(game, hero, f"advance {step} ft", monster)


def resolve_combat_action_for_simulation(
    game: GameEngine,
    hero: CharacterState,
    action: str,
    monster: MonsterState | None = None,
):
    """Resolve combat like automated loops: pass the turn after a lone Action when Bonus remains."""
    resolve_pending_ability_choice_for_test(game, hero)
    if action.casefold().startswith("attack"):
        _advance_via_engine(game, hero, monster)
    result, active = resolve_combat_action(game, hero, action, monster)
    flags = hero.combat_flags or {}
    active = resolve_pending_reaction_for_simulation(game, hero, active)
    sync_combatant(hero, active)
    flags = hero.combat_flags or {}
    if (
        hero.in_combat
        and active is not None
        and hero.combat_turn == "player"
        and flags.get("action_used")
        and not flags.get("bonus_action_used")
    ):
        result, active = game.resolve_action(hero, "end turn", active)
        sync_combatant(hero, active)
        active = resolve_pending_reaction_for_simulation(game, hero, active)
    elif (
        hero.in_combat
        and active is not None
        and hero.combat_turn == "player"
        and action.casefold().startswith("attack")
        and not flags.get("action_used")
        and not _attack_in_range(hero)
        and movement_remaining(hero) == 0
    ):
        result, active = game.resolve_action(hero, "end turn", active)
        sync_combatant(hero, active)
        active = resolve_pending_reaction_for_simulation(game, hero, active)
    resolve_pending_ability_choice_for_test(game, hero)
    return result, active


def finish_survey_encounter(game: GameEngine, hero: CharacterState, monster: MonsterState) -> None:
    """Play through the encounter, keeping the real HP and location on either outcome."""
    active: MonsterState | None = monster
    sync_combatant(hero, active)
    for _ in range(120):
        if not hero.in_combat:
            return
        assert active is not None, "Survey combat lost its opponent"
        _, active = resolve_combat_action_for_simulation(game, hero, f"attack {active.name}", active)
        sync_combatant(hero, active)
    assert not hero.in_combat, f"Survey combat still active at {hero.location} after 120 turns"


def resolve_pending_ability_choice_for_test(
    game: GameEngine,
    hero: CharacterState,
) -> None:
    """Make a deterministic legal L4 choice when a test fixture needs later turns."""
    if not hero.pending_ability_score_improvement:
        return

    class_spec = CLASSES.get(hero.character_class)
    primary = getattr(class_spec, "primary", None)
    scores = hero.abilities or {}
    focused = next(
        (
            ability
            for ability in (primary, *ABILITY_ORDER)
            if ability in ABILITY_ORDER and scores.get(ability, 10) <= 18
        ),
        None,
    )
    if focused:
        action = f"Improve {focused} by 2"
    else:
        eligible = [ability for ability in ABILITY_ORDER if scores.get(ability, 10) <= 19]
        if len(eligible) < 2:
            raise AssertionError("Pending ability choice has no legal allocation in simulation")
        action = f"Improve {eligible[0]} and {eligible[1]} by 1"

    result, _ = game.resolve_action(hero, action, None)
    if result.action_rejected or hero.pending_ability_score_improvement:
        raise AssertionError(f"Simulation ability choice was rejected: {result.events!r}")


def resolve_action_with_pending_ability_choice(
    game: GameEngine,
    hero: CharacterState,
    action: str,
    monster: MonsterState | None = None,
):
    """Model the player making the visible level-up choice before their next action."""
    resolve_pending_ability_choice_for_test(game, hero)
    return game.resolve_action(hero, action, monster)


def resolve_combat_action_and_end_turn(
    game: GameEngine,
    hero: CharacterState,
    action: str,
    monster: MonsterState | None = None,
):
    result, active = resolve_combat_action(game, hero, action, monster)
    if hero.in_combat and active is not None and hero.combat_turn == "player":
        result, active = game.resolve_action(hero, "end turn", active)
        sync_combatant(hero, active)
        active = resolve_pending_reaction_for_simulation(game, hero, active)
    return result, active


def sync_combatant(hero: CharacterState, active: MonsterState | None) -> None:
    hero.combatant = asdict(active) if active else None

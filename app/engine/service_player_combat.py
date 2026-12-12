"""Player attacks, initiative, and attack-turn resolution."""

from __future__ import annotations

from typing import TYPE_CHECKING

from .encounters import (
    build_monster,
    monster_allowed_for_character,
    monster_key_from_phrase,
    monster_template_key,
)
from .srd_chapter_one_facts import (
    BANDIT_CAPTAIN_FULL_TEMPLATE_KEY,
    BANDIT_CAPTAIN_UNDERLEVEL_TEMPLATE_KEY,
)
from .equipment import (
    attack_modifier,
    damage_modifier,
    equipped_weapon,
    equipped_weapon_enchantment,
    item_attack_bonus,
    item_damage_bonus,
)
from .models import CharacterState, MonsterState, TurnResult, combat_action_denied

if TYPE_CHECKING:
    from .service import GameEngine


class PlayerCombatSurface:
    __slots__ = ("_engine",)

    def __init__(self, engine: GameEngine) -> None:
        self._engine = engine

    def open_combat_encounter(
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
        lines.extend(self.roll_initiative(character, monster))
        if character.combat_turn == "enemy" and character.in_combat and monster.hp > 0:
            enemy_events, _ = self._engine._enemy_turn(character, monster)
            lines.extend(enemy_events)
            if not character.in_combat:
                return lines
        return lines


    def roll_initiative(self, character: CharacterState, monster: MonsterState) -> list[str]:
        player = self._engine.roll("1d20", self._engine.modifier(character.abilities.get("dexterity", 10)))
        enemy_initiative = monster.saving_throws.get("dexterity", 0)
        enemy = self._engine.roll("1d20", enemy_initiative)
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
            self._engine,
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
            self._engine._record_resolution_beat(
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
            self._engine._record_resolution_beat(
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
        damage = self._engine.roll(dice, dmg_mod, natural == 20)
        monster.hp = max(0, monster.hp - max(1, damage.total))
        ench = equipped_weapon_enchantment(character)
        self._engine._record_resolution_beat(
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
            self._engine._record_resolution_beat(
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
            extra = self._engine.roll(extra_dice, 0, natural == 20)
            dealt = max(0, int(extra.total))
            if dealt:
                monster.hp = max(0, monster.hp - dealt)
                dtype = str((ench or {}).get("damage_type") or "force")
                spell_name = str((ench or {}).get("spell") or "spell")
                self._engine._record_resolution_beat(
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
            extra, sneak_facts = apply_sneak_attack(self._engine, character, weapon, critical=natural == 20)
            monster.hp = max(0, monster.hp - extra)
            class_facts["sneak_attack"] = sneak_facts
            self._engine._record_resolution_beat(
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

            phase_events, phase_facts = maybe_bell_warden_phase_transition(self._engine, character, monster)
            events.extend(phase_events)
            if phase_facts:
                class_facts = {**class_facts, **phase_facts}
            sync_monster_to_combatant(character, monster)
        character.combat_flags["hidden"] = False
        character.combat_flags["attack_advantage"] = False
        return invis_end + events, class_facts


    def resolve_attack_turn(
        self,
        character: CharacterState,
        action: str,
        monster: MonsterState | None,
    ) -> tuple[TurnResult, MonsterState | None]:
        character.invisible = False
        fresh_combat = monster is None and not character.in_combat
        events: list[str] = []
        if fresh_combat:
            phrase = self._engine._attack_target_phrase(action)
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
            events.extend(self.roll_initiative(character, monster))
            if character.combat_turn == "enemy":
                enemy_events, enemy_save = self._engine._enemy_turn(character, monster)
                events.extend(enemy_events)
                if not character.in_combat:
                    return TurnResult(action, events, True, True, save_facts=enemy_save), None
        blocked = self._engine._require_player_combat_turn(character, action)
        if blocked:
            return blocked, monster
        blocked_turn = self._engine._begin_player_combat_action(character, action)[1]
        if blocked_turn:
            return self._engine._finish_paralyzed_player_turn(character, action, monster)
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
                level_up_facts = self._engine._on_monster_killed_in_combat(character, monster, events)
                return TurnResult(
                    action,
                    events,
                    True,
                    True,
                    class_facts={"extra_attack": True, **attack_class_facts},
                    level_up_facts=level_up_facts,
                ), None
        if monster.hp == 0:
            level_up_facts = self._engine._on_monster_killed_in_combat(character, monster, events)
            return TurnResult(
                action,
                events,
                True,
                True,
                level_up_facts=level_up_facts,
                class_facts=attack_class_facts,
            ), None
        save_payload: dict = {}
        events, save_payload = self._engine._maybe_advance_enemy_after_player_action(character, monster, events)
        self._engine._regenerate_mana(character)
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



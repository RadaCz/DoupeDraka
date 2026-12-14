"""Enemy combat turns, strike resolution, and Shield / Uncanny Dodge reactions."""

from __future__ import annotations

from typing import TYPE_CHECKING

from .conditions import (
    consume_monster_disadvantage,
    player_paralyzed,
    strike_modifiers_against_player,
)
from .encounters import MONSTERS, enemy_attack_is_melee, monster_template_key
from .models import CharacterState, MonsterState, TurnResult, combat_action_denied

if TYPE_CHECKING:
    from .service import GameEngine


class CombatEnemyTurn:
    """Enemy initiative strikes and reaction windows — owned by GameEngine."""

    __slots__ = ("_engine",)

    def __init__(self, engine: GameEngine) -> None:
        self._engine = engine

    def enemy_strike_roll(
        self,
        monster: MonsterState,
        *,
        attack_advantage: bool,
        attack_disadvantage: bool,
    ) -> tuple[int, int]:
        game = self._engine
        if attack_advantage and attack_disadvantage:
            attack_advantage = False
            attack_disadvantage = False
        if attack_advantage:
            enemy = game.roll("2d20", monster.attack_bonus)
            chosen = max(enemy.values[0], enemy.values[1])
            return chosen, chosen + enemy.modifier
        if attack_disadvantage:
            enemy = game.roll("2d20", monster.attack_bonus)
            chosen = min(enemy.values[0], enemy.values[1])
            return chosen, chosen + enemy.modifier
        enemy = game.roll("1d20", monster.attack_bonus)
        return enemy.values[0], enemy.total

    def resolve_enemy_hit_on_player(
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
        from .equipment import refresh_armor_class
        from .reactive_spells import (
            apply_pending_attack_damage,
            attack_roll_hits,
            build_pending_attack_payload,
            open_shield_reaction_window,
            open_uncanny_dodge_reaction_window,
            shield_reaction_offer_available,
            uncanny_dodge_offer_available,
        )
        from .turn_resolution import attack_outcome, beat_enemy_attack_roll

        game = self._engine
        refresh_armor_class(character)
        ac = character.armor_class
        attack_modifier = attack_total - natural
        if not attack_roll_hits(ac, natural=natural, attack_total=attack_total):
            game._record_resolution_beat(
                beat_enemy_attack_roll(
                    monster_name=monster.name,
                    natural=natural,
                    attack_modifier=attack_modifier,
                    attack_total=attack_total,
                    target_ac=ac,
                    outcome=attack_outcome(natural=natural, hit=False),
                    character=character,
                    monster=monster,
                    label=label,
                )
            )
            if label == "ranged attack":
                adv_note = " (long range)" if range_disadv and not attack_disadvantage else ""
                return [f"{monster.name}'s {label} misses{adv_note}."]
            if attack_disadvantage and natural != 1:
                return [f"{monster.name}'s disadvantaged attack misses. You keep your guard."]
            if attack_advantage:
                return [f"{monster.name}'s attack misses despite advantage against you."]
            return [f"{monster.name}'s attack misses."]

        if not melee:
            from .combat_positioning import monster_profile

            profile = monster_profile(key)
        else:
            profile = None
        if profile is not None and profile.ranged_damage_dice:
            dice = profile.ranged_damage_dice
            melee_bonus_text = monster.damage.partition("+")[2]
            melee_bonus = int(melee_bonus_text) if melee_bonus_text else 0
            template_bonus = MONSTERS[key].damage_bonus if key in MONSTERS else melee_bonus
            damage_bonus = max(0, profile.ranged_damage_bonus + (melee_bonus - template_bonus))
        else:
            dice, _, bonus = monster.damage.partition("+")
            damage_bonus = int(bonus) if bonus else 0
        critical = natural == 20
        if melee and player_paralyzed(character) and natural not in (1, 20):
            critical = True
        pending = build_pending_attack_payload(
            monster=monster,
            monster_key=key,
            label=label,
            melee=melee,
            natural=natural,
            attack_total=attack_total,
            critical=critical,
            damage_dice=dice,
            damage_bonus=damage_bonus,
        )
        game._record_resolution_beat(
            beat_enemy_attack_roll(
                monster_name=monster.name,
                natural=natural,
                attack_modifier=attack_modifier,
                attack_total=attack_total,
                target_ac=ac,
                outcome=attack_outcome(natural=natural, hit=True),
                character=character,
                monster=monster,
                label=label,
            )
        )
        if shield_reaction_offer_available(character):
            return open_shield_reaction_window(character, pending)
        if uncanny_dodge_offer_available(character):
            return open_uncanny_dodge_reaction_window(character, pending)
        events, _dmg = apply_pending_attack_damage(game, character, monster, pending)
        return events

    def enemy_ranged_strike(
        self,
        character: CharacterState,
        monster: MonsterState,
        profile,
        *,
        attack_advantage: bool,
        attack_disadvantage: bool,
    ) -> list[str]:
        distance = max(0, int(character.combat_distance_ft or 0))
        range_disadv = distance > profile.ranged_normal_ft
        if range_disadv:
            attack_disadvantage = True
        natural, attack_total = self.enemy_strike_roll(
            monster,
            attack_advantage=attack_advantage,
            attack_disadvantage=attack_disadvantage,
        )
        key = monster_template_key(monster)
        return self.resolve_enemy_hit_on_player(
            character,
            monster,
            key,
            label="ranged attack",
            melee=False,
            natural=natural,
            attack_total=attack_total,
            attack_advantage=attack_advantage,
            attack_disadvantage=attack_disadvantage,
            range_disadv=range_disadv,
        )

    def enemy_melee_strike(
        self,
        character: CharacterState,
        monster: MonsterState,
        key: str,
        *,
        attack_advantage: bool,
        attack_disadvantage: bool,
    ) -> list[str]:
        natural, attack_total = self.enemy_strike_roll(
            monster,
            attack_advantage=attack_advantage,
            attack_disadvantage=attack_disadvantage,
        )
        return self.resolve_enemy_hit_on_player(
            character,
            monster,
            key,
            label="attack",
            melee=enemy_attack_is_melee(key),
            natural=natural,
            attack_total=attack_total,
            attack_advantage=attack_advantage,
            attack_disadvantage=attack_disadvantage,
        )

    def complete_enemy_turn_after_strike(
        self,
        character: CharacterState,
        monster: MonsterState,
        key: str,
        events: list[str],
        save_facts: dict,
    ) -> tuple[list[str], dict]:
        game = self._engine
        if character.hp > 0:
            post_save, post_facts = game._enemy_save_ability(character, key, "on_hit")
            events.extend(post_save)
            if post_facts:
                save_facts = {**save_facts, **post_facts}
        if character.hp == 0:
            events.extend(game._recover_from_combat_defeat(character))
            return events, save_facts
        game._finish_player_combat_round(character)
        return events, save_facts

    def resolve_decline_reaction(
        self,
        character: CharacterState,
        action: str,
        monster: MonsterState | None,
    ) -> tuple[TurnResult, MonsterState | None]:
        from .reactive_spells import (
            PENDING_SHIELD_VS_ATTACK,
            apply_pending_attack_damage,
            clear_combat_reaction_pending,
            has_pending_reaction,
            open_uncanny_dodge_reaction_window,
            uncanny_dodge_offer_available,
        )

        game = self._engine
        if not has_pending_reaction(character) or monster is None:
            return (
                TurnResult(action, ["There is no reaction window open."], False, costs_adventure_mana=False),
                monster,
            )
        pending = dict(character.combat_reaction_pending)
        clear_combat_reaction_pending(character)
        events = ["You decline the reaction."]
        if pending.get("kind") == PENDING_SHIELD_VS_ATTACK and uncanny_dodge_offer_available(character):
            events.extend(open_uncanny_dodge_reaction_window(character, pending))
            return (
                TurnResult(
                    action,
                    events,
                    True,
                    class_facts={"reaction_shield": {"declined": True}, "uncanny_dodge": {"offered": True}},
                    costs_adventure_mana=False,
                ),
                monster,
            )
        dmg_events, _dmg = apply_pending_attack_damage(game, character, monster, pending)
        events.extend(dmg_events)
        key = monster_template_key(monster)
        save_facts: dict = {}
        events, save_facts = self.complete_enemy_turn_after_strike(
            character, monster, key, events, save_facts,
        )
        class_facts: dict = {"reaction_declined": True}
        if pending.get("kind") == "uncanny_dodge_vs_attack":
            class_facts = {
                "uncanny_dodge": {
                    "declined": True,
                    "damage_rolled": _dmg.get("damage_rolled"),
                    "damage_applied": _dmg.get("damage_applied"),
                }
            }
        return (
            TurnResult(
                action,
                events,
                True,
                save_facts=save_facts,
                class_facts=class_facts,
                costs_adventure_mana=False,
            ),
            monster if character.in_combat else None,
        )

    def resolve_uncanny_dodge_reaction(
        self,
        character: CharacterState,
        action: str,
        monster: MonsterState | None,
    ) -> tuple[TurnResult, MonsterState | None]:
        from .combat_action_economy import spend_reaction
        from .reactive_spells import (
            PENDING_UNCANNY_DODGE,
            apply_pending_attack_damage,
            clear_combat_reaction_pending,
            has_pending_reaction,
            uncanny_dodge_offer_available,
        )

        game = self._engine
        pending = dict(character.combat_reaction_pending or {})
        if (
            not has_pending_reaction(character)
            or monster is None
            or pending.get("kind") != PENDING_UNCANNY_DODGE
        ):
            return (
                TurnResult(
                    action,
                    ["Uncanny Dodge can only be used as a reaction when an attack hits you."],
                    False,
                    costs_adventure_mana=False,
                ),
                monster,
            )
        if not uncanny_dodge_offer_available(character):
            return (
                TurnResult(
                    action,
                    ["You cannot use Uncanny Dodge right now."],
                    False,
                    costs_adventure_mana=False,
                ),
                monster,
            )
        ok, reason = spend_reaction(character)
        if not ok:
            return combat_action_denied(action, reason), monster
        clear_combat_reaction_pending(character)
        events, dmg = apply_pending_attack_damage(
            game, character, monster, pending, halve_damage=True
        )
        key = monster_template_key(monster)
        save_facts: dict = {}
        events, save_facts = self.complete_enemy_turn_after_strike(
            character, monster, key, events, save_facts,
        )
        return (
            TurnResult(
                action,
                events,
                True,
                save_facts=save_facts,
                class_facts={
                    "uncanny_dodge": {
                        "used": True,
                        "halved": True,
                        "damage_rolled": dmg.get("damage_rolled"),
                        "damage_applied": dmg.get("damage_applied"),
                    }
                },
                costs_adventure_mana=False,
            ),
            monster if character.in_combat else None,
        )

    def resolve_shield_reaction_cast(
        self,
        character: CharacterState,
        action: str,
        monster: MonsterState | None,
    ) -> tuple[TurnResult, MonsterState | None]:
        from .combat_action_economy import spend_reaction
        from .reactive_spells import (
            SHIELD_SPELL_NAME,
            activate_shield_buff,
            apply_pending_attack_damage,
            clear_combat_reaction_pending,
            has_pending_reaction,
            spend_shield_slot,
        )

        game = self._engine
        if not has_pending_reaction(character) or monster is None:
            return (
                TurnResult(
                    action,
                    ["Shield can only be cast as a reaction when an attack triggers the window."],
                    False,
                    costs_adventure_mana=False,
                ),
                monster,
            )
        slot_level, slot_lines = spend_shield_slot(character)
        if slot_level is None:
            return TurnResult(action, slot_lines, False, costs_adventure_mana=False), monster
        ok, reason = spend_reaction(character)
        if not ok:
            character.spell_slots[slot_level] = character.spell_slots.get(slot_level, 0) + 1
            return combat_action_denied(action, reason), monster
        events = list(slot_lines)
        events.extend(activate_shield_buff(character))
        pending = dict(character.combat_reaction_pending)
        clear_combat_reaction_pending(character)
        dmg_events, _dmg = apply_pending_attack_damage(game, character, monster, pending)
        events.extend(dmg_events)
        key = monster_template_key(monster)
        save_facts: dict = {}
        events, save_facts = self.complete_enemy_turn_after_strike(
            character, monster, key, events, save_facts,
        )
        return (
            TurnResult(
                action,
                events,
                True,
                save_facts=save_facts,
                spell_facts={
                    "spell_name": SHIELD_SPELL_NAME,
                    "spell_level": 1,
                    "slot_level": slot_level,
                    "slot_consumed": True,
                    "effect": {"type": "reaction_shield", "ac": character.armor_class},
                },
                class_facts={"reaction_shield": {"cast": True, "ac": character.armor_class}},
                costs_adventure_mana=False,
            ),
            monster if character.in_combat else None,
        )

    def enemy_turn(
        self,
        character: CharacterState,
        monster: MonsterState,
        disadvantage: bool = False,
    ) -> tuple[list[str], dict]:
        from .combat_positioning import (
            enemy_can_melee_attack,
            enemy_can_ranged_attack,
            enemy_movement_toward,
            enemy_retreat_from_melee,
            monster_profile,
        )
        from .combat_reactions import reset_enemy_reaction_for_new_enemy_turn
        from .conditions import clear_monster_turned, monster_is_turned, monster_unconscious

        game = self._engine
        if character.hp <= 0:
            return [], {}
        reset_enemy_reaction_for_new_enemy_turn(character)
        if monster_unconscious(monster):
            game._finish_player_combat_round(character)
            return (
                [f"{monster.name} sleeps through the round, oblivious to the fight."],
                {},
            )
        if monster_is_turned(monster):
            clear_monster_turned(monster)
            game._finish_player_combat_round(character)
            return (
                [f"{monster.name} is turned and cannot bring itself to attack this round."],
                {},
            )
        events: list[str] = []
        save_facts: dict = {}
        key = monster_template_key(monster)
        profile = monster_profile(key)
        pre_save, pre_facts = game._enemy_save_ability(character, key, "every_turn")
        events.extend(pre_save)
        if pre_facts:
            save_facts = {**save_facts, **pre_facts}
        if character.hp <= 0:
            events.extend(game._recover_from_combat_defeat(character))
            return events, save_facts

        consumed_disadvantage = consume_monster_disadvantage(monster)

        melee_ok = enemy_can_melee_attack(character)
        ranged_ok = enemy_can_ranged_attack(character, profile)

        if not melee_ok and not ranged_ok:
            from .combat_reactions import movement_left_melee_reach

            before_ft = max(0, int(character.combat_distance_ft or 0))
            if not profile.preferred_melee and profile.ranged_long_ft > 0:
                events.extend(enemy_retreat_from_melee(character, profile, target_ft=min(60, profile.ranged_normal_ft)))
                if movement_left_melee_reach(before_ft, character.combat_distance_ft):
                    oa_events, oa_facts = game._player_opportunity_attack_on_enemy(character, monster)
                    events.extend(oa_events)
                    if oa_facts:
                        save_facts = {**save_facts, **{"level_up_facts": oa_facts}}
            else:
                events.extend(enemy_movement_toward(character, profile))
            melee_ok = enemy_can_melee_attack(character)
            ranged_ok = enemy_can_ranged_attack(character, profile)

        attack_advantage, attack_disadvantage = strike_modifiers_against_player(
            character,
            monster,
            extra_disadvantage=bool(disadvantage) or consumed_disadvantage,
        )

        use_ranged = ranged_ok and (not profile.preferred_melee or not melee_ok)

        if use_ranged:
            events.extend(
                self.enemy_ranged_strike(
                    character, monster, profile,
                    attack_advantage=attack_advantage,
                    attack_disadvantage=attack_disadvantage,
                )
            )
        elif melee_ok:
            if key == "bell_warden" and getattr(monster, "boss_phase", 1) >= 2:
                events.append(
                    "Bells still crashing — the Warden's shackled steel follows the chorus toward you."
                )
            events.extend(
                self.enemy_melee_strike(
                    character, monster, key,
                    attack_advantage=attack_advantage,
                    attack_disadvantage=attack_disadvantage,
                )
            )
        else:
            events.append(f"{monster.name} cannot reach you this turn.")
            game._finish_player_combat_round(character)
            return events, save_facts

        from .reactive_spells import has_pending_reaction

        if has_pending_reaction(character):
            return events, save_facts
        events, save_facts = self.complete_enemy_turn_after_strike(
            character, monster, key, events, save_facts,
        )
        return events, save_facts

    def enemy_opportunity_attack_on_player(
        self,
        character: CharacterState,
        monster: MonsterState,
    ) -> list[str]:
        from .combat_reactions import (
            opportunity_attack_preamble,
            spend_enemy_reaction,
        )

        game = self._engine
        if monster.hp <= 0:
            return []
        ok, reason = spend_enemy_reaction(character)
        if not ok:
            return [reason]
        key = monster_template_key(monster)
        events = [
            opportunity_attack_preamble(attacker_is_player=False, defender_name=monster.name),
        ]
        oa_advantage, oa_disadvantage = strike_modifiers_against_player(
            character, monster,
        )
        events.extend(
            self.enemy_melee_strike(
                character,
                monster,
                key,
                attack_advantage=oa_advantage,
                attack_disadvantage=oa_disadvantage,
            )
        )
        if character.hp <= 0:
            events.extend(game._recover_from_combat_defeat(character))
        return events

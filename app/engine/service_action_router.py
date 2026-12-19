"""Intent routing and action dispatch."""

from __future__ import annotations

from typing import TYPE_CHECKING

from .intent import (
    AMBIGUOUS,
    ABILITY_SCORE_IMPROVEMENT,
    ATTACK,
    CAST,
    CLASS_FEATURE,
    COMBAT_MOVE,
    CRAFT,
    DECLINE_REACTION,
    DEFEND,
    DISENGAGE,
    END_TURN,
    EQUIP,
    EXPLORE,
    FLEE,
    IMBUE,
    QUEST,
    REJECTED,
    REST,
    SHOP,
    TALK,
    TRAVEL,
    UNKNOWN,
    USE_ITEM,
    keyword_handler_gate,
    parse_action_intent,
)
from .locations import is_travel_action
from .models import CharacterState, MonsterState, TurnResult, combat_action_denied
from .service_player_text import (
    player_lang,
    unknown_command_message,
    unresolved_action_message,
    unresolved_quest_message,
)
from .spells import ensure_spellcasting

from .service_intent_lexicon import FLEE_DC, HIT_DIE_VERBS, SHORT_REST_VERBS

if TYPE_CHECKING:
    from .service import GameEngine


class ActionRouter:
    __slots__ = ("_engine",)

    def __init__(self, engine: GameEngine) -> None:
        self._engine = engine

    def resolve_core(
        self, character: CharacterState, action: str, monster: MonsterState | None
    ) -> tuple[TurnResult, MonsterState | None]:
        if character.hp <= 0 and "spare the dying" not in action.casefold():
            return TurnResult(action, [f"{character.name} has fallen and can no longer act."], False), monster
        text = action.lower().strip()
        if not text:
            return TurnResult(action, ["Say what your character attempts."], False), monster
        intent = parse_action_intent(action)
        if (
            character.pending_ability_score_improvement
            and intent.kind != ABILITY_SCORE_IMPROVEMENT
        ):
            return TurnResult(
                action,
                ["Choose how to use your two ability points before taking another turn."],
                False,
                action_rejected=True,
                costs_adventure_mana=False,
            ), monster
        from .reactive_spells import pending_blocks_unrelated_action

        uncanny_reaction = intent.kind == CLASS_FEATURE and intent.class_feature == "uncanny_dodge"
        if intent.kind not in (CAST, DECLINE_REACTION) and not uncanny_reaction:
            blocked, msg = pending_blocks_unrelated_action(character)
            if blocked:
                return combat_action_denied(action, msg), monster

        if intent.kind == DECLINE_REACTION:
            return self._engine._resolve_decline_reaction(character, action, monster)

        if intent.kind == ABILITY_SCORE_IMPROVEMENT:
            return self._engine._progression.choose_ability_score_improvement(
                character,
                action,
                intent.ability_changes,
            ), monster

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
            return self._engine._craft_shards(character, action), monster
        if intent.kind == IMBUE:
            return self._engine._imbue_gear(character, action), monster

        if monster is None and not character.in_combat:
            from .moral_choices import try_moral_choice

            choice_result = try_moral_choice(
                character, action, level_up=self._engine._level_up, engine=self._engine
            )
            if choice_result is not None:
                _accepted, message, changed = choice_result
                return TurnResult(action, [message], changed, costs_adventure_mana=False), None

            from .bandit_moral_aftermath import try_bandit_moral_aftermath

            aftermath = try_bandit_moral_aftermath(self._engine, character, action)
            if aftermath is not None:
                return aftermath, None

            from .skill_challenges import try_bandit_captain_stash

            captain_stash = try_bandit_captain_stash(character, action)
            if captain_stash is not None:
                return captain_stash, None

            from .altar_moral_aftermath import try_altar_moral_aftermath

            altar_aftermath = try_altar_moral_aftermath(self._engine, character, action)
            if altar_aftermath is not None:
                return altar_aftermath, None

        if monster is None and not character.in_combat:
            from .waterway_silt_coda import (
                try_collect_silt_market_hush_at_nib,
                try_hear_waterway_market_fence_line_at_nib,
                try_search_waterway_fence_chalk,
            )

            silt_hush = try_collect_silt_market_hush_at_nib(
                character, action, level_up=self._engine._level_up
            )
            if silt_hush is not None:
                return silt_hush, monster
            fence_line = try_hear_waterway_market_fence_line_at_nib(
                character, action, level_up=self._engine._level_up
            )
            if fence_line is not None:
                return fence_line, monster
            fence_chalk = try_search_waterway_fence_chalk(self._engine, character, action)
            if fence_chalk is not None:
                return fence_chalk, monster

            from .nib_ledger_bargain import try_nib_ledger_bargain

            ledger_bargain = try_nib_ledger_bargain(character, action)
            if ledger_bargain is not None:
                return ledger_bargain, monster

            from .chapter_one_prep import (
                try_detect_magic_vault_bells,
                try_echo_shard_vault,
                try_study_scribe_chalk,
            )

            chalk_study = try_study_scribe_chalk(self._engine, character, action)
            if chalk_study is not None:
                return chalk_study, monster

            detect_bells = try_detect_magic_vault_bells(character, action)
            if detect_bells is not None:
                return detect_bells, monster

            shard_use = try_echo_shard_vault(character, action)
            if shard_use is not None:
                return shard_use, None

            from .waterway_silt_breach import try_post_brass_creative_intent

            post_brass = try_post_brass_creative_intent(self._engine, character, action)
            if post_brass is not None:
                return post_brass, None

            from .discoveries import try_chapter_spare_finds

            spare_find = try_chapter_spare_finds(character, action)
            if spare_find is not None:
                return spare_find, None

            from .echo_ward import try_echo_ward_arc

            # Full Echo Ward arc before crypt relic prompts swallow bind/silence/study.
            echo = try_echo_ward_arc(self._engine, character, action, monster)
            if echo is not None:
                return echo

            from .crypt_relic import try_crypt_relic_action

            crypt = try_crypt_relic_action(self._engine, character, action, self._engine._level_up)
            if crypt is not None:
                return crypt

        if intent.kind == QUEST:
            quest_result = self._engine._resolve_quest_action(character, action, intent.quest_step)
            if quest_result is not None:
                return quest_result, monster
            msg = unresolved_quest_message(character)
            return TurnResult(action, [msg], False, costs_adventure_mana=False), monster

        if intent.kind == SHOP:
            return self._engine._shop(character, action), monster
        if intent.kind == USE_ITEM:
            return self._engine._use_item(character, action, monster)

        if intent.kind == EQUIP:
            return self._engine._equip_item(character, action, monster)

        if intent.kind == CLASS_FEATURE:
            return self._engine._resolve_class_feature(
                character,
                action,
                intent.class_feature,
                monster,
            )

        if intent.kind == END_TURN:
            return self._engine._resolve_end_combat_turn(character, action, monster)

        if intent.kind == COMBAT_MOVE:
            return self._engine._resolve_combat_move(character, action, monster, intent.move_delta_ft)

        if intent.kind == DISENGAGE:
            return self._engine._resolve_disengage(character, action, monster)

        if intent.kind == DEFEND:
            if monster is None or not character.in_combat:
                return TurnResult(action, ["You take a guarded stance, but there is no active enemy."], False), monster
            blocked = self._engine._require_player_combat_turn(character, action)
            if blocked:
                return blocked, monster
            blocked_turn = self._engine._begin_player_combat_action(character, action)[1]
            if blocked_turn:
                return self._engine._finish_paralyzed_player_turn(character, action, monster)
            from .combat_action_economy import reserve_combat_cost

            ok, reason = reserve_combat_cost(character, "action")
            if not ok:
                return combat_action_denied(action, reason), monster
            character.dodging = True
            from .conditions import player_dodge_active

            dodge_active = player_dodge_active(character)
            events = (
                [
                    "Until the start of your next turn, attacks against you by enemies you can see "
                    "have disadvantage, and your Dexterity saving throws have advantage."
                ]
                if dodge_active
                else ["You take the Dodge action, but cannot benefit while your speed is 0 or you are incapacitated."]
            )
            from .turn_resolution import beat_defend

            self._engine._record_resolution_beat(beat_defend(character=character, monster=monster, action="dodge"))
            events, save_payload = self._engine._maybe_advance_enemy_after_player_action(
                character, monster, events
            )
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
                healing = self._engine.roll(
                    f"1d{hit_die}",
                    self._engine.modifier(character.abilities.get("constitution", 10)),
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
                healing = self._engine.roll(
                    f"1d{hit_die}",
                    self._engine.modifier(character.abilities.get("constitution", 10)),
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
                        rest_core = (
                            f"You take a short rest and recover {restored} HP. "
                            f"Your HP: {character.hp}/{character.max_hp}."
                        )
                        if feature_notes:
                            lines = [rest_core + " " + " ".join(feature_notes)]
                        else:
                            lines = [rest_core]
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
            result, monster = self._engine._cast_spell(character, action, monster)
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
            from .silt_heart_echo import try_silt_heart_echo

            silt_fight = try_silt_heart_echo(self._engine, character, action, monster)
            if silt_fight is not None:
                return silt_fight
            from .waterway_silt_breach import try_fight_silt_breach

            breach_fight = try_fight_silt_breach(character, action, self._engine)
            if breach_fight is not None:
                return breach_fight
            from .river_brass_scavenge import try_fight_river

            river_fight = try_fight_river(character, action, self._engine)
            if river_fight is not None:
                return river_fight
            return self._engine._resolve_attack_turn(character, action, monster)

        if intent.kind == FLEE:
            if character.in_combat:
                blocked = self._engine._require_player_combat_turn(character, action)
                if blocked:
                    return blocked, monster
                from .combat_action_economy import reserve_combat_cost

                ok, reason = reserve_combat_cost(character, "action")
                if not ok:
                    return combat_action_denied(action, reason), monster
            check, success, lucky = self._engine.ability_check(character, "dexterity", FLEE_DC)
            from .turn_resolution import beat_flee

            if not success:
                self._engine._record_resolution_beat(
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
            self._engine._record_resolution_beat(
                beat_flee(
                    success=True,
                    ability="dexterity",
                    dc=FLEE_DC,
                    check=check,
                    character=character,
                    monster=monster,
                )
            )
            self._engine._exit_combat(character)
            character.exploration_cooldown = 1
            from .combat_continuity import mark_combat_exit_fled

            mark_combat_exit_fled(character)
            from .combat_action_economy import clear_economy_on_combat_end

            clear_economy_on_combat_end(character)
            flee_events = [
                f"Dexterity check: {check.total} vs DC {FLEE_DC} — you break away and escape the fight.{lucky}"
            ]
            from .story_beat_common import note_all_story_fight_fled

            from . import bandit_camp_fallout as _bandit_camp_fallout  # noqa: F401
            from . import broken_moon_wharf as _broken_moon_wharf  # noqa: F401
            from . import echo_ward as _echo_ward  # noqa: F401
            from . import green_hand_arc as _green_hand_arc  # noqa: F401
            from . import green_hand_brass_yard as _green_hand_brass_yard  # noqa: F401
            from . import river_brass_scavenge as _river_brass_scavenge  # noqa: F401
            from . import silt_heart_echo as _silt_heart_echo  # noqa: F401
            from . import waterway_silt_breach as _waterway_silt_breach  # noqa: F401

            flee_events.extend(note_all_story_fight_fled(character))
            flee_events.extend(self._engine._post_combat_recovery_hint(character))
            return TurnResult(action, flee_events, True, True), None

        if intent.kind in (TRAVEL, EXPLORE):
            if monster is not None or character.in_combat:
                return TurnResult(action, ["You cannot explore safely while a fight is still raging."], False), monster
            if intent.kind == TRAVEL or is_travel_action(action):
                travel_result, travel_monster = self._engine._travel(character, action)
                return travel_result, travel_monster if travel_monster is not None else monster
            return self._engine._explore(character, action)

        from .green_hand_arc import try_green_hand_arc

        # Post–Chapter One Green Hand beat before generic Caldus/Nib talk templates.
        green_hand_early = try_green_hand_arc(self._engine, character, action, monster)
        if green_hand_early is not None:
            return green_hand_early

        if intent.kind == TALK:
            from .npc_interactions import npc_id_from_action, resolve_npc_talk

            npc_id = npc_id_from_action(action)
            if npc_id:
                roll_heal = lambda: self._engine.roll("1d4").total
                return (
                    resolve_npc_talk(
                        character,
                        action,
                        npc_id,
                        roll_heal=roll_heal,
                        level_up=self._engine._level_up,
                    ),
                    monster,
                )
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

        green_hand = try_green_hand_map_action(self._engine, character, action)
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

        cellar_panel = try_cellar_panel_action(self._engine, character, action, self._engine._level_up)
        if cellar_panel is not None:
            return cellar_panel, monster

        from .discoveries import try_river_chain_secure

        river_chain = try_river_chain_secure(self._engine, character, action)
        if river_chain is not None:
            return river_chain, monster

        from .waterway_arc import (
            try_corridor_stalker,
            try_river_acrobatics_cross,
            try_river_echo_shard,
        )

        river_acro = try_river_acrobatics_cross(self._engine, character, action)
        if river_acro is not None:
            return river_acro, monster

        river_shard = try_river_echo_shard(character, action)
        if river_shard is not None:
            return river_shard, monster

        stalker = try_corridor_stalker(self._engine, character, action)
        if stalker is not None:
            return stalker, monster

        from .waterway_silt_coda import try_pilgrim_watch_patrol

        pilgrim_watch = try_pilgrim_watch_patrol(self._engine, character, action)
        if pilgrim_watch is not None:
            return pilgrim_watch, monster

        from .skill_challenges import try_skill_challenge

        challenge = try_skill_challenge(self._engine, character, action)
        if challenge is not None:
            return challenge, monster

        from .background_features import try_background_feature

        background_outcome = try_background_feature(character, action)
        if background_outcome is not None:
            return background_outcome, monster

        if intent.kind == UNKNOWN:
            unknown_msg = unknown_command_message(character)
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

        unresolved_msg = unresolved_action_message(character)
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

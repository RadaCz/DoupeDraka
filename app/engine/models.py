from dataclasses import dataclass, field

TONES = ("light", "balanced", "dark", "grimdark")
HUMORS = ("serious", "rare", "frequent", "comedy")
DIFFICULTIES = ("easy", "normal", "hard")
DEATH_STATES = ("alive", "defeated", "fallen")
SAFE_RESPAWN_LOCATION = "The Whispering Cellar"

@dataclass
class CharacterState:
    id: str; owner_id: int; name: str; race: str; character_class: str
    level: int = 1; abilities: dict[str, int] = field(default_factory=dict)
    max_hp: int = 10; hp: int = 10; armor_class: int = 10
    mana: int = 0; max_mana: int = 0; xp: int = 0; gold: int = 0
    inventory: list[str] = field(default_factory=lambda: ["traveler's clothes", "shortsword"])
    item_instances: list[dict] = field(default_factory=list)
    combat_turn: str = "player"
    combat_round: int = 0
    location: str = "The Whispering Cellar"; in_combat: bool = False
    visited_locations: list[str] = field(default_factory=list)
    quest_flags: dict[str, bool] = field(default_factory=dict)
    combatant: dict | None = None
    exploration_cooldown: int = 0
    spell_slots: dict[int, int] = field(default_factory=dict)
    max_spell_slots: dict[int, int] = field(default_factory=dict)
    known_spells: list[str] = field(default_factory=list)
    prepared_spells: list[str] = field(default_factory=list)
    spellcasting_ability: str = ""
    invisible: bool = False
    concentration_spell: str = ""
    concentration_effect: str = ""
    concentration_bonus: int = 0
    mage_armor_active: bool = False
    shield_active: bool = False
    combat_reaction_pending: dict = field(default_factory=dict)
    # Explicit life cycle for UX and API. Existing payloads default to alive.
    # defeated = knocked out in combat and moved to a safe hub (MVP auto-recover).
    # fallen = 0 HP and cannot act until revived.
    death_state: str = "alive"
    dodging: bool = False
    conditions: list[dict] = field(default_factory=list)
    memory_summary: str = ""
    long_term_memory: str = ""
    # DM-3 structured canonical facts (engine-authored; not narrator prose).
    campaign_facts: list[dict] = field(default_factory=list)
    journal_archived_through_event_id: int = 0
    turn_count: int = 0
    # Campaign settings. Every field is defaulted so character payloads stored
    # before these existed still decode cleanly.
    difficulty: str = "normal"; tone: str = "balanced"; humor: str = "rare"; verbose: bool = True
    narration_language: str = "en"
    # Character creation v2 (Sprint 16) — defaulted for legacy payloads.
    background: str = ""
    skill_proficiencies: list[str] = field(default_factory=list)
    saving_throw_proficiencies: list[str] = field(default_factory=list)
    speed: int = 30
    equipment_package: str = ""
    alignment: str = ""
    ideal: str = ""
    bond: str = ""
    flaw: str = ""
    backstory: str = ""
    # Sprint 21 — class identity (safe defaults for legacy payloads).
    fighting_style: str = ""
    expertise_skills: list[str] = field(default_factory=list)
    divine_domain: str = ""
    second_wind_available: bool = False
    action_surge_available: bool = False
    channel_divinity_available: bool = False
    arcane_recovery_available: bool = False
    arcane_recovery_ready: bool = False
    # L5 class features — defaulted False for backward compat with legacy saves.
    extra_attack_available: bool = False
    uncanny_dodge_available: bool = False
    destroy_undead_available: bool = False
    combat_flags: dict[str, bool] = field(default_factory=dict)
    combat_distance_ft: int = 0
    combat_movement_remaining_ft: int = 0
    # Serialized random.Random state — one stream per character (Sprint 37.2).
    rng_state: dict | None = None
    # Permadeath mode: when True, defeat permanently ends the run (no auto-revive).
    hardcore_mode: bool = False
    # Seeded run: when set, the engine RNG is initialized with this value for deterministic play.
    run_seed: int | None = None
    # Total turns taken this run (used for seeded leaderboards).
    total_turns: int = 0
    # SRD ability-score damage (shadow Strength Drain). Added back on a short or long rest.
    ability_drain: dict[str, int] = field(default_factory=dict)
    # Spent class Hit Dice. None is a save from before the pool existed.
    hit_dice_spent: int | None = None
    # L4's two ability points must be assigned by the player before another turn.
    # Defaulted at the end so old JSON saves and positional construction remain safe.
    pending_ability_score_improvement: bool = False

@dataclass
class MonsterState:
    name: str = "Goblin scout"; hp: int = 7; max_hp: int = 7; armor_class: int = 13
    attack_bonus: int = 4; damage: str = "1d6+2"
    # Defaulted so combatants persisted before rewards existed still decode.
    reward_xp: int = 50
    saving_throws: dict[str, int] = field(default_factory=dict)
    conditions: list[dict] = field(default_factory=list)
    template_key: str = ""
    boss_phase: int = 1

@dataclass(frozen=True)
class RollResult:
    dice: str; values: tuple[int, ...]; modifier: int; total: int; critical: bool = False

@dataclass
class TurnResult:
    action: str; events: list[str]; state_changed: bool; combat_over: bool = False
    spell_facts: dict = field(default_factory=dict)
    save_facts: dict = field(default_factory=dict)
    rest_facts: dict = field(default_factory=dict)
    level_up_facts: dict = field(default_factory=dict)
    purchase_facts: dict = field(default_factory=dict)
    class_facts: dict = field(default_factory=dict)
    resolution: dict = field(default_factory=dict)
    costs_adventure_mana: bool = True
    # Combat/economy denial before a roll or spend — must not journal (spec B1 / audit N5).
    action_rejected: bool = False


def combat_action_denied(action: str, events: list[str] | str, **kwargs) -> TurnResult:
    """Rejected combat turn: denial text only, no journal row.

    Still carries a structured action-outcome envelope so the client can show
    why the action did not resolve (range, economy, paralysis, …).
    """
    from .action_outcome import attach_action_outcome, infer_reason_code

    lines = [events] if isinstance(events, str) else list(events)
    kwargs.setdefault("costs_adventure_mana", False)
    reason_code = kwargs.pop("reason_code", None) or infer_reason_code(lines)
    resolution = dict(kwargs.pop("resolution", None) or {})
    result = TurnResult(
        action,
        lines,
        False,
        action_rejected=True,
        resolution=resolution,
        **kwargs,
    )
    return attach_action_outcome(result, reason_code=reason_code)

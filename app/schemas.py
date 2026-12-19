from pydantic import BaseModel, Field

class UserCreate(BaseModel):
    username: str = Field(min_length=1, max_length=32)
    password: str = Field(min_length=6, max_length=128)

class UserResponse(BaseModel):
    id: int
    username: str

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"

class TelegramAuthRequest(BaseModel):
    """The raw initData query string produced by Telegram.WebApp.initData."""
    init_data: str = Field(min_length=1, max_length=8192)

class CharacterCreate(BaseModel):
    name: str = Field(min_length=1, max_length=48)
    race: str
    character_class: str
    abilities: dict[str, int] | None = None
    background: str | None = None
    class_skills: list[str] | None = Field(default=None, max_length=6)
    equipment_package: str | None = None
    cantrips: list[str] | None = Field(default=None, max_length=6)
    level_one_spells: list[str] | None = Field(default=None, max_length=8)
    alignment: str | None = Field(default=None, max_length=48)
    ideal: str | None = Field(default=None, max_length=256)
    bond: str | None = Field(default=None, max_length=256)
    flaw: str | None = Field(default=None, max_length=256)
    backstory: str | None = Field(default=None, max_length=2048)
    fighting_style: str | None = Field(default=None, max_length=16)
    expertise_skills: list[str] | None = Field(default=None, max_length=4)
    divine_domain: str | None = Field(default=None, max_length=24)
    # Optional campaign settings applied at creation time.
    difficulty: str | None = None
    tone: str | None = None
    humor: str | None = None
    language: str | None = Field(default=None, max_length=8)
    hardcore_mode: bool = False
    run_seed: int | None = None

class CharacterSettings(BaseModel):
    """Partial update: every field is optional, absent means "leave as is"."""
    difficulty: str | None = None
    tone: str | None = None
    humor: str | None = None
    verbose: bool | None = None
    language: str | None = Field(default=None, max_length=8)
    hardcore_mode: bool | None = None

class CharacterTier(BaseModel):
    """Switch the model tier that priced each turn. Validated against economy.MODEL_TIERS."""
    tier: str = Field(max_length=16)

class ActionRequest(BaseModel):
    action: str = Field(min_length=1, max_length=1000)

class ActionResponse(BaseModel):
    events: list[str]
    narration: str
    character: dict
    # Stable identity for the committed journal row; lets streaming clients reconcile
    # their optimistic row with history without comparing player-facing content.
    journal_event_id: int | None = None
    # Paid-currency fields. Defaulted so clients written before the ledger work.
    energy_tenths: int = 0
    energy: float = 0.0
    tier: str = "normal"
    # "narrated" when the LLM wrote the prose, "fallback" when it was
    # unreachable and deterministic framing was used instead. The turn itself is
    # committed either way.
    narration_status: str = "narrated"
    spell_facts: dict | None = None
    rest_facts: dict | None = None
    level_up_facts: dict | None = None
    class_facts: dict | None = None
    # Structured engine beats + action-outcome envelope — never invented by the narrator.
    resolution: dict | None = None
    # True when the engine denied the attempt before spending a turn/resources.
    # Rejected outcomes are not journal EventRecords, but clients must still show them.
    action_rejected: bool = False
    # Lite narrator: oddělené vrstvy Příběh / Výsledek / Co dál (Úkol 17).
    narration_layers: dict | None = None

class TopUpRequest(BaseModel):
    package: str = Field(default="starter", max_length=32)


class StarsInvoiceRequest(BaseModel):
    package: str = Field(default="starter", max_length=32)


class StarsRefundRequest(BaseModel):
    telegram_payment_charge_id: str = Field(min_length=8, max_length=128)


class DeleteGameDataRequest(BaseModel):
    confirm: str = Field(max_length=64)


class DeleteGameDataResponse(BaseModel):
    deleted_characters: int


class PlaytestFeedbackRequest(BaseModel):
    rating: int | None = Field(default=None, ge=1, le=5)
    broke: str | None = Field(default=None, max_length=2000)
    fun: str | None = Field(default=None, max_length=2000)
    confusing: str | None = Field(default=None, max_length=2000)
    locale: str | None = Field(default=None, max_length=8)
    screen: str | None = Field(default=None, max_length=32)
    character_id: str | None = Field(default=None, max_length=36)


class PlaytestFeedbackResponse(BaseModel):
    accepted: bool = True
    issue_url: str

class CombatCalculatorRequest(BaseModel):
    party_levels: list[int] = Field(min_length=1, max_length=8)
    monsters: list[str] = Field(min_length=1, max_length=12)


class ShopItemStat(BaseModel):
    item_name: str
    purchases: int


class AdminStatsResponse(BaseModel):
    total_active_characters: int
    total_deaths: int
    average_deaths_per_character: float
    top_shop_items: list[ShopItemStat]
    llm_narration_turns: int
    llm_narration_fallback_turns: int
    llm_gateway_fallback_events: int
    llm_fallback_rate: float


class FunnelTelemetryEventIn(BaseModel):
    event_type: str = Field(min_length=1, max_length=64)
    character_id: str | None = Field(default=None, max_length=36)
    session_id: str | None = Field(default=None, max_length=64)
    client_ts: str | None = Field(default=None, max_length=64)


class FunnelTelemetryBatchRequest(BaseModel):
    events: list[FunnelTelemetryEventIn] = Field(min_length=1, max_length=32)


class FunnelTelemetryBatchResponse(BaseModel):
    accepted: int


class FunnelStageStat(BaseModel):
    event_type: str
    count: int
    drop_from_prior_stage: int


class FunnelStatsResponse(BaseModel):
    stages: list[FunnelStageStat]
    biggest_drop_off_stage: str | None
    biggest_drop_off_count: int


class RunSummaryResponse(BaseModel):
    """Shareable run statistics — safe to expose publicly via link sharing."""
    character_id: str
    character_name: str
    character_class: str
    character_race: str
    level: int
    total_turns: int
    chapter_one_complete: bool
    hardcore_mode: bool
    run_seed: int | None = None
    run_label: str | None = None
    death_state: str
    location: str
    gold: int
    xp: int

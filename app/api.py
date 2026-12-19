import asyncio
import os
import random as _random_module
from dataclasses import asdict
from datetime import datetime, timedelta
import json
from fastapi import FastAPI, HTTPException, Depends, Header, Query, Request
from fastapi.responses import HTMLResponse, JSONResponse, StreamingResponse
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.middleware.cors import CORSMiddleware
from slowapi import Limiter
from slowapi.errors import RateLimitExceeded
from .rate_limit_client import client_ip_for_rate_limit, session_or_client_ip_key
from sqlalchemy import func, select, text, update
from sqlalchemy.exc import IntegrityError
import bcrypt
from .auth.telegram import InitDataError, TelegramUser, verify_init_data
from .db import ActionReceipt, AnalyticsEvent, CharacterRecord, EventRecord, EnergyTransaction, User, ApiKey, Session, decode_character_state, decode_state, encode_character_state, encode_state, init_db
from .engine import economy, reference, tools
from .engine.equipment import load_character_state
from .engine.models import CharacterState, MonsterState, TurnResult
from .engine.locations import LOCATIONS
from .engine.service import GameEngine
from .engine.race_features import enrich_character_dict
from .engine.rng_state import bind_engine_rng, capture_engine_rng
from .billing_policy import narration_charge_applies
from .billing_settlement import (
    BILLING_HELD,
    BILLING_NONE,
    BILLING_REFUNDED,
    BILLING_SETTLED,
    debit_ledger_ref,
    refund_ledger_ref,
)
from .e2e_rng import build_e2e_rng_identity, parse_e2e_rng_base
from .time_utils import utc_now


def character_api_payload(character: CharacterState) -> dict:
    payload = enrich_character_dict(character)
    from .director.scene_package import build_scene_package

    package = build_scene_package(character)
    if package is not None:
        payload["scene_package"] = package
    if character.in_combat:
        from .engine.combat_positioning import positioning_facts
        from .engine.combat_range import combat_range_facts
        from .engine.combat_spell_range import combat_spell_tactics
        from .engine.equipment import equipped_weapon

        payload["combat_tactics"] = {
            **positioning_facts(character),
            "weapon_range": combat_range_facts(character, equipped_weapon(character)),
            "spells": combat_spell_tactics(character),
        }
    from .engine.shop import nib_shop_offers_for_character

    nib_offers = nib_shop_offers_for_character(character)
    if nib_offers:
        payload["nib_shop_offers"] = nib_offers
    return payload
from .heroes import HEROES, get_hero
from .campaign_memory import effective_long_term_memory
from .narration_dossier import narration_beats_from_journal, scene_dossier_for_character
from .narration_scene import infer_scene_kind
from .narration_events import defeat_facts_from_events
from .ai.completion_meta import take_completion_meta
from .narration_language import normalize_narration_language
from .memory_summarizer import maybe_archive_journal
from .admin_stats import aggregate_admin_stats
from .funnel_telemetry import (
    aggregate_funnel_stats,
    append_funnel_event,
    append_funnel_milestones_from_turn,
    persist_client_funnel_events,
    render_funnel_dashboard,
)
from .health_details import build_health_payload
from .telemetry import (
    analytics_rows_from_turn,
    append_analytics,
    record_character_created,
    record_llm_narration_status,
    record_llm_provider_usage,
    record_turn_billing,
)
from .narrator import NarrationContext, Narrator
from .ai.registry import narration_gateway_for
from .ai.stream_frames import StreamReplaceFrame
from .character_delete import delete_all_characters_owned, delete_character_owned
from .privacy_content import privacy_policy_payload
from .schemas import (
    ActionRequest,
    ActionResponse,
    AdminStatsResponse,
    CharacterCreate,
    CharacterSettings,
    CharacterTier,
    CombatCalculatorRequest,
    DeleteGameDataRequest,
    DeleteGameDataResponse,
    FunnelStatsResponse,
    FunnelTelemetryBatchRequest,
    FunnelTelemetryBatchResponse,
    PlaytestFeedbackRequest,
    PlaytestFeedbackResponse,
    TelegramAuthRequest,
    Token,
    StarsInvoiceRequest,
    StarsRefundRequest,
    TopUpRequest,
    UserCreate,
    UserResponse,
)
from .telegram_stars import (
    StarsPaymentError,
    create_stars_invoice_for_user,
    reverse_stars_fulfillment,
    stars_payments_enabled,
)
from .settings import get_settings
from .logging import logger
import secrets
import hashlib

app = FastAPI(title="Solo D&D Engine", version="0.1.0")

from .http_middleware import strip_api_and_v1_prefix

app.middleware("http")(strip_api_and_v1_prefix)
limiter = Limiter(key_func=client_ip_for_rate_limit)
app.state.limiter = limiter


async def _structured_rate_limit_handler(request: Request, exc: RateLimitExceeded) -> JSONResponse:
    return JSONResponse(
        status_code=429,
        content={"error": "rate_limit_exceeded", "detail": exc.detail},
    )


app.add_exception_handler(RateLimitExceeded, _structured_rate_limit_handler)
app.add_middleware(
    CORSMiddleware,
    allow_origins=get_settings().origins,
    allow_credentials=False,
    allow_methods=["GET", "POST", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type", "Idempotency-Key"],
)
_e2e_rng_base = parse_e2e_rng_base()
game = (
    GameEngine(_random_module.Random(_e2e_rng_base))
    if _e2e_rng_base is not None
    else GameEngine()
)
narrator = Narrator()
security = HTTPBearer()
optional_security = HTTPBearer(auto_error=False)

def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()

def verify_password(plain: str, hashed: str) -> bool:
    """Constant-time-ish password check that never raises on a malformed hash.

    Accounts created through Telegram have no password, and bcrypt raises on a
    value that is not a valid hash. Treat any such value as a failed login rather
    than letting it become a 500.
    """
    try:
        return bcrypt.checkpw(plain.encode(), hashed.encode())
    except (ValueError, TypeError):
        return False

def hash_token(token: str) -> str:
    """Hash API token using SHA-256 for secure storage."""
    return hashlib.sha256(token.encode()).hexdigest()

def narration_mock_requested(request: Request | None) -> bool:
    if request is None or not get_settings().load_test_enabled:
        return False
    return request.headers.get("X-Load-Test-Mock", "").strip() == "1"


@app.get("/health")
async def health():
    body, status_code = await build_health_payload()
    if status_code != 200:
        return JSONResponse(status_code=status_code, content=body)
    return body


@app.get("/ready")
async def ready() -> dict:
    """Process is up and the database answers a trivial query."""
    try:
        async with Session() as session:
            await session.execute(text("SELECT 1"))
        return {"status": "ready"}
    except Exception as error:
        logger.exception("Readiness check failed")
        raise HTTPException(503, "Database unavailable") from error

@app.on_event("startup")
async def startup() -> None:
    if get_settings().db_bootstrap == "create_all":
        await init_db()

def require_admin(token: str) -> None:
    """Guard for money-shaped routes. No configured token means no access."""
    expected = get_settings().admin_token
    if not expected or not secrets.compare_digest(token, expected):
        raise HTTPException(403, "Admin token required")

MAX_API_KEYS_PER_USER = 5

# Telegram-only accounts have no password to check, so they must never satisfy a
# password login. bcrypt can never produce this value, so verification always fails.
UNUSABLE_PASSWORD = "!telegram-no-password!"

async def prune_api_keys(session, user_id: int) -> None:
    """Keep only the newest keys so repeated logins cannot grow the table forever."""
    await session.flush()
    keys = (await session.scalars(
        select(ApiKey).where(ApiKey.user_id == user_id).order_by(ApiKey.created_at.desc())
    )).all()
    for stale in keys[MAX_API_KEYS_PER_USER:]:
        await session.delete(stale)


async def get_or_create_telegram_user(session, tg_user: TelegramUser) -> User:
    """Create a Telegram account once; concurrent initData logins must converge on one row."""
    for attempt in range(6):
        existing = await session.scalar(select(User).where(User.telegram_id == tg_user.id))
        if existing is not None:
            return existing

        base = tg_user.display_name
        candidate = base
        for name_attempt in range(5):
            taken = await session.scalar(select(User).where(User.username == candidate))
            if taken is None:
                break
            candidate = f"{base[:26]}_{tg_user.id % 10000}_{name_attempt}"[:32]

        user = User(
            username=candidate,
            hashed_password=UNUSABLE_PASSWORD,
            telegram_id=tg_user.id,
        )
        session.add(user)
        try:
            await session.flush()
            logger.info(f"Telegram user created: {user.username} (tg {tg_user.id})")
            return user
        except IntegrityError as error:
            await session.rollback()
            # Unique telegram_id or username collision from a concurrent login — retry lookup.
            logger.debug(
                "Telegram user insert race for tg %s (attempt %s): %s",
                tg_user.id,
                attempt + 1,
                error.orig if hasattr(error, "orig") else error,
            )
            if attempt == 5:
                break
    existing = await session.scalar(select(User).where(User.telegram_id == tg_user.id))
    if existing is not None:
        return existing
    raise HTTPException(409, "Telegram account setup conflicted; retry sign-in")

async def require_energy(session, user_id: int, tier: str) -> User:
    """Load the stored user and refuse the turn (402) when it cannot be paid for.

    Affordability is checked before resolving so an exhausted player never gets a
    free turn, but the debit itself happens afterwards so a no-op turn (a refused
    rest, an action that changed nothing) is not charged.
    """
    record = await session.get(User, user_id)
    if not record: raise HTTPException(401, "User not found")
    if not economy.can_afford(record.energy_tenths, tier):
        logger.warning(f"Energy exhausted for user {record.username}: {record.energy_tenths} tenths")
        raise HTTPException(402, "Not enough narrator credits for this turn. Top up to continue.")
    return record

async def atomic_debit_energy(
    session,
    user_id: int,
    tier: str,
    detail: str,
    *,
    ledger_ref: str | None = None,
) -> int:
    """Debit one turn with a conditional UPDATE so concurrent turns cannot lose a charge."""
    cost = economy.turn_cost(tier)
    if cost == 0:
        record = await session.get(User, user_id)
        if record is None:
            raise HTTPException(401, "User not found")
        return record.energy_tenths
    if ledger_ref:
        existing = await session.scalar(
            select(EnergyTransaction).where(EnergyTransaction.ledger_ref == ledger_ref)
        )
        if existing is not None:
            record = await session.get(User, user_id)
            if record is None:
                raise HTTPException(401, "User not found")
            return record.energy_tenths
    result = await session.execute(
        update(User)
        .where(User.id == user_id, User.energy_tenths >= cost)
        .values(energy_tenths=User.energy_tenths - cost)
        .returning(User.energy_tenths)
        .execution_options(synchronize_session=False)
    )
    balance = result.scalar_one_or_none()
    if balance is None:
        raise HTTPException(402, "Not enough narrator credits for this turn. Top up to continue.")
    session.add(EnergyTransaction(
        user_id=user_id, amount_tenths=-cost, reason="turn",
        detail=detail[:128], balance_after=balance,
        ledger_ref=ledger_ref,
    ))
    return balance


async def atomic_refund_energy(
    session,
    user_id: int,
    tenths: int,
    detail: str,
    *,
    ledger_ref: str | None = None,
) -> int:
    """Restore credits when paid narration was not delivered (E2b)."""
    if tenths <= 0:
        record = await session.get(User, user_id)
        if record is None:
            raise HTTPException(401, "User not found")
        return record.energy_tenths
    if ledger_ref:
        existing = await session.scalar(
            select(EnergyTransaction).where(EnergyTransaction.ledger_ref == ledger_ref)
        )
        if existing is not None:
            record = await session.get(User, user_id)
            if record is None:
                raise HTTPException(401, "User not found")
            return record.energy_tenths
    result = await session.execute(
        update(User)
        .where(User.id == user_id)
        .values(energy_tenths=User.energy_tenths + tenths)
        .returning(User.energy_tenths)
        .execution_options(synchronize_session=False)
    )
    balance = result.scalar_one_or_none()
    if balance is None:
        raise HTTPException(401, "User not found")
    session.add(EnergyTransaction(
        user_id=user_id,
        amount_tenths=tenths,
        reason="refund",
        detail=detail[:128],
        balance_after=balance,
        ledger_ref=ledger_ref,
    ))
    return balance


async def recover_held_receipt_billing(receipt_key: str) -> ActionResponse | None:
    """Refund a held receipt exactly once after a crash between debit and reconcile."""
    if not receipt_key:
        return None
    async with Session() as session:
        receipt = await session.get(ActionReceipt, receipt_key)
        if receipt is None or receipt.billing_status != BILLING_HELD:
            return None
        debit = await session.scalar(
            select(EnergyTransaction).where(EnergyTransaction.ledger_ref == debit_ledger_ref(receipt_key))
        )
        stored = decode_state(receipt.response)
        refund_tenths = -debit.amount_tenths if debit is not None else 0
        if refund_tenths > 0:
            balance = await atomic_refund_energy(
                session,
                receipt.owner_id,
                refund_tenths,
                f"held-recovery:{receipt_key[:12]}",
                ledger_ref=refund_ledger_ref(receipt_key),
            )
        else:
            account = await session.get(User, receipt.owner_id)
            if account is None:
                return None
            balance = account.energy_tenths
        stored["energy_tenths"] = balance
        stored["energy"] = economy.to_units(balance)
        receipt.response = encode_state(stored)
        receipt.billing_status = BILLING_REFUNDED
        receipt.status = "complete"
        await session.commit()
        return ActionResponse(**stored)


def _engine_unhandled_unknown(result: TurnResult) -> bool:
    """True when the engine emitted only a generic unknown / cannot-resolve stub.

    Prefer structured reason codes when present; fall back to EN/CS stub text for
    older TurnResult payloads that predate the action-outcome envelope.
    """
    if result.state_changed or result.action_rejected:
        return False
    code = (result.resolution or {}).get("reason_code")
    if code in {"unknown_command", "unresolved_action"}:
        return True
    blob = " ".join(result.events).casefold()
    return (
        "does not understand that command yet" in blob
        or "nerozumím tomu příkazu" in blob
        or "that action cannot be resolved here" in blob
        or "tuto akci tady nelze vyhodnotit" in blob
    )


def billing_tier_for_user(stored_tier: str) -> str:
    settings = get_settings()
    from .ai.registry import has_external_paid_narration_provider

    gateway = narration_gateway_for(settings)
    return economy.effective_billing_tier(
        stored_tier,
        has_online_provider=gateway.has_online_providers,
        has_external_paid_provider=has_external_paid_narration_provider(settings),
    )


async def reconcile_narrator_billing(
    *,
    user_id: int,
    stored_tier: str,
    billing_tier: str,
    charged_tenths: int,
    narration_status: str,
    action_detail: str,
    character_id: str,
    state_changed: bool,
    receipt_key: str,
    response: ActionResponse,
    narration_provider: str | None = None,
    narration_model: str | None = None,
) -> None:
    """Refund the commit-time hold when paid narration did not land (D32 / E2b)."""
    refunded = 0
    balance = response.energy_tenths
    if charged_tenths > 0 and narration_status != "narrated":
        async with Session() as session:
            balance = await atomic_refund_energy(
                session,
                user_id,
                charged_tenths,
                f"narration:{narration_status}:{action_detail[:96]}",
                ledger_ref=refund_ledger_ref(receipt_key) if receipt_key else None,
            )
            if receipt_key:
                receipt = await session.get(ActionReceipt, receipt_key)
                if receipt is not None:
                    stored = decode_state(receipt.response)
                    stored["energy_tenths"] = balance
                    stored["energy"] = economy.to_units(balance)
                    stored["narration_status"] = narration_status
                    receipt.response = encode_state(stored)
                    receipt.billing_status = BILLING_REFUNDED
            await session.commit()
            refunded = charged_tenths
    elif charged_tenths > 0 and narration_status == "narrated" and receipt_key:
        async with Session() as session:
            receipt = await session.get(ActionReceipt, receipt_key)
            if receipt is not None:
                receipt.billing_status = BILLING_SETTLED
                await session.commit()
    net_charged = charged_tenths - refunded
    response.energy_tenths = balance
    response.energy = economy.to_units(balance)
    record_turn_billing(
        character_id,
        billing_tier=billing_tier,
        stored_tier=stored_tier,
        state_changed=state_changed,
        narration_status=narration_status,
        energy_charged_tenths=net_charged,
        energy_refunded_tenths=refunded,
        narration_provider=narration_provider,
        narration_model=narration_model,
    )

async def get_user_by_token(credentials: HTTPAuthorizationCredentials = Depends(security)) -> User:
    token = credentials.credentials
    token_hash = hash_token(token)
    async with Session() as session:
        result = await session.execute(select(ApiKey).where(ApiKey.token_hash == token_hash))
        api_key = result.scalar_one_or_none()
        if not api_key: raise HTTPException(401, "Invalid API token")
        result = await session.execute(select(User).where(User.id == api_key.user_id))
        user = result.scalar_one_or_none()
        if not user: raise HTTPException(401, "User not found")
        return user

@app.post("/auth/register", response_model=UserResponse)
@limiter.limit(get_settings().auth_rate_limit)
async def register(request: Request, payload: UserCreate) -> User:
    async with Session() as session:
        result = await session.execute(select(User).where(User.username == payload.username))
        if result.scalar_one_or_none(): 
            logger.warning(f"Registration attempt with existing username: {payload.username}")
            raise HTTPException(400, "Username already exists")
        user = User(username=payload.username, hashed_password=hash_password(payload.password))
        session.add(user)
        await session.commit()
        await session.refresh(user)
        logger.info(f"User registered: {user.username}")
        return user

@app.post("/auth/login", response_model=Token)
@limiter.limit(get_settings().auth_rate_limit)
async def login(request: Request, payload: UserCreate) -> Token:
    async with Session() as session:
        result = await session.execute(select(User).where(User.username == payload.username))
        user = result.scalar_one_or_none()
        if not user or not verify_password(payload.password, user.hashed_password):
            logger.warning(f"Failed login attempt for user: {payload.username}")
            raise HTTPException(401, "Invalid credentials")
        token = secrets.token_urlsafe(32)
        api_key = ApiKey(token_hash=hash_token(token), user_id=user.id)
        session.add(api_key)
        await prune_api_keys(session, user.id)
        await session.commit()
        logger.info(f"User logged in: {user.username}")
        return Token(access_token=token)

def build_character(
    user: User,
    name: str,
    race: str,
    character_class: str,
    abilities: dict[str, int] | None = None,
    settings_payload: dict | None = None,
    *,
    creation: dict | None = None,
) -> CharacterState:
    """Create and validate a character, applying any campaign settings."""
    from .engine.character_creation import CreationChoices, default_creation_choices
    from .engine.ruleset_v1 import validate_mvp_creation

    validate_mvp_creation(race, character_class)
    creation_defaults = default_creation_choices(character_class)
    personality = None
    extra: dict = {}
    if creation:
        personality = CreationChoices(
            background=creation.get("background") or "",
            alignment=creation.get("alignment") or "",
            ideal=creation.get("ideal") or "",
            bond=creation.get("bond") or "",
            flaw=creation.get("flaw") or "",
            backstory=creation.get("backstory") or "",
            fighting_style=creation.get("fighting_style") or creation_defaults.fighting_style,
            expertise_skills=list(creation.get("expertise_skills") or []),
            divine_domain=creation.get("divine_domain") or "life",
        )
        extra = {
            "background": creation.get("background"),
            "class_skills": creation.get("class_skills"),
            "equipment_package": creation.get("equipment_package"),
            "cantrips": creation.get("cantrips"),
            "level_one_spells": creation.get("level_one_spells"),
            "personality": personality,
        }
    character = game.create_character(
        owner_id=user.id,
        name=name,
        race=race,
        character_class=character_class,
        abilities=abilities,
        **extra,
    )
    if settings_payload: game.apply_settings(character, **settings_payload)
    return character

async def persist_character(session, character: CharacterState) -> None:
    session.add(CharacterRecord(id=character.id, owner_id=character.owner_id, payload=encode_character_state(asdict(character))))

@app.get("/characters/presets")
async def list_presets() -> list[dict]:
    # Unauthenticated on purpose: the preset list is static reference data.
    return [{"key": hero.key, "name": hero.name, "race": hero.race, "character_class": hero.character_class, "role": hero.role} for hero in HEROES.values()]

@app.post("/characters/presets/{key}", status_code=201)
async def create_from_preset(
    key: str,
    user: User = Depends(get_user_by_token),
    language: str | None = None,
) -> dict:
    try: hero = get_hero(key)
    except ValueError as error:
        raise HTTPException(404, str(error)) from error
    character = build_character(
        user,
        hero.name,
        hero.race,
        hero.character_class,
        hero.abilities,
        {"language": language} if language else None,
    )
    async with Session() as session:
        await persist_character(session, character)
        record_character_created(session, character.id, character.race, character.character_class)
        await session.commit()
    logger.info(f"Preset character created: {character.name} from {key} by {user.username}")
    return asdict(character)

@app.post("/auth/telegram", response_model=Token)
@limiter.limit(get_settings().auth_rate_limit)
async def telegram_login(request: Request, payload: TelegramAuthRequest) -> Token:
    """Authenticate a Mini App player from Telegram-signed initData.

    This is the only trusted way to claim a Telegram identity: the signature is
    computed with the bot token, so a forged `user.id` cannot be accepted.
    """
    try:
        tg_user = verify_init_data(payload.init_data, get_settings().bot_token)
    except InitDataError as error:
        logger.warning(f"Rejected initData: {error}")
        raise HTTPException(401, f"Invalid Telegram credentials: {error}") from error

    async with Session() as session:
        user = await get_or_create_telegram_user(session, tg_user)
        token = secrets.token_urlsafe(32)
        session.add(ApiKey(token_hash=hash_token(token), user_id=user.id))
        await prune_api_keys(session, user.id)
        await session.commit()
    return Token(access_token=token)


@app.post("/auth/link-telegram", response_model=UserResponse)
@limiter.limit(get_settings().auth_rate_limit)
async def link_telegram_account(
    request: Request,
    payload: TelegramAuthRequest,
    user: User = Depends(get_user_by_token),
) -> User:
    """Attach a verified Telegram identity to an existing password account."""
    try:
        tg_user = verify_init_data(payload.init_data, get_settings().bot_token)
    except InitDataError as error:
        logger.warning(f"Rejected link-telegram initData: {error}")
        raise HTTPException(401, f"Invalid Telegram credentials: {error}") from error

    async with Session() as session:
        db_user = await session.get(User, user.id)
        if db_user is None:
            raise HTTPException(401, "User not found")
        occupied = await session.scalar(select(User).where(User.telegram_id == tg_user.id))
        if occupied is not None and occupied.id != db_user.id:
            raise HTTPException(
                409,
                "This Telegram account is already linked to another player.",
            )
        if db_user.telegram_id is not None and db_user.telegram_id != tg_user.id:
            raise HTTPException(409, "This account already has a different Telegram identity.")
        db_user.telegram_id = tg_user.id
        if not db_user.username or db_user.username.startswith("E2E "):
            db_user.username = tg_user.display_name
        await session.commit()
        await session.refresh(db_user)
        logger.info("Linked Telegram %s to user id %s", tg_user.id, db_user.id)
        return UserResponse(id=db_user.id, username=db_user.username)

@app.post("/characters/daily", status_code=201)
async def create_daily_character(
    request: CharacterCreate,
    user: User = Depends(get_user_by_token),
) -> dict:
    """Create a character seeded with today's daily dungeon seed."""
    from .engine.daily_seed import run_label_for_seed, today_seed

    seed = today_seed()
    try:
        character = build_character(
            user,
            request.name,
            request.race,
            request.character_class,
            request.abilities,
            {
                "difficulty": request.difficulty,
                "tone": request.tone,
                "humor": request.humor,
                "language": request.language,
            },
            creation={
                "background": request.background,
                "class_skills": request.class_skills,
                "equipment_package": request.equipment_package,
                "cantrips": request.cantrips,
                "level_one_spells": request.level_one_spells,
                "alignment": request.alignment,
                "ideal": request.ideal,
                "bond": request.bond,
                "flaw": request.flaw,
                "backstory": request.backstory,
                "fighting_style": request.fighting_style,
                "expertise_skills": request.expertise_skills,
                "divine_domain": request.divine_domain,
            },
        )
    except ValueError as error:
        logger.warning(f"Daily character creation failed for user {user.username}: {error}")
        raise HTTPException(422, str(error)) from error

    character.run_seed = seed
    if request.hardcore_mode:
        character.hardcore_mode = True

    async with Session() as session:
        await persist_character(session, character)
        record_character_created(session, character.id, character.race, character.character_class)
        await session.commit()

    logger.info("Daily character created: %s (seed %s) by %s", character.name, seed, user.username)
    payload = character_api_payload(character)
    payload["run_seed"] = seed
    payload["run_label"] = run_label_for_seed(seed)
    return payload


@app.post("/characters", status_code=201)
async def create_character(request: CharacterCreate, user: User = Depends(get_user_by_token)) -> dict:
    try: 
        character = build_character(
            user,
            request.name,
            request.race,
            request.character_class,
            request.abilities,
            {
                "difficulty": request.difficulty,
                "tone": request.tone,
                "humor": request.humor,
                "language": request.language,
            },
            creation={
                "background": request.background,
                "class_skills": request.class_skills,
                "equipment_package": request.equipment_package,
                "cantrips": request.cantrips,
                "level_one_spells": request.level_one_spells,
                "alignment": request.alignment,
                "ideal": request.ideal,
                "bond": request.bond,
                "flaw": request.flaw,
                "backstory": request.backstory,
                "fighting_style": request.fighting_style,
                "expertise_skills": request.expertise_skills,
                "divine_domain": request.divine_domain,
            },
        )
    except ValueError as error: 
        logger.warning(f"Character creation failed for user {user.username}: {error}")
        raise HTTPException(422, str(error)) from error
    if request.hardcore_mode:
        character.hardcore_mode = True
    if request.run_seed is not None:
        character.run_seed = request.run_seed
    async with Session() as session:
        await persist_character(session, character)
        record_character_created(session, character.id, character.race, character.character_class)
        await session.commit()
    logger.info(f"Character created: {character.name} by user {user.username}")
    return character_api_payload(character)

@app.get("/reference")
async def get_reference() -> dict:
    from .engine.quests import quest_catalog
    from .engine.ruleset_v1 import public_summary as ruleset_summary

    return {
        "ruleset": ruleset_summary(),
        "quests": quest_catalog(),
        "races": reference.race_list(),
        "classes": reference.class_list(),
        "feats": reference.feat_list(),
        "backgrounds": reference.background_list(),
        "character_creation": __import__(
            "app.engine.character_creation", fromlist=["public_creation_reference"]
        ).public_creation_reference(),
        "draconic_ancestry": reference.draconic_ancestry(),
        "locations": [
            {
                "name": location.name,
                "connections": list(location.connections),
                "arrival_beat": location.arrival_beat,
            }
            for location in LOCATIONS.values()
        ],
    }

@app.get("/reference/spells")
async def get_spells() -> list[dict]:
    return tools.spell_library()

@app.post("/tools/combat-calculator")
async def combat_calculator(request: CombatCalculatorRequest) -> dict:
    try: return tools.combat_calculator(request.party_levels, request.monsters)
    except ValueError as error: raise HTTPException(422, str(error)) from error

def _available_narration_tiers() -> list[dict]:
    from .ai.registry import has_external_paid_narration_provider

    settings = get_settings()
    tiers = economy.tier_list()
    if settings.closed_beta_lite_only:
        return [tier for tier in tiers if tier["key"] == "lite"]
    if not has_external_paid_narration_provider(settings):
        return [tier for tier in tiers if tier["key"] == "lite"]
    if settings.llm_provider.lower() != "openrouter" or not settings.openrouter_api_key.strip():
        return [tier for tier in tiers if tier["key"] != "pro"]
    return tiers


@app.get("/economy")
async def get_economy(user: User = Depends(get_user_by_token)) -> dict:
    tier = user.model_tier
    settings = get_settings()
    from .ai.registry import has_external_paid_narration_provider

    if tier != "lite" and (
        settings.closed_beta_lite_only or not has_external_paid_narration_provider(settings)
    ):
        async with Session() as session:
            record = await session.get(User, user.id)
            if record is not None:
                record.model_tier = "lite"
                await session.commit()
                tier = "lite"
    stars_on = stars_payments_enabled(settings)
    return {
        "balance": economy.to_units(user.energy_tenths),
        "balance_tenths": user.energy_tenths,
        "tier": tier,
        "tiers": _available_narration_tiers(),
        "packages": economy.package_list(include_stars=stars_on),
        "stars_payments_enabled": stars_on,
    }

@app.post("/economy/tier")
@limiter.limit(get_settings().economy_tier_rate_limit, key_func=session_or_client_ip_key)
async def set_tier(
    request: Request,
    tier_request: CharacterTier,
    user: User = Depends(get_user_by_token),
) -> dict:
    """Switch the model tier that prices each turn (lite / normal / pro)."""
    if tier_request.tier not in economy.MODEL_TIERS:
        raise HTTPException(422, f"Unknown tier: {tier_request.tier}")
    if tier_request.tier == "pro":
        raise HTTPException(422, "Pro tier is not available in this build.")
    settings = get_settings()
    if settings.closed_beta_lite_only and tier_request.tier != "lite":
        raise HTTPException(
            422,
            "Paid narration tiers are disabled during closed beta; use lite.",
        )
    from .ai.registry import has_external_paid_narration_provider

    if tier_request.tier != "lite" and not has_external_paid_narration_provider(settings):
        raise HTTPException(422, "Paid narration tiers require a configured external provider; use lite.")
    async with Session() as session:
        record = await session.get(User, user.id)
        if not record: raise HTTPException(404, "User not found")
        record.model_tier = tier_request.tier
        await session.commit()
    tier = economy.MODEL_TIERS[tier_request.tier]
    logger.info(f"Tier changed for {user.username}: {tier_request.tier}")
    return {"tier": tier.key, "cost": economy.to_units(tier.cost_tenths), "label": tier.label}

@app.get("/admin/stats", response_model=AdminStatsResponse)
async def admin_stats(x_admin_token: str = Header(default="", alias="X-Admin-Token")) -> AdminStatsResponse:
    """Aggregated product telemetry (admin token required)."""
    require_admin(x_admin_token)
    async with Session() as session:
        return await aggregate_admin_stats(session)


@app.get("/admin/funnel", response_model=FunnelStatsResponse)
async def admin_funnel_stats(x_admin_token: str = Header(default="", alias="X-Admin-Token")) -> FunnelStatsResponse:
    """Onboarding funnel counts and largest drop-off (admin token required)."""
    require_admin(x_admin_token)
    async with Session() as session:
        return await aggregate_funnel_stats(session)


@app.get("/admin/funnel/view")
async def admin_funnel_view(x_admin_token: str = Header(default="", alias="X-Admin-Token")) -> HTMLResponse:
    """Minimal HTML funnel dashboard (admin token required)."""
    require_admin(x_admin_token)
    async with Session() as session:
        stats = await aggregate_funnel_stats(session)
    return HTMLResponse(render_funnel_dashboard(stats))


@app.post("/economy/stars/invoice")
@limiter.limit(get_settings().economy_tier_rate_limit, key_func=session_or_client_ip_key)
async def create_stars_invoice(
    request: Request,
    body: StarsInvoiceRequest,
    user: User = Depends(get_user_by_token),
) -> dict:
    """Create a Telegram Stars invoice link for narrator credits (XTR). Fulfillment is bot-authoritative."""
    if not stars_payments_enabled():
        raise HTTPException(503, "Telegram Stars purchases are not enabled on this deployment.")
    try:
        economy.package_for_stars(body.package)
    except ValueError as error:
        raise HTTPException(404, str(error)) from error
    async with Session() as session:
        record = await session.get(User, user.id)
        if not record:
            raise HTTPException(404, "User not found")
        try:
            invoice = await create_stars_invoice_for_user(session, record, body.package)
        except StarsPaymentError as error:
            raise HTTPException(422, str(error)) from error
    return {
        "invoice_url": invoice.invoice_url,
        "payload": invoice.payload,
        "stars_amount": invoice.stars_amount,
        "package": body.package,
    }


@app.post("/admin/economy/stars/refund")
async def admin_stars_refund(
    body: StarsRefundRequest,
    x_admin_token: str = Header(default="", alias="X-Admin-Token"),
) -> dict:
    """Reverse narrator credits and request Telegram Stars refund (operator, idempotent)."""
    require_admin(x_admin_token)
    result = await reverse_stars_fulfillment(body.telegram_payment_charge_id)
    if result is None:
        raise HTTPException(404, "No paid Stars invoice for that charge id")
    return result


@app.post("/economy/topup")
async def top_up(request: TopUpRequest, user: User = Depends(get_user_by_token), x_admin_token: str = Header(default="")) -> dict:
    """Admin-gated top-up. Real payment providers are not wired here on purpose."""
    require_admin(x_admin_token)
    try: package = economy.package_for(request.package)
    except ValueError as error: raise HTTPException(404, str(error)) from error
    async with Session() as session:
        record = await session.get(User, user.id)
        if not record: raise HTTPException(404, "User not found")
        record.energy_tenths += package.mana_tenths
        session.add(EnergyTransaction(user_id=record.id, amount_tenths=package.mana_tenths, reason="topup", detail=package.key, balance_after=record.energy_tenths))
        await session.commit()
    logger.info(f"Energy top-up for {user.username}: +{economy.to_units(package.mana_tenths)}")
    return {"balance": economy.to_units(record.energy_tenths), "balance_tenths": record.energy_tenths}

@app.get("/characters")
async def list_characters(user: User = Depends(get_user_by_token)) -> list[dict]:
    async with Session() as session:
        records = await session.scalars(
            select(CharacterRecord)
            .where(CharacterRecord.owner_id == user.id)
            .order_by(CharacterRecord.updated_at.desc(), CharacterRecord.id.desc())
        )
        # Same enrichment as GET-by-id — list payloads must include combat_tactics in combat.
        return [
            character_api_payload(load_character_state(decode_character_state(record.payload)))
            for record in records
        ]

@app.get("/characters/{character_id}/events")
async def list_character_events(
    character_id: str,
    user: User = Depends(get_user_by_token),
    limit: int = 100,
) -> list[dict]:
    """Return the recent saved journal for one of the user's characters."""
    if not 1 <= limit <= 200:
        raise HTTPException(422, "Event limit must be between 1 and 200")
    async with Session() as session:
        record = await session.get(CharacterRecord, character_id)
        if not record or record.owner_id != user.id:
            logger.warning(f"Character events not found for user {user.username}: {character_id}")
            raise HTTPException(404, "Character not found")
        rows = (await session.scalars(
            select(EventRecord)
            .where(EventRecord.character_id == character_id)
            .order_by(EventRecord.id.desc())
            .limit(limit)
        )).all()
        return [
            {
                "id": row.id,
                "action": row.action,
                "result": row.result,
                "created_at": row.created_at.isoformat(),
                **({"resolution": row.resolution_json} if row.resolution_json else {}),
            }
            for row in reversed(rows)
        ]

@app.get("/characters/{character_id}")
async def get_character(character_id: str, user: User = Depends(get_user_by_token)) -> dict:
    async with Session() as session:
        record = await session.get(CharacterRecord, character_id)
        # Same response for missing and foreign characters so ownership cannot be probed.
        if not record or record.owner_id != user.id: 
            logger.warning(f"Character not found for user {user.username}: {character_id}")
            raise HTTPException(404, "Character not found")
        character = load_character_state(decode_character_state(record.payload))
        return character_api_payload(character)


@app.delete("/characters/{character_id}")
async def delete_character(
    character_id: str,
    user: User = Depends(get_user_by_token),
) -> dict:
    """Remove one hero save, journal, receipts, and analytics for that character."""
    async with Session() as session:
        removed = await delete_character_owned(
            session,
            character_id=character_id,
            owner_id=user.id,
        )
        if not removed:
            raise HTTPException(404, "Character not found")
        await session.commit()
    logger.info("Deleted character %s for user %s", character_id, user.username)
    return {"deleted": True, "character_id": character_id}


@app.delete("/account/game-data", response_model=DeleteGameDataResponse)
async def delete_all_game_data(
    request: DeleteGameDataRequest,
    user: User = Depends(get_user_by_token),
) -> DeleteGameDataResponse:
    """Delete every hero save on this account (playtest self-service wipe)."""
    if request.confirm.strip() != "DELETE":
        raise HTTPException(422, 'Confirmation must be exactly "DELETE".')
    async with Session() as session:
        removed = await delete_all_characters_owned(session, owner_id=user.id)
        await session.commit()
    logger.info("Deleted %s character(s) for user %s (account game-data wipe)", removed, user.username)
    return DeleteGameDataResponse(deleted_characters=removed)


@app.get("/legal/privacy")
async def legal_privacy() -> dict:
    """Public draft privacy policy (CS + EN) for Mini App and static clients."""
    return privacy_policy_payload()


async def _optional_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(optional_security),
) -> User | None:
    if credentials is None:
        return None
    try:
        return await get_user_by_token(credentials)
    except HTTPException:
        return None


@app.post("/playtest/feedback", response_model=PlaytestFeedbackResponse)
@limiter.limit(get_settings().playtest_feedback_rate_limit)
async def submit_playtest_feedback(
    request: Request,
    body: PlaytestFeedbackRequest,
    user: User | None = Depends(_optional_user),
) -> PlaytestFeedbackResponse:
    """Closed friends playtest — store lightweight feedback in first-party analytics."""
    from urllib.parse import quote

    settings = get_settings()
    issue_url = settings.privacy_contact_url.strip() or "https://github.com/RadaCz/DoupeDraka/issues"
    if not any((body.rating, body.broke, body.fun, body.confusing)):
        raise HTTPException(422, "Provide a rating or at least one note field.")
    metadata = {
        "rating": body.rating,
        "broke": (body.broke or "").strip() or None,
        "fun": (body.fun or "").strip() or None,
        "confusing": (body.confusing or "").strip() or None,
        "locale": (body.locale or "").strip() or None,
        "screen": (body.screen or "").strip() or None,
        "user_id": user.id if user else None,
        "username": user.username if user else None,
    }
    character_id = (body.character_id or "").strip() or None
    if character_id and user:
        async with Session() as session:
            record = await session.get(CharacterRecord, character_id)
            if not record or record.owner_id != user.id:
                character_id = None
    async with Session() as session:
        session.add(
            AnalyticsEvent(
                event_type="playtest_feedback",
                character_id=character_id,
                metadata_json=metadata,
            )
        )
        await session.commit()
    title = quote("[Friends playtest] feedback", safe="")
    body_parts = [p for p in (body.broke, body.confusing, body.fun) if p and p.strip()]
    body_text = quote("\n\n".join(body_parts)[:1500] if body_parts else "See in-app survey.", safe="")
    deep_link = f"{issue_url.rstrip('/')}/new?title={title}&body={body_text}"
    logger.info("Playtest feedback from user=%s rating=%s", user.username if user else "anon", body.rating)
    return PlaytestFeedbackResponse(accepted=True, issue_url=deep_link)


@app.post("/telemetry/funnel", response_model=FunnelTelemetryBatchResponse)
@limiter.limit("120/minute")
async def ingest_funnel_telemetry(
    request: Request,
    body: FunnelTelemetryBatchRequest,
    user: User | None = Depends(_optional_user),
) -> FunnelTelemetryBatchResponse:
    """Batch client funnel beacons (app open, wizard start, session end)."""
    rows = [event.model_dump() for event in body.events]
    async with Session() as session:
        accepted = await persist_client_funnel_events(
            session,
            rows,
            user_id=user.id if user else None,
            username=user.username if user else None,
        )
        if accepted:
            await session.commit()
    return FunnelTelemetryBatchResponse(accepted=accepted)


@app.get("/characters/{character_id}/run-summary")
async def run_summary(
    character_id: str,
    user: User = Depends(get_user_by_token),
) -> dict:
    """Shareable run statistics for one of this user's characters."""
    async with Session() as session:
        record = await session.get(CharacterRecord, character_id)
        if not record or record.owner_id != user.id:
            raise HTTPException(404, "Character not found")
        character = load_character_state(decode_character_state(record.payload))

    run_seed = getattr(character, "run_seed", None)
    run_label = None
    if run_seed is not None:
        from .engine.daily_seed import run_label_for_seed

        try:
            run_label = run_label_for_seed(int(run_seed))
        except (TypeError, ValueError):
            run_label = None

    return {
        "character_id": character.id,
        "character_name": character.name,
        "character_class": character.character_class,
        "character_race": character.race,
        "level": character.level,
        "total_turns": getattr(character, "total_turns", 0),
        "chapter_one_complete": bool(character.quest_flags.get("chapter_one_complete")),
        "hardcore_mode": bool(getattr(character, "hardcore_mode", False)),
        "run_seed": run_seed,
        "run_label": run_label,
        "death_state": character.death_state,
        "location": character.location,
        "gold": character.gold,
        "xp": character.xp,
    }

IDEMPOTENCY_HEADER = "Idempotency-Key"
IDEMPOTENCY_KEY_LIMIT = 64
IDEMPOTENCY_ACTION_FIELD = "_idempotency_action"
MAX_TURN_ATTEMPTS = 3
IDEMPOTENCY_WINDOW = timedelta(hours=24)


def build_narration_context(
    character: CharacterState,
    text: str,
    events: tuple[str, ...],
    history: list[str],
    spell_facts: dict | None = None,
    rest_facts: dict | None = None,
    level_up_facts: dict | None = None,
    resolution: dict | None = None,
) -> NarrationContext:
    """Everything the narrator is allowed to see. Facts come from the engine."""
    target_refs = (resolution or {}).get("target_refs") if isinstance(resolution, dict) else None
    if isinstance(target_refs, str):
        target_refs = (target_refs,)
    from .engine.npc_interactions import NPC_HOME, npc_id_from_action

    resolved_targets = (
        {str(target).casefold() for target in target_refs}
        if isinstance(target_refs, (tuple, list))
        else set()
    )
    npc_id = next(
        (npc for npc in NPC_HOME if npc in resolved_targets),
        None,
    )
    if npc_id is None:
        npc_id = npc_id_from_action(text)
    return NarrationContext(
        text, events, character.location, tuple(history),
        difficulty=character.difficulty, tone=character.tone, humor=character.humor,
        verbose=character.verbose, language=normalize_narration_language(character.narration_language),
        spell_facts=spell_facts,
        rest_facts=rest_facts,
        level_up_facts=level_up_facts,
        defeat_facts=defeat_facts_from_events(events),
        long_term_memory=effective_long_term_memory(character),
        scene_dossier=scene_dossier_for_character(character, npc_id=npc_id),
        scene_kind=infer_scene_kind(
            text, events, in_combat=character.in_combat,
            resolved_talk=(
                (resolution or {}).get("intent_kind") == "talk"
                and npc_id in resolved_targets
                and NPC_HOME.get(npc_id) == character.location
            ),
        ),
        resolution=resolution,
    )


def attach_narration_layers(response: ActionResponse, context: NarrationContext) -> None:
    from .narration_layers import compose_narration_layers

    response.narration_layers = compose_narration_layers(context, response.narration or "")


def record_narration_delivery(character_id: str | None, status: str) -> tuple[str | None, str | None]:
    meta = take_completion_meta()
    provider = meta.provider if meta else None
    model = (meta.model or None) if meta else None
    record_llm_narration_status(character_id, status, provider=provider, model=model)
    if meta:
        record_llm_provider_usage(
            character_id,
            provider=meta.provider,
            model=meta.model,
            narration_status=status,
            delivered_to_player=meta.delivered_to_player or status in ("narrated", "offline", "fallback"),
            latency_ms=meta.latency_ms,
            prompt_tokens=meta.prompt_tokens,
            completion_tokens=meta.completion_tokens,
            total_tokens=meta.total_tokens,
            provider_request_status=meta.provider_request_status,
            fallback_reason=meta.fallback_reason,
        )
    return provider, model


def journal_result(narration: str, events: tuple[str, ...]) -> str:
    """Keep the saved journal complete without changing the action API contract."""
    facts = "\n".join(events)
    return f"{narration}\n\n{facts}" if facts else narration


def _decode_action_receipt_response(stored: dict) -> ActionResponse:
    payload = dict(stored)
    payload.pop(IDEMPOTENCY_ACTION_FIELD, None)
    return ActionResponse(**payload)


def _encode_action_receipt_response(response: ActionResponse, action: str) -> str:
    payload = response.model_dump()
    payload[IDEMPOTENCY_ACTION_FIELD] = action
    return encode_state(payload)


def _assert_receipt_matches_request(
    receipt: ActionReceipt,
    user: User,
    character_id: str,
    action: str,
) -> None:
    if receipt.owner_id != user.id:
        raise HTTPException(409, "Idempotency key belongs to another account")
    if receipt.character_id != character_id:
        raise HTTPException(409, "Idempotency key belongs to another character")
    stored = decode_state(receipt.response)
    bound_action = stored.get(IDEMPOTENCY_ACTION_FIELD)
    if bound_action is not None and bound_action != action:
        raise HTTPException(409, "Idempotency key was used for a different action")


async def replay_receipt(
    key: str,
    user: User,
    character_id: str,
    action: str,
) -> ActionResponse | None:
    """Return the stored response for a repeated key instead of resolving again."""
    async with Session() as session:
        now = utc_now()
        await session.execute(
            ActionReceipt.__table__.delete().where(
                (ActionReceipt.expires_at <= now) | ActionReceipt.expires_at.is_(None)
            )
        )
        await session.commit()
        if not key:
            return None
        receipt = await session.get(ActionReceipt, key)
        if receipt is None:
            return None
        _assert_receipt_matches_request(receipt, user, character_id, action)
        if receipt.billing_status == BILLING_HELD:
            await session.commit()
            recovered = await recover_held_receipt_billing(key)
            if recovered is not None:
                return recovered
        return _decode_action_receipt_response(decode_state(receipt.response))


async def narrate_committed(
    context: NarrationContext,
    event_id: int,
    key: str,
    fallback: str,
    character_id: str | None = None,
    billing_tier: str = "lite",
) -> tuple[str, str, str | None, str | None]:
    """Narrate a turn that is already durable.

    The model only chooses wording, and it runs after the commit, so a slow or
    unreachable provider can neither roll back a decided turn nor hold a
    database transaction open while it thinks.
    """
    try:
        narration, status = await narrator.narrate_detailed(context, billing_tier=billing_tier)
    except Exception:  # a broken model must never cost the player their turn
        logger.exception(f"Narration failed for event {event_id}; keeping fallback prose")
        provider, model = record_narration_delivery(character_id, "fallback")
        return fallback, "fallback", provider, model
    if not narration.strip():
        provider, model = record_narration_delivery(character_id, "fallback")
        return fallback, "fallback", provider, model
    provider, model = record_narration_delivery(character_id, status)
    if status not in ("narrated", "offline"):
        return fallback, "fallback", provider, model
    from .narration_prose_guard import maybe_record_prose_language_mismatch

    from .narration_prose_guard import coerce_narration_prose

    narration = coerce_narration_prose(context, narration)
    maybe_record_prose_language_mismatch(context.language, narration, character_id)
    async with Session() as session:
        row = await session.get(EventRecord, event_id)
        if row is not None:
            row.result = journal_result(narration, context.events)
        if key:
            receipt = await session.get(ActionReceipt, key)
            if receipt is not None:
                stored = decode_state(receipt.response)
                stored["narration"] = narration
                stored["narration_status"] = status
                receipt.response = encode_state(stored)
                receipt.status = "complete"
        await session.commit()
    return narration, status, provider, model


@app.patch("/characters/{character_id}/settings")
async def update_settings(character_id: str, request: CharacterSettings, user: User = Depends(get_user_by_token)) -> dict:
    async with Session() as session:
        record = await session.get(CharacterRecord, character_id)
        if not record or record.owner_id != user.id:
            raise HTTPException(404, "Character not found")
        base_version = record.version
        character = load_character_state(decode_character_state(record.payload))
        try: game.apply_settings(character, **request.model_dump(exclude_none=True))
        except ValueError as error: raise HTTPException(422, str(error)) from error
        # Settings are state too: a turn that read the old payload must not put
        # the old settings back, so this write takes the same version fence.
        updated = await session.execute(
            update(CharacterRecord)
            .where(
                CharacterRecord.id == character_id,
                CharacterRecord.owner_id == user.id,
                CharacterRecord.version == base_version,
            )
            .values(
                payload=encode_character_state(asdict(character)),
                version=base_version + 1,
                updated_at=utc_now(),
            )
            .execution_options(synchronize_session=False)
        )
        if updated.rowcount != 1:
            await session.rollback()
            logger.warning(f"Settings conflict on character {character_id} at v{base_version}")
            raise HTTPException(409, "Character changed while saving settings; retry")
        await session.commit()
    logger.info(f"Settings updated for character {character_id}")
    # Must match GET/action enrichment — raw asdict omits combat_tactics and ScenePackage,
    # and clients apply this payload via updateCharacter (would blank the tactics strip).
    return character_api_payload(character)

@app.post("/characters/{character_id}/actions", response_model=ActionResponse)
@limiter.limit(get_settings().action_rate_limit, key_func=session_or_client_ip_key)
async def action(
    request: Request,
    character_id: str,
    payload: ActionRequest,
    user: User = Depends(get_user_by_token),
    idempotency_key: str = Header(default="", alias=IDEMPOTENCY_HEADER),
) -> ActionResponse:
    (
        response,
        context,
        event_id,
        key,
        replayed,
        charged_tenths,
        billing_tier,
        stored_tier,
        state_changed,
    ) = await commit_action_turn(character_id, payload, user, idempotency_key)
    if replayed:
        logger.info(f"Replayed committed turn for character {character_id}")
        return response
    assert context is not None
    if narration_mock_requested(request):
        response.narration_status = "fallback"
        delivery_provider, delivery_model = None, None
    elif event_id is not None:
        response.narration, response.narration_status, delivery_provider, delivery_model = await narrate_committed(
            context,
            event_id,
            key,
            response.narration,
            character_id=character_id,
            billing_tier=billing_tier,
        )
    else:
        response.narration_status = "fallback"
        delivery_provider, delivery_model = None, None
    attach_narration_layers(response, context)
    await reconcile_narrator_billing(
        user_id=user.id,
        stored_tier=stored_tier,
        billing_tier=billing_tier,
        charged_tenths=charged_tenths,
        narration_status=response.narration_status,
        action_detail=payload.action.strip(),
        character_id=character_id,
        state_changed=state_changed,
        receipt_key=key,
        response=response,
        narration_provider=delivery_provider,
        narration_model=delivery_model,
    )
    logger.info(f"Action processed for character {character_id}: {payload.action.strip()[:50]}")
    return response


def sse_message(event: str, payload: dict) -> str:
    return f"event: {event}\ndata: {json.dumps(payload, ensure_ascii=False, separators=(',', ':'))}\n\n"


def _client_narration_prose(context: NarrationContext, prose: str) -> str:
    """Validate/coerce narration before any SSE payload reaches the client."""
    from .narration_prose_guard import coerce_narration_prose

    return coerce_narration_prose(context, prose)


@app.post("/characters/{character_id}/actions/stream")
@limiter.limit(get_settings().action_rate_limit, key_func=session_or_client_ip_key)
async def action_stream(
    request: Request,
    character_id: str,
    payload: ActionRequest,
    user: User = Depends(get_user_by_token),
    idempotency_key: str = Header(default="", alias=IDEMPOTENCY_HEADER),
) -> StreamingResponse:
    (
        response,
        context,
        event_id,
        key,
        replayed,
        charged_tenths,
        billing_tier,
        stored_tier,
        state_changed,
    ) = await commit_action_turn(character_id, payload, user, idempotency_key)

    async def events():
        yield sse_message("turn", response.model_dump())
        if replayed:
            yield sse_message(
                "complete",
                {"narration": response.narration, "narration_status": response.narration_status},
            )
            return

        assert context is not None
        chunks: list[str] = []
        stream_live_deltas = normalize_narration_language(context.language) != "cs"
        mock = narration_mock_requested(request)
        from .ai.registry import has_external_paid_narration_provider

        status = "fallback" if mock else (
            "offline" if billing_tier == "lite" else (
                "narrated" if has_external_paid_narration_provider(get_settings()) else "fallback"
            )
        )
        narration = response.narration
        delivery_provider: str | None = None
        delivery_model: str | None = None
        billing_settled = False

        async def finalize_turn() -> None:
            nonlocal billing_settled, narration, status, delivery_provider, delivery_model
            if billing_settled:
                return
            billing_settled = True
            from .narration_prose_guard import coerce_narration_prose

            narration = coerce_narration_prose(context, narration)
            response.narration = narration
            response.narration_status = status
            async with Session() as session:
                row = await session.get(EventRecord, event_id)
                if row is not None:
                    row.result = journal_result(narration, context.events)
                if key:
                    receipt = await session.get(ActionReceipt, key)
                    if receipt is not None:
                        receipt.response = encode_state(response.model_dump())
                        receipt.status = "complete"
                await session.commit()
            from .narration_prose_guard import maybe_record_prose_language_mismatch

            maybe_record_prose_language_mismatch(context.language, narration, character_id)
            delivery_provider, delivery_model = record_narration_delivery(character_id, status)
            await reconcile_narrator_billing(
                user_id=user.id,
                stored_tier=stored_tier,
                billing_tier=billing_tier,
                charged_tenths=charged_tenths,
                narration_status=status,
                action_detail=payload.action.strip(),
                character_id=character_id,
                state_changed=state_changed,
                receipt_key=key,
                response=response,
                narration_provider=delivery_provider,
                narration_model=delivery_model,
            )

        if event_id is None:
            await finalize_turn()
            yield sse_message(
                "complete",
                {
                    "narration": response.narration,
                    "narration_status": response.narration_status,
                    "energy_tenths": response.energy_tenths,
                    "energy": response.energy,
                },
            )
            return

        try:
            if mock:
                narration = response.narration
            else:
                async for chunk in narrator.stream(context, billing_tier=billing_tier):
                    if isinstance(chunk, StreamReplaceFrame):
                        chunks.clear()
                        safe = _client_narration_prose(context, chunk.narration)
                        chunks.append(safe)
                        status = "fallback"
                        if stream_live_deltas:
                            yield sse_message("replace", {"narration": safe})
                    elif chunk:
                        chunks.append(chunk)
                        if stream_live_deltas:
                            yield sse_message("delta", {"text": chunk})
                narration = _client_narration_prose(context, "".join(chunks).strip())
            if not narration:
                status = "fallback"
                narration = _client_narration_prose(context, response.narration)
                if stream_live_deltas:
                    yield sse_message("replace", {"narration": narration})
        except asyncio.CancelledError:
            logger.info("Client disconnected during narration stream for event %s", event_id)
            status = "fallback"
            narration = response.narration
            await finalize_turn()
            raise
        except Exception:
            logger.exception(f"Streaming narration failed for event {event_id}; using offline fallback")
            status = "fallback"
            narration = _client_narration_prose(context, Narrator.narrate_offline(context))
            if stream_live_deltas:
                yield sse_message("replace", {"narration": narration})

        await finalize_turn()
        yield sse_message(
            "complete",
            {
                "narration": narration,
                "narration_status": status,
                "energy_tenths": response.energy_tenths,
                "energy": response.energy,
            },
        )

    return StreamingResponse(
        events(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache, no-transform",
            "X-Accel-Buffering": "no",
            "Connection": "keep-alive",
        },
    )


async def commit_action_turn(
    character_id: str,
    payload: ActionRequest,
    user: User,
    idempotency_key: str,
) -> tuple[ActionResponse, NarrationContext | None, int | None, str, bool, int, str, str, bool]:
    """Resolve and persist the engine turn under the version fence.

    Order matters and is the whole point of this route:
      1. read the character and the version it was read at
      2. let the engine decide the outcome (pure, no I/O)
      3. claim the row with a version-guarded UPDATE - a concurrent turn that
         already moved the version makes rowcount 0, so this attempt writes
         nothing, charges nothing, and retries
      4. write state, ledger entry, event and idempotency receipt in ONE commit
      5. return the committed turn; narration happens after the commit
    """
    text = payload.action.strip()
    if not text:
        logger.warning(f"Empty action for character {character_id}")
        raise HTTPException(400, "Action cannot be empty")
    key = idempotency_key.strip()[:IDEMPOTENCY_KEY_LIMIT]

    billing_tier = billing_tier_for_user(user.model_tier)
    stored_tier = user.model_tier

    replayed = await replay_receipt(key, user, character_id, text)
    if replayed is not None:
        return replayed, None, None, key, True, 0, billing_tier, stored_tier, False

    for _ in range(MAX_TURN_ATTEMPTS):
        async with Session() as session:
            record = await session.get(CharacterRecord, character_id)
            # Same response for missing and foreign characters so ownership cannot be probed.
            if not record or record.owner_id != user.id:
                logger.warning(f"Character not found for user {user.username}: {character_id}")
                raise HTTPException(404, "Character not found")
            base_version = record.version
            character = load_character_state(decode_character_state(record.payload))
            if character.hp <= 0:
                logger.warning(f"Action attempted by dead character {character_id}")
                raise HTTPException(409, "Character has fallen and can no longer act")
            history = (await session.scalars(
                select(EventRecord)
                .where(
                    EventRecord.character_id == character_id,
                    EventRecord.id > character.journal_archived_through_event_id,
                )
                .order_by(EventRecord.id.desc())
                .limit(5)
            )).all()
            short_term_beats = narration_beats_from_journal(
                [row.result or "" for row in reversed(history)]
            )

            turn_location = character.location
            was_in_combat = character.in_combat
            if character.combatant and not character.in_combat:
                character.combatant = None
            active_monster = MonsterState(**character.combatant) if character.combatant else None
            from app.director.interpret import interpret_player_text

            language = normalize_narration_language(character.narration_language)
            interpreted = await interpret_player_text(
                text,
                character,
                narration_tier=billing_tier,
                settings=get_settings(),
                language=language,
            )
            def _proposal_resolution_fields() -> dict:
                proposal = interpreted.proposal
                if proposal is None:
                    return {"dm_interpretation": interpreted.kind}
                fields: dict = {"dm_interpretation": interpreted.kind}
                if proposal.approach:
                    fields["approach"] = proposal.approach
                if proposal.interaction_id:
                    fields["interaction_id"] = proposal.interaction_id
                if proposal.item_reference:
                    fields["item_reference"] = proposal.item_reference
                if proposal.target_refs:
                    fields["target_refs"] = list(proposal.target_refs)
                if proposal.ability:
                    fields["ability"] = proposal.ability
                return fields

            engine_resolved_turn = False
            if interpreted.kind in ("clarification", "unsupported"):
                from app.engine.action_outcome import (
                    STATUS_CLARIFICATION,
                    STATUS_REJECTED,
                    attach_action_outcome,
                )

                result = TurnResult(
                    text,
                    [interpreted.player_message],
                    False,
                    action_rejected=True,
                    costs_adventure_mana=False,
                    resolution={
                        **_proposal_resolution_fields(),
                        "status": (
                            STATUS_CLARIFICATION
                            if interpreted.kind == "clarification"
                            else STATUS_REJECTED
                        ),
                        "reason_code": (
                            "needs_clarification"
                            if interpreted.kind == "clarification"
                            else "unsupported_intent"
                        ),
                        "player_message": interpreted.player_message,
                        "intent_kind": interpreted.kind,
                    },
                )
                result = attach_action_outcome(result)
                monster = active_monster
            else:
                e2e_identity = (
                    build_e2e_rng_identity(user.telegram_id, character.name)
                    if _e2e_rng_base is not None
                    else None
                )
                bind_engine_rng(character, game, _e2e_rng_base, e2e_identity)
                if interpreted.kind == "normalized":
                    action_for_engine = interpreted.action_text
                else:
                    action_for_engine = text
                result, monster = game.resolve_action(character, action_for_engine, active_monster)
                engine_resolved_turn = True
                if interpreted.kind == "narrative" and _engine_unhandled_unknown(result):
                    from app.engine.action_outcome import STATUS_NARRATIVE_ONLY, attach_action_outcome

                    result = TurnResult(
                        text,
                        [interpreted.player_message],
                        False,
                        costs_adventure_mana=False,
                        action_rejected=False,
                        resolution={
                            **_proposal_resolution_fields(),
                            "status": STATUS_NARRATIVE_ONLY,
                            "reason_code": "narrative_only",
                            "player_message": interpreted.player_message,
                            "intent_kind": "narrative",
                        },
                    )
                    result = attach_action_outcome(result)
                    engine_resolved_turn = False
                elif interpreted.kind == "normalized":
                    # Preserve open-intent metadata beside engine beats / skill facts.
                    from app.engine.action_outcome import attach_action_outcome

                    merged = dict(result.resolution or {})
                    merged.update(_proposal_resolution_fields())
                    result.resolution = merged
                    result = attach_action_outcome(result)
            if not engine_resolved_turn:
                result = game._finalize_turn_result(result, character=character, monster=monster)
            bill_narration = narration_charge_applies(
                billing_tier=billing_tier,
                state_changed=result.state_changed,
            )
            if bill_narration:
                account = await require_energy(session, user.id, billing_tier)
            else:
                account = await session.get(User, user.id)
            if account is None:
                raise HTTPException(401, "User not found")
            character.combatant = asdict(monster) if monster else None
            context = build_narration_context(
                character, text, tuple(result.events), list(short_term_beats),
                result.spell_facts or None,
                result.rest_facts or None,
                result.level_up_facts or None,
                resolution=result.resolution or None,
            )

            fallback = Narrator.narrate_offline(context)
            resolution_payload = result.resolution if result.resolution else {}
            event_id = None
            if not result.action_rejected:
                event = EventRecord(
                    character_id=character_id,
                    action=text,
                    result=journal_result(fallback, context.events),
                    resolution_json=resolution_payload,
                )
                session.add(event)
                await session.flush()
                event_id = event.id
                character.turn_count += 1
                from app.campaign_facts import stamp_campaign_fact_provenance

                stamp_campaign_fact_provenance(character, event_id)
                character = await maybe_archive_journal(session, character_id, character)
                capture_engine_rng(character, game)
            claimed = await session.execute(
                update(CharacterRecord)
                .where(
                    CharacterRecord.id == character_id,
                    CharacterRecord.owner_id == user.id,
                    CharacterRecord.version == base_version,
                )
                .values(
                    payload=encode_character_state(asdict(character)),
                    version=base_version + 1,
                    updated_at=utc_now(),
                )
                .execution_options(synchronize_session=False)
            )
            if claimed.rowcount != 1:
                # Another turn moved this character first; rollback also clears any
                # event/fact writes from this attempt so no orphan provenance survives.
                await session.rollback()
                logger.warning(f"Version conflict on character {character_id} at v{base_version}; retrying")
                replayed = await replay_receipt(key, user, character_id, text)
                if replayed is not None:
                    return replayed, None, None, key, True, 0, billing_tier, stored_tier, False
                await asyncio.sleep(0)
                continue

            charged_tenths = 0
            try:
                if bill_narration and economy.turn_cost(billing_tier) > 0:
                    balance = await atomic_debit_energy(
                        session,
                        user.id,
                        billing_tier,
                        text,
                        ledger_ref=debit_ledger_ref(key) if key else None,
                    )
                    charged_tenths = economy.turn_cost(billing_tier)
                else:
                    balance = account.energy_tenths
            except HTTPException:
                await session.rollback()
                raise
            record.payload = encode_character_state(asdict(character))
            append_analytics(
                session,
                analytics_rows_from_turn(
                    character_id,
                    result,
                    location=turn_location,
                    monster_name=active_monster.name if active_monster else None,
                ),
            )
            if not result.action_rejected:
                await append_funnel_milestones_from_turn(
                    session,
                    character_id,
                    result,
                    was_in_combat=was_in_combat,
                    now_in_combat=character.in_combat,
                    character_hp=character.hp,
                    location=turn_location,
                )

            response = ActionResponse(
                events=result.events, narration=fallback, character=character_api_payload(character),
                journal_event_id=event_id,
                energy_tenths=balance, energy=economy.to_units(balance), tier=stored_tier,
                narration_status="fallback",
                spell_facts=result.spell_facts or None,
                rest_facts=result.rest_facts or None,
                level_up_facts=result.level_up_facts or None,
                class_facts=result.class_facts or None,
                resolution=result.resolution or None,
                action_rejected=bool(result.action_rejected),
            )
            attach_narration_layers(response, context)
            # The receipt is written in the same commit as the turn, so a retry
            # arriving a millisecond later finds the turn and cannot repeat it.
            if key:
                receipt_created_at = utc_now()
                session.add(ActionReceipt(
                    key=key, owner_id=user.id, character_id=character_id,
                    status="committed",
                    response=_encode_action_receipt_response(response, text),
                    created_at=receipt_created_at,
                    expires_at=receipt_created_at + IDEMPOTENCY_WINDOW,
                    billing_status=BILLING_HELD if charged_tenths > 0 else BILLING_NONE,
                ))
            try:
                await session.commit()
            except IntegrityError:
                await session.rollback()
                logger.warning(f"Idempotency receipt race for key {key[:8]}…")
                replayed = await replay_receipt(key, user, character_id, text)
                if replayed is not None:
                    return replayed, None, None, key, True, 0, billing_tier, stored_tier, False
                raise HTTPException(409, "Concurrent idempotency conflict; retry") from None

        return (
            response,
            context,
            event_id,
            key,
            False,
            charged_tenths,
            billing_tier,
            stored_tier,
            result.state_changed,
        )

    raise HTTPException(409, "Character state changed during the turn; retry")

E2E_TEST_BOT_TOKEN = "123456:e2e-test-token"


def e2e_hooks_enabled() -> bool:
    """Explicit opt-in + dedicated test bot token; never on in production."""
    settings = get_settings()
    if settings.app_environment.strip().casefold() == "production":
        return False
    if not settings.e2e_hooks_enabled:
        return False
    return settings.bot_token == E2E_TEST_BOT_TOKEN


def e2e_echo_fight_hp_floor(character) -> None:
    """E2E-only: GH marathon can leave the hero hurt — fair HP for Echo fight UI, no spell grants."""
    character.max_hp = max(int(character.max_hp or 1), int(character.hp or 1))
    character.hp = character.max_hp


@app.post("/characters/{character_id}/__e2e/bandit-ledger-evidence")
async def e2e_seed_bandit_ledger_evidence(
    character_id: str,
    user: User = Depends(get_user_by_token),
) -> dict:
    """Deterministic E2E setup: bandit evidence flag + Shrine goods ledger (no RNG)."""
    if not e2e_hooks_enabled():
        raise HTTPException(404, "Not found")
    from app.engine.economy_balance import healing_potion_price_gp
    from app.engine.nib_ledger_bargain import FLAG_NIB_LEDGER_DISCOUNT_AVAILABLE
    from app.engine.skill_challenges import FLAG_EVIDENCE

    async with Session() as session:
        record = await session.get(CharacterRecord, character_id)
        if not record or record.owner_id != user.id:
            raise HTTPException(404, "Character not found")
        character = load_character_state(decode_character_state(record.payload))
        # Idempotent seed already applied (or a loser of a concurrent race that
        # re-reads after the winner committed) must 409 — not a second 200.
        if character.quest_flags.get(FLAG_EVIDENCE):
            raise HTTPException(409, "Character changed while updating; retry")
        character.quest_flags[FLAG_EVIDENCE] = True
        if not any("shrine goods ledger" in item.casefold() for item in character.inventory):
            character.inventory.append("Shrine goods ledger")
        preview_flags = dict(character.quest_flags)
        preview_flags[FLAG_NIB_LEDGER_DISCOUNT_AVAILABLE] = True
        shop_budget_gp = healing_potion_price_gp(preview_flags)
        if character.gold < shop_budget_gp:
            character.gold = shop_budget_gp
        claimed = await session.execute(
            update(CharacterRecord)
            .where(
                CharacterRecord.id == character_id,
                CharacterRecord.owner_id == user.id,
                CharacterRecord.version == record.version,
            )
            .values(
                payload=encode_character_state(asdict(character)),
                version=record.version + 1,
                updated_at=utc_now(),
            )
        )
        if claimed.rowcount != 1:
            raise HTTPException(409, "Character changed while updating; retry")
        await session.commit()
        return character_api_payload(character)


@app.post("/characters/{character_id}/__e2e/cellar-goblin-combat")
async def e2e_cellar_goblin_combat(
    character_id: str,
    user: User = Depends(get_user_by_token),
) -> dict:
    """Deterministic E2E combat: Whispering Cellar goblin, player turn, action free."""
    if not e2e_hooks_enabled():
        raise HTTPException(404, "Not found")
    from app.engine.class_features import mark_player_turn_start
    from app.engine.combat_positioning import MELEE_REACH_FT
    from app.engine.encounters import build_monster

    async with Session() as session:
        record = await session.get(CharacterRecord, character_id)
        if not record or record.owner_id != user.id:
            raise HTTPException(404, "Character not found")
        character = load_character_state(decode_character_state(record.payload))
        if character.character_class == "rogue" and character.level < 2:
            character.level = 2
            character.max_hp = (character.max_hp or 10) + 7
            character.hp = character.max_hp
        character.location = "The Whispering Cellar"
        character.in_combat = False
        character.combatant = None
        character.combat_reaction_pending = {}
        monster = build_monster(character.difficulty, "goblin")
        character.in_combat = True
        character.combat_round = 1
        character.combat_turn = "player"
        character.combat_flags = {
            "action_used": False,
            "bonus_action_used": False,
            "reaction_used": False,
        }
        character.combat_distance_ft = MELEE_REACH_FT
        character.combat_movement_remaining_ft = character.speed
        mark_player_turn_start(character)
        character.combatant = asdict(monster)
        claimed = await session.execute(
            update(CharacterRecord)
            .where(
                CharacterRecord.id == character_id,
                CharacterRecord.owner_id == user.id,
                CharacterRecord.version == record.version,
            )
            .values(
                payload=encode_character_state(asdict(character)),
                version=record.version + 1,
                updated_at=utc_now(),
            ),
        )
        if claimed.rowcount != 1:
            raise HTTPException(409, "Character changed while updating; retry")
        await append_funnel_event(
            session,
            "first_combat_entered",
            character_id=character_id,
            metadata={"location": character.location, "source": "e2e_hook"},
        )
        await session.commit()
        return character_api_payload(character)


@app.post("/characters/{character_id}/__e2e/fallen")
async def e2e_force_fallen(character_id: str, user: User = Depends(get_user_by_token)) -> dict:
    """Set hp to 0 so browser tests can exercise revive without simulating combat death."""
    if not e2e_hooks_enabled():
        raise HTTPException(404, "Not found")
    async with Session() as session:
        record = await session.get(CharacterRecord, character_id)
        if not record or record.owner_id != user.id:
            raise HTTPException(404, "Character not found")
        character = load_character_state(decode_character_state(record.payload))
        character.hp = 0
        character.in_combat = False
        character.combatant = None
        character.death_state = "fallen"
        claimed = await session.execute(update(CharacterRecord).where(
            CharacterRecord.id == character_id,
            CharacterRecord.owner_id == user.id,
            CharacterRecord.version == record.version,
        ).values(payload=encode_character_state(asdict(character)), version=record.version + 1, updated_at=utc_now()))
        if claimed.rowcount != 1:
            raise HTTPException(409, "Character changed while updating; retry")
        await append_funnel_event(
            session,
            "first_death_or_failure",
            character_id=character_id,
            metadata={"source": "e2e_hook", "death_state": character.death_state},
        )
        await session.commit()
        return {"character": asdict(character)}


@app.post("/characters/{character_id}/__e2e/white-shards")
async def e2e_place_five_white_shards(
    character_id: str,
    user: User = Depends(get_user_by_token),
) -> dict:
    """Test-only pack: five White shards so the fuse verb can be typed.

    Does not grant a Green shard, does not touch the Echo shard, and does not
    run during a normal chapter.
    """
    if not e2e_hooks_enabled():
        raise HTTPException(404, "Not found")
    from app.engine.equipment import WHITE_SHARD_LABEL, add_carried_item

    async with Session() as session:
        record = await session.get(CharacterRecord, character_id)
        if not record or record.owner_id != user.id:
            raise HTTPException(404, "Character not found")
        character = load_character_state(decode_character_state(record.payload))
        have = sum(
            1 for item in character.inventory if str(item).casefold().strip() == WHITE_SHARD_LABEL.casefold()
        )
        for _ in range(max(0, 5 - have)):
            add_carried_item(character, WHITE_SHARD_LABEL)
        claimed = await session.execute(
            update(CharacterRecord)
            .where(
                CharacterRecord.id == character_id,
                CharacterRecord.owner_id == user.id,
                CharacterRecord.version == record.version,
            )
            .values(
                payload=encode_character_state(asdict(character)),
                version=record.version + 1,
                updated_at=utc_now(),
            )
        )
        if claimed.rowcount != 1:
            raise HTTPException(409, "Character changed while updating; retry")
        await session.commit()
        return character_api_payload(character)


@app.post("/characters/{character_id}/__e2e/green-crafted")
async def e2e_place_green_crafted_longsword(
    character_id: str,
    user: User = Depends(get_user_by_token),
) -> dict:
    """Test-only: one green-crafted longsword and one Green shard to pay an imbue.

    The player still types the imbue. This is not a chapter find. It does not
    grant spark residue, does not touch the Echo shard, and does not supply
    the five green shards a catalog fuse needs.
    """
    if not e2e_hooks_enabled():
        raise HTTPException(404, "Not found")
    from app.engine.equipment import GREEN_SHARD_LABEL, add_carried_item

    label = "longsword"

    async with Session() as session:
        record = await session.get(CharacterRecord, character_id)
        if not record or record.owner_id != user.id:
            raise HTTPException(404, "Character not found")
        character = load_character_state(decode_character_state(record.payload))
        crafted = any(
            str(entry.get("name", "")).casefold().strip() == label and entry.get("crafted_from_green")
            for entry in character.item_instances
        )
        if not crafted and not any(str(item).casefold().strip() == label for item in character.inventory):
            add_carried_item(character, label)
        greens = sum(
            1 for item in character.inventory if str(item).casefold().strip() == GREEN_SHARD_LABEL.casefold()
        )
        if greens == 0:
            add_carried_item(character, GREEN_SHARD_LABEL)
        if not any(
            str(entry.get("name", "")).casefold().strip() == label and entry.get("crafted_from_green")
            for entry in character.item_instances
        ):
            for entry in reversed(character.item_instances):
                if str(entry.get("name", "")).casefold().strip() != label:
                    continue
                if entry.get("crafted_from_green"):
                    continue
                entry["crafted_from_green"] = True
                break
        claimed = await session.execute(
            update(CharacterRecord)
            .where(
                CharacterRecord.id == character_id,
                CharacterRecord.owner_id == user.id,
                CharacterRecord.version == record.version,
            )
            .values(
                payload=encode_character_state(asdict(character)),
                version=record.version + 1,
                updated_at=utc_now(),
            )
        )
        if claimed.rowcount != 1:
            raise HTTPException(409, "Character changed while updating; retry")
        await session.commit()
        return character_api_payload(character)


_CH1_NATURAL_CLOSURE_CLASSES = frozenset({"fighter", "rogue", "cleric", "wizard"})


def _e2e_apply_natural_chapter_closure(
    character: CharacterState,
    *,
    character_class: str,
    seed: int,
) -> CharacterState:
    """Engine-played Chapter One closure — campaign bridge, not post-coda flag inject."""
    from tests.chapter_one_natural_helpers import run_natural_chapter_closure

    _, hero = run_natural_chapter_closure(character_class, seed)
    merged = asdict(hero)
    merged["id"] = character.id
    merged["owner_id"] = character.owner_id
    merged["name"] = character.name
    if character.narration_language:
        merged["narration_language"] = character.narration_language
    flags = dict(merged.get("quest_flags") or {})
    flags["e2e_natural_chapter_closure"] = True
    merged["quest_flags"] = flags
    return load_character_state(merged)


@app.post("/characters/{character_id}/__e2e/chapter-one-natural-closure")
async def e2e_chapter_one_natural_closure(
    character_id: str,
    character_class: str = Query(default="rogue"),
    seed: int = Query(default=2, ge=0, le=99),
    user: User = Depends(get_user_by_token),
) -> dict:
    """E2E: playable engine Chapter One closure at shrine — Green Hand campaign entry without post-coda seed."""
    if not e2e_hooks_enabled():
        raise HTTPException(404, "Not found")
    if character_class not in _CH1_NATURAL_CLOSURE_CLASSES:
        raise HTTPException(422, "character_class must be fighter, rogue, cleric, or wizard")

    async with Session() as session:
        record = await session.get(CharacterRecord, character_id)
        if not record or record.owner_id != user.id:
            raise HTTPException(404, "Character not found")
        character = load_character_state(decode_character_state(record.payload))
        if character.quest_flags.get("e2e_natural_chapter_closure"):
            raise HTTPException(409, "Character changed while updating; retry")
        character = _e2e_apply_natural_chapter_closure(
            character,
            character_class=character_class,
            seed=seed,
        )
        claimed = await session.execute(
            update(CharacterRecord)
            .where(
                CharacterRecord.id == character_id,
                CharacterRecord.owner_id == user.id,
                CharacterRecord.version == record.version,
            )
            .values(
                payload=encode_character_state(asdict(character)),
                version=record.version + 1,
                updated_at=utc_now(),
            )
        )
        if claimed.rowcount != 1:
            raise HTTPException(409, "Character changed while updating; retry")
        await session.commit()
        return character_api_payload(character)


@app.post("/characters/{character_id}/__e2e/green-hand-post-coda")
async def e2e_seed_green_hand_post_coda(
    character_id: str,
    user: User = Depends(get_user_by_token),
) -> dict:
    """Deterministic E2E: Chapter One coda done at shrine — ready for Green Hand UI playpass."""
    if not e2e_hooks_enabled():
        raise HTTPException(404, "Not found")
    from app.engine.srd_chapter_one_facts import FLAG_MC_HELPED_BANDIT

    async with Session() as session:
        record = await session.get(CharacterRecord, character_id)
        if not record or record.owner_id != user.id:
            raise HTTPException(404, "Character not found")
        character = load_character_state(decode_character_state(record.payload))
        # Idempotent: already seeded (or concurrent winner) must 409 — not a second 200.
        if character.quest_flags.get("caldus_warden_victory_reported") and character.quest_flags.get(
            "chapter_one_complete"
        ):
            raise HTTPException(409, "Character changed while updating; retry")
        character.level = max(int(character.level or 1), 3)
        character.hp = max(int(character.hp or 1), 20)
        character.max_hp = max(int(character.max_hp or 1), character.hp)
        character.gold = max(int(character.gold or 0), 80)
        character.location = "The Shrine of the Forgotten"
        character.in_combat = False
        character.combatant = None
        character.quest_flags["chapter_one_complete"] = True
        character.quest_flags["caldus_warden_victory_reported"] = True
        character.quest_flags["vault_unlocked"] = True
        character.quest_flags["bell_quest_complete"] = True
        character.quest_flags[FLAG_MC_HELPED_BANDIT] = True
        if "The Shrine of the Forgotten" not in character.visited_locations:
            character.visited_locations.append("The Shrine of the Forgotten")
        claimed = await session.execute(
            update(CharacterRecord)
            .where(
                CharacterRecord.id == character_id,
                CharacterRecord.owner_id == user.id,
                CharacterRecord.version == record.version,
            )
            .values(
                payload=encode_character_state(asdict(character)),
                version=record.version + 1,
                updated_at=utc_now(),
            )
        )
        if claimed.rowcount != 1:
            raise HTTPException(409, "Character changed while updating; retry")
        await session.commit()
        return character_api_payload(character)


@app.post("/characters/{character_id}/__e2e/echo-fight-hp-floor")
async def e2e_echo_fight_hp_floor_endpoint(
    character_id: str,
    user: User = Depends(get_user_by_token),
) -> dict:
    """E2E: top up HP after a long GH marathon before Echo fight UI (no spell mutation)."""
    if not e2e_hooks_enabled():
        raise HTTPException(404, "Not found")

    async with Session() as session:
        record = await session.get(CharacterRecord, character_id)
        if not record or record.owner_id != user.id:
            raise HTTPException(404, "Character not found")
        character = load_character_state(decode_character_state(record.payload))
        e2e_echo_fight_hp_floor(character)
        claimed = await session.execute(
            update(CharacterRecord)
            .where(
                CharacterRecord.id == character_id,
                CharacterRecord.owner_id == user.id,
                CharacterRecord.version == record.version,
            )
            .values(
                payload=encode_character_state(asdict(character)),
                version=record.version + 1,
                updated_at=utc_now(),
            )
        )
        if claimed.rowcount != 1:
            raise HTTPException(409, "Character changed while updating; retry")
        await session.commit()
        return character_api_payload(character)


@app.post("/characters/{character_id}/__e2e/echo-ward-offered")
async def e2e_seed_echo_ward_offered(
    character_id: str,
    user: User = Depends(get_user_by_token),
) -> dict:
    """Deterministic E2E: Green Hand closed; Echo Ward offered at shrine for UI playpass."""
    if not e2e_hooks_enabled():
        raise HTTPException(404, "Not found")

    async with Session() as session:
        record = await session.get(CharacterRecord, character_id)
        if not record or record.owner_id != user.id:
            raise HTTPException(404, "Character not found")
        character = load_character_state(decode_character_state(record.payload))
        if character.quest_flags.get("echo_ward_quest_offered") and character.quest_flags.get(
            "green_hand_campaign_complete"
        ):
            raise HTTPException(409, "Character changed while updating; retry")
        character.level = max(int(character.level or 1), 3)
        character.hp = max(int(character.hp or 1), 20)
        character.max_hp = max(int(character.max_hp or 1), character.hp)
        character.gold = max(int(character.gold or 0), 40)
        character.location = "The Shrine of the Forgotten"
        character.in_combat = False
        character.combatant = None
        character.quest_flags["chapter_one_complete"] = True
        character.quest_flags["caldus_warden_victory_reported"] = True
        character.quest_flags["bell_quest_complete"] = True
        character.quest_flags["green_hand_campaign_complete"] = True
        character.quest_flags["green_hand_courier_met"] = True
        character.quest_flags["river_brass_scavenge_known"] = True
        character.quest_flags["river_brass_scavenge_complete"] = True
        character.quest_flags["echo_ward_quest_offered"] = True
        character.quest_flags.pop("echo_ward_quest_accepted", None)
        character.quest_flags.pop("echo_ward_complete", None)
        if "The Shrine of the Forgotten" not in character.visited_locations:
            character.visited_locations.append("The Shrine of the Forgotten")
        claimed = await session.execute(
            update(CharacterRecord)
            .where(
                CharacterRecord.id == character_id,
                CharacterRecord.owner_id == user.id,
                CharacterRecord.version == record.version,
            )
            .values(
                payload=encode_character_state(asdict(character)),
                version=record.version + 1,
                updated_at=utc_now(),
            )
        )
        if claimed.rowcount != 1:
            raise HTTPException(409, "Character changed while updating; retry")
        await session.commit()
        return character_api_payload(character)


@app.post("/characters/{character_id}/__e2e/echo-charm-payoff")
async def e2e_seed_echo_charm_payoff(
    character_id: str,
    user: User = Depends(get_user_by_token),
) -> dict:
    """Deterministic E2E: GH + Echo bind done; warning charm in pack for pilgrim payoff UI."""
    if not e2e_hooks_enabled():
        raise HTTPException(404, "Not found")
    from app.engine.echo_ward import FLAG_COMPLETE, ITEM_WARNING_CHARM

    async with Session() as session:
        record = await session.get(CharacterRecord, character_id)
        if not record or record.owner_id != user.id:
            raise HTTPException(404, "Character not found")
        character = load_character_state(decode_character_state(record.payload))
        if character.quest_flags.get("e2e_echo_charm_payoff_seeded"):
            raise HTTPException(409, "Character changed while updating; retry")
        character.level = max(int(character.level or 1), 3)
        character.hp = max(int(character.hp or 1), 20)
        character.max_hp = max(int(character.max_hp or 1), character.hp)
        character.gold = max(int(character.gold or 0), 40)
        character.location = "The Shrine of the Forgotten"
        character.in_combat = False
        character.combatant = None
        character.quest_flags["chapter_one_complete"] = True
        character.quest_flags["caldus_warden_victory_reported"] = True
        character.quest_flags["bell_quest_complete"] = True
        character.quest_flags["green_hand_campaign_complete"] = True
        character.quest_flags["green_hand_lasting_quiet_favor"] = True
        character.quest_flags["green_hand_courier_met"] = True
        character.quest_flags["echo_ward_quest_accepted"] = True
        character.quest_flags[FLAG_COMPLETE] = True
        character.quest_flags["echo_ward_bound"] = True
        character.quest_flags.pop("echo_charm_shrine_blessing", None)
        character.quest_flags.pop("echo_pilgrim_hush_used", None)
        character.quest_flags.pop("soft_ledger_pilgrim_door", None)
        character.quest_flags.pop("mara_pilgrim_pier_tip", None)
        character.quest_flags["e2e_echo_charm_payoff_seeded"] = True
        inventory = list(character.inventory or [])
        if ITEM_WARNING_CHARM not in inventory:
            inventory.append(ITEM_WARNING_CHARM)
        character.inventory = inventory
        if "The Shrine of the Forgotten" not in character.visited_locations:
            character.visited_locations.append("The Shrine of the Forgotten")
        claimed = await session.execute(
            update(CharacterRecord)
            .where(
                CharacterRecord.id == character_id,
                CharacterRecord.owner_id == user.id,
                CharacterRecord.version == record.version,
            )
            .values(
                payload=encode_character_state(asdict(character)),
                version=record.version + 1,
                updated_at=utc_now(),
            )
        )
        if claimed.rowcount != 1:
            raise HTTPException(409, "Character changed while updating; retry")
        await session.commit()
        return character_api_payload(character)


@app.post("/characters/{character_id}/__e2e/echo-fight-payoff")
async def e2e_seed_echo_fight_payoff(
    character_id: str,
    user: User = Depends(get_user_by_token),
) -> dict:
    """Deterministic E2E: GH + Echo fight done; muted brass dust in pack for quest chronicle UI."""
    if not e2e_hooks_enabled():
        raise HTTPException(404, "Not found")
    from app.engine.echo_ward import FLAG_COMPLETE, FLAG_FOUGHT, ITEM_MUTED_DUST

    async with Session() as session:
        record = await session.get(CharacterRecord, character_id)
        if not record or record.owner_id != user.id:
            raise HTTPException(404, "Character not found")
        character = load_character_state(decode_character_state(record.payload))
        if character.quest_flags.get("e2e_echo_fight_payoff_seeded"):
            raise HTTPException(409, "Character changed while updating; retry")
        character.level = max(int(character.level or 1), 3)
        character.hp = max(int(character.hp or 1), 20)
        character.max_hp = max(int(character.max_hp or 1), character.hp)
        character.gold = max(int(character.gold or 0), 40)
        character.location = "The Shrine of the Forgotten"
        character.in_combat = False
        character.combatant = None
        character.quest_flags["chapter_one_complete"] = True
        character.quest_flags["caldus_warden_victory_reported"] = True
        character.quest_flags["bell_quest_complete"] = True
        character.quest_flags["green_hand_campaign_complete"] = True
        character.quest_flags["green_hand_lasting_quiet_favor"] = True
        character.quest_flags["green_hand_courier_met"] = True
        character.quest_flags["echo_ward_quest_accepted"] = True
        character.quest_flags[FLAG_COMPLETE] = True
        character.quest_flags[FLAG_FOUGHT] = True
        character.quest_flags.pop("echo_ward_bound", None)
        character.quest_flags.pop("echo_ward_silenced", None)
        character.quest_flags.pop("echo_charm_shrine_blessing", None)
        character.quest_flags.pop("muted_brass_dust_spent", None)
        character.quest_flags.pop("muted_brass_stealth_ready", None)
        character.quest_flags["e2e_echo_fight_payoff_seeded"] = True
        inventory = list(character.inventory or [])
        if ITEM_MUTED_DUST not in inventory:
            inventory.append(ITEM_MUTED_DUST)
        character.inventory = inventory
        if "The Shrine of the Forgotten" not in character.visited_locations:
            character.visited_locations.append("The Shrine of the Forgotten")
        claimed = await session.execute(
            update(CharacterRecord)
            .where(
                CharacterRecord.id == character_id,
                CharacterRecord.owner_id == user.id,
                CharacterRecord.version == record.version,
            )
            .values(
                payload=encode_character_state(asdict(character)),
                version=record.version + 1,
                updated_at=utc_now(),
            )
        )
        if claimed.rowcount != 1:
            raise HTTPException(409, "Character changed while updating; retry")
        await session.commit()
        return character_api_payload(character)


@app.post("/characters/{character_id}/__e2e/echo-silence-payoff")
async def e2e_seed_echo_silence_payoff(
    character_id: str,
    user: User = Depends(get_user_by_token),
) -> dict:
    """Deterministic E2E: GH + Echo silence done; muted brass dust in pack for quest chronicle UI."""
    if not e2e_hooks_enabled():
        raise HTTPException(404, "Not found")
    from app.engine.echo_ward import FLAG_COMPLETE, FLAG_SILENCED, ITEM_MUTED_DUST

    async with Session() as session:
        record = await session.get(CharacterRecord, character_id)
        if not record or record.owner_id != user.id:
            raise HTTPException(404, "Character not found")
        character = load_character_state(decode_character_state(record.payload))
        if character.quest_flags.get("e2e_echo_silence_payoff_seeded"):
            raise HTTPException(409, "Character changed while updating; retry")
        character.level = max(int(character.level or 1), 3)
        character.hp = max(int(character.hp or 1), 20)
        character.max_hp = max(int(character.max_hp or 1), character.hp)
        character.gold = max(int(character.gold or 0), 40)
        character.location = "The Shrine of the Forgotten"
        character.in_combat = False
        character.combatant = None
        character.quest_flags["chapter_one_complete"] = True
        character.quest_flags["caldus_warden_victory_reported"] = True
        character.quest_flags["bell_quest_complete"] = True
        character.quest_flags["green_hand_campaign_complete"] = True
        character.quest_flags["green_hand_lasting_quiet_favor"] = True
        character.quest_flags["green_hand_courier_met"] = True
        character.quest_flags["echo_ward_quest_accepted"] = True
        character.quest_flags[FLAG_COMPLETE] = True
        character.quest_flags[FLAG_SILENCED] = True
        character.quest_flags.pop("echo_ward_bound", None)
        character.quest_flags.pop("echo_ward_fought", None)
        character.quest_flags.pop("echo_charm_shrine_blessing", None)
        character.quest_flags.pop("muted_brass_dust_spent", None)
        character.quest_flags.pop("muted_brass_stealth_ready", None)
        character.quest_flags["e2e_echo_silence_payoff_seeded"] = True
        inventory = list(character.inventory or [])
        if ITEM_MUTED_DUST not in inventory:
            inventory.append(ITEM_MUTED_DUST)
        character.inventory = inventory
        if "The Shrine of the Forgotten" not in character.visited_locations:
            character.visited_locations.append("The Shrine of the Forgotten")
        claimed = await session.execute(
            update(CharacterRecord)
            .where(
                CharacterRecord.id == character_id,
                CharacterRecord.owner_id == user.id,
                CharacterRecord.version == record.version,
            )
            .values(
                payload=encode_character_state(asdict(character)),
                version=record.version + 1,
                updated_at=utc_now(),
            )
        )
        if claimed.rowcount != 1:
            raise HTTPException(409, "Character changed while updating; retry")
        await session.commit()
        return character_api_payload(character)


@app.post("/characters/{character_id}/__e2e/pin-next-skill-success")
async def e2e_pin_next_skill_success(
    character_id: str,
    user: User = Depends(get_user_by_token),
) -> dict:
    """E2E: force the next skill_check to succeed (natural 20 + modifiers). Harness-only."""
    if not e2e_hooks_enabled():
        raise HTTPException(404, "Not found")
    from app.e2e_rng import E2E_PIN_NEXT_SKILL_SUCCESS

    async with Session() as session:
        record = await session.get(CharacterRecord, character_id)
        if not record or record.owner_id != user.id:
            raise HTTPException(404, "Character not found")
        character = load_character_state(decode_character_state(record.payload))
        character.quest_flags[E2E_PIN_NEXT_SKILL_SUCCESS] = True
        claimed = await session.execute(
            update(CharacterRecord)
            .where(
                CharacterRecord.id == character_id,
                CharacterRecord.owner_id == user.id,
                CharacterRecord.version == record.version,
            )
            .values(
                payload=encode_character_state(asdict(character)),
                version=record.version + 1,
                updated_at=utc_now(),
            )
        )
        if claimed.rowcount != 1:
            raise HTTPException(409, "Character changed while updating; retry")
        await session.commit()
        return character_api_payload(character)


@app.post("/characters/{character_id}/revive")
async def revive_character(character_id: str, user: User = Depends(get_user_by_token)) -> dict:
    """Recover a fallen hero at the cost of 10% of carried gold (minimum 1)."""
    async with Session() as session:
        record = await session.get(CharacterRecord, character_id)
        if not record or record.owner_id != user.id:
            raise HTTPException(404, "Character not found")
        character = load_character_state(decode_character_state(record.payload))
        if character.hp > 0:
            raise HTTPException(409, "Character has not fallen")
        lost = min(character.gold, max(1, character.gold // 10)) if character.gold else 0
        character.gold -= lost
        character.hp = 1
        character.in_combat = False
        character.combatant = None
        character.death_state = "alive"
        from .memory_summarizer import merge_long_term_memory

        character.long_term_memory = merge_long_term_memory(
            character.long_term_memory,
            "Revived at the last safe location.",
        )
        claimed = await session.execute(update(CharacterRecord).where(
            CharacterRecord.id == character_id,
            CharacterRecord.owner_id == user.id,
            CharacterRecord.version == record.version,
        ).values(payload=encode_character_state(asdict(character)), version=record.version + 1, updated_at=utc_now()))
        if claimed.rowcount != 1:
            raise HTTPException(409, "Character changed while reviving; retry")
        await session.commit()
        # Same enrichment as GET/action — ScenePackage must be present for play UI.
        return {"character": character_api_payload(character), "gold_lost": lost}


from .frontend_static import mount_frontend_app, resolve_frontend_dist

_frontend_dist = resolve_frontend_dist()
if _frontend_dist is not None:
    mount_frontend_app(app, _frontend_dist)

"""First-party onboarding funnel milestones (Roll&Die / Doupě Draka)."""

from __future__ import annotations

import html
from collections.abc import Iterable
from typing import Any

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from .db import AnalyticsEvent
from .engine.models import TurnResult
from .narration_events import DEFEAT_EVENT_PREFIX
from .schemas import FunnelStageStat, FunnelStatsResponse
from .telemetry import _metadata

# Ordered funnel stages for drop-off reporting.
FUNNEL_STAGE_ORDER: tuple[str, ...] = (
    "app_open",
    "character_creation_started",
    "character_creation_completed",
    "first_exploration_action",
    "first_combat_entered",
    "first_spell_cast",
    "first_item_used",
    "first_death_or_failure",
    "session_end",
)

CLIENT_FUNNEL_EVENTS: frozenset[str] = frozenset(
    {"app_open", "character_creation_started", "session_end"},
)

SERVER_FUNNEL_EVENTS: frozenset[str] = frozenset(set(FUNNEL_STAGE_ORDER) - CLIENT_FUNNEL_EVENTS)


def _spell_cast_milestone(result: TurnResult) -> bool:
    facts = result.spell_facts or {}
    if not facts.get("spell_name"):
        return False
    effect = facts.get("effect")
    if isinstance(effect, dict) and effect.get("type") == "unavailable":
        return False
    return bool(result.state_changed and not result.action_rejected)


def _item_used_milestone(result: TurnResult) -> bool:
    if result.action_rejected or not result.state_changed:
        return False
    blob = " ".join(result.events).casefold()
    return ("drink" in blob and "potion" in blob) or (
        "healing potion" in blob and "recover" in blob
    )


def _death_or_failure_milestone(result: TurnResult, character_hp: int) -> bool:
    if any(event.startswith(DEFEAT_EVENT_PREFIX) for event in result.events):
        return True
    return character_hp <= 0


async def funnel_already_recorded(
    session: AsyncSession,
    event_type: str,
    *,
    character_id: str | None,
) -> bool:
    if not character_id or event_type not in SERVER_FUNNEL_EVENTS:
        return False
    existing = await session.scalar(
        select(AnalyticsEvent.id)
        .where(
            AnalyticsEvent.event_type == event_type,
            AnalyticsEvent.character_id == character_id,
        )
        .limit(1)
    )
    return existing is not None


async def append_funnel_event(
    session: AsyncSession,
    event_type: str,
    *,
    character_id: str | None = None,
    metadata: dict[str, Any] | None = None,
) -> bool:
    """Insert a funnel row; server milestones dedupe per character. Returns True if inserted."""
    if event_type not in FUNNEL_STAGE_ORDER:
        return False
    if character_id and event_type in SERVER_FUNNEL_EVENTS:
        if await funnel_already_recorded(session, event_type, character_id=character_id):
            return False
    session.add(
        AnalyticsEvent(
            event_type=event_type,
            character_id=character_id,
            metadata_json=_metadata(metadata or {}),
        )
    )
    return True


async def append_funnel_milestones_from_turn(
    session: AsyncSession,
    character_id: str,
    result: TurnResult,
    *,
    was_in_combat: bool,
    now_in_combat: bool,
    character_hp: int,
    location: str,
) -> None:
    """Record first-touch gameplay milestones from a committed engine turn."""
    if not result.action_rejected and not was_in_combat:
        await append_funnel_event(
            session,
            "first_exploration_action",
            character_id=character_id,
            metadata={"location": location},
        )
    if not was_in_combat and now_in_combat:
        await append_funnel_event(
            session,
            "first_combat_entered",
            character_id=character_id,
            metadata={"location": location},
        )
    if _spell_cast_milestone(result):
        facts = result.spell_facts or {}
        await append_funnel_event(
            session,
            "first_spell_cast",
            character_id=character_id,
            metadata={"spell_name": facts.get("spell_name"), "location": location},
        )
    if _item_used_milestone(result):
        await append_funnel_event(
            session,
            "first_item_used",
            character_id=character_id,
            metadata={"location": location},
        )
    if _death_or_failure_milestone(result, character_hp):
        await append_funnel_event(
            session,
            "first_death_or_failure",
            character_id=character_id,
            metadata={"location": location},
        )


async def persist_client_funnel_events(
    session: AsyncSession,
    events: Iterable[dict[str, Any]],
    *,
    user_id: int | None,
    username: str | None,
) -> int:
    accepted = 0
    for raw in events:
        event_type = str(raw.get("event_type") or "").strip()
        if event_type not in CLIENT_FUNNEL_EVENTS:
            continue
        character_id = (raw.get("character_id") or "").strip() or None
        metadata = {
            "session_id": (raw.get("session_id") or "").strip() or None,
            "client_ts": (raw.get("client_ts") or "").strip() or None,
            "user_id": user_id,
            "username": username,
        }
        session.add(
            AnalyticsEvent(
                event_type=event_type,
                character_id=character_id,
                metadata_json=_metadata({k: v for k, v in metadata.items() if v is not None}),
            )
        )
        accepted += 1
    return accepted


async def aggregate_funnel_stats(session: AsyncSession) -> FunnelStatsResponse:
    stages: list[FunnelStageStat] = []
    previous_count = 0
    biggest_drop_stage: str | None = None
    biggest_drop = 0

    client_volume_stages = frozenset({"app_open", "character_creation_started", "session_end"})

    for stage in FUNNEL_STAGE_ORDER:
        if stage in client_volume_stages:
            count = (
                await session.scalar(
                    select(func.count())
                    .select_from(AnalyticsEvent)
                    .where(AnalyticsEvent.event_type == stage)
                )
            ) or 0
        else:
            count = (
                await session.scalar(
                    select(func.count(func.distinct(AnalyticsEvent.character_id)))
                    .select_from(AnalyticsEvent)
                    .where(
                        AnalyticsEvent.event_type == stage,
                        AnalyticsEvent.character_id.is_not(None),
                    )
                )
            ) or 0
        drop_from_prior = max(0, previous_count - count) if previous_count else 0
        if drop_from_prior > biggest_drop:
            biggest_drop = drop_from_prior
            biggest_drop_stage = stage
        stages.append(
            FunnelStageStat(
                event_type=stage,
                count=count,
                drop_from_prior_stage=drop_from_prior,
            )
        )
        previous_count = count

    return FunnelStatsResponse(
        stages=stages,
        biggest_drop_off_stage=biggest_drop_stage,
        biggest_drop_off_count=biggest_drop,
    )


def render_funnel_dashboard(stats: FunnelStatsResponse) -> str:
    rows = []
    for stage in stats.stages:
        rows.append(
            "<tr>"
            f"<td>{html.escape(stage.event_type)}</td>"
            f"<td style='text-align:right'>{stage.count}</td>"
            f"<td style='text-align:right'>{stage.drop_from_prior_stage}</td>"
            "</tr>"
        )
    drop_label = html.escape(stats.biggest_drop_off_stage or "—")
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Funnel telemetry</title>
  <style>
    body {{ font-family: system-ui, sans-serif; margin: 1.5rem; background: #0f1419; color: #e8e6e3; }}
    table {{ border-collapse: collapse; width: min(640px, 100%); }}
    th, td {{ border: 1px solid #3a4550; padding: 0.5rem 0.75rem; }}
    th {{ text-align: left; background: #1a2330; }}
    .meta {{ margin-bottom: 1rem; color: #9aa8b5; }}
  </style>
</head>
<body>
  <h1>Onboarding funnel</h1>
  <p class="meta">Largest drop-off: <strong>{drop_label}</strong> ({stats.biggest_drop_off_count} players)</p>
  <table>
    <thead><tr><th>Stage</th><th>Count</th><th>Drop from prior</th></tr></thead>
    <tbody>{''.join(rows)}</tbody>
  </table>
</body>
</html>"""
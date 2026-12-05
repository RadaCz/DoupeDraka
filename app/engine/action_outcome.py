"""Versioned action-outcome envelope attached to TurnResult.resolution.

Extends Combat V2 beats — does not invent a parallel resolution system.
Narrator must never invent or rewrite these fields.
"""

from __future__ import annotations

from typing import Any

from .models import TurnResult

ACTION_OUTCOME_SCHEMA_VERSION = 1

STATUS_RESOLVED = "resolved"
STATUS_REJECTED = "rejected"
STATUS_CLARIFICATION = "clarification"
STATUS_NARRATIVE_ONLY = "narrative_only"
STATUS_INTERRUPTED = "interrupted"


def infer_reason_code(events: list[str] | tuple[str, ...] | str) -> str | None:
    if isinstance(events, str):
        text = events.lower()
    else:
        text = " ".join(events).lower()
    if not text.strip():
        return None
    if "cannot reach" in text or "beyond" in text and "maximum range" in text:
        return "range_denied"
    if "has a range of" in text and "ft away" in text:
        return "range_denied"
    if "already used your action" in text:
        return "action_already_used"
    if "already used your bonus" in text:
        return "bonus_already_used"
    if "already used your reaction" in text:
        return "reaction_already_used"
    if "paralyzed" in text and "cannot act" in text:
        return "paralyzed"
    if "not your turn" in text or "enemy's turn" in text:
        return "not_your_turn"
    if "cannot be resolved here" in text or "nelze vyhodnotit" in text:
        return "unresolved_action"
    if "do not understand that command" in text or "nerozumím tomu příkazu" in text:
        return "unknown_command"
    if "quest step cannot be resolved" in text or "úkol tady právě teď nejde" in text:
        return "unresolved_quest"
    return "action_denied"


def beat_action_denied(
    *,
    message: str,
    reason_code: str,
    denial_kind: str | None = None,
) -> dict[str, Any]:
    beat: dict[str, Any] = {
        "kind": "action_denied",
        "reason_code": reason_code,
        "message": message,
    }
    if denial_kind:
        beat["denial_kind"] = denial_kind
    return beat


def outcome_status_for(result: TurnResult) -> str:
    existing = result.resolution or {}
    if existing.get("status") in {
        STATUS_RESOLVED,
        STATUS_REJECTED,
        STATUS_CLARIFICATION,
        STATUS_NARRATIVE_ONLY,
        STATUS_INTERRUPTED,
    }:
        return str(existing["status"])
    interp = existing.get("dm_interpretation")
    if interp == "clarification":
        return STATUS_CLARIFICATION
    if interp == "unsupported":
        return STATUS_REJECTED
    if interp == "narrative":
        return STATUS_NARRATIVE_ONLY
    if result.action_rejected:
        return STATUS_REJECTED
    return STATUS_RESOLVED


def attach_action_outcome(
    result: TurnResult,
    *,
    beats: list[dict[str, Any]] | None = None,
    reason_code: str | None = None,
    player_message: str | None = None,
    intent_kind: str | None = None,
) -> TurnResult:
    """Merge a versioned outcome envelope into result.resolution (preserving beats)."""
    existing = dict(result.resolution or {})
    merged_beats = list(beats if beats is not None else existing.get("beats") or [])
    status = outcome_status_for(result)

    if result.action_rejected and not merged_beats and result.events:
        code = reason_code or existing.get("reason_code") or infer_reason_code(result.events)
        denial_kind = "range" if code == "range_denied" else None
        merged_beats = [
            beat_action_denied(
                message=result.events[0],
                reason_code=code or "action_denied",
                denial_kind=denial_kind,
            )
        ]

    message = player_message or existing.get("player_message")
    if not message and result.action_rejected and result.events:
        message = result.events[0]
    code = reason_code or existing.get("reason_code")
    if result.action_rejected and not code:
        code = infer_reason_code(result.events)

    envelope: dict[str, Any] = {
        "schema_version": ACTION_OUTCOME_SCHEMA_VERSION,
        "status": status,
        "state_changed": bool(result.state_changed),
    }
    if code:
        envelope["reason_code"] = code
    if message:
        envelope["player_message"] = message
    if intent_kind or existing.get("intent_kind"):
        envelope["intent_kind"] = intent_kind or existing.get("intent_kind")
    if existing.get("dm_interpretation"):
        envelope["dm_interpretation"] = existing["dm_interpretation"]
    if merged_beats:
        envelope["beats"] = merged_beats
    # Preserve any forward-compatible keys already present.
    for key, value in existing.items():
        if key not in envelope and value is not None:
            envelope[key] = value

    result.resolution = envelope
    return result

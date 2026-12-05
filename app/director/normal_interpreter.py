"""Optional LLM intent interpreter for Normal tier (constrained JSON)."""

from __future__ import annotations

import json
import logging
import re
from typing import Any

import httpx

from app.ai.base import NarrationContext, NarrationRequest
from app.ai.errors import RETRYABLE_PROVIDER_ERRORS
from app.ai.provider_call_stats import take_provider_call_stats
from app.ai.registry import narration_gateway_for
from app.settings import Settings

from .models import StructuredActionProposal

logger = logging.getLogger(__name__)

_RETRYABLE = RETRYABLE_PROVIDER_ERRORS + (httpx.ConnectError, httpx.ReadError)


def _interaction_roster(package: dict[str, Any]) -> str:
    lines = []
    for row in package.get("interactions") or []:
        iid = row.get("interaction_id")
        label = row.get("label")
        action = row.get("suggested_action_text") or ""
        lines.append(f"- {iid}: {label} | canonical={action!r}")
    return "\n".join(lines) or "- (none)"


def _proposal_from_llm_content(
    text: str,
    content: str,
    *,
    allowed: set[str],
    package: dict[str, Any],
) -> StructuredActionProposal | None:
    match = re.search(r"\{.*\}", content, re.S)
    if not match:
        return None
    try:
        data = json.loads(match.group(0))
    except json.JSONDecodeError:
        return None
    if data.get("unsupported") is True:
        return StructuredActionProposal(
            interaction_id=None,
            normalized_action=text.strip(),
            unsupported=True,
            unsupported_message=str(data.get("unsupported_message") or "That request is not possible here."),
            confidence=float(data.get("confidence") or 0.6),
        )
    if data.get("needs_clarification"):
        return StructuredActionProposal(
            interaction_id=None,
            normalized_action=text.strip(),
            needs_clarification=True,
            clarification_question=str(data.get("clarification_question") or "What do you want to do?"),
            confidence=float(data.get("confidence") or 0.5),
        )
    if data.get("narrative_only") is True:
        hint = data.get("narrative_hint") or data.get("scene_response")
        return StructuredActionProposal(
            interaction_id=None,
            normalized_action=text.strip(),
            narrative_only=True,
            narrative_hint=str(hint).strip() if hint else None,
            confidence=float(data.get("confidence") or 0.5),
        )
    iid = data.get("interaction_id")
    if not iid or iid not in allowed:
        return None
    row = next(r for r in package["interactions"] if r["interaction_id"] == iid)
    action = row.get("suggested_action_text") or text.strip()
    approach = data.get("approach")
    return StructuredActionProposal(
        interaction_id=iid,
        normalized_action=action,
        approach=str(approach).strip() if approach else None,
        confidence=float(data.get("confidence") or 0.7),
    )


async def interpret_with_llm(
    text: str,
    package: dict[str, Any],
    *,
    settings: Settings,
) -> StructuredActionProposal | None:
    """Returns None on any failure so caller can fall back to Lite."""
    gateway = narration_gateway_for(settings)
    if not gateway.has_online_providers:
        return None
    allowed = {row["interaction_id"] for row in package.get("interactions") or []}
    if not allowed:
        return None
    system = (
        "Classify player roleplay for a tabletop scene. Respond with JSON only. "
        "Use exactly one outcome: "
        '(1) {"interaction_id":"<id from list>","confidence":0-1,"needs_clarification":false,'
        '"approach":"inspect|listen|pry|force|find_support|optional"} '
        '(2) {"narrative_only":true,"narrative_hint":"short in-scene description, no dice or rewards"} '
        '(3) {"needs_clarification":true,"clarification_question":"..."} '
        '(4) {"unsupported":true,"unsupported_message":"why impossible"}. '
        "Never invent interaction_id not in the list. Never claim rolls, HP, loot, or quest flags changed. "
        "Prefer a listed interaction over narrative_only when the player targets a scene object or NPC."
    )
    objects = package.get("objects") or []
    object_lines = "\n".join(
        f"- {row.get('object_id')}: {row.get('label')} ({row.get('state')})"
        for row in objects
    ) or "- (none)"
    user = (
        f"Scene: {package.get('location_id')}\n"
        f"Objects present:\n{object_lines}\n"
        f"Allowed interactions:\n{_interaction_roster(package)}\n"
        f"Player text: {text}"
    )
    request = NarrationRequest(
        context=NarrationContext(
            action=text.strip(),
            events=(),
            location=str(package.get("location_id") or ""),
            memories=(),
        ),
        system_prompt=system,
        user_prompt=user,
    )

    for entry in gateway.providers:
        take_provider_call_stats()
        try:
            raw = await entry.complete(request)
        except _RETRYABLE as exc:
            take_provider_call_stats()
            logger.info("intent_llm_fallback: %s: %s", entry.name, exc)
            continue
        except Exception as exc:
            take_provider_call_stats()
            logger.info("intent_llm_fallback: %s: %s", entry.name, exc)
            continue
        take_provider_call_stats()
        if not raw.strip():
            continue
        proposal = _proposal_from_llm_content(text, raw, allowed=allowed, package=package)
        if proposal is not None:
            return proposal
        logger.info("intent_llm_fallback: %s returned unparseable intent JSON", entry.name)
    return None
"""Frozen Normal-tier narrator billing contract (MERGED queue item 6 / GDS01 C.4).

Lite stays free. Normal charges adventure mana only when paid external narration
lands (`narration_status` == ``narrated``). Fallback, offline, and interrupted
streams follow the same refund policy — no debit without delivered quality.
"""

from __future__ import annotations

from .engine import economy

LITE_TIER_KEY = "lite"
NORMAL_TIER_KEY = "normal"
PAID_NARRATION_DELIVERED_STATUS = "narrated"
NORMAL_TURN_COST_TENTHS = economy.turn_cost(NORMAL_TIER_KEY)


def paid_narration_delivered(narration_status: str) -> bool:
    """True when the player received billable external narration."""
    return narration_status == PAID_NARRATION_DELIVERED_STATUS


def should_refund_commit_hold(*, charged_tenths: int, narration_status: str) -> bool:
    """Refund a commit-time hold when paid narration did not land."""
    return charged_tenths > 0 and not paid_narration_delivered(narration_status)
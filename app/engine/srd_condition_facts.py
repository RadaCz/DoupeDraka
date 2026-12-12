"""Condition reference facts from the pinned SRD appendix + engine riders.

Mechanical hooks stay in ``conditions.py`` (`SRD_CONDITION_RULES`). This module
is the read-only pin gate — no second condition vocabulary.
"""

from __future__ import annotations

from functools import lru_cache

from .srd_catalog import ENGINE_CONDITION_IDS, srd_condition_definition, srd_condition_ids


def pin_condition_ids() -> frozenset[str]:
    return srd_condition_ids()


def engine_rider_condition_ids() -> frozenset[str]:
    return ENGINE_CONDITION_IDS


def all_allowed_condition_ids() -> frozenset[str]:
    return pin_condition_ids() | engine_rider_condition_ids()


def condition_desc_from_pin(condition_id: str) -> str | None:
    return srd_condition_definition(condition_id)


@lru_cache(maxsize=1)
def srd_condition_rules_registry_keys() -> frozenset[str]:
    """Keys in ``conditions.SRD_CONDITION_RULES`` must be pin appendix ids only."""
    from .conditions import SRD_CONDITION_RULES

    keys = frozenset(SRD_CONDITION_RULES)
    pin = pin_condition_ids()
    unknown = keys - pin
    if unknown:
        raise RuntimeError(f"SRD_CONDITION_RULES keys not in pin: {sorted(unknown)}")
    return keys
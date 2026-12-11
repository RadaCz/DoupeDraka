"""Shared MVP tuning numbers — single source for level XP and adventure mana drip."""

from __future__ import annotations

XP_PER_LEVEL = 100
XP_THRESHOLD = XP_PER_LEVEL  # Legacy name used by GameEngine and public ruleset summary.
MANA_REGEN = 1  # Mana restored after any costly turn.
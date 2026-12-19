"""Attach engine pay prices to ScenePackage ui_suggestions (no client-side economy literals)."""

from __future__ import annotations

from app.director.chapter_one_scenes import UiSuggestion
from app.engine.bandit_camp_fallout import fallout_payoff_gp
from app.engine.broken_moon_wharf import crate_hush_gp
from app.engine.green_hand_arc import TOLL_GOLD_GP
from app.engine.green_hand_brass_yard import vex_hush_gp
from app.engine.models import CharacterState
from app.engine.river_brass_scavenge import river_payoff_gp

_PAY_PRICE: dict[str, object] = {
    "landing.pay_toll": lambda c: TOLL_GOLD_GP,
    "brass_yard.buy_hush": lambda c: vex_hush_gp(c.quest_flags),
    "wharf.buy_hush": lambda c: crate_hush_gp(c.quest_flags),
    "river.pay_scavengers": lambda c: river_payoff_gp(c.quest_flags),
    "bandit.fallout_pay": lambda c: fallout_payoff_gp(c.quest_flags),
}


def with_pay_affordance(character: CharacterState, suggestion: UiSuggestion) -> UiSuggestion:
    calc = _PAY_PRICE.get(suggestion.interaction_id)
    if not calc:
        return suggestion
    price = int(calc(character))
    gold = character.gold or 0
    return UiSuggestion(
        interaction_id=suggestion.interaction_id,
        label_key=suggestion.label_key,
        action=suggestion.action,
        priority=suggestion.priority,
        price_gp=price,
        afford=gold >= price,
    )
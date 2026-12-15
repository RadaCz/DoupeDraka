"""Player text → engine action (DM-1 orchestration)."""

from __future__ import annotations

from app.engine.intent import ABILITY_SCORE_IMPROVEMENT, AMBIGUOUS, UNKNOWN, parse_action_intent

# UI chips / combat deck / inventory verbs must reach engine resolvers — not soft narrative ack.
_MECHANICAL_PASSTHROUGH = frozenset(
    {
        "attack",
        "cast_spell",
        "rest",
        "explore",
        "travel",
        "talk",
        "flee",
        "defend",
        "shop",
        "use_item",
        "equip",
        "craft",
        "imbue",
        "quest",
        "class_feature",
        "end_turn",
        "combat_move",
        "disengage",
        "decline_reaction",
        "ability_check",
        ABILITY_SCORE_IMPROVEMENT,
    }
)
from app.engine.models import CharacterState
from app.settings import Settings

from .impossible import is_clearly_impossible
from .lite_interpreter import lite_interpret
from .models import InterpretResult, StructuredActionProposal
from .narrative_fallback import narrative_scene_response
from .normal_interpreter import interpret_with_llm
from .scene_package import build_scene_package
from .validator import validate_proposal

_UNSUPPORTED_CS = (
    "Tuto akci tady právě teď nelze provést — zkus něco, co odpovídá tomu, co vidíš ve scéně."
)
_UNSUPPORTED_EN = "That action is not available in this scene right now."
_CLARIFY_FALLBACK_CS = "Co přesně chceš udělat?"
_CLARIFY_FALLBACK_EN = "What do you want to do?"


def _narrative_result(
    text: str,
    package: dict,
    *,
    language: str,
    hint: str | None = None,
) -> InterpretResult:
    message = (hint or "").strip() or narrative_scene_response(text, package, language=language)
    return InterpretResult(
        kind="narrative",
        action_text=text,
        player_message=message,
        proposal=StructuredActionProposal(
            interaction_id=None,
            normalized_action=text,
            narrative_only=True,
            narrative_hint=hint,
        ),
    )


def _proposal_is_scene_bound(proposal: StructuredActionProposal) -> bool:
    """True when Lite/Normal produced a scene decision (not a bare intent stub)."""
    return bool(
        proposal.interaction_id
        or proposal.approach
        or proposal.needs_clarification
        or proposal.unsupported
        or proposal.narrative_only
    )


async def interpret_player_text(
    text: str,
    character: CharacterState,
    *,
    narration_tier: str,
    settings: Settings,
    language: str = "en",
) -> InterpretResult:
    """Interpret natural language without mutating character state.

    ScenePackage-aware Lite/Normal must run before the known-intent passthrough.
    Otherwise ``talk to Caldus`` short-circuits as generic TALK and never binds the
    active shrine quest interaction (vertical-slice integrity break).
    """
    stripped = text.strip()
    package = build_scene_package(character)
    if package is None:
        return InterpretResult(kind="passthrough", action_text=stripped)

    intent = parse_action_intent(stripped)
    # L4's UI emits one bounded, engine-owned choice. Do not let a narrator model
    # reinterpret a stat allocation as flavor text or another scene action.
    if intent.kind == ABILITY_SCORE_IMPROVEMENT and not intent.needs_clarification:
        return InterpretResult(kind="passthrough", action_text=stripped)

    proposal = lite_interpret(
        stripped,
        package,
        language=language,
        inventory=list(character.inventory or []),
    )
    # Normal may upgrade soft narrative-only Lite stubs. Provider failure keeps Lite.
    if narration_tier != "lite":
        soft_narrative = (
            proposal is not None
            and proposal.narrative_only
            and not proposal.interaction_id
            and not proposal.approach
            and not proposal.needs_clarification
            and not proposal.unsupported
        )
        if proposal is None or soft_narrative:
            llm_proposal = await interpret_with_llm(stripped, package, settings=settings)
            if llm_proposal is not None:
                proposal = llm_proposal

    if proposal is not None and _proposal_is_scene_bound(proposal):
        proposal = validate_proposal(proposal, package, character)
        if proposal.needs_clarification:
            fallback = _CLARIFY_FALLBACK_CS if language == "cs" else _CLARIFY_FALLBACK_EN
            question = proposal.clarification_question or fallback
            return InterpretResult(
                kind="clarification",
                action_text=stripped,
                player_message=question,
                proposal=proposal,
            )
        if proposal.unsupported:
            msg = proposal.unsupported_message or _UNSUPPORTED_EN
            return InterpretResult(
                kind="unsupported",
                action_text=stripped,
                player_message=msg,
                proposal=proposal,
            )
        if proposal.narrative_only:
            mechanical = proposal.intent_kind or intent.kind
            if mechanical in _MECHANICAL_PASSTHROUGH and not intent.needs_clarification:
                return InterpretResult(
                    kind="passthrough",
                    action_text=proposal.normalized_action or stripped,
                )
            return _narrative_result(
                stripped,
                package,
                language=language,
                hint=proposal.narrative_hint,
            )
        action_text = proposal.normalized_action
        if proposal.intent_kind == "talk" and proposal.target_refs:
            target_id = proposal.target_refs[0].casefold()
            action_text = f"talk to {target_id}: {action_text}"
        return InterpretResult(
            kind="normalized",
            action_text=action_text,
            proposal=proposal,
        )

    # No scene-bound proposal: known mechanical intents still go straight to the engine.
    if intent.kind not in (UNKNOWN, AMBIGUOUS) and not intent.needs_clarification:
        return InterpretResult(kind="passthrough", action_text=stripped)

    if is_clearly_impossible(stripped):
        msg = _UNSUPPORTED_CS if language == "cs" else _UNSUPPORTED_EN
        return InterpretResult(
            kind="unsupported",
            action_text=stripped,
            player_message=msg,
            proposal=StructuredActionProposal(
                interaction_id=None,
                normalized_action=stripped,
                unsupported=True,
                unsupported_message=msg,
            ),
        )
    return _narrative_result(stripped, package, language=language)

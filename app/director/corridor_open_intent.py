"""Sunken Corridor open-intent: natural language → existing ScenePackage handlers.

Maps free-text onto inspect tracks, listen water, stalker save, and waterway travel.
Never rolls dice or mutates world state — only proposes interaction IDs.
"""

from __future__ import annotations

import re
from typing import Any

from .models import StructuredActionProposal

CORRIDOR = "The Sunken Corridor"

_INSPECT_TRACKS = "corridor.inspect_tracks"
_LISTEN_WATER = "corridor.listen_water"
_FACE_STALKER = "corridor.face_stalker"
_FOLLOW_TRAIL = "corridor.follow_stalker_trail"
_FOLLOW_TRACKS = "corridor.follow_tracks_to_shrine"
_FOLLOW_WATERWAY = "corridor.follow_waterway"

_TRACKS_RE = re.compile(
    r"(?:footprint|track|stopy|stopa|šlépěj|slepej|otisk|"
    r"wet (?:print|mark|foot)|mokré? (?:stopy|stopa)|"
    r"inspect.{0,24}(?:print|track|stop)|"
    r"prohléd.{0,24}(?:stop|šlép)|prohled.{0,24}(?:stop|šlép)|"
    r"stud(?:y|uj).{0,24}(?:print|track|stop))",
    re.I,
)

_FOLLOW_TRACKS_RE = re.compile(
    r"(?:follow.{0,40}(?:footprints?|tracks?|wet prints?|prints?)|"
    r"(?:následuj|nasleduj|jdi|jít|jit|půjdu|pujdu|vydej se).{0,40}"
    r"(?:stopy|stopu|stopě|stope|stopách|stopach|šlépěj|slepěj|otisk))",
    re.I,
)

_LISTEN_WATER_RE = re.compile(
    r"(?:listen.{0,32}water|ear.{0,24}water|hear.{0,24}water|"
    r"poslouch.{0,32}vod|ucho.{0,24}vod|naslouch.{0,32}vod|"
    r"poslechni.{0,24}vod|slyš.{0,24}vod)",
    re.I,
)

_STALKER_RE = re.compile(
    r"(?:stalker|pronásledovatel|pronasledovatel|shadow in (?:the )?water|"
    r"listen.{0,40}stalker|face.{0,24}stalker|"
    r"(?:poslouch|naslouch|slyš|slys).{0,40}"
    r"(?:stalker|pronásled|pronasled|nebezpeč|nebezpec)|"
    r"slyš.{0,40}(?:něco|neco).{0,24}vod)",
    re.I,
)

_FOLLOW_TRAIL_RE = re.compile(
    r"(?:follow.{0,40}trail|trail.{0,24}shrine|"
    r"sleduj.{0,32}(?:stop|trail|stopu)|"
    r"jdi.{0,24}(?:ke )?svatyn|go.{0,24}shrine|"
    r"travel.{0,40}shrine)",
    re.I,
)

_FOLLOW_WATERWAY_RE = re.compile(
    r"(?:follow.{0,32}waterway|downstream|underground river|"
    r"sleduj.{0,32}(?:vodní|vodni|tok|řek|rek)|"
    r"(?:jdi|půjdu|pujdu|jít|jit).{0,40}(?:vodní|vodni|cest).{0,24}(?:řek|rek|river)|"
    r"(?:jdi|půjdu|pujdu).{0,32}(?:k )?(?:řece|rece|river)|"
    r"travel.{0,40}(?:underground )?river|"
    r"po vodní cestě|po vodni ceste)",
    re.I,
)

_AMBIGUOUS_RE = re.compile(
    r"(?:něco (?:s |se )?(?:vod|chodb|tunel)|"
    r"zkusím (?:tu |tady )?(?:něco|neco)|"
    r"what should i do.{0,24}(?:corridor|water|tunnel)|"
    r"co (?:mám|mam) (?:udělat|udelat).{0,24}(?:vod|chodb))",
    re.I,
)

_NEGATE_RE = re.compile(
    r"(?:nechci|nebudu|don't|dont|do not|never|not).{0,40}"
    r"(?:listen|poslouch|inspect|prohléd|follow|sleduj|stalker)",
    re.I,
)


def _fold(text: str) -> str:
    return re.sub(r"\s+", " ", text.casefold()).strip()


def _mentions_stalker(text: str) -> bool:
    return bool(re.search(r"(?:stalker|pronásledovatel|pronasledovatel)", _fold(text)))


def classify_corridor_approach(text: str) -> str | None:
    """Return the requested corridor approach without turning travel into inspection."""
    folded = _fold(text)
    if not folded:
        return None
    if _NEGATE_RE.search(folded):
        return "ambiguous"

    hits: list[str] = []
    if _TRACKS_RE.search(folded):
        hits.append("tracks")
    if _FOLLOW_TRACKS_RE.search(folded):
        hits.append("follow_tracks")
    if _LISTEN_WATER_RE.search(folded):
        hits.append("listen_water")
    if _STALKER_RE.search(folded):
        hits.append("stalker")
    if _FOLLOW_TRAIL_RE.search(folded):
        hits.append("follow_trail")
    if _FOLLOW_WATERWAY_RE.search(folded):
        hits.append("follow_waterway")

    # Prefer stalker over generic listen-water when both match (post-warning phrasing).
    if "stalker" in hits and "listen_water" in hits:
        hits = [h for h in hits if h != "listen_water"]
    # "follow the stalker's trail" is travel, not the stalker save.
    if "follow_trail" in hits and "stalker" in hits:
        hits = [h for h in hits if h != "stalker"]
    if "follow_tracks" in hits and "follow_trail" in hits:
        preferred = "follow_trail" if _mentions_stalker(folded) else "follow_tracks"
        discarded = "follow_tracks" if preferred == "follow_trail" else "follow_trail"
        hits = [hit for hit in hits if hit != discarded]
    if "follow_tracks" in hits and "tracks" in hits:
        hits = [h for h in hits if h != "tracks"]
    if "follow_tracks" in hits and "stalker" in hits:
        hits = [h for h in hits if h != "stalker"]
    # Waterway travel phrases often mention water — keep travel, drop bare listen.
    if "follow_waterway" in hits and "listen_water" in hits:
        hits = [h for h in hits if h != "listen_water"]

    if len(hits) > 1:
        return "ambiguous"
    if len(hits) == 1:
        return hits[0]
    if _AMBIGUOUS_RE.search(folded):
        return "ambiguous"
    return None


def corridor_open_intent_proposal(
    text: str,
    package: dict[str, Any],
    *,
    language: str = "en",
) -> StructuredActionProposal | None:
    if package.get("location_id") != CORRIDOR:
        return None

    approach = classify_corridor_approach(text)
    if approach is None:
        return None

    cs = language == "cs"
    interactions = {row["interaction_id"]: row for row in (package.get("interactions") or [])}

    id_by_approach = {
        "tracks": _INSPECT_TRACKS,
        "listen_water": _LISTEN_WATER,
        "stalker": _FACE_STALKER,
        "follow_trail": _FOLLOW_TRAIL,
        "follow_tracks": _FOLLOW_TRACKS,
        "follow_waterway": _FOLLOW_WATERWAY,
    }

    if approach == "ambiguous":
        options: list[str] = []
        if _INSPECT_TRACKS in interactions:
            options.append("prohlédnout mokré stopy" if cs else "study the wet footprints")
        if _LISTEN_WATER in interactions:
            options.append("poslouchat vodu" if cs else "listen to the water")
        if _FACE_STALKER in interactions:
            options.append("naslouchat stalkerovi" if cs else "listen for the waterway stalker")
        if _FOLLOW_TRAIL in interactions:
            options.append("sledovat stopu ke svatyni" if cs else "follow the stalker's trail to the shrine")
        if _FOLLOW_TRACKS in interactions:
            options.append("následovat mokré otisky ke svatyni" if cs else "follow the wet footprints to the shrine")
        if _FOLLOW_WATERWAY in interactions:
            options.append("jít po vodní cestě k řece" if cs else "follow the waterway to the river")
        if not options:
            return StructuredActionProposal(
                interaction_id=None,
                normalized_action=text.strip(),
                narrative_only=True,
                confidence=0.3,
            )
        question = (
            "Co přesně chceš v chodbě zkusit: " + ", nebo ".join(options) + "?"
            if cs
            else "What exactly do you want to try in the corridor: " + ", or ".join(options) + "?"
        )
        return StructuredActionProposal(
            interaction_id=None,
            normalized_action=text.strip(),
            needs_clarification=True,
            clarification_question=question,
            confidence=0.45,
        )

    interaction_id = id_by_approach[approach]
    if approach == "follow_trail":
        if not _mentions_stalker(text) and _FOLLOW_TRACKS in interactions:
            interaction_id = _FOLLOW_TRACKS
    row = interactions.get(interaction_id)
    if not row:
        labels = {
            "tracks": ("Stopy už jsi prozkoumal." if cs else "Those footprints are already studied."),
            "listen_water": (
                "Naslouchání vodě už tady není k dispozici — zkus Mara nebo stalkera."
                if cs
                else "Listening at the water is no longer available — try Mara or the stalker."
            ),
            "stalker": (
                "Stalkerova výzva už je vyřešená."
                if cs
                else "The waterway stalker challenge is already resolved."
            ),
            "follow_trail": (
                "Stopa pronásledovatele se ještě neukázala."
                if cs
                else "The stalker has not revealed a trail yet."
            ),
            "follow_tracks": (
                "Stopy zatím neukazují cestu — nejdřív je prohlédni."
                if cs
                else "The footprints do not reveal a route yet — study them first."
            ),
            "follow_waterway": (
                "Cesta k řece tu teď není nabízená — možná nejdřív varování od Mary."
                if cs
                else "The waterway travel option is not available — Mara's warning may be required first."
            ),
        }
        if approach == "follow_trail" and _mentions_stalker(text):
            if _FOLLOW_TRACKS in interactions:
                labels[approach] = (
                    "Stopa pronásledovatele ještě není odhalená. Mokré otisky vedou ke svatyni; chceš sledovat je, nebo nejdřív zjistit, co číhá ve vodě?"
                    if cs
                    else "The stalker's trail is not marked yet. Wet footprints lead to the shrine; do you want those, or to find what is moving in the water first?"
                )
            elif _FACE_STALKER in interactions:
                labels[approach] = (
                    "Stopa pronásledovatele se ještě neukázala. Nejdřív se můžeš připravit a zjistit, co se skrývá ve vodě."
                    if cs
                    else "The stalker has not revealed a trail yet. You can prepare and find what is moving in the water first."
                )
        elif approach in {"follow_trail", "follow_tracks"} and _INSPECT_TRACKS in interactions:
            labels[approach] = (
                "Mokré otisky zatím neukazují cestu — nejdřív je prohlédni."
                if cs
                else "The wet footprints do not reveal a route yet — study them first."
            )
        return StructuredActionProposal(
            interaction_id=None,
            normalized_action=text.strip(),
            needs_clarification=True,
            clarification_question=labels[approach],
            confidence=0.5,
        )

    intent_kind = (
        "travel"
        if approach in ("follow_trail", "follow_tracks", "follow_waterway")
        else "inspect"
    )
    if approach == "stalker":
        intent_kind = "skill"
    return StructuredActionProposal(
        interaction_id=interaction_id,
        normalized_action=row.get("suggested_action_text") or text.strip(),
        intent_kind=intent_kind,
        confidence=0.88,
        target_refs=(),
    )

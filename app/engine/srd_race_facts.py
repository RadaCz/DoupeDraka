"""Race reference facts from pinned 5e-bits race rows."""

from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache

from .ruleset_v1 import MVP_RACES
from .srd_catalog import pinned_rows


@dataclass(frozen=True)
class RaceTraitFact:
    name: str
    desc_preview: str


@dataclass(frozen=True)
class RaceFactSpec:
    pin_index: str
    name: str
    speed_ft: int
    size: str
    ability_bonuses: tuple[tuple[str, int], ...]
    traits: tuple[RaceTraitFact, ...]
    classification: str = "pin_race"


@dataclass(frozen=True)
class RacePinCoverageReport:
    pin_race_count: int
    mvp_race_count: int
    mvp_with_pin_facts: int


def _races_by_index() -> dict[str, dict]:
    return {str(row.get("index") or ""): row for row in pinned_rows("races")}


def _ability_bonuses(row: dict) -> tuple[tuple[str, int], ...]:
    bonuses = row.get("ability_bonuses")
    if not isinstance(bonuses, list):
        return ()
    out: list[tuple[str, int]] = []
    for item in bonuses:
        if not isinstance(item, dict):
            continue
        ab = item.get("ability_score")
        bonus = item.get("bonus")
        if isinstance(ab, dict) and ab.get("index") is not None and bonus is not None:
            out.append((str(ab["index"]).casefold(), int(bonus)))
    return tuple(out)


def race_speed_ft_from_pin(race_index: str) -> int | None:
    facts = resolve_race_facts_from_pin(race_index)
    return facts.speed_ft if facts is not None else None


def resolve_race_facts_from_pin(race_index: str) -> RaceFactSpec | None:
    key = str(race_index or "").strip().casefold()
    row = _races_by_index().get(key)
    if row is None:
        return None
    speed = row.get("speed")
    speed_ft = 30
    if isinstance(speed, int):
        speed_ft = speed
    elif isinstance(speed, str) and speed.strip().isdigit():
        speed_ft = int(speed.strip())
    traits_block = row.get("traits")
    traits: list[RaceTraitFact] = []
    if isinstance(traits_block, list):
        for item in traits_block:
            if not isinstance(item, dict) or not item.get("name"):
                continue
            desc = item.get("desc")
            preview = ""
            if isinstance(desc, list):
                preview = " ".join(str(p) for p in desc)[:180]
            elif isinstance(desc, str):
                preview = desc[:180]
            traits.append(RaceTraitFact(name=str(item["name"]), desc_preview=preview))
    return RaceFactSpec(
        pin_index=key,
        name=str(row.get("name") or key),
        speed_ft=speed_ft,
        size=str(row.get("size") or "Medium"),
        ability_bonuses=_ability_bonuses(row),
        traits=tuple(traits),
    )


@lru_cache(maxsize=1)
def compute_race_pin_coverage() -> RacePinCoverageReport:
    pin_count = len(pinned_rows("races"))
    mvp = tuple(MVP_RACES)
    with_pin = sum(1 for r in mvp if resolve_race_facts_from_pin(r) is not None)
    return RacePinCoverageReport(
        pin_race_count=pin_count,
        mvp_with_pin_facts=with_pin,
        mvp_race_count=len(mvp),
    )
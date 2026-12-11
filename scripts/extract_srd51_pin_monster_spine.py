"""Inventory pin monster facts for engine ``encounters.MONSTERS`` keys (no PDF).

Regenerate:

    PYTHONPATH=. python scripts/extract_srd51_pin_monster_spine.py

Output: ``data/srd/srd51_monster_spine_traits.json``

Maps Chapter One (and engine) monster template keys to 5e-bits rows plus trait
names for gap tracking against ``SRD_UNMAPPED_MONSTER_TRAITS``.
"""

from __future__ import annotations

import json
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
OUT_PATH = REPO / "data" / "srd" / "srd51_monster_spine_traits.json"


def _trait_names(row: dict, key: str) -> list[str]:
    block = row.get(key)
    if not isinstance(block, list):
        return []
    out: list[str] = []
    for item in block:
        if isinstance(item, dict) and item.get("name"):
            out.append(str(item["name"]))
    return out


def _action_summaries(row: dict) -> list[dict]:
    actions = row.get("actions")
    if not isinstance(actions, list):
        return []
    summaries: list[dict] = []
    for act in actions:
        if not isinstance(act, dict):
            continue
        summaries.append(
            {
                "name": act.get("name"),
                "attack_bonus": act.get("attack_bonus"),
                "damage": act.get("damage"),
                "desc_preview": (str(act.get("desc") or ""))[:240],
            }
        )
    return summaries


def build_artifact() -> dict:
    from app.engine import encounters
    from app.engine.srd_catalog import pinned_rows

    by_index = {str(r.get("index") or ""): r for r in pinned_rows("monsters")}

    entries: list[dict] = []
    for template_key, template in sorted(encounters.MONSTERS.items()):
        pin_row = by_index.get(template_key)
        unmapped = encounters.SRD_UNMAPPED_MONSTER_TRAITS.get(template_key, ())
        entry: dict = {
            "engine_key": template_key,
            "engine_display": template.name,
            "house_boss": template_key == "bell_warden",
            "pin_index_match": template_key if pin_row else None,
            "engine_unmapped_trait_notes": list(unmapped),
        }
        if pin_row:
            entry["pin_name"] = pin_row.get("name")
            entry["pin_challenge_rating"] = pin_row.get("challenge_rating")
            entry["pin_xp"] = pin_row.get("xp")
            entry["pin_ac"] = pin_row.get("armor_class")
            entry["pin_hp"] = (pin_row.get("hit_points") or pin_row.get("hit_points_roll"))
            entry["damage_vulnerabilities"] = pin_row.get("damage_vulnerabilities") or []
            entry["damage_resistances"] = pin_row.get("damage_resistances") or []
            entry["damage_immunities"] = pin_row.get("damage_immunities") or []
            entry["condition_immunities"] = pin_row.get("condition_immunities") or []
            entry["special_ability_names"] = _trait_names(pin_row, "special_abilities")
            entry["action_summaries"] = _action_summaries(pin_row)
        elif template_key == "bandit_captain_alerted":
            entry["pin_index_match"] = None
            entry["derived_from"] = "bandit_captain (house tuned variant)"
        entries.append(entry)

    return {
        "source": "data/srd/5e-bits-2014/5e-SRD-Monsters.json",
        "extractor": "scripts/extract_srd51_pin_monster_spine.py",
        "engine_monster_template_count": len(encounters.MONSTERS),
        "pin_monster_row_count": len(by_index),
        "entries": entries,
    }


def main() -> None:
    artifact = build_artifact()
    OUT_PATH.write_text(json.dumps(artifact, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(
        f"wrote {OUT_PATH} ({artifact['engine_monster_template_count']} engine keys, "
        f"pin rows {artifact['pin_monster_row_count']})"
    )


if __name__ == "__main__":
    main()
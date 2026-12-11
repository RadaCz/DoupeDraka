"""Build a spell combat manifest from the pinned 5e-bits 2014 JSON (no PDF).

Regenerate:

    PYTHONPATH=. python scripts/extract_srd51_pin_spell_combat_index.py

Output: ``data/srd/srd51_spell_combat_index.json``

Purpose: audit which pin spells expose ``damage`` / ``attack_type`` fields that
``app/engine/srd_spell_effects.py`` can consume vs legacy ``MODELED_SPELL_EFFECTS``.
"""

from __future__ import annotations

import json
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
OUT_PATH = REPO / "data" / "srd" / "srd51_spell_combat_index.json"


def build_artifact() -> dict:
    from app.engine.spells import MODELED_SPELL_EFFECTS, SPELL_UNMAPPED_RIDERS
    from app.engine.srd_catalog import pinned_rows
    from app.engine.srd_spell_effects import (
        compute_srd_effect_coverage,
        srd_combat_effect,
        srd_spell_effect,
        srd_spell_has_combat_effect,
    )

    spells: list[dict] = []
    expressible = 0
    modeled_keys = set(MODELED_SPELL_EFFECTS)

    for row in pinned_rows("spells"):
        name = str(row.get("name") or "").strip()
        if not name:
            continue
        effect = srd_spell_effect(name, caster_level=5, slot_level=3)
        pin_ok = srd_spell_has_combat_effect(name)
        if pin_ok:
            expressible += 1
        damage = row.get("damage")
        has_damage = isinstance(damage, list) and bool(damage)
        entry = {
            "index": row.get("index"),
            "name": name,
            "level": row.get("level"),
            "school_index": (row.get("school") or {}).get("index")
            if isinstance(row.get("school"), dict)
            else None,
            "attack_type": row.get("attack_type"),
            "has_damage_block": has_damage,
            "pin_combat_expressible": pin_ok,
            "pin_effect_kind": effect.kind if effect else None,
            "pin_effect_dice_sample": effect.dice if effect else None,
            "pin_combat_kind": effect.kind if effect and pin_ok else None,
            "pin_combat_dice_sample": effect.dice if effect and pin_ok else None,
            "modeled_spell_effect": name in modeled_keys,
            "spell_unmapped_riders": list(SPELL_UNMAPPED_RIDERS.get(name, ())),
        }
        spells.append(entry)

    coverage = compute_srd_effect_coverage()
    return {
        "source": "data/srd/5e-bits-2014/5e-SRD-Spells.json",
        "extractor": "scripts/extract_srd51_pin_spell_combat_index.py",
        "source_note": "Pin snapshot only; complements srd51_spells.json (PDF extract).",
        "spell_count": len(spells),
        "pin_combat_expressible_count": expressible,
        "generic_effect_tuple_count": coverage.generic_tuple,
        "generic_combat_tuple_count": coverage.generic_combat_only,
        "engine_modeled_in_registry_count": coverage.engine_modeled_in_registry,
        "manual_override_only_count": coverage.manual_override_only,
        "neither_mapped_count": coverage.neither_mapped,
        "with_unmapped_riders_count": coverage.with_unmapped_riders,
        "modeled_spell_effects_count": len(MODELED_SPELL_EFFECTS),
        "modeled_and_pin_expressible": sum(
            1 for s in spells if s["modeled_spell_effect"] and s["pin_combat_expressible"]
        ),
        "spells": spells,
    }


def main() -> None:
    artifact = build_artifact()
    OUT_PATH.write_text(json.dumps(artifact, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"wrote {OUT_PATH} ({artifact['spell_count']} spells, expressible {artifact['pin_combat_expressible_count']})")


if __name__ == "__main__":
    main()
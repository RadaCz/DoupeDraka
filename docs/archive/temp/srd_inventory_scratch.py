"""One-off SRD vs engine inventory (scratch)."""
from __future__ import annotations

import json
import re
import inspect
from pathlib import Path

from app.engine.srd_catalog import pinned_rows, PIN_FILES, srd_condition_ids, srd_damage_type_ids
from app.engine.spells import MODELED_SPELL_EFFECTS, SPELL_CASTING_META
from app.engine.ruleset_v1 import MVP_CLASSES, MVP_RACES, MAX_MVP_LEVEL
from app.engine import encounters, equipment, class_features, conditions, race_features
from app.engine import economy_balance, reference

ROOT = Path("data/srd")


def main() -> None:
    pin = {d: len(pinned_rows(d)) for d in PIN_FILES}
    print("PIN", pin)
    print("MODELED_SPELL_EFFECTS", len(MODELED_SPELL_EFFECTS))
    print("SPELL_CASTING_META", len(SPELL_CASTING_META))
    pin_spell_names = {row["name"] for row in pinned_rows("spells")}
    modeled_in_pin = sum(1 for n in MODELED_SPELL_EFFECTS if n in pin_spell_names)
    print("modeled spells also in pin by name", modeled_in_pin)

    s51 = {}
    for f in sorted(ROOT.glob("srd51_*.json")):
        data = json.loads(f.read_text(encoding="utf-8"))
        if isinstance(data, list):
            s51[f.name] = len(data)
        elif isinstance(data, dict):
            s51[f.name] = len(data)
    print("srd51 files", len(s51))
    for k, v in sorted(s51.items(), key=lambda x: -x[1])[:12]:
        print(" ", k, v)

    print("MONSTERS engine", len(encounters.MONSTERS))
    print("pin monsters", pin["monsters"])
    print("WEAPONS", len(equipment.WEAPONS), "ARMORS", len(equipment.ARMORS))
    pin_eq = len(pinned_rows("equipment"))
    print("pin equipment rows", pin_eq)

    rules = conditions.SRD_CONDITION_RULES
    partial = sum(1 for v in rules.values() if v.get("unmapped"))
    print("SRD_CONDITION_RULES", len(rules), "with unmapped clauses", partial)
    print("pin conditions", len(srd_condition_ids()))

    uses = re.findall(r"def (use_[a-z_]+)", inspect.getsource(class_features))
    print("use handlers", len(uses), uses)

    races_pin = {row["index"] for row in pinned_rows("races")}
    classes_pin = {row["index"] for row in pinned_rows("classes")}
    print("pin races", len(races_pin), "mvp", MVP_RACES)
    print("pin classes", len(classes_pin), "mvp", MVP_CLASSES)

    traits_modeled = deferred = 0
    for race, traits in race_features.MVP_RACE_TRAITS.items():
        for t in traits:
            if t.modeled:
                traits_modeled += 1
            if t.deferred:
                deferred += 1
    print("mvp race traits modeled/deferred", traits_modeled, deferred)

    if hasattr(economy_balance, "PRICE_TABLE"):
        print("economy PRICE_TABLE", len(economy_balance.PRICE_TABLE))


if __name__ == "__main__":
    main()
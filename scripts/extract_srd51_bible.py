"""Extract SRD 5.1 domains as structured entries, one JSON file each.

Raw page dumps are not the output. Regeneration:

    python scripts/extract_srd51_bible.py

The PDF is gitignored (``SRD_CC_v5.1.pdf``). CI checks the JSON.

Heuristics (this file is the record):

- pypdf has no usable outline. ``\\r`` is a word separator, not a line
  break. Visual lines are ``\\n``. Header lines are dropped.
- A spell is the line before a level line (``evocation cantrip`` or
  ``3rd-level evocation``). The next lines are Casting Time, Range,
  Components, and Duration, then the description.
- A weapon or armor row is a table line with a coin cost and ``lb.``
- A race or class starts at its name on its own line.
- A monster starts at a size/type/alignment line. The name is the
  previous line. Armor Class, Hit Points, and Speed are read from the
  following lines.
- A magic item is the line before a type line that names a rarity.
- A skill is one of the eighteen PHB skills written as ``Name. text``.
- Conditions stay in ``srd51_conditions_damage.json`` (existing extractor).
- Unicode dashes are folded only so the level line can be recognized.
  Description text is otherwise the PDF line text joined by spaces.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
PDF_PATH = REPO / "SRD_CC_v5.1.pdf"
OUT_DIR = REPO / "data" / "srd"

_DASHES = re.compile(r"[-\u2010\u2011\u2012\u2013\u2014\u2212‐‑–—]+")
_LEVEL_LINE = re.compile(
    r"^(?:(?P<cantrip_school>[A-Za-z]+)\s+cantrip|(?P<level>\d+)(?:st|nd|rd|th)-level\s+(?P<school>[A-Za-z]+)(?:\s+\(ritual\))?)$",
    re.IGNORECASE,
)
_FIELD = re.compile(r"^(Casting Time|Range|Components|Duration):\s*(.*)$")
_WEAPON = re.compile(
    r"^(?P<name>.+?)\s+(?P<cost>\d+)\s+(?P<coin>cp|sp|gp|pp)\s+"
    r"(?P<damage>\d+d\d+|\d+|—)\s+"
    r"(?P<damage_type>bludgeoning|piercing|slashing|—)\s+"
    r"(?P<weight>\d+)\s+lb\.\s*(?P<properties>.*)$",
    re.IGNORECASE,
)
_ARMOR = re.compile(
    r"^(?P<name>.+?)\s+(?P<cost>\d+)\s+(?P<coin>cp|sp|gp)\s+"
    r"(?P<armor_class>.+?)\s+(?P<weight>\d+)\s+lb\.\s*$",
    re.IGNORECASE,
)
_GEAR_ROW = re.compile(
    r"^(?P<name>[A-Z][A-Za-z'’(), -]{1,40}?)\s+(?P<cost>\d+)\s+(?P<coin>cp|sp|gp|pp)\s+"
    r"(?P<weight>[\d./]+)\s+lb\.\s*$"
)
_GEAR_DESC = re.compile(r"^([A-Z][A-Za-z'’ -]{2,40})\.\s+(\S.*)$")
_MONSTER_TYPE = re.compile(
    r"^(Tiny|Small|Medium|Large|Huge|Gargantuan)\s+\S.+,",
    re.IGNORECASE,
)
_AC = re.compile(r"^Armor Class\s+(.+)$", re.IGNORECASE)
_HP = re.compile(r"^Hit Points\s+(.+)$", re.IGNORECASE)
_SPEED = re.compile(r"^Speed\s+(.+)$", re.IGNORECASE)
_CHALLENGE = re.compile(r"^Challenge\s+(.+)$", re.IGNORECASE)
_ITEM_TYPE = re.compile(
    r"^(Wondrous item|Weapon|Armor|Ring|Rod|Staff|Wand|Potion|Scroll|Ammunition)\b.*,\s*"
    r"(common|uncommon|rare|very rare|legendary|rarity varies|artifact)\b",
    re.IGNORECASE,
)
_HIT_DICE = re.compile(
    r"Hit Dice:\s*(1d\d+)\s+per\s+([a-z]+)\s+level",
    re.IGNORECASE,
)
_SKILL_LINE = re.compile(
    r"^(Acrobatics|Animal Handling|Arcana|Athletics|Deception|History|Insight|"
    r"Intimidation|Investigation|Medicine|Nature|Perception|Performance|Persuasion|"
    r"Religion|Sleight of Hand|Stealth|Survival)\.\s+(.+)$"
)

RACE_NAMES = (
    "Dwarf",
    "Elf",
    "Halfling",
    "Human",
    "Dragonborn",
    "Gnome",
    "Half-Elf",
    "Half-Orc",
    "Tiefling",
)
CLASS_NAMES = (
    "Barbarian",
    "Bard",
    "Cleric",
    "Druid",
    "Fighter",
    "Monk",
    "Paladin",
    "Ranger",
    "Rogue",
    "Sorcerer",
    "Warlock",
    "Wizard",
)
SECTION_TITLES = (
    "Races",
    "Classes",
    "Beyond 1st Level",
    "Equipment",
    "Feats",
    "Using Ability Scores",
    "Adventuring",
    "Combat",
    "Spellcasting",
    "Spells",
    "Monsters",
    "Magic Items",
    "Conditions",
    "Traps",
    "Poisons",
    "Madness",
    "Objects",
    "Sentient Magic Items",
    "Artifacts",
    "Nonplayer Characters",
    "Languages",
    "Inspiration",
    "Multiclassing",
    "Alignment",
    "Personality and Background",
    "Damage Types",
)
WEAPON_CATEGORIES = (
    "Simple Melee Weapons",
    "Simple Ranged Weapons",
    "Martial Melee Weapons",
    "Martial Ranged Weapons",
)
ARMOR_CATEGORIES = ("Light Armor", "Medium Armor", "Heavy Armor", "Shields")
COMBAT_HEADINGS = (
    "The Order of Combat",
    "Surprise",
    "Initiative",
    "Movement and Position",
    "Actions in Combat",
    "Making an Attack",
    "Attack Rolls",
    "Melee Attacks",
    "Ranged Attacks",
    "Opportunity Attacks",
    "Two-Weapon Fighting",
    "Grappling",
    "Shoving a Creature",
    "Cover",
    "Damage and Healing",
    "Critical Hits",
    "Damage Resistance and Vulnerability",
    "Dropping to 0 Hit Points",
    "Knocking a Creature Out",
    "Mounted Combat",
    "Underwater Combat",
)


def _clean_line(line: str) -> str:
    line = (
        line.replace("\u00ad", "")
        .replace("\u200b", "")
        .replace("\u00a0", " ")
        .replace("\t", " ")
        .replace("’", "'")
        .replace("`", "'")
    )
    return re.sub(r"[ ]+", " ", line).strip()


def _lines(raw: str) -> list[str]:
    raw = raw.replace("\r", " ")
    return [cleaned for line in raw.split("\n") if (cleaned := _clean_line(line))]


def _fold(line: str) -> str:
    return _DASHES.sub("-", line)


def _is_header(line: str) -> bool:
    return line.startswith("System Reference Document") or line.startswith("System  Reference")


def load_pages(pdf_path: Path) -> list[dict]:
    from pypdf import PdfReader

    if not pdf_path.is_file():
        raise FileNotFoundError(pdf_path)
    reader = PdfReader(str(pdf_path))
    pages = []
    for index, page in enumerate(reader.pages):
        pages.append({"page": index + 1, "lines": [ln for ln in _lines(page.extract_text() or "") if not _is_header(ln)]})
    return pages


def _iter_lines(pages: list[dict]):
    for page in pages:
        for line in page["lines"]:
            yield page["page"], line


def _page_text(lines: list[str]) -> str:
    return " ".join(lines)


def chapter_index(pages: list[dict]) -> list[dict]:
    """Major sections in document order. A heading that also appears inside a class is ignored."""

    def first(predicate) -> int:
        for page in pages:
            if predicate(int(page["page"]), page["lines"]):
                return int(page["page"])
        raise RuntimeError("SRD chapter anchor not found")

    specs = (
        ("Legal Information", lambda page, lines: page == 1),
        ("Races", lambda page, lines: page < 10 and "Races" in lines),
        ("Classes", lambda page, lines: "Barbarian" in lines and any("Hit Dice: 1d12" in line for line in lines)),
        ("Beyond 1st Level", lambda page, lines: "Beyond 1st Level" in lines),
        ("Equipment", lambda page, lines: page >= 60 and "Equipment" in lines),
        ("Feats", lambda page, lines: page >= 70 and "Feats" in lines),
        ("Using Ability Scores", lambda page, lines: page >= 70 and "Using Ability" in lines),
        ("Adventuring", lambda page, lines: page >= 80 and "Time" in lines and "passage of time" in _page_text(lines)),
        ("Combat", lambda page, lines: "The Order of Combat" in lines),
        ("Spellcasting", lambda page, lines: page >= 90 and "Spellcasting" in lines and "Magic permeates" in _page_text(lines)),
        ("Spell Lists", lambda page, lines: "Spell Lists" in lines),
        ("Spell Descriptions", lambda page, lines: "Spell Descriptions" in lines),
        ("Traps", lambda page, lines: page >= 180 and "Traps" in lines),
        ("Diseases", lambda page, lines: page >= 190 and "Diseases" in lines),
        ("Madness", lambda page, lines: page >= 190 and "Madness" in lines),
        ("Objects", lambda page, lines: page >= 190 and "Objects" in lines and "destructible" in _page_text(lines)),
        ("Poisons", lambda page, lines: page >= 190 and "Poisons" in lines),
        ("Magic Items", lambda page, lines: page >= 200 and "Magic Items" in lines),
        ("Monsters", lambda page, lines: page >= 240 and "Monsters" in lines and "stat block" in _page_text(lines)),
        ("Conditions", lambda page, lines: page >= 350 and "Conditions" in lines),
        ("Fantasy-Historical Pantheons", lambda page, lines: any("Appendix PH-B" in line for line in lines)),
        ("Planes of Existence", lambda page, lines: any("Appendix PH-C" in line for line in lines)),
        ("Miscellaneous Creatures", lambda page, lines: any("Appendix MM-A" in line for line in lines)),
        ("Nonplayer Characters", lambda page, lines: any("Appendix MM-B" in line for line in lines)),
    )
    found: list[dict] = []
    last = 0
    for name, predicate in specs:
        start = first(predicate)
        if start < last:
            raise RuntimeError(f"SRD chapter out of order: {name} at {start}")
        found.append({"name": name, "pdf_page": start})
        last = start
    return found


def _chapter_end(chapters: list[dict], name: str, last_page: int) -> int:
    for index, chapter in enumerate(chapters):
        if chapter["name"] == name:
            if index + 1 < len(chapters):
                return int(chapters[index + 1]["pdf_page"]) - 1
            return last_page
    raise RuntimeError(name)


def extract_prose(
    pages: list[dict],
    section: str,
    start: int,
    end: int,
    headings: tuple[str, ...],
) -> dict[str, dict]:
    flat = [(page, line) for page, line in _iter_lines(pages) if start <= page <= end]
    wanted = set(headings)
    starts = [index for index, (_page, line) in enumerate(flat) if line in wanted]
    entries: dict[str, dict] = {}
    if not starts:
        body = " ".join(line for _page, line in flat).strip()
        if len(body) < 80:
            raise RuntimeError(f"{section} extract is empty ({start}-{end})")
        entries[section] = {"name": section, "section": section, "pdf_page": start, "body": body}
        return entries
    for pos, index in enumerate(starts):
        name = flat[index][1]
        stop = starts[pos + 1] if pos + 1 < len(starts) else len(flat)
        body = " ".join(flat[i][1] for i in range(index + 1, stop)).strip()
        key = name.casefold()
        if key in entries:
            continue
        entries[key] = {
            "name": name,
            "section": section,
            "pdf_page": flat[index][0],
            "body": body or name,
        }
    return dict(sorted(entries.items()))


def _valid_spell_name(name: str) -> bool:
    if not name or len(name) > 48 or len(name) < 3:
        return False
    if name.endswith(".") or name.startswith("At Higher"):
        return False
    if any(ch.isdigit() for ch in name):
        return False
    lowered = name.casefold()
    if lowered.endswith(" spells") or lowered in {"cantrips", "spellcasting", "spells"}:
        return False
    return True


def extract_spells(pages: list[dict]) -> dict[str, dict]:
    flat = [(page, line) for page, line in _iter_lines(pages)]
    spells: dict[str, dict] = {}
    level_at = []
    for index, (page, line) in enumerate(flat):
        if _LEVEL_LINE.match(_fold(line)):
            level_at.append(index)
    for pos, index in enumerate(level_at):
        if index == 0:
            continue
        name = flat[index - 1][1]
        if not _valid_spell_name(name):
            continue
        match = _LEVEL_LINE.match(_fold(flat[index][1]))
        assert match is not None
        if match.group("cantrip_school"):
            level = 0
            school = match.group("cantrip_school").casefold()
        else:
            level = int(match.group("level"))
            school = match.group("school").casefold()
        end = level_at[pos + 1] - 1 if pos + 1 < len(level_at) else min(index + 80, len(flat))
        # Drop the next spell's name line from this body.
        body = [flat[i][1] for i in range(index + 1, end)]
        fields, description = _spell_fields(body)
        if "casting_time" not in fields or "duration" not in fields:
            continue
        key = name.casefold()
        if key in spells:
            continue
        spells[key] = {
            "name": name,
            "level": level,
            "school": school,
            "casting_time": fields.get("casting_time", ""),
            "range": fields.get("range", ""),
            "components": fields.get("components", ""),
            "duration": fields.get("duration", ""),
            "description": description,
            "pdf_page": flat[index][0],
        }
    if len(spells) < 100:
        raise RuntimeError(f"spell extract looks truncated: {len(spells)}")
    return dict(sorted(spells.items()))


def _spell_fields(body: list[str]) -> tuple[dict[str, str], str]:
    order = ["casting_time", "range", "components", "duration"]
    labels = {
        "Casting Time": "casting_time",
        "Range": "range",
        "Components": "components",
        "Duration": "duration",
    }
    fields: dict[str, str] = {}
    expecting = 0
    desc: list[str] = []
    mode = "fields"
    current: str | None = None
    buf: list[str] = []

    def flush() -> None:
        nonlocal current, buf
        if current:
            fields[current] = " ".join(buf).strip()
        current = None
        buf = []

    for line in body:
        match = _FIELD.match(line)
        if mode == "fields" and match and labels[match.group(1)] == order[expecting]:
            flush()
            current = order[expecting]
            buf = [match.group(2)] if match.group(2) else []
            expecting += 1
            if expecting == len(order):
                mode = "after_duration"
            continue
        if mode == "fields" and current:
            buf.append(line)
            continue
        if mode == "after_duration":
            if line[:1].islower():
                buf.append(line)
                continue
            flush()
            mode = "description"
        if mode == "description":
            desc.append(line)
    if mode != "description":
        flush()
    return fields, " ".join(desc).strip()


def extract_equipment(pages: list[dict]) -> dict[str, list[dict]]:
    weapons: list[dict] = []
    armor: list[dict] = []
    gear: list[dict] = []
    category = ""
    armor_category = ""
    describing = False
    gear_name = ""
    gear_buf: list[str] = []
    gear_page = 0

    def flush_gear() -> None:
        nonlocal gear_name, gear_buf
        if gear_name:
            gear.append(
                {
                    "name": gear_name,
                    "category": "adventuring gear",
                    "description": " ".join(gear_buf).strip(),
                    "pdf_page": gear_page,
                }
            )
        gear_name = ""
        gear_buf = []

    for page, line in _iter_lines(pages):
        if line in WEAPON_CATEGORIES:
            category = line
            describing = False
            flush_gear()
            continue
        if line in ARMOR_CATEGORIES:
            armor_category = line
            category = ""
            describing = False
            flush_gear()
            continue
        if line == "Adventuring Gear":
            describing = True
            category = ""
            flush_gear()
            continue
        if line in SECTION_TITLES and line != "Equipment":
            describing = False
            flush_gear()
        weapon = _WEAPON.match(line)
        if weapon and category:
            weapons.append(
                {
                    "name": weapon.group("name").strip(),
                    "category": category,
                    "cost": f"{weapon.group('cost')} {weapon.group('coin')}",
                    "damage": weapon.group("damage"),
                    "damage_type": weapon.group("damage_type").casefold(),
                    "weight": f"{weapon.group('weight')} lb.",
                    "properties": weapon.group("properties").strip(" —-"),
                    "pdf_page": page,
                }
            )
            continue
        piece = _ARMOR.match(line)
        if piece and armor_category and not category:
            armor.append(
                {
                    "name": piece.group("name").strip(),
                    "category": armor_category,
                    "cost": f"{piece.group('cost')} {piece.group('coin')}",
                    "armor_class": piece.group("armor_class").strip(),
                    "weight": f"{piece.group('weight')} lb.",
                    "pdf_page": page,
                }
            )
            continue
        row = _GEAR_ROW.match(line)
        if row and not category and not armor_category and 60 <= page <= 80:
            gear.append(
                {
                    "name": row.group("name").strip(),
                    "category": "adventuring gear",
                    "cost": f"{row.group('cost')} {row.group('coin')}",
                    "weight": f"{row.group('weight')} lb.",
                    "description": "",
                    "pdf_page": page,
                }
            )
            continue
        if describing:
            desc = _GEAR_DESC.match(line)
            if desc:
                flush_gear()
                gear_name = desc.group(1)
                gear_buf = [desc.group(2)]
                gear_page = page
            elif gear_name:
                gear_buf.append(line)
    flush_gear()
    # De-duplicate gear descriptions by name.
    gear_by_name: dict[str, dict] = {}
    for item in gear:
        key = item["name"].casefold()
        existing = gear_by_name.get(key)
        if existing is None:
            gear_by_name[key] = item
            continue
        if item.get("description") and not existing.get("description"):
            existing["description"] = item["description"]
        if item.get("cost") and not existing.get("cost"):
            existing["cost"] = item["cost"]
            existing["weight"] = item.get("weight", "")
    if len(weapons) < 20:
        raise RuntimeError(f"weapon extract looks truncated: {len(weapons)}")
    return {
        "weapons": weapons,
        "armor": armor,
        "adventuring_gear": list(gear_by_name.values()),
    }


def _slice_named(pages: list[dict], names: tuple[str, ...], start_page: int) -> list[dict]:
    flat = [(page, line) for page, line in _iter_lines(pages) if page >= start_page]
    starts = [i for i, (_, line) in enumerate(flat) if line in names]
    blocks = []
    for pos, index in enumerate(starts):
        name = flat[index][1]
        end = starts[pos + 1] if pos + 1 < len(starts) else min(index + 400, len(flat))
        body = [flat[i][1] for i in range(index + 1, end)]
        # Stop a block early at the next major section title.
        trimmed = []
        for line in body:
            if line in SECTION_TITLES:
                break
            trimmed.append(line)
        blocks.append({"name": name, "pdf_page": flat[index][0], "lines": trimmed})
    return blocks


def extract_races(pages: list[dict]) -> dict[str, dict]:
    races: dict[str, dict] = {}
    for block in _slice_named(pages, RACE_NAMES, 3):
        body = " ".join(block["lines"]).strip()
        if "Ability Score Increase" not in body and block["name"] not in races:
            # Subrace-like false hits before the real entry. Keep the first
            # block that actually states the ability increase; else keep body.
            pass
        key = block["name"].casefold()
        if key in races and "Ability Score Increase" in races[key]["description"]:
            continue
        traits = []
        for line in block["lines"]:
            if ". " in line and line.split(". ", 1)[0].istitle() and len(line.split(". ", 1)[0]) < 42:
                label, text = line.split(". ", 1)
                if label not in {"System Reference Document"}:
                    traits.append({"name": label, "text": text})
        races[key] = {
            "name": block["name"],
            "description": body,
            "traits": traits,
            "pdf_page": block["pdf_page"],
        }
    if "dwarf" not in races or "elf" not in races:
        raise RuntimeError(f"race extract missing core races: {sorted(races)}")
    return dict(sorted(races.items()))


def extract_classes(pages: list[dict]) -> dict[str, dict]:
    classes: dict[str, dict] = {}
    for block in _slice_named(pages, CLASS_NAMES, 7):
        body = " ".join(block["lines"]).strip()
        hit = _HIT_DICE.search(body)
        if not hit:
            continue
        key = block["name"].casefold()
        if key in classes:
            continue
        classes[key] = {
            "name": block["name"],
            "hit_dice": hit.group(1),
            "description": body,
            "pdf_page": block["pdf_page"],
        }
    if len(classes) < 12:
        raise RuntimeError(f"class extract looks truncated: {sorted(classes)}")
    return dict(sorted(classes.items()))


def _previous_name(flat: list[tuple[int, str]], index: int) -> str | None:
    if index == 0:
        return None
    name = flat[index - 1][1]
    if len(name) > 40 or name.endswith(".") or name in SECTION_TITLES:
        return None
    if name.startswith("Armor Class") or name.startswith("Hit Points") or name.startswith("Speed"):
        return None
    return name


def extract_monsters(pages: list[dict]) -> dict[str, dict]:
    flat = [(page, line) for page, line in _iter_lines(pages)]
    starts = []
    for index, (page, line) in enumerate(flat):
        if page < 180:
            continue
        if _MONSTER_TYPE.match(line):
            name = _previous_name(flat, index)
            if name:
                starts.append(index)
    monsters: dict[str, dict] = {}
    for pos, index in enumerate(starts):
        name = flat[index - 1][1]
        end = starts[pos + 1] - 1 if pos + 1 < len(starts) else min(index + 80, len(flat))
        chunk = [flat[i][1] for i in range(index, end)]
        ac = hp = speed = challenge = ""
        for line in chunk:
            if not ac and (match := _AC.match(line)):
                ac = match.group(1).strip()
            elif not hp and (match := _HP.match(line)):
                hp = match.group(1).strip()
            elif not speed and (match := _SPEED.match(line)):
                speed = match.group(1).strip()
            elif not challenge and (match := _CHALLENGE.match(line)):
                challenge = match.group(1).strip()
        if not ac or not hp:
            continue
        key = name.casefold()
        if key in monsters:
            continue
        monsters[key] = {
            "name": name,
            "type_line": flat[index][1],
            "armor_class": ac,
            "hit_points": hp,
            "speed": speed,
            "challenge": challenge,
            "description": " ".join(chunk).strip(),
            "pdf_page": flat[index][0],
        }
    if len(monsters) < 30:
        raise RuntimeError(f"monster extract looks truncated: {len(monsters)}")
    return dict(sorted(monsters.items()))


def extract_magic_items(pages: list[dict]) -> dict[str, dict]:
    flat = [(page, line) for page, line in _iter_lines(pages)]
    items: dict[str, dict] = {}
    type_at = [i for i, (_, line) in enumerate(flat) if _ITEM_TYPE.match(line)]
    for pos, index in enumerate(type_at):
        if index == 0:
            continue
        name = flat[index - 1][1]
        if not _valid_spell_name(name) or len(name) > 50:
            continue
        end = type_at[pos + 1] - 1 if pos + 1 < len(type_at) else min(index + 40, len(flat))
        body = [flat[i][1] for i in range(index + 1, end)]
        key = name.casefold()
        if key in items:
            continue
        items[key] = {
            "name": name,
            "item_type": flat[index][1],
            "description": " ".join(body).strip(),
            "pdf_page": flat[index][0],
        }
    if len(items) < 20:
        raise RuntimeError(f"magic item extract looks truncated: {len(items)}")
    return dict(sorted(items.items()))


def extract_skills(pages: list[dict]) -> dict[str, dict]:
    skills: dict[str, dict] = {}
    buf_name = ""
    buf: list[str] = []
    buf_page = 0

    def flush() -> None:
        nonlocal buf_name, buf
        if buf_name:
            skills.setdefault(
                buf_name.casefold(),
                {"name": buf_name, "description": " ".join(buf).strip(), "pdf_page": buf_page},
            )
        buf_name = ""
        buf = []

    for page, line in _iter_lines(pages):
        match = _SKILL_LINE.match(line)
        if match:
            flush()
            buf_name = match.group(1)
            buf = [match.group(2)]
            buf_page = page
        elif buf_name and line[:1].islower():
            buf.append(line)
        elif buf_name:
            flush()
    flush()
    if len(skills) < 12:
        raise RuntimeError(f"skill extract looks truncated: {sorted(skills)}")
    return dict(sorted(skills.items()))


def extract_combat(pages: list[dict]) -> dict[str, dict]:
    headings = set(COMBAT_HEADINGS)
    flat = [(page, line) for page, line in _iter_lines(pages)]
    starts = [i for i, (page, line) in enumerate(flat) if line in headings and page >= 70]
    rules: dict[str, dict] = {}
    for pos, index in enumerate(starts):
        name = flat[index][1]
        end = starts[pos + 1] if pos + 1 < len(starts) else min(index + 60, len(flat))
        body_lines = []
        for i in range(index + 1, end):
            if flat[i][1] in SECTION_TITLES:
                break
            body_lines.append(flat[i][1])
        key = name.casefold()
        if key in rules:
            continue
        rules[key] = {
            "name": name,
            "description": " ".join(body_lines).strip(),
            "pdf_page": flat[index][0],
        }
    if len(rules) < 8:
        raise RuntimeError(f"combat-rule extract looks truncated: {sorted(rules)}")
    return dict(sorted(rules.items()))


def _write(name: str, payload: dict) -> Path:
    path = OUT_DIR / name
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return path


def _envelope(domain: str, entries_key: str, entries: object, heuristics: list[str]) -> dict:
    count = len(entries) if isinstance(entries, (dict, list)) else 0
    return {
        "source_pdf": "SRD_CC_v5.1.pdf",
        "source_note": (
            "Creative Commons SRD 5.1. Structured entries from pypdf text. "
            "Gitignored PDF; CI checks this JSON. Not a page dump."
        ),
        "extractor": "scripts/extract_srd51_bible.py",
        "domain": domain,
        "entry_count": count,
        "heuristics": heuristics,
        entries_key: entries,
    }


def _prose_domains(pages: list[dict], chapters: list[dict]) -> dict[str, dict]:
    last_page = int(pages[-1]["page"])
    specs = (
        ("character_creation", "Beyond 1st Level", ("Beyond 1st Level", "Experience Points", "Multiclassing", "Alignment", "Inspiration"), "Leveling, multiclassing, alignment, and inspiration"),
        ("feats", "Feats", ("Feats", "Grappler"), "Feat rules and the Grappler feat"),
        ("ability_scores", "Using Ability Scores", ("Using Ability", "Ability Scores and Modifiers", "Advantage and Disadvantage", "Proficiency Bonus", "Ability Checks", "Saving Throws", "Strength", "Dexterity", "Constitution", "Intelligence", "Wisdom", "Charisma"), "Ability-score chapter. The eighteen skills are also in srd51_skills.json"),
        ("adventuring", "Adventuring", ("Time", "Movement", "Difficult Terrain", "The Environment", "Food and Water", "Resting", "Between Adventures", "Researching"), "Travel, environment, rest, and downtime"),
        ("spellcasting", "Spellcasting", ("Spellcasting", "What Is a Spell?", "Cantrips", "Rituals", "Casting a Spell", "Spell Level", "Known and Prepared Spells", "Spell Slots", "Casting in Armor", "The Schools of Magic"), "Spellcasting rules. Not spell effects"),
        ("spell_lists", "Spell Lists", ("Bard Spells", "Cleric Spells", "Druid Spells", "Paladin Spells", "Ranger Spells", "Sorcerer Spells", "Warlock Spells", "Wizard Spells"), "Class spell lists"),
        ("traps", "Traps", ("Traps", "Trap Effects", "Collapsing Roof", "Falling Net", "Pits", "Poison Darts", "Poison Needle", "Fire-Breathing Statue", "Rolling Sphere", "Sphere of Annihilation"), "Trap rules and the sample traps"),
        ("diseases", "Diseases", ("Diseases", "Sample Diseases", "Cackle Fever", "Sewer Plague", "Sight Rot"), "Disease rules and the sample diseases"),
        ("madness", "Madness", ("Madness", "Going Mad", "Madness Effects", "Short-Term Madness", "Long-Term Madness", "Indefinite Madness", "Curing Madness"), "Madness rules and the madness tables"),
        ("objects", "Objects", ("Objects", "Statistics for Objects", "Object Armor Class", "Object Hit Points", "Huge and Gargantuan Object", "Large object", "Medium object", "Small object", "Tiny object"), "Object statistics"),
        ("poisons", "Poisons", ("Poisons", "Sample Poisons", "Assassin's Blood", "Burnt Othur Fumes", "Crawler Mucus", "Drow Poison", "Essence of Ether", "Malice", "Midnight Tears", "Oil of Taggit", "Pale Tincture", "Purple Worm Poison", "Serpent Venom", "Torpor", "Truth Serum", "Wyvern Poison"), "Poison types and the sample poisons"),
        ("pantheons", "Fantasy-Historical Pantheons", ("The Celtic Pantheon", "The Greek Pantheon", "The Egyptian Pantheon", "The Norse Pantheon"), "Appendix PH-B"),
        ("planes", "Planes of Existence", ("The Material Plane", "The Transitive Planes", "Beyond the Material"), "Appendix PH-C"),
        ("sentient_items", "Magic Items", ("Sentient Magic Items", "Creating Sentient Magic Items", "Abilities", "Communication", "Senses", "Alignment", "Purpose", "Conflict"), "Sentient magic item rules"),
    )
    domains: dict[str, dict] = {}
    for domain_id, chapter_name, headings, heuristic in specs:
        start = next(int(chapter["pdf_page"]) for chapter in chapters if chapter["name"] == chapter_name)
        end = _chapter_end(chapters, chapter_name, last_page)
        if domain_id == "sentient_items":
            start, end = 251, 252
        entries = extract_prose(pages, domain_id, start, end, headings)
        payload = _envelope(domain_id, "entries", entries, [heuristic, f"PDF pages {start}-{end}"])
        payload["pdf_pages"] = [start, end]
        domains[domain_id] = payload
    return domains


def build_artifacts(pdf_path: Path | None = None) -> dict[str, dict]:
    pages = load_pages(pdf_path or PDF_PATH)
    sections = chapter_index(pages)
    prose = _prose_domains(pages, sections)
    spells = extract_spells(pages)
    equipment = extract_equipment(pages)
    races = extract_races(pages)
    classes = extract_classes(pages)
    monsters = extract_monsters(pages)
    magic_items = extract_magic_items(pages)
    skills = extract_skills(pages)
    combat = extract_combat(pages)
    artifacts: dict[str, object] = {
        "sections_found": sections,
    }
    artifacts.update(prose)
    artifacts.update({
        "page_count": len(pages),
        "spells": _envelope(
            "spells",
            "spells",
            spells,
            ["Line before 'Nth-level school' or 'school cantrip' is the spell name", "Casting Time, Range, Components, Duration, then description"],
        ),
        "equipment": _envelope(
            "equipment",
            "equipment",
            equipment,
            ["Weapon rows: name, cost, damage, damage type, weight, properties", "Armor rows under Light/Medium/Heavy/Shields", "Adventuring gear entries are 'Name. description' after that heading"],
        ),
        "races": _envelope(
            "races",
            "races",
            races,
            ["Race entry starts at Dwarf, Elf, Halfling, Human, Dragonborn, Gnome, Half-Elf, Half-Orc, or Tiefling on its own line"],
        ),
        "classes": _envelope(
            "classes",
            "classes",
            classes,
            ["Class entry starts at the class name on its own line and includes Hit Dice"],
        ),
        "monsters": _envelope(
            "monsters",
            "monsters",
            monsters,
            ["Stat block starts at a size/type/alignment line; the previous line is the name", "Armor Class, Hit Points, Speed, and Challenge are separate lines"],
        ),
        "magic_items": _envelope(
            "magic_items",
            "magic_items",
            magic_items,
            ["Item name is the line before a type line that includes a rarity"],
        ),
        "skills": _envelope(
            "skills",
            "skills",
            skills,
            ["One of the eighteen skills written as 'Name. description'"],
        ),
        "combat": _envelope(
            "combat",
            "rules",
            combat,
            ["Named combat headings on their own line, body until the next heading"],
        ),
    })
    return artifacts


def main() -> None:
    artifacts = build_artifacts()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    files = {
        "spells": "srd51_spells.json",
        "equipment": "srd51_equipment.json",
        "races": "srd51_races.json",
        "classes": "srd51_classes.json",
        "monsters": "srd51_monsters.json",
        "magic_items": "srd51_magic_items.json",
        "skills": "srd51_skills.json",
        "combat": "srd51_combat.json",
        "character_creation": "srd51_character_creation.json",
        "feats": "srd51_feats.json",
        "ability_scores": "srd51_ability_scores.json",
        "adventuring": "srd51_adventuring.json",
        "spellcasting": "srd51_spellcasting.json",
        "spell_lists": "srd51_spell_lists.json",
        "traps": "srd51_traps.json",
        "diseases": "srd51_diseases.json",
        "madness": "srd51_madness.json",
        "objects": "srd51_objects.json",
        "poisons": "srd51_poisons.json",
        "pantheons": "srd51_pantheons.json",
        "planes": "srd51_planes.json",
        "sentient_items": "srd51_sentient_items.json",
    }
    extracted = []
    for key, filename in files.items():
        payload = artifacts[key]
        if key == "equipment":
            buckets = payload["equipment"]
            payload["entry_count"] = (
                len(buckets["weapons"]) + len(buckets["armor"]) + len(buckets["adventuring_gear"])
            )
        path = _write(filename, payload)
        extracted.append(
            {
                "domain": payload["domain"],
                "path": f"data/srd/{filename}",
                "entry_count": payload["entry_count"],
            }
        )
        print(f"{payload['domain']}: {payload['entry_count']} -> {path}")
    conditions_path = OUT_DIR / "srd51_conditions_damage.json"
    condition_count = 0
    if conditions_path.is_file():
        existing = json.loads(conditions_path.read_text(encoding="utf-8"))
        condition_count = len(existing.get("conditions", {}))
        extracted.append(
            {
                "domain": "conditions",
                "path": "data/srd/srd51_conditions_damage.json",
                "entry_count": condition_count,
                "note": "Kept from scripts/extract_srd51_conditions.py",
            }
        )
    manifest = {
        "source_pdf": "SRD_CC_v5.1.pdf",
        "source_note": "Section inventory for the structured SRD extract. Not a page dump.",
        "extractor": "scripts/extract_srd51_bible.py",
        "pdf_page_count": artifacts["page_count"],
        "sections_found": artifacts["sections_found"],
        "extracted": extracted,
    }
    manifest_path = _write("srd51_bible_manifest.json", manifest)
    print(f"manifest -> {manifest_path}")
    print("sections found:", ", ".join(item["name"] for item in artifacts["sections_found"]))


if __name__ == "__main__":
    main()

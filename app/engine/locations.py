"""Campaign location graph, encounter pools, and travel helpers."""

from dataclasses import dataclass
import re


@dataclass(frozen=True)
class Location:
    name: str
    connections: tuple[str, ...]
    encounter_pool: tuple[str, ...]
    track_discovery: str
    clue_discovery: str
    arrival_beat: str


LOCATIONS = {
    location.name: location
    for location in (
        Location(
            name="The Whispering Cellar",
            connections=("The Sunken Corridor",),
            encounter_pool=("kobold", "goblin", "wolf", "skeleton", "bandit", "giant_spider"),
            track_discovery="Fresh tracks cross the dust and lead toward the sunken corridor.",
            clue_discovery="Scratches around a stone panel mark the cellar's hidden passage.",
            arrival_beat="A cold draft curls around the old stone stairs.",
        ),
        Location(
            name="The Sunken Corridor",
            connections=(
                "The Shrine of the Forgotten",
                "The Whispering Cellar",
                "The Vault of Echoes",
                "The Underground River",
            ),
            encounter_pool=("kobold", "goblin", "wolf", "skeleton", "ghoul", "shadow"),
            track_discovery="Wet footprints lead toward a pale light beneath the shrine doors.",
            clue_discovery="A brass token stamped with a broken moon lies in the silt.",
            arrival_beat="Mara, a lantern-bearing scavenger, warns that something follows the waterway.",
        ),
        Location(
            name="The Shrine of the Forgotten",
            connections=("The Goblin Market", "The Sunken Corridor", "The Vault of Echoes"),
            encounter_pool=("bandit", "ghoul", "wolf", "skeleton", "cultist"),
            track_discovery="Boot prints cross the shrine dust and continue toward a crowded bazaar.",
            clue_discovery="An offering bowl hides a map fragment marked with a green hand.",
            arrival_beat="A quiet caretaker named Caldus asks you to return a stolen shrine bell.",
        ),
        Location(
            name="The Goblin Market",
            connections=(
                "The Shrine of the Forgotten",
                "The Bandit Camp",
                "The Moonbroken Landing",
                "The Soft Ledger Cut",
                "The North Brass Yard",
                "The Broken Moon Wharf",
            ),
            encounter_pool=("kobold", "goblin", "bandit", "hobgoblin", "dire_wolf"),
            track_discovery="A trail of copper scales vanishes behind the market's shuttered stalls.",
            clue_discovery="Nib, a goblin trader, claims the stolen shrine bell changed hands at this market.",
            arrival_beat="Goblin trader Nib watches from a stall of mismatched charms and stolen bells.",
        ),
        Location(
            name="The Moonbroken Landing",
            connections=("The Goblin Market", "The Broken Moon Wharf"),
            encounter_pool=("bandit", "goblin", "hobgoblin", "wolf"),
            track_discovery="Wet boot prints and green-hand chalk lead along the crooked pier.",
            clue_discovery="A rope of cracked shrine bells bars the pier — a false toll for the Green Hand.",
            arrival_beat="Broken moon tokens glitter in the silt; a fence named Rell watches the toll rope.",
        ),
        Location(
            name="The Broken Moon Wharf",
            connections=("The Moonbroken Landing", "The Goblin Market"),
            encounter_pool=("bandit", "hobgoblin", "goblin"),
            track_discovery="Broken-moon chalk marks a warehouse door above the black water.",
            clue_discovery="Wax seals on a shrine-brass crate match Soft Ledger scrap under a broken moon.",
            arrival_beat="A pier warehouse under a broken-moon mark; Sera guards the last Green Hand crate.",
        ),
        Location(
            name="The Soft Ledger Cut",
            connections=("The Goblin Market", "The North Brass Yard"),
            encounter_pool=("bandit", "goblin", "hobgoblin"),
            track_discovery="Chalk arrows mark a dry culvert under the market stalls.",
            clue_discovery="A soft-bound ledger lists shrine brass moving without bells.",
            arrival_beat="Damp culvert air; Green Hand chalk frames a narrow cut under the market.",
        ),
        Location(
            name="The North Brass Yard",
            connections=("The Soft Ledger Cut", "The Goblin Market"),
            encounter_pool=("hobgoblin", "bandit", "orc"),
            track_discovery="Wagon ruts packed with green-hand chalk lead into stacked shrine brass.",
            clue_discovery="A fence named Vex keeps manifests for brass that never rings a shrine bell.",
            arrival_beat="Stacked shrine brass, chalk alarms, and a hobgoblin fence named Vex.",
        ),
        Location(
            name="The Vault of Echoes",
            connections=(
                "The Sunken Corridor",
                "The Bell Warden's Pit",
                "The Forgotten Crypt",
                "The Shrine of the Forgotten",
            ),
            encounter_pool=("ghoul", "bandit", "wolf", "skeleton", "orc", "animated_armor", "shadow"),
            track_discovery="Bell scratches mark a spiral path deeper into the vault.",
            clue_discovery="A rusted key ring holds a shrine tag that reads 'return what was stolen'.",
            arrival_beat="Damp stone amplifies every footstep; broken bells hang from rusted chains.",
        ),
        Location(
            name="The Bell Warden's Pit",
            connections=("The Vault of Echoes",),
            encounter_pool=("bell_warden", "ghoul", "orc"),
            track_discovery="The pit floor is scorched in a ring around a shattered brazier.",
            clue_discovery="Carved into the wall: 'The Warden keeps tolls even in death.'",
            arrival_beat="A hulking Bell Warden stirs, shackled bells rattling on its rusted armor.",
        ),
        Location(
            name="The Forgotten Crypt",
            connections=("The Vault of Echoes", "The Underground River"),
            encounter_pool=("skeleton", "ghoul", "wolf", "hobgoblin", "shadow", "giant_spider"),
            track_discovery="Bone dust swirls in a draft from deeper niches.",
            clue_discovery="A nameless sarcophagus lid bears claw marks from the inside.",
            arrival_beat="Collapsed biers and cracked skulls remember a burial rite gone wrong.",
        ),
        Location(
            name="The Bandit Camp",
            connections=("The Goblin Market",),
            encounter_pool=("bandit", "bandit_captain", "orc", "wolf", "dire_wolf"),
            track_discovery="Cookfire smoke stains the tree line above hidden tents.",
            clue_discovery="A bounty notice lists stolen shrine goods headed for the market.",
            arrival_beat="Rough laughter and whetstones — a bandit captain drills recruits by firelight.",
        ),
        Location(
            name="The Underground River",
            connections=("The Sunken Corridor", "The Forgotten Crypt"),
            encounter_pool=("kobold", "ghoul", "skeleton", "orc", "giant_spider"),
            track_discovery="Cold water trails toward a tunnel mouth slick with moss.",
            clue_discovery="A ferry chain hangs broken; something dragged it into the dark.",
            arrival_beat="Black water whispers past echoing stone; the current tugs at your boots.",
        ),
    )
}


CHAPTER_ONE_GATED_DESTINATIONS = ("The Vault of Echoes", "The Bell Warden's Pit")
CAMPAIGN_GATED_DESTINATIONS = (
    *CHAPTER_ONE_GATED_DESTINATIONS,
    "The Moonbroken Landing",
    "The Soft Ledger Cut",
    "The North Brass Yard",
    "The Broken Moon Wharf",
)


def travel_allowed(destination: str, quest_flags: dict) -> bool:
    """Campaign gates for Chapter One vault routes and post-chapter Green Hand roads."""
    if destination in CHAPTER_ONE_GATED_DESTINATIONS:
        return bool(quest_flags.get("vault_unlocked"))
    if destination == "The Moonbroken Landing":
        return bool(quest_flags.get("caldus_warden_victory_reported"))
    if destination == "The Soft Ledger Cut":
        return bool(quest_flags.get("green_hand_courier_met"))
    if destination == "The North Brass Yard":
        return bool(quest_flags.get("green_hand_north_yard_known"))
    if destination == "The Broken Moon Wharf":
        return bool(quest_flags.get("broken_moon_wharf_known"))
    return True


def travel_lock_reason(destination: str, quest_flags: dict) -> str | None:
    """Player-facing map lock copy when ``travel_allowed`` is false."""
    if destination == "The Moonbroken Landing":
        if travel_allowed(destination, quest_flags):
            return None
        return (
            "Locked — report the Bell Warden's fall to Caldus at the shrine, "
            "then the Moonbroken Landing opens beyond the Goblin Market."
        )
    if destination == "The Soft Ledger Cut":
        if travel_allowed(destination, quest_flags):
            return None
        return (
            "Locked — silence the Moonbroken Landing toll, then seek the Green Hand courier "
            "at the Goblin Market for the Soft Ledger Cut."
        )
    if destination == "The North Brass Yard":
        if travel_allowed(destination, quest_flags):
            return None
        return (
            "Locked — press the Soft Ledger Cut for the north brass route, "
            "then the North Brass Yard opens."
        )
    if destination == "The Broken Moon Wharf":
        if travel_allowed(destination, quest_flags):
            return None
        return (
            "Locked — end Vex's brass racket first; Soft Ledger scrap then names "
            "the Broken Moon Wharf and the last crate."
        )
    if destination not in CHAPTER_ONE_GATED_DESTINATIONS:
        return "This path is not open yet."
    if travel_allowed(destination, quest_flags):
        return None
    if quest_flags.get("bell_quest_complete"):
        return (
            "Return to the Shrine of the Forgotten and speak with Caldus again "
            "to learn the way to the Vault of Echoes."
        )
    return "Locked — complete the shrine bell quest first."


def chapter_one_travel_gates(quest_flags: dict) -> dict[str, dict[str, object]]:
    """Serialized gates for ScenePackage quest_context (frontend map SOT)."""
    gates: dict[str, dict[str, object]] = {}
    for dest in CAMPAIGN_GATED_DESTINATIONS:
        allowed = travel_allowed(dest, quest_flags)
        gates[dest] = {
            "allowed": allowed,
            "lock_reason": None if allowed else travel_lock_reason(dest, quest_flags),
        }
    return gates


def visible_connections(current_location: str, quest_flags: dict) -> tuple[str, ...]:
    location = LOCATIONS.get(current_location)
    if location is None:
        return ()
    return tuple(route for route in location.connections if travel_allowed(route, quest_flags))


def first_hop_toward(start: str, goal: str, quest_flags: dict) -> str | None:
    """Next legal travel stop on the shortest open route toward goal (existing graph only)."""
    if start == goal or goal not in LOCATIONS or start not in LOCATIONS:
        return None
    from collections import deque

    queue: deque[str] = deque([start])
    parent: dict[str, str | None] = {start: None}
    while queue:
        current = queue.popleft()
        for nxt in visible_connections(current, quest_flags):
            if nxt in parent:
                continue
            parent[nxt] = current
            if nxt == goal:
                cursor = nxt
                while parent[cursor] != start:
                    prev = parent[cursor]
                    if prev is None:
                        return cursor
                    cursor = prev
                return cursor
            queue.append(nxt)
    return None


def _travel_location_key(name: str) -> str:
    """Case- and article-insensitive key for matching player travel phrases to graph nodes."""
    normalized = re.sub(r"\s+", " ", name.strip()).casefold()
    if normalized.startswith("the "):
        return normalized[4:]
    return normalized


def _travel_phrase_tail(action: str) -> str | None:
    match = re.match(
        r"^\s*(?:(?:travel|go|head|move|cestuj|jdi|vydej se)\s+(?:to|do|k)|leave\s+for)\s+(.+?)\s*[.!?]*\s*$",
        action,
        re.IGNORECASE,
    )
    if not match:
        return None
    return re.sub(r"\s+", " ", match.group(1)).strip()


def resolve_travel_goal_name(requested: str) -> str | None:
    """Map a travel phrase tail to a single canonical location name, if unambiguous."""
    key = _travel_location_key(requested)
    matches = [name for name in LOCATIONS if _travel_location_key(name) == key]
    if len(matches) == 1:
        return matches[0]
    return None


def travel_destination(current_location: str, action: str) -> str | None:
    """Return a connected destination for explicit 'travel/go/head to' / 'leave for' actions."""
    requested = _travel_phrase_tail(action)
    if not requested:
        return None

    current = LOCATIONS.get(current_location)
    if current is None:
        return None
    requested_key = _travel_location_key(requested)
    matches = [dest for dest in current.connections if _travel_location_key(dest) == requested_key]
    if len(matches) == 1:
        return matches[0]
    return None


def travel_destination_or_first_hop(
    current_location: str, action: str, quest_flags: dict
) -> str | None:
    """Direct adjacent travel, else the next hop on the shortest open route to a named goal."""
    direct = travel_destination(current_location, action)
    if direct is not None:
        return direct
    tail = _travel_phrase_tail(action)
    if not tail:
        return None
    goal = resolve_travel_goal_name(tail)
    if goal is None:
        return None
    return first_hop_toward(current_location, goal, quest_flags)


def is_travel_action(action: str) -> bool:
    return re.match(
        r"^\s*(?:(?:travel|go|head|move|cestuj|jdi|vydej se)\s+(?:to|do|k)|leave\s+for)\s+.+",
        action,
        re.IGNORECASE,
    ) is not None


def travel_targets_current_location(current_location: str, action: str) -> bool:
    """True when the travel phrase names the hero's present place (article-insensitive)."""
    tail = _travel_phrase_tail(action)
    if not tail:
        return False
    goal = resolve_travel_goal_name(tail)
    if goal is None:
        return False
    return _travel_location_key(goal) == _travel_location_key(current_location)

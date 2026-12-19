from collections.abc import AsyncIterator

from ..display_localization import display_location_in
from ..narration_language import normalize_narration_language
from .base import NarrationContext, NarrationRequest
from .offline_prose import (
    breath_pause_prose,
    combat_opening_prose,
    combat_prose_from_events,
    empty_search_prose,
    rest_recovery_prose,
    shrine_bell_return_prose,
    skill_check_prose,
)
from .offline_variety import (
    choose_variety,
    generic_scene_prose,
    last_variant_from_memories,
    variety_seed,
)


class OfflineProvider:
    async def complete(self, request: NarrationRequest) -> str:
        return narrate_offline(request.context)

    async def stream(self, request: NarrationRequest) -> AsyncIterator[str]:
        yield narrate_offline(request.context)


def narrate_offline(context: NarrationContext) -> str:
    """Turn resolved engine facts into varied prose without changing them."""
    language = normalize_narration_language(context.language)
    if context.defeat_facts or any(event.startswith("Defeated in combat.") for event in context.events):
        raw_location = (context.defeat_facts or {}).get("respawn_location", "The Whispering Cellar")
        if language == "cs":
            location = display_location_in(str(raw_location), "cs")
            return (
                f"Tma tě pohltí. Probudíš se {location} s jedním životem — boj skončil dřív, než přišel konec."
            )
        location = raw_location
        return (
            f"Darkness swallows you. You wake in {location} with a single breath left — "
            "the fight ended before you could fall for good."
        )
    if language == "cs":
        from ..display_localization import embed_catalog_names
        from .offline_cs import narrate_offline_cs

        return embed_catalog_names(narrate_offline_cs(context), "cs")
    facts = " ".join(context.events).lower()
    seed = variety_seed(context)

    def choose(options: tuple[str, ...]) -> str:
        text, _ = choose_variety(
            options,
            seed,
            last_index=last_variant_from_memories(context, options),
        )
        return text

    if context.spell_facts:
        spell_name = context.spell_facts.get("spell_name", "The spell")
        effect = context.spell_facts.get("effect", {})
        if effect.get("type") == "not_modeled":
            return f"{spell_name} resolves, but its effect is not modeled yet; no spell slot is spent."
        if effect.get("type") == "heal":
            return choose((
                f"{spell_name} washes over you; warmth seeps into aching flesh.",
                f"The weave of {spell_name} knits skin and breath back together.",
                f"{spell_name} blooms in your hands and mends what the fight tore open.",
            ))
        if effect.get("type") in {"spell_attack", "auto_damage", "save_damage"}:
            return choose((
                f"{spell_name} leaps from your grasp and slams into your foe.",
                f"You shape {spell_name}; power crackles and strikes home.",
                f"{spell_name} erupts — the air shivers as it hits.",
            ))
        if effect.get("type") == "unavailable":
            return next(
                (event for event in context.events if "no spell slot was spent" in event.lower()),
                f"{spell_name} cannot be cast in the current situation; no spell slot is spent.",
            )
    if "spell effects are not implemented" in facts:
        return "The words of power have no force here yet; you lose no spell mana."
    if "agree to recover the stolen shrine bell" in facts:
        return "You accept Caldus's request, and the trail now leads toward Nib's market stall."
    if "hands you the shrine bell" in facts:
        return "Nib admits the theft and places the recovered shrine bell in your hands."
    if "return the shrine bell to caldus" in facts:
        return shrine_bell_return_prose(context, language="en")
    # New monster specific prose
    if "giant spider" in facts or "giant_spider" in facts:
        if any("defeated" in e.lower() for e in context.events):
            return choose((
                "The great spider twitches its last. Silk and chitin settle into silence.",
                "The spider collapses, legs curling inward. The air smells faintly of venom.",
                "It falls. The web it anchored goes slack around you.",
            ))
    if "shadow" in facts and any("defeated" in e.lower() for e in context.events):
        return choose((
            "The Shadow dissolves like smoke in dawn light. The cold lifts.",
            "It unravels at your blow, silence replacing the chill it brought.",
            "The Shadow is gone. The stone floor feels solid again.",
        ))
    if "animated armor" in facts and any("defeated" in e.lower() for e in context.events):
        return choose((
            "The armor's magic gutters out. Plates clatter to the floor, empty.",
            "With a hollow ring, the suit collapses — nothing inside but air and old rust.",
            "The enchantment breaks. Iron falls to stone, inert.",
        ))
    if "an enemy appears:" in facts:
        enemy = next(
            (event.split("An enemy appears:", 1)[1].split("(", 1)[0].strip()
             for event in context.events if "An enemy appears:" in event),
            "A foe",
        )
        return choose((
            f"The silence breaks: {enemy} steps into your path. It has not struck yet. What do you do?",
            f"A sudden movement reveals {enemy}. The creature waits, giving you the first move.",
            f"Your search uncovers danger—{enemy} blocks the way, but has not attacked.",
            f"Something shifts in the dark. {enemy} is here—close, watching, not yet lunging.",
            f"The air changes before you see it: {enemy}. It hasn't moved yet. Neither have you.",
            f"{enemy} emerges from the shadow ahead. It has not attacked yet.",
        ))
    if "gold pieces tucked beneath loose stones" in facts:
        amount = next(
            (event.split("find ", 1)[1].split(" gold", 1)[0]
             for event in context.events if "gold pieces tucked beneath loose stones" in event),
            "some",
        )
        return choose((
            f"Something glints between the stones. You pocket {amount} gold pieces.",
            f"Your search pays off: {amount} gold pieces were hidden under the loose stone.",
            f"You uncover a small cache of {amount} gold pieces in the cellar floor.",
        ))
    if "fresh tracks leading deeper" in facts:
        return choose((
            "Fresh tracks cross the dust and disappear deeper into the cellar.",
            "Someone passed this way recently. Their tracks lead farther underground.",
            "The dust tells a story: fresh footprints continue into the darkness ahead.",
        ))
    if "scratches around a stone panel" in facts:
        return choose((
            "A scratched stone panel catches your eye; someone has used it recently.",
            "You find marks around a stone panel, evidence that it may conceal a passage.",
            "Scratches mar the stonework. Whatever lies behind that panel has not stayed untouched.",
        ))
    if "no immediate threat" in facts or "find no immediate threat" in facts:
        return empty_search_prose(context, language="en")
    if (
        "catch your breath" in facts
        or "searching again so soon" in facts
        or "pause to watch and listen" in facts
    ):
        return breath_pause_prose(context, language="en")
    opening = combat_opening_prose(context, language="en")
    if opening:
        return opening
    combat = combat_prose_from_events(context, language="en")
    if combat:
        return combat
    if "you rest and recover" in facts:
        return rest_recovery_prose(context, language="en")
    if "break away and escape" in facts:
        return "You find an opening and escape the fight before the enemy can stop you."
    if "fail to break away" in facts:
        return "The enemy holds its ground, and you cannot get clear."
    if "check:" in facts:
        return skill_check_prose(context, language="en")
    if any(
        "travel to the underground river" in event.casefold()
        for event in context.events
    ) and any("— not at " in event or "not at the" in event.casefold() for event in context.events):
        # Post-brass location redirect — engine events are the player-facing copy.
        return " ".join(context.events)
    # Keep the actual answer in the engine events. Add a voice only for the
    # present speaker the resolver confirmed, never a name in the question.
    if context.scene_kind == "talk" and (context.resolution or {}).get("intent_kind") == "talk":
        from .offline_cs_catalog import CALDUS_RELATIONSHIP_KEY, MARA_RELATIONSHIP_KEY, NIB_RELATIONSHIP_KEY
        from .offline_cs_narration import _quest_flags

        targets = context.resolution.get("target_refs") or []
        for npc in (context.scene_dossier or {}).get("npcs_present") or []:
            speaker = npc.get("id")
            if targets != [speaker]:
                continue
            relationship = npc.get("relationship_to_hero", "")
            if speaker == "mara":
                stance = MARA_RELATIONSHIP_KEY.get(relationship)
                if stance == "respectful":
                    return choose((
                        'Mara grins. “Next time we cross, you lead.”',
                        '“You know that current as well as I do now,” Mara says.',
                    ))
                if stance in {"watchful", "concerned"}:
                    return choose((
                        '“Take a breath,” Mara says. “The river can wait.”',
                        'Mara holds the light steady. “Find your footing first.”',
                    ))
                return choose((
                    '“Keep close to the wall,” Mara whispers. “It drops away in the middle.”',
                    'Mara cups a hand around the flame. “Hear how far a voice carries down here?”',
                    '“Watch the water,” Mara says. “I’ll mind the light.”',
                ))
            if speaker == "caldus":
                flags = _quest_flags(context)
                if flags.get("echo_ward_silenced"):
                    return choose((
                        '“Listen,” Caldus murmurs. “I missed that sound.”',
                        'Caldus rests a hand on the altar. “The warning is gone, and I will not pretend the shrine feels whole.”',
                    ))
                if flags.get("echo_ward_bound"):
                    return choose((
                        'Caldus rests a hand on the altar. “You gave this place its voice back.”',
                        '“The bell hums with mercy now,” Caldus says softly.',
                    ))
                if flags.get("echo_ward_fought"):
                    return choose((
                        'Caldus traces a fresh gouge on the returned bell. “Steel answered where binding might have spared the warning.”',
                        '“The haunt is gone,” Caldus says, “but so is the brass hum pilgrims counted on.”',
                    ))
                if CALDUS_RELATIONSHIP_KEY.get(relationship) in {"grateful", "vault"}:
                    if flags.get("chapter_one_complete") or flags.get("echo_ward_complete"):
                        return choose((
                            'Caldus rests a hand on the altar. “The warning is gone, and I will not pretend the shrine feels whole.”',
                            '“Listen,” Caldus murmurs. “I missed that sound.”',
                        ))
                    return choose((
                        '“Listen,” Caldus murmurs. “I missed that sound.”',
                        'Caldus rests a hand on the altar. “You gave this place its voice back.”',
                    ))
                return choose((
                    'Caldus looks up at the empty hook. “I still wake before it should ring.”',
                    '“We used to count the hours by it,” Caldus says, almost to himself.',
                ))
            if speaker == "nib":
                if NIB_RELATIONSHIP_KEY.get(relationship) == "wary":
                    return choose((
                        '“We’re square,” Nib mutters, watching your hands.',
                        'Nib glances at the next stall. “Keep your voice down, will you?”',
                    ))
                return choose((
                    'Nib drums his fingers on the counter. “Time costs money, too.”',
                    '“Just looking?” Nib asks without taking his eyes off your purse.',
                ))
    return generic_scene_prose(context, language="en")

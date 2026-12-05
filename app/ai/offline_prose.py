"""Shared immersive offline prose helpers (facts-only, no fourth-wall wording)."""

from __future__ import annotations

import re
from typing import Iterable

from ..display_localization import display_creature, display_location, embed_catalog_names
from .base import NarrationContext
from .offline_variety import choose, familiarity_lead, variety_seed

# Re-export for tests
__all__ = [
    "narration_contains_meta_terms",
    "bell_return_rewards_from_events",
    "shrine_bell_return_prose",
    "breath_pause_prose",
    "empty_search_prose",
    "rest_recovery_prose",
    "combat_prose_from_events",
    "combat_opening_prose",
    "skill_check_prose",
]

_SKILL_CHECK_RE = re.compile(r"([A-Za-z]+)\s+check:", re.IGNORECASE)
_CS_ACTION_MARK_RE = re.compile(
    r"[áčďéěíňóřšťúůýž]|zkusím|zkus|přilož|priloz|zaposlouch|zatlač|zatlac|"
    r"opřu|opru|nastraž|nastraz|prohléd|prohled|poslouch|vypáč|vypac|"
    r"nechci|najdu|podep|dveř",
    re.I,
)
_EN_ACTION_MARK_RE = re.compile(
    r"\b(?:i'll|i |try|push|listen|pry|inspect|examine|force|open|look around|"
    r"with my|the panel|the old|search|study)\b",
    re.I,
)


def _action_phrase_for_narration(action: str, *, language: str) -> str | None:
    """Return a short action phrase only when it matches the narration language.

    Never splice Czech player text into English templates (or the reverse).
    """
    text = action.strip().rstrip(".!?")
    if not text or len(text) > 80:
        return None
    has_cs = bool(_CS_ACTION_MARK_RE.search(text))
    has_en = bool(_EN_ACTION_MARK_RE.search(text))
    if language == "cs":
        if has_en and not has_cs:
            return None
        return text
    if has_cs and not has_en:
        return None
    return text


def skill_check_prose(context: NarrationContext, *, language: str) -> str:
    """Describe a skill-check outcome from engine events, with safe action context.

    Keeps language consistent: never builds \"You try to zkusím…\". When the
    action phrase matches the narration language, include it; otherwise describe
    the check outcome without pasting mismatched player text.
    """
    seed = variety_seed(context)
    succeeded = any("— success" in event.lower() for event in context.events)
    skill = None
    for event in context.events:
        match = _SKILL_CHECK_RE.search(event)
        if match:
            skill = match.group(1)
            break
    phrase = _action_phrase_for_narration(context.action, language=language)

    if language == "cs":
        if phrase:
            lowered = phrase.casefold()
            if succeeded:
                return choose(
                    (
                        f"Podaří se ti {lowered} bez komplikací.",
                        f"Tvůj pokus ({lowered}) vyjde dobře.",
                        f"Pozorně {lowered} — okamžik ti přeje.",
                    ),
                    seed,
                )
            return choose(
                (
                    f"Zkoušíš {lowered}, ale pokus se nepovede.",
                    f"Pokus o {lowered} selže.",
                    f"Snažíš se {lowered}, ale bez výhody — zkouška neúspěšná.",
                ),
                seed,
            )
        if succeeded:
            options: tuple[str, ...] = (
                "Zkouška vyjde — okamžik ti přeje.",
                "Úsilí při pokusu se vyplatí; překážka povolí.",
                "Podaří se ti pokus bez zbytečných komplikací.",
                "Tvůj pokus vyjde dobře.",
            )
            if skill:
                options = options + (f"Zkouška ({skill}) — tvůj pokus dopadne úspěšně.",)
            return choose(options, seed)
        options = (
            "Zkouška selže; nic z toho nemáš.",
            "Pokus se nepovede podle plánu.",
            "Úsilí při pokusu nepřinese výhodu.",
            "Snažení se nepovede podle plánu.",
        )
        if skill:
            options = options + (f"Zkouška ({skill}) dopadne neúspěšně.",)
        return choose(options, seed)

    if phrase:
        lowered = phrase.casefold()
        if succeeded:
            return choose(
                (
                    f"You manage to {lowered}, and the moment goes your way.",
                    f"Careful and quick, you {lowered} without mishap.",
                    f"Your attempt to {lowered} goes well; you make progress.",
                    f"Your effort pays off: {lowered} succeeds.",
                ),
                seed,
            )
        return choose(
            (
                f"You try to {lowered}, but the moment slips away from you.",
                f"Your attempt to {lowered} does not go as planned.",
                f"You make the effort to {lowered}, but gain no advantage.",
            ),
            seed,
        )
    if succeeded:
        options = (
            "Your check succeeds; the moment goes your way.",
            "Careful effort pays off without mishap.",
            "You make progress — the obstacle yields.",
        )
        if skill:
            options = options + (f"Your {skill} check succeeds.",)
        return choose(options, seed)
    options = (
        "Your check fails; the moment slips away.",
        "The attempt does not go as planned.",
        "You make the effort, but gain no advantage.",
    )
    if skill:
        options = options + (f"Your {skill} check falls short.",)
    return choose(options, seed)

# Player-facing narration must not read like internal tooling copy.
META_TERM_PATTERN = re.compile(
    r"\b(engine|journal|mechanics?|processing|action result|game rules?|"
    r"rolls and hp live|scene answers from|scene respond|moment forward|"
    r"moves the moment|your choice|body thanks you)\b",
    re.IGNORECASE,
)


def narration_contains_meta_terms(text: str) -> bool:
    return bool(META_TERM_PATTERN.search(text))


_BELL_RETURN_RE = re.compile(
    r"return the shrine bell to caldus and receive (\d+) gold pieces(?: and (\d+) xp)?",
    re.IGNORECASE,
)


def bell_return_rewards_from_events(context: NarrationContext) -> tuple[int | None, int | None]:
    """Parse gold/XP from the engine's return-bell fact line, if present."""
    for event in context.events:
        match = _BELL_RETURN_RE.search(event)
        if match:
            gold = int(match.group(1))
            xp = int(match.group(2)) if match.group(2) else None
            return gold, xp
    return None, None


def shrine_bell_return_prose(context: NarrationContext, *, language: str) -> str:
    """Caldus accepts the shrine bell; mention only rewards confirmed in engine facts."""
    seed = variety_seed(context)
    gold, xp = bell_return_rewards_from_events(context)
    if language == "cs":
        if gold is not None:
            reward = f"{gold} zlatých"
            if xp is not None:
                reward = f"{gold} zlatých a zkušenost za {xp} bodů"
            return choose(
                (
                    f"Caldus s úlevou přijímá chrámový zvon a vkládá ti do ruky {reward}.",
                    f"Strážce chrámu kývá; zvon znovu zazní a ty dostáváš slíbených {reward}.",
                    f"Caldusův pohled změkne, když vracíš zvon — na oplátku ti předá {reward}.",
                ),
                seed,
            )
        return choose(
            (
                "Caldus s úlevou přijímá chrámový zvon a poděkuje ti za návrat.",
                "Strážce chrámu kývá; zvon znovu zazní nad svatyní.",
                "Caldusův pohled změkne, když vracíš zvon do jeho rukou.",
            ),
            seed,
        )
    if gold is not None:
        pieces = "piece" if gold == 1 else "pieces"
        reward = f"{gold} gold {pieces}"
        if xp is not None:
            reward = f"{gold} gold {pieces} and the weight of {xp} experience"
        return choose(
            (
                f"Caldus cradles the shrine bell with relief and presses {reward} into your palm.",
                f"The shrine keeper accepts the bell with a solemn nod and thanks you with {reward}.",
                f"Caldus's eyes soften as the bell returns; he honors his word with {reward}.",
            ),
            seed,
        )
    return choose(
        (
            "Caldus cradles the shrine bell with relief and thanks you for bringing it home.",
            "The shrine keeper accepts the bell with a solemn nod and bows in gratitude.",
            "Caldus's eyes soften as the bell returns; the shrine feels whole again.",
        ),
        seed,
    )


def _place_name(context: NarrationContext) -> str:
    dossier = context.scene_dossier or {}
    loc = dossier.get("location") or {}
    return (loc.get("name") or context.location or "the shadows").strip()


def _place_phrase_cs(context: NarrationContext, case: str = "in") -> str:
    from ..display_localization import display_location, display_location_in, display_location_to

    name = _place_name(context)
    if case == "in":
        return display_location_in(name, "cs")
    if case == "to":
        return display_location_to(name, "cs")
    return display_location(name, "cs", case)  # type: ignore[arg-type]


def _atmosphere_line(context: NarrationContext, *, language: str) -> str:
    dossier = context.scene_dossier or {}
    loc = dossier.get("location") or {}
    atmosphere = (loc.get("atmosphere") or "").strip()
    if atmosphere:
        snippet = atmosphere.split(".", 1)[0].strip()
        if snippet:
            return snippet + ("." if not snippet.endswith(".") else "")
    place = _place_name(context)
    if language == "cs":
        phrase = _place_phrase_cs(context)
        return f"{phrase.capitalize()} visí tíha vlhkého kamene a tichá ozvěna."
    return f"The air in {place} settles around you."


def breath_pause_prose(context: NarrationContext, *, language: str) -> str:
    """Cooldown / catch breath — sensory pause, not a single fixed sentence."""
    seed = variety_seed(context)
    lead = familiarity_lead(context, language=language)
    place = _place_name(context)
    place_cs = _place_phrase_cs(context)
    atm = _atmosphere_line(context, language=language)
    if language == "cs":
        from .offline_cs_narration import location_prose_v2_cs

        beat = location_prose_v2_cs(context, breath=True)
        if beat:
            return beat
        return choose(
            (
                f"{lead}Zastavíš se na okamžik a necháš tep utichnout. {place_cs.capitalize()} se nic nového neblíží.",
                f"{lead}Na chvíli vydechneš a dáváš pozor na zvuky kolem. {atm}",
                f"{lead}Odpočineš oko i dech — {atm} Žádné nebezpečí se zatím nehlásí.",
                f"{lead}Na moment se zastavíš a nasloucháš — {place_cs} je zatím ticho.",
            ),
            seed,
        )
    return choose(
        (
            f"{lead}You pause to steady your breathing and listen. Nothing new stirs in {place}.",
            f"{lead}You take a short breath and scan the room. The moment stays still.",
            f"{lead}You slow your breathing. {atm} No fresh danger surfaces.",
        ),
        seed,
    )


def rest_recovery_prose(context: NarrationContext, *, language: str) -> str:
    """Rest / sleep beats — sensation and place, not command-echo."""
    seed = variety_seed(context)
    lead = familiarity_lead(context, language=language)
    place = _place_name(context)
    place_cs = _place_phrase_cs(context)
    atm = _atmosphere_line(context, language=language)
    if language == "cs":
        return choose(
            (
                f"{lead}Opřeš se o vlhkou zeď. Kamenný chlad ti proniká přes zbroj, ale vzdálené kapání vody a ticho ti konečně dovolí na chvíli zavřít oči a nabrat síly.",
                f"{lead}Kamenná podlaha je chladná, ale únava tě přemůže. {atm} Když otevřeš oči, ticho {place_cs} je stejně tíživé jako dřív.",
                f"{lead}Sedneš si a necháš ramena klesnout. Dech se srovná, zatímco {place_cs} dřímá kolem tebe.",
                f"{lead}Na okamžik zavřeš oči {place_cs}; tělo si bere zpět dech, i když chlad kamene neustává.",
            ),
            seed,
        )
    return choose(
        (
            f"{lead}The stone floor is cold, but weariness wins. {atm} When you open your eyes again, {place} feels unchanged.",
            f"{lead}You sit back and let your shoulders drop. Breath steadies while {place} dozes around you.",
            f"{lead}You close your eyes briefly; the air in {place} smells of dust and damp. Strength creeps back.",
        ),
        seed,
    )


def empty_search_prose(context: NarrationContext, *, language: str) -> str:
    seed = variety_seed(context)
    lead = familiarity_lead(context, language=language)
    atm = _atmosphere_line(context, language=language)
    place = _place_phrase_cs(context)
    if language == "cs":
        from .offline_cs_narration import location_prose_v2_cs

        beat = location_prose_v2_cs(context, explore=True)
        if beat:
            return beat
        return choose(
            (
                f"{lead}Odhrneš vrstvu shnilé slámy. Pod ní jsou jen vlhké třísky a černá plíseň. {place.capitalize()} se nic nepohnulo — ale pach mokré hlíny je stále silnější.",
                f"{lead}Prohledáváš okolí pečlivě, ale narazíš jen na prach a ticho.",
                f"{lead}Zrak ti nic cenného neukáže — jen obvyklé stopy po minulých návštěvách.",
                f"{lead}Hledání nic nového nepřináší. {atm}",
                f"{lead}Oči marní službu — jen prach a tíha {place}.",
            ),
            seed,
        )
    return choose(
        (
            f"{lead}You search carefully, but find only dust, stone, and quiet.",
            f"{lead}Your search turns up nothing new — only the familiar stillness.",
            f"{lead}Nothing of value reveals itself. {atm}",
        ),
        seed,
    )


def _enemy_from_appears(events: Iterable[str]) -> str | None:
    for event in events:
        low = event.lower()
        if "an enemy appears:" not in low:
            continue
        rest = event.split(":", 1)[-1].strip()
        name = rest.split("(", 1)[0].strip()
        if name:
            return name
    return None


def combat_opening_prose(context: NarrationContext, *, language: str) -> str | None:
    """First beat when combat starts (enemy spawn / initiative) before any attack roll."""
    joined = " ".join(context.events).lower()
    if "attack roll" in joined or "attack with" in joined:
        return None
    if not any("an enemy appears:" in event.lower() for event in context.events):
        if "initiative:" not in joined:
            return None
    if language == "cs":
        from .offline_cs_narration import combat_opening_v2_cs

        return combat_opening_v2_cs(context)
    seed = variety_seed(context)
    lead = familiarity_lead(context, language=language)
    raw_foe = _enemy_from_appears(context.events) or _enemy_label(context, context.events)
    raw_place = (context.location or _place_name(context)).strip()
    foe = display_creature(raw_foe, language) if language == "cs" else raw_foe
    place = display_location(raw_place, language) if language == "cs" else raw_place
    from ..display_localization import display_location_in

    place_in = display_location_in(raw_place, "cs") if language == "cs" else raw_place
    foe_low = raw_foe.lower()

    if language == "cs":
        if "goblin" in foe_low:
            where = f"{place_in.capitalize()} " if place_in else ""
            return choose(
                (
                    f"{lead}{where}se z temnoty vynoří {foe}. Vychrtlé prsty svírají zbraň "
                    f"a jeho pohled tě měří — jakmile tě zaznamená, napřímí se do bojového postoje.",
                    f"{lead}{foe.capitalize()} vykoukne ze stínu a okamžitě se připraví k útoku.",
                ),
                seed,
            )
        if place:
            return choose(
                (
                    f"{lead}{place_in.capitalize()} se před tebou rýsuje {foe}. "
                    "Střetnutí přeruší chladné ticho — protivník čeká tvůj první tah.",
                    f"{lead}{foe.capitalize()} se objeví {place_in} a napřímí se proti tobě.",
                ),
                seed,
            )
        return choose(
            (
                f"{lead}Před tebou se vynoří {foe} a ustoupí do bojového postoje.",
                f"{lead}{foe.capitalize()} se rýsuje proti tobě — boj právě začíná.",
            ),
            seed,
        )

    if "goblin" in foe_low:
        where = f"In {place}, " if place else ""
        return choose(
            (
                f"{lead}{where}{foe} slips from the shadows with a wary grip on a blade. "
                "The moment you are spotted, the creature squares up to fight.",
                f"{lead}{foe} emerges with rust-stained steel and drops into a fighting stance.",
            ),
            seed,
        )
    if place:
        return choose(
            (
                f"{lead}In {place}, {foe} steps into view. The stillness breaks as your foe squares up.",
                f"{lead}{foe} appears in {place} and braces for your first move.",
            ),
            seed,
        )
    return choose(
        (
            f"{lead}{foe} emerges to face you. As you meet its gaze, the fight is ready to begin.",
            f"{lead}Steel is drawn as {foe} squares up against you.",
        ),
        seed,
    )


def _enemy_label(context: NarrationContext, events: Iterable[str]) -> str:
    dossier = context.scene_dossier or {}
    combat = dossier.get("combat") or {}
    if combat.get("enemy_name"):
        return str(combat["enemy_name"])
    for event in events:
        low = event.lower()
        if "damage" in low and " has " in low:
            # "Damage 7 — the goblin has 3 HP left."
            # "Damage 6 (1d6 + modifier); Goblin scout has 1/7 HP."
            part = event
            if "—" in event:
                part = event.split("—", 1)[-1]
            elif ";" in event:
                part = event.split(";", 1)[-1]
            part = part.strip()
            part_low = part.lower()
            if " has " in part_low:
                name = part_low.split(" has ", 1)[0].replace("the ", "").strip()
                # Preserve original casing from the event slice for display_creature lookup.
                original = part.split(" has ", 1)[0].replace("The ", "").replace("the ", "").strip()
                return original or name or "your foe"
        if "hits you for" in low:
            return event.split(" hits you", 1)[0].strip() or "your foe"
    return "your foe" if context.language != "cs" else "nepřítel"


def combat_prose_from_events(context: NarrationContext, *, language: str) -> str | None:
    """Natural-language combat beat when attack-roll facts are present."""
    if language == "cs":
        from .offline_cs_narration import combat_prose_v2_cs

        return combat_prose_v2_cs(context)
    joined = " ".join(context.events)
    facts = joined.lower()
    if "attack roll" not in facts:
        return None
    seed = variety_seed(context)
    lead = familiarity_lead(context, language=language)
    raw_foe = _enemy_label(context, context.events)
    foe = display_creature(raw_foe, language) if language == "cs" else raw_foe
    action = context.action.strip().rstrip(".!?")

    if "critical miss" in facts:
        if language == "cs":
            return choose(
                (
                    f"{lead}Zamíříš a udeříš, ale {foe} uskočí v poslední chvíli — čepel seká jen vzduch.",
                    f"{lead}Tvůj výpad je nešikovný; {foe} zůstává bez zranění.",
                    f"{lead}Noha klouže a ruka ujede — {foe} se vysmívá tvé neobranosti.",
                    f"{lead}Čepel zazvoní o kámen; {foe} přešel stranou dřív, než jsi vůbec zamáchl.",
                    f"{lead}Výpad minuje o píď — {foe} ve stínu ani nezamrká.",
                ),
                seed,
            )
        return choose(
            (
                f"{lead}Your strike goes wildly wide — {foe} slips clear and stays unharmed.",
                f"{lead}The blow fails badly; {foe} dances aside untouched.",
                f"{lead}Your foot slips and the blade finds nothing — {foe} sneers.",
                f"{lead}Steel rings against stone; {foe} had already moved.",
                f"{lead}The lunge misses by a hand's width — {foe} doesn't even flinch.",
            ),
            seed,
        )

    if "— hit" in facts or "— critical hit" in facts or ("damage" in facts and "hit" in facts):
        defeated = "is defeated" in facts or "defeated" in facts
        if language == "cs":
            if defeated:
                return choose(
                    (
                        f"{lead}Vykročíš a {action.lower()} — čepel zasáhne {foe} a hrozba padá k zemi.",
                        f"{lead}Tvůj úder najde cíl; {foe} se zhroutí a boj končí.",
                        f"{lead}Rána dopadne přesně — {foe} se skácí a boj je u konce.",
                        f"{lead}Ocel najde mezeru; {foe} padá a temnota dungeonu znovu dýchá.",
                        f"{lead}Poslední výpad je přesný. {foe.capitalize()} sklouzne na kamennou dlažbu.",
                    ),
                    seed,
                )
            return choose(
                (
                    f"{lead}Prudce {action.lower()} a ocel zasáhne {foe}. Stvůra zakolísá, ale ještě stojí.",
                    f"{lead}Úder sedí — {foe} ustoupí bolestivě, jenže boj pokračuje.",
                    f"{lead}Čepel projde obranou — {foe} vrávorá, ale nevzdává se.",
                    f"{lead}Rána zanechá stopu; {foe} zavrčí bolestí a znovu se nastaví do střehu.",
                    f"{lead}Tvůj úder prorazí obranu {foe}. Stvůra ustupuje, ale boj nekončí.",
                ),
                seed,
            )
        if defeated:
            return choose(
                (
                    f"{lead}You press forward and land your blow; {foe} falls at last.",
                    f"{lead}Steel finds its mark and {foe} can fight no longer.",
                    f"{lead}The strike lands clean. {foe.capitalize()} drops and the fight is done.",
                    f"{lead}One last blow finds the gap in {foe}'s guard. It's over.",
                    f"{lead}Your attack breaks through. {foe.capitalize()} collapses onto cold stone.",
                ),
                seed,
            )
        return choose(
            (
                f"{lead}You lash out — your strike hits {foe}, who staggers but keeps fighting.",
                f"{lead}Your attack connects; {foe} reels, yet the clash continues.",
                f"{lead}The blade finds {foe} — a hit, but not the last blow.",
                f"{lead}Steel bites. {foe.capitalize()} flinches but refuses to fall.",
                f"{lead}You drive the attack home. {foe.capitalize()} is hurt but still standing.",
            ),
            seed,
        )

    if "— miss" in facts or "miss." in facts:
        if language == "cs":
            return choose(
                (
                    f"{lead}{foe.capitalize()} se vykroutí a tvůj výpad minuje.",
                    f"{lead}Čepel prosviští kolem {foe}; soupeř stále blokuje cestu.",
                    f"{lead}Rána mine o vlásek — {foe} se nestačí ani usmát.",
                    f"{lead}{foe.capitalize()} vykročí stranou; želepo svítí prázdnotou.",
                    f"{lead}Výpad letí kolem — {foe} ani neustoupí.",
                ),
                seed,
            )
        return choose(
            (
                f"{lead}{foe.capitalize()} ducks aside; your attack cuts empty air.",
                f"{lead}Your blow misses, and {foe} still stands between you and safety.",
                f"{lead}The attack falls short — {foe} shifts and the steel finds nothing.",
                f"{lead}{foe.capitalize()} steps clear; the blade sings past without connecting.",
                f"{lead}You swing and miss. {foe.capitalize()} doesn't even blink.",
            ),
            seed,
        )

    if "hits you for" in facts:
        if language == "cs":
            return choose(
                (
                    f"{lead}Tvůj útok nezadrží protivníka — {foe} se otočí a zasáhne tebe.",
                    f"{lead}Útočíš, ale {foe} proklouzne a oplatí ránu.",
                    f"{lead}Čepel se otočí ve vzduchu — {foe} odpovídá vlastním úderem.",
                    f"{lead}{foe.capitalize()} nevnímá tvou ránu jako hrozbu a bije zpět.",
                    f"{lead}Tvůj výpad nestačí zastavit protiútok {foe}.",
                ),
                seed,
            )
        return choose(
            (
                f"{lead}Your strike fails to stop {foe}, who hits back hard.",
                f"{lead}You press the attack, but {foe} slips through and strikes you.",
                f"{lead}The blade turns — {foe} answers with a hit of its own.",
                f"{lead}{foe.capitalize()} shrugs off your strike and swings back.",
                f"{lead}Your attack doesn't slow {foe}, who retaliates immediately.",
            ),
            seed,
        )

    return None

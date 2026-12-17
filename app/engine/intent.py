"""Validated player intent — engine authority, not the LLM."""

from dataclasses import dataclass
import re
import unicodedata

ATTACK = "attack"
CAST = "cast_spell"
REST = "rest"
EXPLORE = "explore"
TRAVEL = "travel"
TALK = "talk"
FLEE = "flee"
DEFEND = "defend"
CHECK = "ability_check"
AMBIGUOUS = "ambiguous"
UNKNOWN = "unknown"
REJECTED = "rejected"
SHOP = "shop"
USE_ITEM = "use_item"
EQUIP = "equip"
CRAFT = "craft"
IMBUE = "imbue"
QUEST = "quest"
CLASS_FEATURE = "class_feature"
END_TURN = "end_turn"
COMBAT_MOVE = "combat_move"
DISENGAGE = "disengage"
DECLINE_REACTION = "decline_reaction"
ABILITY_SCORE_IMPROVEMENT = "ability_score_improvement"

SECOND_WIND_PATTERN = re.compile(r"\b(?:second wind|druh[yý]\s+dech)\b", re.IGNORECASE)
END_TURN_PATTERN = re.compile(
    r"\b(?:end(?:\s+my)?\s+turn|finish\s+my\s+turn|konec\s+tahu|ukonč(?:i|it)\s+tah)\b",
    re.IGNORECASE,
)
ARCANE_RECOVERY_PATTERN = re.compile(r"\b(?:arcane recovery|arcan\w*\s+obnov)\b", re.IGNORECASE)
HIDE_COMBAT_PATTERN = re.compile(r"\b(?:hide|schovej|ukry)\b", re.IGNORECASE)
DASH_COMBAT_PATTERN = re.compile(r"\b(?:\bdash\b|cunning action dash)\b", re.IGNORECASE)
SPRINT_COMBAT_PATTERN = re.compile(r"\b(?:sprint|výpad)\b", re.IGNORECASE)
PRESERVE_LIFE_PATTERN = re.compile(
    r"\b(?:preserve life|channel divinity preserve|channel divinity)\b",
    re.IGNORECASE,
)
TURN_UNDEAD_PATTERN = re.compile(r"\b(?:turn undead|zahnat nemrtv)\b", re.IGNORECASE)
ACTION_SURGE_PATTERN = re.compile(r"\b(?:action surge|p?ř?íval akce)\b", re.IGNORECASE)
DISENGAGE_PATTERN = re.compile(
    r"\b(?:disengage|disengaging|vykroč\s+bez\s+útoku|odstup\s+bez\s+útoku)\b",
    re.IGNORECASE,
)
DECLINE_REACTION_PATTERN = re.compile(
    r"\b(?:decline reaction|pass reaction|skip reaction|reject reaction|odmitnout reakci|nechci reakci)\b",
    re.IGNORECASE,
)

CAST_PATTERN = re.compile(r"\b(cast|kouzl)\b", re.IGNORECASE)
ATTACK_PATTERN = re.compile(r"\b(attack|strike|hit|útok|zaútoč|zaútočit)\b", re.IGNORECASE)
REST_PATTERN = re.compile(
    r"\b(?:short\s+rest|brief\s+rest|take\s+a\s+breather|rest|sleep|odpočí|odpocin|kratky\s+odpocinek|kratky\s+oddech|hit\s+die|hit\s+dice|kostka\s+zivotu|kostka\s+životů)\b",
    re.IGNORECASE,
)
FLEE_PATTERN = re.compile(r"\b(flee|retreat|run away|utek|útěk)\b", re.IGNORECASE)
EXPLORE_PATTERN = re.compile(
    r"\b(look around|explore|search|investigate|prozkoumej|prohledej|rozhléd)\b",
    re.IGNORECASE,
)
TRAVEL_EXPLORE_PATTERN = re.compile(
    r"\btravel\b(?!\s+(?:to|do|k)\s)",
    re.IGNORECASE,
)
TRAVEL_PATTERN = re.compile(
    r"\b(?:(?:travel(?:ing)?|go(?:ing)?|head(?:ing)?|move|cestuj|jdi|vydej se)\s+(?:to|do|k)|leave\s+for)\s+",
    re.IGNORECASE,
)
TALK_PATTERN = re.compile(
    r"\b(talk|speak|ask|show|explain|tell|present|mluv|mluvit|zeptej|promluv|předlož|predloz)\b",
    re.IGNORECASE,
)
UNCANNY_DODGE_PATTERN = re.compile(r"\buncanny\s+dodge\b", re.IGNORECASE)
DEFEND_PATTERN = re.compile(
    r"\b(?:(?<!uncanny\s)dodge|defend|brace|on guard|guard up|uhni|bran)\b",
    re.IGNORECASE,
)

# Keyword-handler families for fallthrough negation / contradiction checks (DM-4.3.1).
KEYWORD_INTENT_FAMILIES: dict[str, tuple[str, ...]] = {
    "secure": ("secure", "lash", "tie", "zajist", "připev", "pripev"),
    "balance": ("balance", "acrobatic", "balanc", "přehoup", "prehoup"),
    "shard": ("shard", "úlomek", "ulomek", "ozvěn", "ozven", "střep", "strep"),
    "stalker": ("stalker", "pronásledovatel", "pronasledovatel", "disturbance"),
    "panel": ("panel", "force", "mechanism", "desku", "otevřít", "otevrit"),
    "inspect": ("inspect", "study", "examine", "zkoum", "prozkoum"),
    "help": ("help the bandit", "help bandit", "pomoz"),
    "sneak": ("sneak", "stealth", "plíž", "pliz"),
    "bluff": ("bluff", "persuade", "intimidate", "přesvědč", "presvedc"),
}
SHOP_PATTERN = re.compile(
    r"\b(buy|purchase|kup|nakup|koupit|koup|sell|prodej|prodat|odprodat)\w*\b",
    re.IGNORECASE,
)
USE_ITEM_PATTERN = re.compile(
    r"\b(?:use|drink|pouzij|vypij|present)\w*\s+(?:(?:the|a|an|my|our)\s+)?(?:"
    r"(?:healing\s+)?(?:potion|item|lektvar)|"
    r"echo\s+warning\s+charm|warning\s+charm|"
    r"muted\s+brass\s+dust|brass\s+dust"
    r")\b",
    re.IGNORECASE,
)
_CRAFT_VERB = (
    r"(?:fuse|recombine|combine|smelt|craft|"
    r"slou[cč]\w*|slo[zž]\w*|spoj\w*|p[rř]ekov\w*|p[rř]ekuj\w*)"
)
_SHARD_WORD = r"(?:green\s+shards?|shards?|st[rř]ep\w*|[uú]lom\w*)"
CRAFT_PATTERN = re.compile(
    rf"\b{_CRAFT_VERB}\b.{{0,48}}\b{_SHARD_WORD}\b|\b{_SHARD_WORD}\b.{{0,48}}\b{_CRAFT_VERB}\b",
    re.IGNORECASE,
)
DISMANTLE_PATTERN = re.compile(
    r"\b(?:dismantle|break down|rozeber\w*|rozeb\w*|rozlo[zž]\w*)\b",
    re.IGNORECASE,
)
IMBUE_PATTERN = re.compile(
    r"\b(?:imbue\w*|enchant\w*|o[cč]ar\w*|napus[tť]\w*|zaklej\w*|zakli\w*|zakl[ií]t\w*)\b",
    re.IGNORECASE,
)
EQUIP_PATTERN = re.compile(
    r"\b(?:equip|wield|draw|ready|wear|don|vybav\w*|vzít do ruky|obleč|oblec)\s+(?:the\s+|a\s+|my\s+)?(.+)",
    re.IGNORECASE,
)
UNEQUIP_PATTERN = re.compile(
    r"\b(?:unequip|remove|take off|put away|holster|stow|sheathe|sundat|sejmout|odlož|odloz|zasun)\s+(?:the\s+|a\s+|my\s+)?(.+)",
    re.IGNORECASE,
)
QUEST_RETURN_PATTERN = re.compile(
    r"\b(?:return|give|deliver|vrat\w*|vrát\w*|odevz\w*|pred\w*|před\w*)\b.{0,48}\b(?:shrine\s+bell|bell|zvon)\b",
    re.IGNORECASE,
)
_QUEST_ADDRESS_VERB = (
    r"(?:talk|speak|ask|accept|help|mluv\w*|zeptej|promluv)"
)
QUEST_CALDUS_PATTERN = re.compile(
    rf"\b{_QUEST_ADDRESS_VERB}\s+(?:to\s+|with\s+|s\s+)?caldus\b"
    rf".+?\b(?:about\s+)?(?:the\s+)?"
    rf"(?:shrine\s+bell|stolen\s+bell|zvon|market\s+brass\s+rumor|brass\s+rumor|"
    rf"sanction(?:\s+the\s+market)?|mosazn\w*\s+klep)\b",
    re.IGNORECASE,
)
QUEST_NIB_PATTERN = re.compile(
    rf"\b{_QUEST_ADDRESS_VERB}\s+(?:to\s+|with\s+)?nib\b"
    rf".+?\b(?:about\s+)?(?:the\s+)?(?:shrine\s+bell|bell|zvon)\b",
    re.IGNORECASE,
)
QUEST_CALDUS_VAULT_PATTERN = re.compile(
    rf"\b{_QUEST_ADDRESS_VERB}\s+(?:to\s+|with\s+|s\s+)?caldus\b"
    rf".+\b(?:vault of echoes|vault|treasury|temple crypt)\b",
    re.IGNORECASE,
)

_KIND_ORDER = (
    QUEST,
    DECLINE_REACTION,
    SHOP,
    USE_ITEM,
    CRAFT,
    IMBUE,
    EQUIP,
    END_TURN,
    COMBAT_MOVE,
    DISENGAGE,
    CAST,
    FLEE,
    DEFEND,
    CLASS_FEATURE,
    REST,
    TRAVEL,
    EXPLORE,
    TALK,
    ATTACK,
)

_PATTERNS: dict[str, re.Pattern[str]] = {
    CAST: CAST_PATTERN,
    ATTACK: ATTACK_PATTERN,
    FLEE: FLEE_PATTERN,
    REST: REST_PATTERN,
    DEFEND: DEFEND_PATTERN,
    TRAVEL: TRAVEL_PATTERN,
    EXPLORE: EXPLORE_PATTERN,
    TALK: TALK_PATTERN,
    SHOP: SHOP_PATTERN,
    USE_ITEM: USE_ITEM_PATTERN,
    EQUIP: EQUIP_PATTERN,
    CRAFT: CRAFT_PATTERN,
    IMBUE: IMBUE_PATTERN,
}

_NEGATION_BY_KIND: dict[str, tuple[str, ...]] = {
    ATTACK: ("attack", "strike", "hit", "útok", "zaútoč", "zaútočit"),
    CAST: ("cast", "kouzl"),
    FLEE: ("flee", "retreat", "utek", "útěk"),
    REST: (
        "rest",
        "sleep",
        "odpočí",
        "odpocin",
        "odpočin",
        "breather",
        "brief rest",
        "short rest",
        "kratky odpocinek",
        "kratky oddech",
    ),
    DEFEND: ("dodge", "defend", "brace", "uhni", "bran"),
    TRAVEL: ("travel", "cestuj", "jdi", "vydej"),
    TALK: ("talk", "speak", "ask", "show", "tell", "present", "mluv", "mluvit", "zeptej", "promluv"),
    SHOP: ("buy", "purchase", "kup", "nakup", "koupit", "koup", "sell", "prodej", "prodat", "odprodat"),
    USE_ITEM: ("use", "drink", "pouzij", "vypij", "potion", "lektvar"),
    EQUIP: ("equip", "wield", "draw", "wear", "don", "vybav", "vzít", "obleč", "oblec", "unequip", "remove", "sundat", "sejmout"),
    CRAFT: ("fuse", "recombine", "combine", "smelt", "craft", "dismantle", "break down", "rozeber", "rozloz", "rozlož", "sloučit", "sloucit", "slož", "sloz", "spojit", "překov", "prekov", "shards", "střepy", "strepy"),
    IMBUE: ("imbue", "enchant", "očar", "ocar", "napusť", "napust", "zaklej", "zakli"),
    EXPLORE: ("explore", "search", "investigate", "prozkoumej", "prohledej"),
}

_QUEST_NEGATION: dict[str, tuple[str, ...]] = {
    "return_bell": ("return", "give", "deliver", "vratit", "vrátit", "vrat", "vrát", "odevzdat", "predat", "předat", "zvon", "bell"),
    "accept_caldus": ("talk", "speak", "ask", "mluv", "mluvit", "zeptej", "accept", "caldus"),
    "ask_nib": ("ask", "talk", "speak", "mluv", "zeptej", "nib"),
}


@dataclass(frozen=True)
class ActionIntent:
    kind: str
    raw_text: str
    confidence: float = 1.0
    needs_clarification: bool = False
    skill_hint: str = ""
    target_hint: str = ""
    quest_step: str = ""
    class_feature: str = ""
    move_delta_ft: int = 0
    ability_changes: tuple[tuple[str, int], ...] = ()


_ABILITY_NAME_ALIASES = {
    "strength": "strength",
    "sila": "strength",
    "silu": "strength",
    "dexterity": "dexterity",
    "obratnost": "dexterity",
    "constitution": "constitution",
    "odolnost": "constitution",
    "intelligence": "intelligence",
    "inteligence": "intelligence",
    "wisdom": "wisdom",
    "moudrost": "wisdom",
    "charisma": "charisma",
}
_ABILITY_SCORE_IMPROVEMENT_PATTERN = re.compile(
    r"^(?:improve|increase|raise|boost|zvys\w*|zleps\w*)\s+"
    r"([a-z]+)(?:\s+(?:and|a)\s+([a-z]+))?\s+(?:by|o)\s+([12])$"
)


def _parse_ability_score_improvements(text: str) -> tuple[tuple[str, int], ...] | None:
    """Parse the bounded English/Czech action strings emitted by the L4 choice UI."""
    normalized = unicodedata.normalize("NFKD", text).casefold()
    folded = "".join(char for char in normalized if not unicodedata.combining(char))
    folded = re.sub(r"\s+", " ", folded.strip())
    match = _ABILITY_SCORE_IMPROVEMENT_PATTERN.fullmatch(folded)
    if not match:
        return None
    first, second, amount_text = match.groups()
    abilities = [first, second] if second else [first]
    if any(ability not in _ABILITY_NAME_ALIASES for ability in abilities):
        return None
    amount = int(amount_text)
    return tuple((_ABILITY_NAME_ALIASES[ability], amount) for ability in abilities)


_CLAUSE_SPLIT = re.compile(
    r"[,;]|\bbut\b|\bale\b|\bhowever\b|\bnicméně\b|\bnicmene\b",
    re.IGNORECASE,
)
# Positive anaphora after a refused family ("ale chci ho použít" / "but I want to use it").
_ANAPHORIC_POSITIVE = re.compile(
    r"(?:"
    r"\b(?:i\s+)?(?:do\s+)?want\s+to\s+(?:use|do|secure)\b"
    r"|\bchci\b.{0,24}\b(?:použ|pouzij|použit|pouzit|zajist|otev)"
    r"|\b(?:use|použij|použít|pouzit|secure)\s+(?:it|ho|jej|ji|that)\b"
    r")",
    re.IGNORECASE,
)


def _clause_negates(clause: str, escaped_term: str) -> bool:
    if re.search(rf"\b(?:no|not|never|don't|dont)\b.{{0,32}}{escaped_term}\b", clause):
        return True
    if re.search(rf"\b(?:nechci|nechce|nebud|nesmi|nemam|nemůžu|nemuzu)\b.{{0,32}}{escaped_term}\b", clause):
        return True
    if re.search(rf"\bne\s+\w+(?:\s+\w+){{0,4}}\s+{escaped_term}\b", clause):
        return True
    if re.search(rf"{escaped_term}\b.{{0,16}}\b(?:ne|not)\b", clause):
        return True
    return False


def _split_intent_clauses(folded: str) -> list[str]:
    return [part.strip() for part in _CLAUSE_SPLIT.split(folded) if part and part.strip()]


def _negated(folded: str, terms: tuple[str, ...]) -> bool:
    """True if any clause refuses a matching term (quest/kind guards; whole-utterance style)."""
    for term in terms:
        escaped = re.escape(term)
        for clause in _split_intent_clauses(folded):
            if not re.search(rf"{escaped}", clause):
                continue
            if _clause_negates(clause, escaped):
                return True
    return False


def _clause_refuses_terms(clause: str, terms: tuple[str, ...]) -> bool:
    for term in terms:
        if term in clause and _clause_negates(clause, re.escape(term)):
            return True
    return False


def _clause_requests_terms(clause: str, terms: tuple[str, ...]) -> bool:
    """Positive mention of a family term in this clause (ignores other clauses)."""
    if _clause_refuses_terms(clause, terms):
        return False
    return any(term in clause for term in terms)


def keyword_family_requested(folded: str, family: str) -> bool:
    """True if any clause positively requests the family (refusal elsewhere does not suppress)."""
    terms = KEYWORD_INTENT_FAMILIES.get(family, ())
    if not terms:
        return False
    return any(_clause_requests_terms(clause, terms) for clause in _split_intent_clauses(folded))


def keyword_family_refused(folded: str, family: str) -> bool:
    """True if any clause refuses the family (positive clauses elsewhere do not clear it)."""
    terms = KEYWORD_INTENT_FAMILIES.get(family, ())
    if not terms:
        return False
    return any(_clause_refuses_terms(clause, terms) for clause in _split_intent_clauses(folded))


def _clause_has_refusal_cue(clause: str) -> bool:
    return bool(
        re.search(
            r"\b(?:no|not|never|don't|dont|nechci|nechce|nebud|nesmi|nemam|nemůžu|nemuzu)\b",
            clause,
        )
    )


def classify_keyword_handler_intents(
    action: str,
) -> tuple[set[str], set[str], dict[str, int], dict[str, int]]:
    """Return refused/requested families plus earliest clause index per family."""
    folded = re.sub(r"\s+", " ", action.casefold())
    clauses = _split_intent_clauses(folded)
    refused: set[str] = set()
    requested: set[str] = set()
    earliest_refuse: dict[str, int] = {}
    earliest_request: dict[str, int] = {}

    for index, clause in enumerate(clauses):
        for family, terms in KEYWORD_INTENT_FAMILIES.items():
            if _clause_refuses_terms(clause, terms):
                refused.add(family)
                earliest_refuse.setdefault(family, index)
            elif _clause_requests_terms(clause, terms):
                requested.add(family)
                earliest_request.setdefault(family, index)

        # Anaphora: positive "use it / chci ho použít" after an earlier refusal.
        if _ANAPHORIC_POSITIVE.search(clause) and not _clause_has_refusal_cue(clause):
            for family in list(refused):
                if family not in requested and earliest_refuse.get(family, 10**9) < index:
                    requested.add(family)
                    earliest_request.setdefault(family, index)

    return refused, requested, earliest_refuse, earliest_request


def keyword_handler_gate(action: str) -> ActionIntent | None:
    """Reject pure refusals; clarify same-family or refusal-then-alternate contradictions."""
    refused, requested, earliest_refuse, earliest_request = classify_keyword_handler_intents(action)

    if refused & requested:
        return ActionIntent(
            AMBIGUOUS,
            action,
            confidence=0.5,
            needs_clarification=True,
        )

    if refused and requested:
        # Refusal-then-alternate ("don't X, but Y") → clarify.
        # Request-then-constraint ("Y, but don't X") → allow Y; handlers block X.
        first_refuse = min(earliest_refuse[f] for f in refused)
        first_request = min(earliest_request[f] for f in requested)
        if first_refuse <= first_request:
            return ActionIntent(
                AMBIGUOUS,
                action,
                confidence=0.5,
                needs_clarification=True,
            )
        return None

    if refused and not requested:
        return ActionIntent(REJECTED, action, confidence=0.9, needs_clarification=True)
    return None


def _detect_quest_step(text: str, folded: str) -> tuple[str | None, bool]:
    """Return (quest_step, was_negated)."""
    if QUEST_RETURN_PATTERN.search(text):
        if _negated(folded, _QUEST_NEGATION["return_bell"]):
            return None, True
        return "return_bell", False
    if QUEST_CALDUS_VAULT_PATTERN.search(text):
        if _negated(folded, _QUEST_NEGATION["accept_caldus"]):
            return None, True
        return "accept_caldus", False
    if QUEST_NIB_PATTERN.search(text):
        if _negated(folded, _QUEST_NEGATION["ask_nib"]):
            return None, True
        return "ask_nib", False
    if QUEST_CALDUS_PATTERN.search(text):
        if _negated(folded, _QUEST_NEGATION["accept_caldus"]):
            return None, True
        return "accept_caldus", False
    return None, False


def _matched_kinds(text: str) -> set[str]:
    found: set[str] = set()
    for kind, pattern in _PATTERNS.items():
        if pattern.search(text):
            found.add(kind)
    if UNEQUIP_PATTERN.search(text):
        found.add(EQUIP)
    if TRAVEL_EXPLORE_PATTERN.search(text):
        found.add(EXPLORE)
    if (
        SECOND_WIND_PATTERN.search(text)
        or ARCANE_RECOVERY_PATTERN.search(text)
        or HIDE_COMBAT_PATTERN.search(text)
        or DASH_COMBAT_PATTERN.search(text)
        or SPRINT_COMBAT_PATTERN.search(text)
        or PRESERVE_LIFE_PATTERN.search(text)
        or TURN_UNDEAD_PATTERN.search(text)
        or ACTION_SURGE_PATTERN.search(text)
        or UNCANNY_DODGE_PATTERN.search(text)
    ):
        found.add(CLASS_FEATURE)
    if END_TURN_PATTERN.search(text):
        found.add(END_TURN)
    from .combat_move import is_combat_move_command

    if is_combat_move_command(text):
        found.add(COMBAT_MOVE)
    if DISENGAGE_PATTERN.search(text):
        found.add(DISENGAGE)
    if DISMANTLE_PATTERN.search(text):
        found.add(CRAFT)
    if DECLINE_REACTION_PATTERN.search(text):
        found.add(DECLINE_REACTION)
    return found


def _apply_negation(kinds: set[str], folded: str) -> set[str]:
    filtered = set(kinds)
    for kind in list(filtered):
        terms = _NEGATION_BY_KIND.get(kind)
        if terms and _negated(folded, terms):
            filtered.discard(kind)
    return filtered


def parse_action_intent(action: str) -> ActionIntent:
    text = action.strip()
    folded = re.sub(r"\s+", " ", text.casefold())
    if not text:
        return ActionIntent(UNKNOWN, text, confidence=0.0, needs_clarification=True)

    ability_changes = _parse_ability_score_improvements(text)
    if ability_changes is not None:
        return ActionIntent(
            ABILITY_SCORE_IMPROVEMENT,
            text,
            confidence=1.0,
            ability_changes=ability_changes,
        )

    raw_kinds = _matched_kinds(text)
    quest_step, quest_negated = _detect_quest_step(text, folded)
    if quest_step:
        raw_kinds.add(QUEST)

    kinds = _apply_negation(raw_kinds, folded)
    if CAST in kinds and REST in kinds and re.search(r"\bcast\s+sleep\b", folded):
        # Spell name "Sleep" must not collide with the rest verb "sleep".
        kinds.discard(REST)
    if ATTACK in kinds and re.search(r"\bhit\s+die\b|\bhit\s+dice\b", folded):
        # "Hit Die" is a rest spend, not an attack.
        kinds.discard(ATTACK)
    if quest_step:
        kinds.add(QUEST)

    if quest_negated and not kinds:
        return ActionIntent(REJECTED, text, confidence=0.9, needs_clarification=True)

    if raw_kinds - kinds and not kinds:
        return ActionIntent(REJECTED, text, confidence=0.85, needs_clarification=True)

    if ATTACK in kinds and TALK in kinds:
        return ActionIntent(AMBIGUOUS, text, confidence=0.45, needs_clarification=True)
    if CAST in kinds and TALK in kinds:
        return ActionIntent(AMBIGUOUS, text, confidence=0.45, needs_clarification=True)

    conflict_pairs = (
        {ATTACK, CAST},
        {ATTACK, FLEE},
        {CAST, FLEE},
        {ATTACK, DEFEND},
        {REST, ATTACK},
        {TRAVEL, CAST},
        {REST, CAST},
        {SHOP, USE_ITEM},
        {CRAFT, IMBUE},
        {CRAFT, ATTACK},
        {CRAFT, CAST},
        {CRAFT, SHOP},
        {IMBUE, ATTACK},
        {IMBUE, CAST},
        {IMBUE, SHOP},
    )
    if len(kinds) >= 2 and any(pair <= kinds for pair in conflict_pairs):
        return ActionIntent(AMBIGUOUS, text, confidence=0.4, needs_clarification=True)

    for kind in _KIND_ORDER:
        if kind in kinds:
            confidence = 0.9 if kind in (CAST, ATTACK, TRAVEL, QUEST) else 0.8
            step = quest_step if kind == QUEST else ""
            feature = ""
            move_delta = 0
            if kind == CLASS_FEATURE:
                if SECOND_WIND_PATTERN.search(text):
                    feature = "second_wind"
                elif ARCANE_RECOVERY_PATTERN.search(text):
                    feature = "arcane_recovery"
                elif ACTION_SURGE_PATTERN.search(text):
                    feature = "action_surge"
                elif SPRINT_COMBAT_PATTERN.search(text):
                    feature = "dash_action"
                elif DASH_COMBAT_PATTERN.search(text):
                    feature = "cunning_dash"
                elif TURN_UNDEAD_PATTERN.search(text):
                    feature = "turn_undead"
                elif PRESERVE_LIFE_PATTERN.search(text):
                    feature = "preserve_life"
                elif UNCANNY_DODGE_PATTERN.search(text):
                    feature = "uncanny_dodge"
                else:
                    feature = "hide"
            if kind == COMBAT_MOVE:
                from .combat_move import combat_move_delta_ft

                parsed = combat_move_delta_ft(text)
                if parsed is None:
                    continue
                if parsed == 0:
                    return ActionIntent(REJECTED, text, confidence=0.9, needs_clarification=True)
                move_delta = parsed
            return ActionIntent(
                kind, text, confidence=confidence, quest_step=step, class_feature=feature, move_delta_ft=move_delta
            )

    if quest_negated:
        return ActionIntent(REJECTED, text, confidence=0.85, needs_clarification=True)

    return ActionIntent(UNKNOWN, text, confidence=0.0, needs_clarification=True)

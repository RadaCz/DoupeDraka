"""Goblin Market open-intent: natural language → existing ScenePackage handlers.

Maps free-text onto ask-bell, stall inspect, ledger confront/bargains,
moral-aftermath chips (pilgrim favor / coin wash / refuse IOU),
and mercy-runner tip chips (fence-board search / packing-slip press).
Never rolls dice or mutates world state — only proposes interaction IDs.
"""

from __future__ import annotations

import re
from typing import Any

from app.engine.skill_challenges import social_skill_from_intent

from .models import StructuredActionProposal

MARKET = "The Goblin Market"

_ASK_BELL = "market.ask_nib_bell"
_BLUFF_BELL = "market.bluff_nib_bell"
_INTIMIDATE_BELL = "market.intimidate_nib_bell"
_INSPECT_STALL = "market.inspect_stall"
_CONFRONT_LEDGER = "market.confront_ledger"
_LEDGER_TRADE_BELL = "market.ledger_trade_bell"
_DEMAND_GOLD = "market.ledger_demand_gold"
_POTION_DISCOUNT = "market.ledger_potion_discount"
_CLAIM_FAVOR = "market.claim_pilgrim_favor"
_WASH_COINS = "market.wash_pilgrim_coins"
_PRESS_REFUSE_IOU = "market.press_refuse_iou"
_SEARCH_RUNNER = "market.search_runner_cache"
_PRESS_RUNNER_SLIP = "market.press_runner_slip"
_SPEAK_NIB = "market.speak_nib"

_ASK_BELL_RE = re.compile(
    r"(?:ask|press|demand|zept|vypt|vyzvídej|vyzvidej|dopt).{0,40}"
    r"(?:nib|him|ho|něj|nej)?.{0,24}"
    r"(?:bell|zvon|shrine brass|chrámov|chramov)|"
    r"(?:bell|zvon).{0,32}(?:nib|stall|stánek|stanek)|"
    r"(?:where|kde).{0,24}(?:bell|zvon)|"
    r"(?:nib).{0,32}(?:bell|zvon)",
    re.I,
)

_INSPECT_STALL_RE = re.compile(
    r"(?:inspect|examine|search|prohléd|prohled|prozkoum|zkoum).{0,40}"
    r"(?:stall|stánek|stanek|booth|wares|zboží|zbozi|counter|pult)|"
    r"(?:look|kouk).{0,24}(?:over|at|na).{0,24}"
    r"(?:stall|stánek|stanek|wares|zboží|zbozi)",
    re.I,
)

_CONFRONT_LEDGER_RE = re.compile(
    r"(?:confront|show|present|wave|press|force|"
    r"předlož|predloz|ukaz|konfront|donut|donutím|donutim|přinut|prinut|prinutím|přinutím)."
    r"{0,40}(?:ledger|doklad|evidence|důkaz|dukaz)|"
    r"(?:ledger|doklad).{0,32}(?:nib|him|ho)|"
    r"(?:nib|him|ho).{0,32}(?:ledger|doklad|evidence)|"
    r"(?:bandit).{0,24}(?:ledger|doklad)",
    re.I,
)

_DEMAND_GOLD_RE = re.compile(
    # Ledger 5 gp buyout only — do not steal refuse-IOU "hush gold" phrasing.
    r"(?:demand|want|vyžad|vyzad|chtěj|chtej|chci).{0,40}"
    r"(?:5|five|pět|pet).{0,16}(?:gp|gold|zlato|zlaťák|zlatak)|"
    r"(?:compensation|odškod|odskod).{0,24}(?:5|five|pět|pet|gp|gold|zlato)?",
    re.I,
)

_DISCOUNT_RE = re.compile(
    r"(?:discount|markdown|slev|cheaper|levněj|levnej)|"
    r"(?:negotiat|vyjedn|domluv).{0,40}(?:potion|lektvar|healing|léčen|lecen)|"
    r"(?:potion|lektvar).{0,32}(?:discount|slev|cheaper)",
    re.I,
)

_CLAIM_FAVOR_RE = re.compile(
    # CS first-person vezmu/beru is natural for taking the charity chip.
    r"(?:claim|ask|remind|collect|take|vyžádej|vyzadej|získa|ziska|získej|ziskej|chci|"
    r"vezmu|vezmi|vem|beru).{0,48}"
    r"(?:pilgrim|poutnick|shrine favor|charity|milodar|charitu)|"
    r"(?:pilgrim|poutnick|milodar).{0,40}"
    r"(?:nib|favor|charity|gold|zlato|respekt|obětin|obetin|oltá[rř]|oltar)|"
    r"(?:ask|zept).{0,24}nib.{0,40}(?:pilgrim|poutnick|charity|milodar|favor)",
    re.I,
)

_WASH_COINS_RE = re.compile(
    # scrub/smyju/očistím are natural EN/CS for removing pilgrim marks.
    r"(?:wash|launder|clean|scrub|vyper|vyčist|vycist|očist|ocist|"
    r"smaž|smaz|smyj|smýt|smyt|smyju|"
    r"umyj|umýt|umyt|umyju|umýv|umyv|omyj|omyju).{0,40}"
    r"(?:pilgrim|altar|coin|minc|zlato|poutnick|marks|mark|stopy|značk\w*|znack\w*)|"
    r"(?:pay|zapla).{0,32}(?:nib)?.{0,24}"
    r"(?:wash|scrub|vypr|clean|vyčist|očist|umyj|umýt|umyt|smyj)",
    re.I,
)

_PRESS_REFUSE_IOU_RE = re.compile(
    r"(?:press|show|collect|confront|ukaz|vymáh|vymah|předlož|predloz).{0,40}"
    r"(?:nib)?.{0,24}(?:iou|úpis|upis|bloodstained|zakrvác|zakrvac|dluhopis)|"
    r"(?:hush\s*gold|výkupné|vykupne).{0,40}(?:iou|úpis|upis|nib)|"
    r"(?:iou|úpis|upis|dluhopis).{0,40}(?:nib|hush|collect|press)|"
    r"(?:pay|vymáh|vymah).{0,32}(?:nib|him).{0,40}"
    r"(?:bloody|bloodstained|debt|scrap|iou|úpis|upis|dluh)|"
    r"(?:nib|him).{0,32}(?:pay|vymáh|vymah).{0,40}"
    r"(?:bloody|bloodstained|debt|scrap|iou|úpis|upis|dluh)|"
    r"(?:bloody|bloodstained).{0,24}(?:debt|scrap|iou|úpis)",
    re.I,
)

_SEARCH_RUNNER_RE = re.compile(
    r"(?:search|look|check|prohled|prohléd|prohledám|prohledam|hledej|hledám|hledam)"
    r".{0,56}(?:fence|board|plank|prkno|desk[aouye]|plot|skrýš|skrys|cache|runner|packing)|"
    r"(?:loose|voln[éa]|volne).{0,24}(?:fence|board|plank|prkno|desk[aouye]|plot)|"
    r"(?:fence|board|plank|prkno|desk[aouye]|plot).{0,40}(?:behind|za).{0,24}"
    r"(?:nib|stall|stánk\w*|stanek)|"
    r"(?:behind|za).{0,24}(?:nib).{0,32}(?:fence|board|prkno|desk[aouye]|plot)|"
    r"search the loose fence board behind nib",
    re.I,
)

_PRESS_RUNNER_SLIP_RE = re.compile(
    r"(?:show|press|ukaz|ukaž|ukáž|předlož|predloz).{0,40}(?:nib)?.{0,24}"
    r"(?:packing\s*slip|runner'?s?\s*(?:packing\s*)?slip|balic[ií]\s*lí?ste?k\w*|"
    r"balici\s*listek\w*|lí?ste?k\w*|listek\w*)|"
    r"(?:admit|přizn|prizn|donu\w*).{0,48}(?:green\s*hand|zelen).{0,40}"
    r"(?:slip|lí?ste?k\w*|listek\w*)|"
    r"(?:green\s*hand|zelen).{0,40}(?:slip|lí?ste?k\w*|listek\w*).{0,24}nib|"
    r"show nib the runner'?s packing slip",
    re.I,
)

_TALK_NIB_RE = re.compile(
    r"(?:talk|speak|mluv|promluv|pozdrav).{0,24}nib|"
    r"(?:ask|zept).{0,24}nib(?!.{0,48}"
    r"(?:bell|zvon|ledger|doklad|pilgrim|poutnick|charity|milodar|favor|"
    r"iou|úpis|upis|wash|vypr|coin|minc|slip|lístek|listek|fence|prkno))",
    re.I,
)

_AMBIGUOUS_RE = re.compile(
    r"(?:něco (?:s |se )?(?:nib|trh|stán|stan)|"
    r"zkusím (?:tu |tady )?(?:něco|neco)|"
    r"what should i do.{0,24}(?:market|nib|stall)|"
    r"co (?:mám|mam) (?:udělat|udelat).{0,24}(?:trh|nib|stán))",
    re.I,
)

_NEGATE_RE = re.compile(
    r"(?:nechci|nebudu|don't|dont|do not|never|not).{0,40}"
    r"(?:ask|zept|inspect|prohléd|confront|předlož|talk|mluv)",
    re.I,
)

_SHOP_TRANSACTION_RE = re.compile(
    r"\b(?:buy|purchase|kup|nakup|koupit|sell|prodej|prodat)\b",
    re.I,
)
_SHOP_WARE_RE = re.compile(
    r"\b(?:healing\s+potion|potion|lektvar|shortsword|meč)\b",
    re.I,
)

_LEDGER_NOUN_RE = re.compile(
    r"(?:ledger|doklad|evidence|shrine goods|bandit.{0,16}ledger)",
    re.I,
)
_BELL_NOUN_RE = re.compile(
    r"(?:bell|zvon|shrine brass|chr[aá]mov\w*)",
    re.I,
)
_TRADE_VERB_RE = re.compile(
    r"\b(?:trade|trades|trading|swap|exchange|barter|"
    r"vyměn\w*|vymen\w*|směn\w*|smen\w*|výměn\w*)\b",
    re.I,
)


def _fold(text: str) -> str:
    return re.sub(r"\s+", " ", text.casefold()).strip()


def _ledger_trade_intent(folded: str) -> bool:
    """Ledger + bell barter without requiring confront verbs or Nib's exact chip wording."""
    has_ledger = bool(_LEDGER_NOUN_RE.search(folded) or _CONFRONT_LEDGER_RE.search(folded))
    has_bell = bool(_BELL_NOUN_RE.search(folded) or _ASK_BELL_RE.search(folded))
    if not (has_ledger and has_bell):
        return False
    if _TRADE_VERB_RE.search(folded):
        return True
    if re.search(r"\b(?:in exchange|výměn[aou]?|vymen[aou]?)\b", folded):
        return True
    # Demand the bell while wielding ledger evidence — not the 5 gp buyout path.
    if re.search(r"\bdemand\b", folded) and not _DEMAND_GOLD_RE.search(folded):
        return True
    if _CONFRONT_LEDGER_RE.search(folded) and re.search(
        r"\b(?:want|give|hand|want|chci|dej|dejte)\b", folded
    ):
        return True
    return False


def classify_market_approach(text: str) -> str | None:
    """Return market approach id or ambiguous/None for free-text binding."""
    folded = _fold(text)
    if not folded:
        return None
    # Junk behind the stalls is a spare find, not the stall-clue inspect.
    if re.search(r"\b(?:junk|copper\s+scales|harampád\w*|harampad\w*|veteš\w*|vetes\w*)\b", folded, re.I):
        return None
    if _NEGATE_RE.search(folded):
        return "ambiguous"
    # Engine-owned buy/sell — do not route to ledger bargains or stall inspect.
    if _SHOP_TRANSACTION_RE.search(folded) and _SHOP_WARE_RE.search(folded):
        return None

    if _ledger_trade_intent(folded):
        return "ledger_trade_bell"

    hits: list[str] = []
    if _ASK_BELL_RE.search(folded):
        hits.append("ask_bell")
    elif (
        social_skill_from_intent(folded)
        and re.search(r"\bnib\w*\b", folded)
        and re.search(r"\b(?:bell|zvon\w*|chr[aá]mov\w*)\b", folded)
    ):
        # Natural persuasion commonly names Nib before the bell. Reuse the
        # engine's skill parser instead of growing a second verb vocabulary here.
        hits.append("ask_bell")
    if _INSPECT_STALL_RE.search(folded):
        hits.append("inspect_stall")
    if _CONFRONT_LEDGER_RE.search(folded):
        hits.append("confront_ledger")
    if _DEMAND_GOLD_RE.search(folded):
        hits.append("demand_gold")
    if _DISCOUNT_RE.search(folded):
        hits.append("potion_discount")
    if _CLAIM_FAVOR_RE.search(folded):
        hits.append("claim_favor")
    if _WASH_COINS_RE.search(folded):
        hits.append("wash_coins")
    if _PRESS_REFUSE_IOU_RE.search(folded):
        hits.append("press_refuse_iou")
    if _SEARCH_RUNNER_RE.search(folded):
        hits.append("search_runner")
    if _PRESS_RUNNER_SLIP_RE.search(folded):
        hits.append("press_runner_slip")
    if _TALK_NIB_RE.search(folded):
        hits.append("talk_nib")

    # Prefer specific bargains over generic confront when both match.
    if "demand_gold" in hits and "confront_ledger" in hits:
        hits = [h for h in hits if h != "confront_ledger"]
    if "potion_discount" in hits and "confront_ledger" in hits:
        hits = [h for h in hits if h != "confront_ledger"]
    # Prefer aftermath chips over bare talk / ledger 5gp demand.
    aftermath = {"claim_favor", "wash_coins", "press_refuse_iou", "search_runner", "press_runner_slip"}
    if aftermath & set(hits):
        hits = [h for h in hits if h not in {"talk_nib", "demand_gold"}]
    # Wash verbs + pilgrim/nib must not also claim pilgrim favor (mutual exclusive chips).
    if "wash_coins" in hits and "claim_favor" in hits:
        hits = [h for h in hits if h != "claim_favor"]
    # Fence-board / packing-slip / wash tip beats bare stall inspect.
    if "search_runner" in hits and "inspect_stall" in hits:
        hits = [h for h in hits if h != "inspect_stall"]
    if "press_runner_slip" in hits and "inspect_stall" in hits:
        hits = [h for h in hits if h != "inspect_stall"]
    if "wash_coins" in hits and "inspect_stall" in hits:
        hits = [h for h in hits if h != "inspect_stall"]
    # Prefer bell ask over bare talk.
    if "ask_bell" in hits and "talk_nib" in hits:
        hits = [h for h in hits if h != "talk_nib"]
    # Prefer ledger confront over bare talk.
    if ("confront_ledger" in hits or "demand_gold" in hits or "potion_discount" in hits) and "talk_nib" in hits:
        hits = [h for h in hits if h != "talk_nib"]

    if len(hits) > 1:
        return "ambiguous"
    if len(hits) == 1:
        return hits[0]
    if _AMBIGUOUS_RE.search(folded):
        return "ambiguous"
    return None


def market_open_intent_proposal(
    text: str,
    package: dict[str, Any],
    *,
    language: str = "en",
) -> StructuredActionProposal | None:
    if package.get("location_id") != MARKET:
        return None

    approach = classify_market_approach(text)
    if approach is None:
        return None

    cs = language == "cs"
    interactions = {row["interaction_id"]: row for row in (package.get("interactions") or [])}
    id_by_approach = {
        "ask_bell": _ASK_BELL,
        "ledger_trade_bell": _LEDGER_TRADE_BELL,
        "inspect_stall": _INSPECT_STALL,
        "confront_ledger": _CONFRONT_LEDGER,
        "demand_gold": _DEMAND_GOLD,
        "potion_discount": _POTION_DISCOUNT,
        "claim_favor": _CLAIM_FAVOR,
        "wash_coins": _WASH_COINS,
        "press_refuse_iou": _PRESS_REFUSE_IOU,
        "search_runner": _SEARCH_RUNNER,
        "press_runner_slip": _PRESS_RUNNER_SLIP,
        "talk_nib": _SPEAK_NIB,
    }

    if approach == "ambiguous":
        options: list[str] = []
        if _ASK_BELL in interactions:
            options.append("zeptat se Niba na zvon" if cs else "ask Nib about the shrine bell")
        if _BLUFF_BELL in interactions:
            options.append("oklamat Niba" if cs else "bluff Nib")
        if _INTIMIDATE_BELL in interactions:
            options.append("zastrašit Niba" if cs else "threaten Nib")
        if _LEDGER_TRADE_BELL in interactions:
            options.append("vyměnit ledger za zvon" if cs else "trade the ledger for the bell")
        if _INSPECT_STALL in interactions:
            options.append("prohlédnout stánek" if cs else "inspect Nib's stall")
        if _CONFRONT_LEDGER in interactions:
            options.append("předložit doklad Nibovi" if cs else "confront Nib with the ledger")
        if _DEMAND_GOLD in interactions:
            options.append("vyžadovat 5 gp" if cs else "demand 5 gp compensation")
        if _POTION_DISCOUNT in interactions:
            options.append("vyjednat slevu na lektvar" if cs else "negotiate a potion discount")
        if _CLAIM_FAVOR in interactions:
            options.append("vyžádat poutnický milodar" if cs else "claim the shrine pilgrim favor")
        if _WASH_COINS in interactions:
            options.append("vyprat poutnické mince" if cs else "wash the pilgrim-marked coins")
        if _PRESS_REFUSE_IOU in interactions:
            options.append("předložit zakrvácený úpis" if cs else "press Nib with the bloodstained IOU")
        if _SEARCH_RUNNER in interactions:
            options.append(
                "prohledat volné prkno za Nibem" if cs else "search the loose fence board behind Nib"
            )
        if _PRESS_RUNNER_SLIP in interactions:
            options.append(
                "ukázat Nibovi balicí lístek" if cs else "show Nib the runner's packing slip"
            )
        if _SPEAK_NIB in interactions:
            options.append("promluvit s Nibem" if cs else "talk to Nib")
        if not options:
            return StructuredActionProposal(
                interaction_id=None,
                normalized_action=text.strip(),
                narrative_only=True,
                confidence=0.3,
            )
        question = (
            "Co přesně chceš na trhu zkusit: " + ", nebo ".join(options) + "?"
            if cs
            else "What exactly do you want to try at the market: " + ", or ".join(options) + "?"
        )
        return StructuredActionProposal(
            interaction_id=None,
            normalized_action=text.strip(),
            needs_clarification=True,
            clarification_question=question,
            confidence=0.45,
        )

    skill = social_skill_from_intent(text) if approach == "ask_bell" else None
    if skill:
        interaction_id = {
            "Persuasion": _ASK_BELL,
            "Deception": _BLUFF_BELL,
            "Intimidation": _INTIMIDATE_BELL,
        }[skill]
        skill_row = interactions.get(interaction_id)
        if not skill_row:
            question = (
                "Tenhle přístup už je vyčerpaný. Předlož Nibovi důkaz nebo zvol jiný dostupný způsob."
                if cs
                else "That approach is spent. Show Nib proof or choose another available method."
            )
            return StructuredActionProposal(
                interaction_id=None,
                normalized_action=text.strip(),
                needs_clarification=True,
                clarification_question=question,
                confidence=0.7,
                ability=skill,
            )
        verb = {"Persuasion": "persuade", "Deception": "bluff", "Intimidation": "threaten"}[skill]
        return StructuredActionProposal(
            interaction_id=interaction_id,
            normalized_action=f"ask Nib about the shrine bell; {verb}",
            intent_kind="skill",
            confidence=0.9,
            ability=skill,
        )

    interaction_id = id_by_approach[approach]
    row = interactions.get(interaction_id)
    if not row:
        labels = {
            "ask_bell": (
                "Otázka na zvon tu teď není nabízená — možná nejdřív přijmi úkol u Calduse."
                if cs
                else "Asking about the bell is not available right now — Caldus may need to sanction it first."
            ),
            "ledger_trade_bell": (
                "Výměna ledgeru za zvon tu teď není dostupná."
                if cs
                else "Trading the ledger for the shrine bell is not available right now."
            ),
            "inspect_stall": (
                "Stánek už jsi prozkoumal."
                if cs
                else "You've already inspected Nib's stall."
            ),
            "confront_ledger": (
                "Předložení dokladu tu teď není k dispozici."
                if cs
                else "Confronting Nib with the ledger is not available right now."
            ),
            "demand_gold": (
                "Požadavek na zlato z dokladu tu teď není k dispozici."
                if cs
                else "Demanding ledger compensation is not available right now."
            ),
            "potion_discount": (
                "Sleva na lektvar tu teď není k dispozici."
                if cs
                else "Negotiating a potion discount is not available right now."
            ),
            "claim_favor": (
                "Poutnický milodar tu teď není k dispozici."
                if cs
                else "Claiming pilgrim charity is not available right now."
            ),
            "wash_coins": (
                "Vyprání poutnických mincí tu teď není k dispozici."
                if cs
                else "Washing pilgrim-marked coins is not available right now."
            ),
            "press_refuse_iou": (
                "Zakrvácený úpis tu teď nelze předložit."
                if cs
                else "Pressing Nib with the bloodstained IOU is not available right now."
            ),
            "search_runner": (
                "Volné prkno za stánkem teď není k prohledání."
                if cs
                else "Searching the loose fence board is not available right now."
            ),
            "press_runner_slip": (
                "Balicí lístek běžce tu teď nelze Nibovi ukázat."
                if cs
                else "Showing Nib the runner's packing slip is not available right now."
            ),
            "talk_nib": (
                "Nib tu teď není k hovoru."
                if cs
                else "Nib is not available to talk right now."
            ),
        }
        return StructuredActionProposal(
            interaction_id=None,
            normalized_action=text.strip(),
            needs_clarification=True,
            clarification_question=labels[approach],
            confidence=0.5,
        )

    intent_kind = "talk" if approach not in {"inspect_stall", "search_runner"} else "inspect"
    if approach in (
        "demand_gold",
        "potion_discount",
        "confront_ledger",
        "ledger_trade_bell",
        "claim_favor",
        "wash_coins",
        "press_refuse_iou",
        "press_runner_slip",
    ):
        intent_kind = "talk"
    return StructuredActionProposal(
        interaction_id=interaction_id,
        normalized_action=row.get("suggested_action_text") or text.strip(),
        intent_kind=intent_kind,
        confidence=0.88,
        target_refs=(),
    )

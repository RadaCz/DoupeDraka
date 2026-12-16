"""Czech prose for the offline narrator (engine facts stay English)."""

from ..display_localization import display_spell
from .base import NarrationContext
from .offline_prose import (
    breath_pause_prose,
    combat_opening_prose,
    combat_prose_from_events,
    empty_search_prose,
    rest_recovery_prose,
    shrine_bell_return_prose,
    skill_check_prose,
)
from .offline_cs_narration import combat_prose_v2_cs, npc_talk_prose_v2_cs
from .offline_variety import (
    choose_variety,
    generic_scene_prose,
    last_variant_from_memories,
    variety_seed,
)


def narrate_offline_cs(context: NarrationContext) -> str:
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
        raw_spell = context.spell_facts.get("spell_name", "Kouzlo")
        spell_name = display_spell(str(raw_spell), "cs")
        effect = context.spell_facts.get("effect", {})
        if effect.get("type") == "not_modeled":
            return f"{spell_name} se rozzáří, ale jeho účinek zatím není modelovaný; žádný slot se neodečte."
        if effect.get("type") == "heal":
            return choose((
                f"{spell_name} tě obklopí teplem a ztiší bolest.",
                f"Síla {spell_name} splývá s tvým dechem a uzdravuje zranění.",
                f"{spell_name} vzplane v dlaních a vrací tělu sílu.",
            ))
        if effect.get("type") in {"spell_attack", "auto_damage", "save_damage"}:
            return choose((
                f"{spell_name} vystřelí z tvých rukou a praští do protivníka.",
                f"Vrháš {spell_name}; vzduch praská a zásah dozní.",
                f"{spell_name} se rozlomí — nepřítel září bolestí.",
            ))
        if effect.get("type") == "unavailable":
            return choose((
                f"{spell_name} v této situaci nevyjde; slot zůstává nedotčený.",
                f"Zatím nemůžeš seslat {spell_name}; žádný slot se neodečte.",
                f"{spell_name} se tu nerozsvítí — podmínky nejsou splněné.",
            ))
    if "spell effects are not implemented" in facts:
        return "Slova moci zatím nepůsobí; žádná kouzla se neodečítají."
    if "agree to recover the stolen shrine bell" in facts:
        return "Přijímáš Caldusovu prosbu a stezka vede k Nibovu stánku na tržišti."
    if "hands you the shrine bell" in facts:
        return "Nib přiznává krádež a vkládá ti do rukou ukradený chrámový zvon."
    if "return the shrine bell to caldus" in facts:
        return shrine_bell_return_prose(context, language="cs")
    if "no loose coin left to find" in facts or "pick over stones and debris" in facts:
        return choose((
            "Prohledáš sutiny, ale volné mince tu už nejsou.",
            "Kamení i prach jsi už důkladně pročesal — další zlato tu neleží.",
            "Tahle místa už nic nedají; mince sis sebral dřív.",
        ))
    if "gold pieces tucked beneath loose stones" in facts:
        amount = next(
            (event.split("find ", 1)[1].split(" gold", 1)[0]
             for event in context.events if "gold pieces tucked beneath loose stones" in event),
            "pár",
        )
        return choose((
            f"Mezi kameny zazáří mince. Schováváš si {amount} zlatých.",
            f"Pod volným kamenem leží {amount} zlatých — patří do tvého měšce.",
            f"V podlaze sklepa najdeš malou schránku: {amount} zlatých.",
        ))
    if "fresh tracks leading deeper" in facts or "fresh tracks cross" in facts:
        return choose((
            "Čerstvé stopy vedou dál do temnoty sklepa.",
            "Někdo tu byl nedávno — stopy mizí hlouběji pod zemí.",
            "Prach vypráví příběh: nové otisky pokračují do tmy.",
        ))
    if "scratches around a stone panel" in facts:
        return choose((
            "Poškrábaný kamenný panel upoutá pozornost; nedávno se s ním někdo zabýval.",
            "Kolem panelu jsou stopy — možná skrývá průchod.",
            "Kamenná deska nese čerstvé rýhy. Něco za ní ještě nedávno někdo hledal.",
        ))
    if "no immediate threat" in facts or "find no immediate threat" in facts:
        return empty_search_prose(context, language="cs")
    if (
        "catch your breath" in facts
        or "searching again so soon" in facts
        or "pause to watch and listen" in facts
    ):
        return breath_pause_prose(context, language="cs")
    # Fact-locked NPC outcomes must win over variety talk (avoids English leaks + wrong shopping beats).
    if "hush gold he paid for ledger silence" in facts or (
        "ledger potion discount" in facts and "nib" in facts
    ):
        return choose((
            "Nib se stále stahuje — tiché zlato za ledger mu nepřišlo vhod, ani po pádu Strážce.",
            "Kupec Nib si pamatuje ledgerovou smlouvu. Trh o tom nemluví nahlas, ale on ano.",
            "Nib měří každý tvůj krok. Obchod s ledgerem mu zůstal v drápech.",
        ))
    if "word reached the market that caldus already knows" in facts or (
        "vault's silence reached even this stall" in facts
    ):
        return choose((
            "Nib už ví, že ticho z Komnaty ozvěn došlo i na trh — Caldus čeká na zprávu o Strážci.",
            "Na trhu se šeptá o pádu Strážce zvonu. Nib se dívá směrem ke svatyni.",
            "Nib přejíždí drápy po amuletech. Zpráva o jámě došla i sem.",
        ))
    if "shrine bell affair is closed" in facts or (
        "keeps his distance" in facts and "nib" in facts
    ):
        return choose((
            "Nib si drží odstup. Záležitost s chrámovým zvonem je uzavřená.",
            "Nib už o zvonu nemluví — ta věc je pro něj hotová.",
            "Kupec Nib uhýbá pohledem. Obchod se zvonem je uzavřený.",
        ))
    if "vault route is open" in facts or "bell warden still waits" in facts:
        return choose((
            "Caldus se tiše usměje. Cesta do krypta je otevřená — Strážce zvonu stále čeká v jámě.",
            "Caldus přikývne: Komnata ozvěn je přístupná, ale Strážce zvonu ještě nesložil zbraň.",
            "Ve svatyni je klid. Caldus připomíná, že Strážce zvonu čeká v jámě pod kryptou.",
        ))
    if "ready to reveal the vault" in facts or "ask him about the vault of echoes" in facts:
        return choose((
            "Caldus je připraven odhalit kryptu — zeptej se ho na Komnatu ozvěn.",
            "Caldus čeká, až se zeptáš na Komnatu ozvěn, aby ti ukázal cestu.",
            "Zvon je vrácený. Caldus teď může promluvit o Komnatě ozvěn — stačí se zeptat.",
        ))
    if "you rest and recover" in facts:
        return rest_recovery_prose(context, language="cs")
    npc_beat = npc_talk_prose_v2_cs(context)
    if npc_beat:
        return npc_beat
    opening = combat_opening_prose(context, language="cs")
    if opening:
        return opening
    combat = combat_prose_from_events(context, language="cs")
    if combat:
        return combat
    if "break away and escape" in facts or "fail to break away" in facts:
        flee = combat_prose_v2_cs(context)
        if flee:
            return flee
    if "check:" in facts:
        return skill_check_prose(context, language="cs")
    return generic_scene_prose(context, language="cs")

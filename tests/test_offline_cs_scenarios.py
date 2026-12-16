"""Czech offline narrator produces non-English prose for common turn shapes."""

from dataclasses import replace

from app.ai.offline import narrate_offline
from app.narrator import NarrationContext, Narrator


def _cs(**kwargs) -> NarrationContext:
    base = dict(
        action="hledat",
        location="The Whispering Cellar",
        memories=(),
        language="cs",
    )
    base.update(kwargs)
    return NarrationContext(**base)


def test_czech_explore_success():
    context = _cs(
        action="prohledat",
        events=("Exploration roll: 5 on a six-sided die — you find 3 gold pieces tucked beneath loose stones.",),
    )
    text = narrate_offline(context)
    assert "You find" not in text
    assert any(word in text.lower() for word in ("zlat", "kam", "mince"))


def test_czech_combat_hit():
    context = _cs(
        action="zaútočit",
        events=(
            "Attack roll: 18 + 4 vs AC 13 — hit.",
            "Damage 7 — the goblin has 3 HP left.",
        ),
    )
    text = narrate_offline(context)
    assert "attack roll" not in text.lower()
    assert any(word in text.lower() for word in ("úder", "zasá", "boj"))


def test_czech_combat_hit_semicolon_damage_without_resolution():
    """Events-only fallback must not paste the Damage mechanic into Czech prose."""
    context = _cs(
        action="zaútočit",
        events=(
            "Attack with shortsword: 23 (d20 +5) — hit.",
            "Damage 6 (1d6 + modifier); Goblin scout has 1/7 HP.",
        ),
    )
    text = narrate_offline(context)
    assert "Damage" not in text
    assert "modifier" not in text.lower()
    assert "1d6" not in text.lower()
    assert any(word in text.lower() for word in ("zásah", "zasáh", "rána", "zbraň", "zvěd", "goblin"))


def test_czech_range_denial_not_generic_scene():
    context = _cs(
        action="zaútočit",
        location="The Sunken Corridor",
        events=("Shortsword cannot reach — 60 ft away (melee reach 5 ft). Move closer first.",),
        scene_kind="combat",
    )
    text = narrate_offline(context)
    assert "cannot reach" not in text.lower()
    assert "move closer" not in text.lower()
    assert "přijme bez zbytečných" not in text.lower()
    assert any(word in text.lower() for word in ("dosáh", "přibliž", "vzdálen", "výpad", "daleko"))


def test_czech_combat_miss():
    context = _cs(
        action="zaútočit",
        events=("Attack roll: 3 + 4 vs AC 13 — miss.",),
    )
    text = narrate_offline(context)
    assert "miss" not in text.lower()
    assert any(word in text.lower() for word in ("mine", "útok", "nepřítel", "čepel", "soupeř"))


def test_czech_quest_bell_return():
    from app.ai.offline_prose import narration_contains_meta_terms

    context = _cs(
        action="vrátit zvon",
        location="The Shrine of the Forgotten",
        events=("You return the shrine bell to Caldus and receive 5 gold pieces and 30 XP.",),
    )
    text = Narrator.narrate_offline(context)
    assert "return the shrine" not in text.lower()
    assert "caldus" in text.lower()
    assert "zvon" in text.lower()
    assert "5" in text and "zlat" in text.lower()
    assert not narration_contains_meta_terms(text)


def test_czech_check_failure():
    context = _cs(
        action="prohledat",
        events=("Dexterity check: 4 vs DC 12 — failure.",),
    )
    text = narrate_offline(context)
    assert "failure" not in text.lower()
    assert "you try" not in text.lower()
    assert any(word in text.lower() for word in ("selže", "nepoved", "úsilí", "zkouška", "neúspěš"))


def test_czech_defeat_rest():
    context = _cs(
        action="odpočinek",
        events=("You take a moment to catch your breath. No new threat appears.",),
    )
    text = Narrator.narrate_offline(context)
    assert "catch your breath" not in text.lower()
    assert any(
        word in text.lower()
        for word in ("dech", "zastav", "klid", "srdce", "sud", "oči", "chlad", "schod")
    )


def test_czech_nib_closed_bell_affair_not_english():
    context = _cs(
        action="promluvit s Nibem",
        location="The Goblin Market",
        events=("Nib keeps his distance. The shrine bell affair is closed.",),
        scene_kind="talk",
        scene_dossier={"npcs_present": [{"id": "nib", "name": "Nib", "relationship_to_hero": "Wary"}]},
    )
    text = narrate_offline(context)
    assert "keeps his distance" not in text.lower()
    assert "shrine bell affair" not in text.lower()
    assert "nib" in text.lower()
    assert any(word in text.lower() for word in ("odstup", "uzavřen", "zvon"))
    assert "koupit" not in text.lower()


def test_czech_nib_chapter_coda_ledger_hush_not_english():
    context = _cs(
        action="promluvit s Nibem",
        location="The Goblin Market",
        events=(
            "Nib's claws fidget over his charms. Word reached the market that Caldus already knows "
            "the Bell Warden fell.",
            "He still flinches when you near the counter — the hush gold he paid for ledger silence "
            "has not warmed.",
        ),
        scene_kind="talk",
        scene_dossier={"npcs_present": [{"id": "nib", "name": "Nib", "relationship_to_hero": "Wary"}]},
    )
    text = narrate_offline(context)
    assert "hush gold" not in text.lower()
    assert "ledger silence" not in text.lower()
    assert "nib" in text.lower()
    assert any(word in text.lower() for word in ("ledger", "tich", "trh", "stráž"))


def test_czech_caldus_vault_open_does_not_claim_bell_missing():
    context = _cs(
        action="promluvit s Caldusem",
        location="The Shrine of the Forgotten",
        events=(
            "Caldus smiles quietly. The vault route is open; the Bell Warden still waits in the pit.",
        ),
        scene_kind="talk",
        scene_dossier={
            "npcs_present": [
                {
                    "id": "caldus",
                    "name": "Caldus",
                    "relationship_to_hero": (
                        "Grateful and attentive; trusts the hero with vault lore "
                        "after studying the bandit ledger."
                    ),
                }
            ],
            "quest_flags": {"bell_quest_complete": True, "vault_hint_given": True},
        },
    )
    text = narrate_offline(context)
    assert "zvon tu chybí" not in text.lower()
    assert "keeps his distance" not in text.lower()
    assert any(word in text.lower() for word in ("krypt", "strážce", "ozvěn", "jáma"))
    repeated = narrate_offline(replace(context, memories=(text,)))
    assert repeated != text
    assert any(word in repeated.lower() for word in ("krypt", "strážce", "ozvěn", "jáma"))


def test_czech_mara_warned_does_not_reissue_first_warning():
    context = _cs(
        action="promluvit s Marou",
        location="The Sunken Corridor",
        events=("Mara already warned you about the waterway danger.",),
        scene_kind="talk",
        scene_dossier={
            "npcs_present": [
                {
                    "id": "mara",
                    "name": "Mara",
                    "relationship_to_hero": (
                        "Cautious; waiting to see if the hero follows the waterway warning."
                    ),
                }
            ],
            "quest_flags": {"mara_warned": True},
        },
    )
    text = narrate_offline(context)
    # First-warning pool line must not reappear once she has already warned the hero.
    assert "něco jde po vodě. nevím co" not in text.lower()
    assert "mara" in text.lower() or "řekne" in text.lower()

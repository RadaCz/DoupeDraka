"""Minimal NPC presence hints for narration — only engine-backed, flag-gated facts."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from .srd_chapter_one_facts import BANDIT_SHRINE_EVIDENCE_FLAG


@dataclass(frozen=True)
class NpcPresence:
    id: str
    name: str
    role: str
    public_facts: tuple[str, ...]
    personality: str = ""
    temperament: str = ""
    motivation: str = ""
    voice: str = ""
    facts_when_all: tuple[tuple[tuple[str, ...], tuple[str, ...]], ...] = ()


LOCATION_NPCS: dict[str, tuple[NpcPresence, ...]] = {
    "The Shrine of the Forgotten": (
        NpcPresence(
            id="caldus",
            name="Caldus",
            role="shrine caretaker",
            personality="Patient, devout, quietly stubborn when sacred things are stolen.",
            temperament="Measured and solemn; anger is rare but deep.",
            motivation="Restore the shrine bell and protect what remains of the Forgotten faith.",
            voice="Soft, respectful cadence; formal address to strangers.",
            public_facts=(
                "Maintains the Shrine of the Forgotten.",
                "Cares about the stolen shrine bell until it is returned.",
            ),
            facts_when_all=(
                (("bell_quest_accepted",), ("Previously asked the hero to speak with Nib at the Goblin Market.",)),
                (
                    ("mc_took_altar_gold",),
                    ("Remembers that the hero took coins from the cracked altar.",),
                ),
                (
                    ("mc_respected_altar",),
                    ("Remembers that the hero respected the cracked altar offering.",),
                ),
                (
                    ("vault_hint_given",),
                    (
                        "Thanked the hero for returning the bell.",
                        "Mentioned a path toward the Vault of Echoes and the Bell Warden.",
                    ),
                ),
                (
                    ("vault_briefed_bandits",),
                    (
                        "Studied the Shrine goods ledger the hero brought from the bandit camp.",
                        "Explained how fenced shrine brass ties to the Vault's bell-magic and coached the hero for the Bell Chorus.",
                    ),
                ),
            ),
        ),
    ),
    "The Goblin Market": (
        NpcPresence(
            id="nib",
            name="Nib",
            role="goblin trader",
            personality="Shrewd, nervous charm; laughs too quickly when cornered.",
            temperament="Restless eyes; performs innocence poorly.",
            motivation="Profit, self-preservation, and keeping the theft secret.",
            voice="Hasty scraps of words, lots of hedging and bargaining fillers.",
            public_facts=("Runs a stall of charms and mismatched goods.",),
            facts_when_all=(
                (
                    ("bell_market_rumor",),
                    ("Knows the hero overheard market gossip about stolen shrine brass.",),
                ),
                (
                    ("bell_quest_accepted",),
                    ("The shrine bell theft is a live topic; the hero may confront Nib about it.",),
                ),
                (
                    ("bell_quest_accepted", "bell_acquired"),
                    ("The hero already obtained the shrine bell from Nib.",),
                ),
                (
                    (BANDIT_SHRINE_EVIDENCE_FLAG,),
                    ("Knows the hero secured proof of stolen shrine goods from the bandit camp.",),
                ),
                (
                    ("nib_ledger_bargain_gold",),
                    ("Paid the hero 5 gp to bury the Shrine goods ledger scandal.",),
                ),
                (
                    ("nib_ledger_bargain_discount", "nib_ledger_discount_consumed"),
                    ("Honored the hero's one-time 5 gp healing potion discount after the ledger bargain.",),
                ),
                (
                    ("nib_ledger_bargain_discount", "nib_ledger_discount_available"),
                    ("Owes the hero a one-time 5 gp discount on a healing potion after the ledger bargain.",),
                ),
            ),
        ),
    ),
    "The Sunken Corridor": (
        NpcPresence(
            id="mara",
            name="Mara",
            role="lantern scavenger",
            personality="Practical survivor; dry humor under pressure.",
            temperament="Alert, candid; prefers warnings over small talk.",
            motivation="Stay alive while scavenging along the flooded corridor.",
            voice="Short sentences, low urgency until danger is near.",
            public_facts=(
                "Carries a lantern along the flooded corridor.",
                "Warns travelers that something follows the waterway.",
            ),
            facts_when_all=(
                (("mara_warned",), ("Already warned the hero about the flooded stalker.",)),
                (
                    ("stalker_trail_found",),
                    ("Knows the hero marked the corridor stalker's trail toward the shrine.",),
                ),
                (
                    ("corridor_stalker_spooked",),
                    ("Knows the corridor stalker rattled the hero once.",),
                ),
                (
                    ("river_chain_secured",),
                    ("Knows the hero secured the Underground River ferry chain.",),
                ),
                (
                    ("river_chain_slipped",),
                    ("Knows the hero failed once while securing the ferry chain.",),
                ),
                (
                    ("river_acrobatics_crossed",),
                    ("Knows the hero balanced across the ferry chain.",),
                ),
                (
                    ("river_shard_parted",),
                    ("Knows the hero spent an Echo shard parting the river.",),
                ),
                (
                    (BANDIT_SHRINE_EVIDENCE_FLAG,),
                    ("Knows bandits move stolen shrine goods through the corridor.",),
                ),
            ),
        ),
    ),
}


def _flags_satisfied(flags: dict[str, bool], required: tuple[str, ...]) -> bool:
    return all(flags.get(name) for name in required)


def _relationship_to_hero(npc_id: str, flags: dict[str, bool]) -> str:
    match npc_id:
        case "caldus":
            if flags.get("vault_briefed_bandits"):
                return "Grateful and attentive; trusts the hero with vault lore after studying the bandit ledger."
            if flags.get("bell_quest_complete"):
                return "Grateful; trusts the hero after the bell was returned."
            if flags.get("bell_quest_accepted"):
                return "Hopeful the hero will recover the bell."
            return "Cautious but welcoming to respectful guests."
        case "nib":
            if flags.get("bell_acquired") or flags.get("bell_quest_complete"):
                return "Wary; knows the hero already confronted him about the bell."
            if flags.get("bell_quest_accepted"):
                return "Defensive; avoids the bell topic unless pressed."
            return "Indifferent merchant until given a reason to talk."
        case "mara":
            if flags.get("river_chain_secured") or flags.get("river_acrobatics_crossed") or flags.get(
                "river_shard_parted"
            ):
                return "Respectful; trusts the hero who opened the river crossing."
            if flags.get("river_chain_slipped") or flags.get("river_acrobatics_slipped"):
                return "Watchful; knows the hero nearly lost footing on the ferry."
            if flags.get("stalker_trail_found"):
                return "Impressed; the hero faced the corridor stalker and marked its trail."
            if flags.get("corridor_stalker_spooked") or flags.get("_corridor_stalker_spook_consumed"):
                return "Concerned; the corridor stalker rattled the hero."
            if flags.get("mara_warned") or flags.get("heard_waterway_danger"):
                return "Cautious; waiting to see if the hero follows the waterway warning."
            return "Neutral; shares warnings freely, owes no favors."
    return ""


def npc_presence_for_location(
    location: str,
    quest_flags: dict[str, bool],
) -> list[dict[str, Any]]:
    """NPC the narrator may reference here — no secrets beyond quest_flags."""
    entries = LOCATION_NPCS.get(location, ())
    flags = dict(quest_flags)
    dossier: list[dict[str, Any]] = []
    for npc in entries:
        known: list[str] = list(npc.public_facts)
        for required, snippets in npc.facts_when_all:
            if _flags_satisfied(flags, required):
                known.extend(snippets)
        block: dict[str, Any] = {
            "id": npc.id,
            "name": npc.name,
            "role": npc.role,
            "personality": npc.personality,
            "temperament": npc.temperament,
            "motivation": npc.motivation,
            "voice": npc.voice,
            "knows": known,
        }
        rel = _relationship_to_hero(npc.id, flags)
        if rel:
            block["relationship_to_hero"] = rel
        if location == "The Shrine of the Forgotten" and not flags.get("vault_hint_given"):
            block["does_not_know"] = ["Details of the Vault of Echoes before Caldus reveals them."]
        if location == "The Goblin Market" and not flags.get("bell_quest_accepted"):
            block["does_not_know"] = ["The shrine bell theft motive before the hero accepts Caldus's quest."]
        dossier.append(block)
    return dossier

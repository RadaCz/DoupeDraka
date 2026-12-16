# Ruleset v1 — SRD 5.1, kapitola 1 (closed beta)

> **Level-cap update:** engine contract is now `MAX_MVP_LEVEL = 5` (`app/engine/ruleset_v1.py`). The 2026-11-20 “ends at level 3” product decision below is **historical**. Bell Warden pit access remains a **separate** minimum character **level 3** gate — not the MVP cap. See [`docs/RULESET_v1.md`](../docs/RULESET_v1.md) and [`docs/REPO_STATUS_CURRENT.md`](../docs/REPO_STATUS_CURRENT.md).

**Historické rozhodnutí (DoupěDraka Designer, 20. 11. 2026):** tehdy Ruleset v1 končil na **úrovni 3** (důvody ASI / Extra Attack / Uncanny Dodge / Destroy Undead / L3 slots — část z toho je dnes v enginu částečně modelovaná; Uncanny Dodge UI/engine mismatch stále platí).

**Ověřeno proti (historický SHA):** `main` @ `b46f85e` (CI run #98 zelený) — ne aktuální HEAD.
**Autorita:** o pravidlech a výsledcích rozhoduje engine. AI vypravěč smí jen vyprávět výsledky enginu, nesmí si domýšlet hody, zásahy, poškození ani efekty.
**Kód:** `app/engine/ruleset_v1.py` (`MAX_MVP_LEVEL = 5`, `MVP_RACES`, `MVP_CLASSES`, `validate_mvp_creation`, `public_summary`); `/reference` vrací `mvp_playable` / `ruleset.max_level`.

## 1. Hratelné volby postavy

| Volba | Hratelné | Zdroj v kódu |
|---|---|---|
| Rasy | Human, Elf, Dwarf, Halfling | `MVP_RACES` |
| Povolání | Fighter, Rogue, Cleric, Wizard | `MVP_CLASSES` |
| Úrovně | 1–5 (MVP cap) | `MAX_MVP_LEVEL = 5`; Bell Warden access min L3 separately |
| Fighting Style | Defense, Dueling | `class_features.py` |
| Cleric doména | jen Life | `class_features.py` |
| Rogue Expertise | 2 dovednosti z profesí | `class_features.py` |
| Vlastnosti | standard array | `docs/RULESET_v1.md` (Sprint 20) |

Ostatní rasy a povolání z katalogu SRD jsou jen referenční (`mvp_playable: false`). Subclass (Martial Archetype, Roguish Archetype, Arcane Tradition) a lineage na L3 jsou **jen popisné**, bez mechaniky.

## 2. Postup úrovní

- Prahy XP dle `XP_THRESHOLD`; XP se může přenést přes více úrovní (testy historicky do L3; cap dnes L5).
- HP při level-upu: průměr kostky životů zaokrouhlený nahoru + CON, minimálně 1 (`level_progression.py`).
- Proficiency bonus dle úrovně (MVP do L5).
- Na `MAX_MVP_LEVEL` (5) se XP zastaví pod dalším prahem; sheet podle `docs/RULESET_v1.md` XP na stropu skrývá.

## 3. Schopnosti povolání (modelované)

| Povolání | L1 | L2 | L3 | L4 | L5 |
|---|---|---|---|---|---|
| Fighter | Fighting Style, Second Wind (bonusová akce, 1d10 + level) | Action Surge (obnova na krátký odpočinek) | archetyp jen popisně | Hráč rozdělí 2 body vlastností: +2 jedné, nebo +1 dvěma různým (strop 20) | Extra Attack |
| Rogue | Expertise, Sneak Attack (výhoda nebo skrytí), **Hide (bonusová akce, house rule)** | Cunning Action: Dash, Disengage; Hide přejmenováno na **Cunning Action: Hide** | archetyp jen popisně; Sneak Attack dle `sneak_attack_dice` | Hráč rozdělí 2 body vlastností: +2 jedné, nebo +1 dvěma různým (strop 20) | Uncanny Dodge (reakce; UI cesta omezená) |
| Cleric | Life doména (doménová kouzla Bless, Cure Wounds), Disciple of Life | Channel Divinity: Turn Undead, Preserve Life; **připravená L2 kouzla Aid, Prayer of Healing** | sloty 4×1. + 2×2. úroveň | Hráč rozdělí 2 body vlastností: +2 jedné, nebo +1 dvěma různým (strop 20) | Destroy Undead (CR ½) |
| Wizard | kniha kouzel vs. připravená kouzla, Arcane Recovery | Arcane Tradition jen popisně (bez mechaniky) | sloty 4×1. + 2×2. úroveň | Hráč rozdělí 2 body vlastností: +2 jedné, nebo +1 dvěma různým (strop 20) | sloty 3. úrovně |

**Hide v boji (Rogue):** `try_hide_in_combat` — **bonusová akce od L1** (úmyslná odchylka od SRD; viz `design/GDD.md` § CONTRADICTIONS). **Úspěch:** Stealth celkem **≥ 12** (ne soutěž s passive Perception). **Neúspěch:** `attack_disadvantage` („vystavený“), ne ležící/strach.

## 4. Souboj

- **Ekonomika tahu:** akce, bonusová akce, reakce (`combat_action_economy.py`). Volné akce bez nákladu.
- **Reakce:** opportunity attack při dobrovolném opuštění dosahu; Disengage jej ruší; nepřítel má jednu reakci za kolo. Vynucený pohyb a teleport OA nespouští (`combat_reactions.py`).
- **Pozice a dosah:** zjednodušený model (`combat_positioning.py`, `combat_range.py`, `combat_move.py`); podrobnosti neověřeny v tomto auditu.
- **Iniciativa:** zjednodušená, v boji je jeden aktivní protivník.
- **Záchranné hody:** `saving_throws.py`, `spell_saves.py`.
- **Stavy:** jen `paralyzed` (ghoul; opakovaný CON hod DC 10 na konci tahu postiženého; max. 10 kol; automatický neúspěch STR/DEX hodů; útoky proti mají výhodu), `turned` (Turn Undead) a jednorázová nevýhoda na další útok (Vicious Mockery).
- **Koncentrace:** Bless, Shield of Faith, Invisibility. Po zásahu CON hod DC max(10, ½ poškození); končí při neschopnosti, 0 HP, pádu a dlouhém odpočinku (`concentration.py`).

## 5. Kouzla

Hratelná jsou **jen** kouzla registrovaná v `MODELED_SPELL_EFFECTS` (**35** jmen k `2025-12-12`; zdroj `app/engine/srd_spell_effects.py`):

- Triky: Acid Splash, Chill Touch, Eldritch Blast, Fire Bolt, Guidance, Light, Mage Hand, Poison Spray, Ray of Frost, Sacred Flame, Shocking Grasp, Spare the Dying, Vicious Mockery
- 1. úroveň: Bless, Burning Hands, Cure Wounds, Guiding Bolt, Healing Word, Inflict Wounds, Mage Armor, Magic Missile, Shield (reakce), Shield of Faith, Sleep, Thunderwave
- 2. úroveň: Aid, Invisibility, Misty Step (bonus), Prayer of Healing, Scorching Ray
- 3. úroveň (modeled těla; L5 sloty u full casterů): Call Lightning, Fireball, Hunger of Hadar, Lightning Bolt, Mass Healing Word

Část jmen (např. Guidance, Light, Sleep) slouží i jako startovní / sheet výběry — UI musí respektovat `effect_modeled` z API; ne-modelované efekty nesmí utratit slot.

Ostatní kouzla v seznamech povolání a v pin katalogu (~284 bez tuple) jsou **jen katalog**.

## 6. Odpočinek, inventář, svět

- Krátký a dlouhý odpočinek; obnova schopností dle tabulky výše.
- Výbava a zbroj přes instance předmětů (`equipment.py`), obchod v Goblin Market.
- Cestování po grafu lokací, questové flagy (zvon, vault, kapitola 1), Bell Warden vyžaduje L3.

## 7. Neslibovat hráči (co engine ještě nemá nebo UI neprodává)

- Úrovně **> 5** (`MAX_MVP_LEVEL`), featy, plné subclass mechaniky (Martial Archetype, Roguish Archetype, Arcane Tradition)
- Další Cleric domény mimo Life
- Plná iniciativa s více protivníky současně, death saves, většina SRD stavů mimo MVP sadu
- Kouzla mimo `MODELED_SPELL_EFFECTS` jako **hrané efekty**
- Multiplayer

**L4–L5 jsou v enginu částečně modelované** (hráčem zvolená ASI, Extra Attack, Uncanny Dodge, Destroy Undead, L3 sloty) — viz `ruleset_v1.public_summary()` a `apply_level_up_class_features`. Volba ASI používá stejný engine action resolver, ukládá se do payloadu postavy a musí být dokončena před dalším tahem. Nepředpokládej plné UI copy nebo stejné pokrytí jako pro L1–3 boss cestu (Bell Warden gate zůstává min L3).

## 8. Zjištěné mezery k rozhodnutí (návrh, neověřeno v UI)

1. **Startovní / sheet kouzla vs. boj:** část startovních jmen je v `MODELED_SPELL_EFFECTS`, část jen v katalogu (např. Detect Magic). UI musí držet `effect_modeled` — viz [`docs/RULESET_AUTHORITY.md`](../docs/RULESET_AUTHORITY.md) § Mechanical follow-ups.
2. **Uncanny Dodge / Destroy Undead:** engine granty na L5; play copy a reakční UX nemusí být stejně viditelné jako Second Wind na L1.
3. **Zjednodušený boj** (solo aktivní nepřítel, zkrácená iniciativa) — záměr, ne mezera k „SRD opravě“ bez rozhodnutí vlastníka.

# Execution sequence (teď → pak)

**Jediná autorita** pro lineární pořadí práce na větvi `agent/nightly-development`. Čtěte tento soubor, když potřebujete vědět **co je hotové**, **co dělat teď** a **co následuje** — bez paralelního číslování v GDD, STATE ani MERGED.

---

## 1. Authority

| Otázka | Zdroj pravdy |
|--------|----------------|
| **Teď / pak (exekuce)** | **Tento soubor** (`EXECUTION_SEQUENCE.md`) |
| **Tip, CI, handoff** | [`NIGHTLY_DEVELOPMENT_STATE.md`](NIGHTLY_DEVELOPMENT_STATE.md) — Snapshot pouze SHA, CI run #, **jeden řádek** odkaz na *Aktuální krok* zde |
| **Index položek 1–10 (detail, závislosti, § popisy)** | [`MERGED_WORK_QUEUE.md`](MERGED_WORK_QUEUE.md) — **ne** duplikovat pořadí „next work“; tabulka odkazuje sem |
| **Produktová vize, scope, zákazy** | [`design/GDD.md`](../design/GDD.md) |
| **North star (zkráceně)** | [`NORTH_STAR.md`](NORTH_STAR.md) |
| **Pojmy, mapování MERGED ↔ Produktová ↔ master** | [`TERMINOLOGY_GLOSSARY.md`](TERMINOLOGY_GLOSSARY.md) |
| **Konflikt pořadí** | **EXECUTION_SEQUENCE** > MERGED tabulka > STATE Produktová prose |
| **Konflikt tip / CI** | **CI + STATE Snapshot** > všechny docs |

**Pro agenty:** Po GDD → [`NORTH_STAR.md`](NORTH_STAR.md) → tento soubor → STATE Snapshot → MERGED jen pro detail aktivního řádku.

---

## 2. Hotovo

Číslované kroky **dokončené exekuce** žijí **jen zde** (MERGED/STATE odkazují, nepřepisují seznam).

| # | Co | Důkaz / SHA |
|---|-----|-------------|
| 1 | **MERGED 1** — zelené CI na tipu (gate pro další produkt) | Owner-green 2025-12-12; tip viz STATE |
| 2 | **MERGED 3** — mobilní layout Kapitola 1, 320–430 px, scene-first | Lineage `f6b5b88` / `700556a` |
| 3 | **MERGED 4** — SRD Kapitola 1 scoped closure (`chapter_one_srd_item4_closure_ready`) | Gate + pytest; bulk import záměrně odložen (MERGED 4) |
| 4 | **SRD import tranche 2** — damage types (`srd_damage_facts`, `srd51_damage_type_hooks.json`) | `e1b1bcf` (+ green CI [48953804827](https://github.com/RadaCz/DoupeDraka/actions/runs/48953804827)) |
| 5 | **SRD import tranche 3** — equipment hooks (`srd_equipment_facts`, `srd51_equipment_hooks.json`) | `6d52158` |
| 6 | **MERGED 5** — Assembly / friend journey marathons (`critical` + `journeys`) | Lineage `bbdc2b0` / `28f2c6b`; local exit **0** per STATE |

CPE skupina **A** (master **17–22**) — **DONE** (viz [`queue-dod-contracts.json`](queue-dod-contracts.json)); není samostatná čísla fronty, navazuje na MERGED **7** (až po billing).

---

## 3. Aktuální krok

### SRD import tranche **4** — Monsters

**Co:** Další číslovaná **SRD import tranche** po equipment (tranche **3**). Monstra **nejsou** „tranche 3“ — to bylo vybavení ([`TERMINOLOGY_GLOSSARY.md`](TERMINOLOGY_GLOSSARY.md)).

**Vzor exekuce (každá tranche 4–10):**

1. **SRD record / data** — pin nebo manifest (`data/srd/srd51_*`, extract skript dle existujícího vzoru damage/equipment).
2. **Generated parity test** — pytest vrstva (jako `test_srd_damage_type_layer.py` / `test_srd_equipment_layer.py`) před širokým engine wiringem.
3. **Engine kód** — `app/engine/srd_*` + existující resolvery (`encounters`, combat path) **až po** zelené parity.

**Scope monstra (tranche 4):** rozšířit pin/manifest + hooks pro Chapter One encounter šablony a traits — **ne** bulk import 334 monsterů najednou; navázat na [`ENGINE_EXTENSION_MAP.md`](ENGINE_EXTENSION_MAP.md) entity tabulku.

**Detail stopa:** [`MERGED_WORK_QUEUE.md`](MERGED_WORK_QUEUE.md) § položka **4** — **SRD stopa**.

### Paralelní inženýrský řez (nezastavuje tranche 4)

**MERGED 2** — rozdělení `app/engine/service.py` (backbone řezy, DoD master **26**). **Paralelní** údržba monolitu po celý SRD blok **4–10** — viz MERGED § backbone.

---

## 4. Pak (ordered)

Po uzavření každého řádku pokračuj **shora dolů** (žádné přeskakování bez owner override). **MERGED 6** billing až **po** dokončení SRD tranches **4–10** (plánovaná sekvence — ne tvrzení, že je implementováno).

| Pořadí | ID / tranche | Téma | Vzor kroků |
|--------|----------------|------|------------|
| 1 | **SRD tranche 5** | **Classes** — pin facts + Ch1 MVP class hooks (4/12 hratelné dnes) | data → parity test → engine |
| 2 | **SRD tranche 6** | **Races** — MVP rasy + trait hooks | data → parity test → engine |
| 3 | **SRD tranche 7** | **Skills** — `srd51_skills` + DC / proficiency parity | data → parity test → engine |
| 4 | **SRD tranche 8** | **Combat / boj** — action economy, attacks, saves na pin | data → parity test → engine |
| 5 | **SRD tranche 9** | **Spellcasting** — sloty, příprava, koncentrace (cast pipeline metadata) | data → parity test → engine |
| 6 | **SRD tranche 10** | **Spells** — **po dávkách** (vertikální batche podle scény/journey; **ne** bulk 319 kouzel) | data → parity test → engine |
| 7 | **MERGED 6** | **Billing #4** — settlement **37.4** v `backend-postgres` **na každém pushi** | Produktová **#4**; STATE § billing |
| 8 | **MERGED 7** | CPE skupina **B** — master **23–26** | lead **23** po billing smlouvě |
| 9 | **MERGED 8** | CPE skupina **C** — master **27–30** | human playtest parallel |
| 10 | **MERGED 9** | Human acceptance — Telegram WebView + Railway SHA | blokuje owner merge `main`, ne kódování 7–8 |
| 11 | **MERGED 10** | Architektura fáze **2–5** | po plánu položky **2** / journal SSOT |

---

## 5. Teď / pak (lineární seznam)

Jediný číslovaný žebříček pro chat a handoff (kombinuje § **Hotovo** + § **3–4**):

| # | Stav | Krok |
|---|------|------|
| 1–6 | **HOTOVO** | MERGED **1**, **3**, **4**, SRD tranches **2–3**, MERGED **5** — viz § **2** |
| 7 | **TEĎ** | SRD import tranche **4** — **Monsters** |
| 8 | **PAK** | SRD import tranche **5** — **Classes** |
| 9 | **PAK** | SRD import tranche **6** — **Races** |
| 10 | **PAK** | SRD import tranche **7** — **Skills** |
| 11 | **PAK** | SRD import tranche **8** — **Combat / boj** |
| 12 | **PAK** | SRD import tranche **9** — **Spellcasting** |
| 13 | **PAK** | SRD import tranche **10** — **Spells** (dávky, ne bulk 319) |
| 14 | **PAK** | **MERGED 6** — Billing #4 |
| 15 | **PAK** | **MERGED 7** — CPE skupina **B** |
| 16 | **PAK** | **MERGED 8** — CPE skupina **C** |
| 17 | **PAK** | **MERGED 9** — Human WebView acceptance |
| 18 | **PAK** | **MERGED 10** — Architektura **2–5** |
| — | **PARALELNĚ** (#7–13) | **MERGED 2** — `service.py` backbone |

---

## 6. SRD import tranche vocabulary

| Téma | Rozhodnutí |
|------|------------|
| **Číslování** | **Tranche 2** = damage, **3** = equipment (landed). **Tranche 4+** = monsters → spells — viz glossary; ne přejmenovávat monstra na „tranche 3“. |
| **Pořadí vs billing** | SRD block **4–10** před **MERGED 6**; structural master **12** zůstává **PARTIAL** až do billing důkazu — viz [`NORTH_STAR.md`](NORTH_STAR.md). |
| **Kouzla** | Tranche **10** jen **vertikální dávky** — GDD zastavil samostatný spell-only lead bez scény; MERGED **4** uzavřel scoped Ch1 katalog. |
| **Inventář / priority** | Entity tabulka: [`ENGINE_EXTENSION_MAP.md`](ENGINE_EXTENSION_MAP.md) — align s tranche pořadím, ne paralelní bulk fronta. |

---

## 7. Zakázané

- Psát **„další práce“ / „next“** odstavce v GDD, STATE, MERGED, NORTH_STAR nebo GLOSSARY **bez odkazu** na tento soubor pro **pořadí exekuce**.
- Zavádět **druhou číslovanou frontu** (P0–P4 jako exekuce, „SRD vrstva 3 = monstra“, paralelní Produktová pořadí) — legacy štítky jen s explicitním mapováním v glossary.
- Leadovat **MERGED 6** billing **před** dokončením plánovaných SRD tranches **4–10** (bez owner override).
- Bulk import **319** kouzel nebo **334** monsterů v jednom řezu místo tranche vzoru + dávek.

---

## Changelog

| Date | Change |
|------|--------|
| 2025-12-12 | Owner reorder — SRD tranches **4–10** (monsters→spells) před **MERGED 6** billing; tranche 4 head; parallel **MERGED 2**; §5 lineární seznam 7–18. |
| 2025-12-12 | Initial EXECUTION_SEQUENCE — owner directive; billing head; SRD tranches 2–3 hotovo; MERGED index subordinate (audits `5d721180`, `9410a61e`, rebuild `f2a54359` lineage). |
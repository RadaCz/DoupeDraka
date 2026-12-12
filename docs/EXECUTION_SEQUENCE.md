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

CPE skupina **A** (master **17–22**) — **DONE** (viz [`queue-dod-contracts.json`](queue-dod-contracts.json)); není samostatná čísla fronty, navazuje na MERGED **7**.

---

## 3. Aktuální krok

### MERGED **6** — Billing #4 (Produktová **#4**)

**Co:** Dokázat settlement **37.4** v jobu `backend-postgres` **na každém pushi** bez změny smlouvy Lite (zdarma) + Normal (placená narrace).

**Proč jednou větou:** GDD nepovoluje tichý drift billingu ani otevřené monetizační experimenty; structural master **12** zůstává **PARTIAL**, dokud Postgres neprokazuje kontrakt kontinuálně ([`NORTH_STAR.md`](NORTH_STAR.md) § Billing vs vision).

**Detail:** [`MERGED_WORK_QUEUE.md`](MERGED_WORK_QUEUE.md) § položka **6**; STATE § Produktová fronta **#4**.

### Paralelní inženýrský řez (nezastavuje krok 6)

**MERGED 2** — rozdělení `app/engine/service.py` (backbone řezy, DoD master **26**). **Paralelní** údržba monolitu, **ne** konkurenční „další číslo“ produktové fronty — viz MERGED § backbone.

---

## 4. Pak (ordered)

Po uzavření MERGED **6** pokračuj **shora dolů** (žádné přeskakování bez owner override):

| Pořadí | ID | Téma |
|--------|-----|------|
| 1 | **MERGED 7** | CPE skupina **B** — master **23–26** (scene-first Play UI, desky, EN kritické cesty, dokončení splitu `service.py`) |
| 2 | **MERGED 8** | CPE skupina **C** — master **27–30** (human playtest notes, triage, invite gate tabulka, owner **30**) |
| 3 | **MERGED 9** | Human acceptance — Telegram WebView + Railway runtime SHA (blokuje owner merge `main`, ne kódování 6–8) |
| 4 | **MERGED 10** | Architektura fáze **2–5** (po plánu položky **2** / journal SSOT) |

**Lead v rámci 7:** master **23** po billing smlouvě — viz [`queue-dod-contracts.json`](queue-dod-contracts.json) `cpe_release_groups`.

---

## 5. SRD po tranches 2–3

| Téma | Rozhodnutí |
|------|------------|
| **Další číslovaná SRD import tranche** | **Žádná** — tranche **2** = damage, **3** = equipment ([`TERMINOLOGY_GLOSSARY.md`](TERMINOLOGY_GLOSSARY.md)); **monstra nejsou „tranche 4“** — pin fakta + scénová poptávka (SRD-A), ne fronta bulk importu |
| **Kouzla / spell modeling** | Pouze **vertikální řezy** na scénu nebo journey beat — GDD zastavil samostatný spell-only řetězec ([`design/GDD.md`](../design/GDD.md) § What was attempted and stopped); MERGED **4** uzavřel scoped Ch1 katalog, ne celý pin |
| **Třídy / rasy / monstra mimo Ch1 pin** | Na poptávku scény, ne frontové bulk fronty — inventář a priority: [`ENGINE_EXTENSION_MAP.md`](ENGINE_EXTENSION_MAP.md) |

---

## 6. Zakázané

- Psát **„další práce“ / „next“** odstavce v GDD, STATE, MERGED, NORTH_STAR nebo GLOSSARY **bez odkazu** na tento soubor pro **pořadí exekuce**.
- Zavádět **druhou číslovanou frontu** (P0–P4, „SRD vrstva 3 = monstra“, paralelní Produktová pořadí) — legacy štítky jen s explicitním mapováním v glossary.
- Leadovat **bulk SRD import** nebo **spell-only commity** místo MERGED **6** / scénových řezů.

---

## Changelog

| Date | Change |
|------|--------|
| 2025-12-12 | Initial EXECUTION_SEQUENCE — owner directive; billing head; SRD tranches 2–3 hotovo; MERGED index subordinate (audits `5d721180`, `9410a61e`, rebuild `f2a54359` lineage). |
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
| 2 | **MERGED 3** — mobilní layout Kapitola 1, 320–430 px, scene-first (baseline) | Lineage `f6b5b88` / `700556a` |
| 3 | **MERGED 4** — SRD Kapitola 1 scoped closure (`chapter_one_srd_item4_closure_ready`) | Gate + pytest; bulk import záměrně odložen (MERGED 4) |
| 4 | **SRD import tranche 2** — damage types (`srd_damage_facts`, `srd51_damage_type_hooks.json`) | `e1b1bcf` (+ green CI [48953804827](https://github.com/RadaCz/DoupeDraka/actions/runs/48953804827)) |
| 5 | **SRD import tranche 3** — equipment hooks (`srd_equipment_facts`, `srd51_equipment_hooks.json`) | `6d52158` |
| 6 | **SRD import tranche 4** — monster hooks (scoped Ch1, ne bulk 334) | `61ce4fd` |
| 7 | **MERGED 5** — Assembly / friend journey marathons **lokálně** (`critical` + `journeys`) | Lineage `bbdc2b0` / `28f2c6b`; local exit **0** per STATE |
| 8 | **Backbone řezy 1–2** na origin — turn resolution + konstanty | `13a3dc8`, `82fc2c6` |
| 9 | **Backbone řezy 3–8** na origin — enemy turn, spellcasting, inventory, progression, exploration, roll_facts | `9f2b06e` … `a140b63` (viz § **5**) |
| 10 | **Backbone řezy 9–11** na origin — shop, movement, checks, player combat, action router, player_text surface | `65fced4` |

CPE skupina **A** (master **17–22**) — **DONE** (viz [`queue-dod-contracts.json`](queue-dod-contracts.json)); není samostatná čísla fronty, navazuje na billing / skupina **B**.

---

## 3. Aktuální krok

### SRD import tranche **5** — Classes

**Předchozí:** Tranche **4** Monsters — data/hooks na tipu (`61ce4fd`); **CI na tipu `a587311`** — ověřit conclusion před claim „green“ ([`NIGHTLY_DEVELOPMENT_STATE.md`](NIGHTLY_DEVELOPMENT_STATE.md) Snapshot).

**Co:** Další číslovaná **SRD import tranche** po monsters (tranche **4**). Třídy **nejsou** „tranche 4“ — to byla monster vrstva ([`TERMINOLOGY_GLOSSARY.md`](TERMINOLOGY_GLOSSARY.md)).

**Vzor exekuce (každá tranche 5–10):**

1. **SRD record / data** — pin nebo manifest (`data/srd/srd51_*`, extract skript dle existujícího vzoru damage/equipment/monsters).
2. **Generated parity test** — pytest vrstva před širokým engine wiringem.
3. **Engine kód** — `app/engine/srd_*` + existující resolvery **až po** zelené parity.

**Scope třídy (tranche 5):** pin facts + Chapter One MVP class hooks (4/12 hratelné dnes) — **ne** bulk implementace všech 12 tříd najednou; navázat na [`ENGINE_EXTENSION_MAP.md`](ENGINE_EXTENSION_MAP.md).

**Detail stopa:** [`MERGED_WORK_QUEUE.md`](MERGED_WORK_QUEUE.md) § položka **4** — **SRD stopa**.

---

## 4. Pak (ordered)

Po uzavření každého řádku pokračuj **shora dolů** (žádné přeskakování bez owner override). **MERGED 6** billing a **CPE 23–30** až **po** SRD tranches **5–10** a závislostních řezech níže (plánovaná sekvence — ne tvrzení, že je implementováno).

| Pořadí | ID / tranche | Téma | Vzor kroků |
|--------|----------------|------|------------|
| 1 | **SRD tranche 6** | **Races** — MVP rasy + trait hooks | data → parity test → engine |
| 2 | **SRD tranche 7** | **Skills** — `srd51_skills` + DC / proficiency parity | data → parity test → engine |
| 3 | **SRD tranche 8** | **Combat / boj** — action economy, attacks, saves na pin | data → parity test → engine |
| 4 | **SRD tranche 9** | **Spellcasting** — sloty, příprava, koncentrace (cast pipeline metadata) | data → parity test → engine |
| 5 | **SRD tranche 10** | **Spells** — **po dávkách** (vertikální batche podle scény/journey; **ne** bulk 319 kouzel) | data → parity test → engine |
| 6 | **Backbone push 3** | `service_combat_turn` enemy slice — **HOTOVO origin** | `9f2b06e` — řádek pro audit / DoD |
| 7 | **Backbone push 4** | spellcasting pipeline — **HOTOVO origin** | `be12908` |
| 8 | **Backbone push 5** | inventory surface — **HOTOVO origin** | `f055b3b` |
| 9 | **Backbone push 6–8** | progression, exploration, roll_facts — **HOTOVO origin** | `a140b63` |
| 10 | **Backbone 9+** | shop, movement, action router, checks, player combat, player_text — **HOTOVO origin** | `65fced4`; zbývá **closeout** monolitu + master **26** |
| 11 | **Backbone closeout** | **MERGED 2** — plán + DoD master **26**; zbytek `service.py` (~1k ř.) bez změny chování | [`MERGED_WORK_QUEUE.md`](MERGED_WORK_QUEUE.md) § položka **2** |
| 12 | **P0 bugs** | **Bell Warden** — wizard sklep `defeatBellWardenViaUiOnly` / engage–End turn loop (`alpha-chapter-ui-stage-cellar.spec.ts`) | harness-ci / engine dle root cause |
| 13 | **P0 bugs** | **Fighter Second Wind** — autoritativní beat v deníku + journey (`fighter-dueling-finish.spec.ts`) | harness-ci; viz MERGED § položka **1** historická tabulka |
| 14 | **Narrator** | `log_offline_builtin` dedupe per tier + narrator/engine hranice (Normal smlouva beze změny) | `fallback_logging.py`, pytest; MERGED arch **fáze 4** |
| 15 | **Assembly resume** | Dlouhý **friend journey** maraton na **zeleném tip CI** (ne jen lokální batch) | MERGED **5** local done; běhy čekaly na backbone + scoped SRD — viz MERGED § **5** |
| 16 | **Mobile layout Ch1** | **320–430 px** regression / scene-first polish (baseline **MERGED 3** hotovo) | SOT [`frontend-layout-stacking.md`](frontend-layout-stacking.md); screenshot gate |
| 17 | **MERGED 6** | **Billing #4** — settlement **37.4** v `backend-postgres` **na každém pushi** | Produktová **#4**; STATE § billing |
| 18 | **MERGED 7** | CPE skupina **B** — master **23–26** | lead **23** po billing smlouvě |
| 19 | **MERGED 8** | CPE skupina **C** — master **27–30** | human playtest parallel po **21** |
| 20 | **MERGED 9** | Human acceptance — **Telegram WebView** + Railway SHA | blokuje owner merge `main`, ne kódování 17–19 |
| 21 | **MERGED 10** | Architektura fáze **2–5** | po plánu položky **2** / journal SSOT |

---

## 5. Teď / pak (lineární seznam)

Jediný číslovaný žebříček pro chat a handoff (kombinuje § **2–4**). Řádky **backbone push** jsou v pořadí **po** SRD bloku **5–10** (owner skeleton 2025-12-12); řezy **3–11** jsou na origin — slouží jako auditní kotvy před **closeout**.

| # | Stav | Krok |
|---|------|------|
| 1–6 | **HOTOVO** | MERGED **1**, **3**, **4** closure; SRD tranches **2–4**; MERGED **5** local marathon — viz § **2** |
| 7 | **HOTOVO** | Backbone **1–2** origin (`13a3dc8`, `82fc2c6`) |
| 8 | **TEĎ** | SRD import tranche **5** — **Classes** (po CI tipu `a587311` dle STATE) |
| 9 | **PAK** | SRD import tranche **6** — **Races** |
| 10 | **PAK** | SRD import tranche **7** — **Skills** |
| 11 | **PAK** | SRD import tranche **8** — **Combat / boj** |
| 12 | **PAK** | SRD import tranche **9** — **Spellcasting** |
| 13 | **PAK** | SRD import tranche **10** — **Spells** (dávky, ne bulk 319) |
| 14 | **HOTOVO** | Backbone push **3** — enemy combat turn (`9f2b06e`) |
| 15 | **HOTOVO** | Backbone push **4** — spellcasting (`be12908`) |
| 16 | **HOTOVO** | Backbone push **5** — inventory (`f055b3b`) |
| 17 | **HOTOVO** | Backbone push **6–8** — progression / exploration / roll_facts (`a140b63`) |
| 18 | **HOTOVO** | Backbone **9+** — shop, movement, action router, checks, player combat, player_text (`65fced4`) |
| 19 | **PAK** | Backbone **closeout** — **MERGED 2** + master **26** |
| 20 | **PAK** | **Bell Warden** P0 — wizard cellar / UI engage loop |
| 21 | **PAK** | **Fighter Second Wind** P0 — journey + journal beaty |
| 22 | **PAK** | **Narrator** — offline log dedupe + billing/engine hranice |
| 23 | **PAK** | **Assembly** — long E2E friend journey na zeleném tip CI |
| 24 | **PAK** | **Mobile layout** Kapitola 1 **320–430 px** (regression po baseline MERGED **3**) |
| 25 | **PAK** | **MERGED 6** — Billing #4 |
| 26 | **PAK** | **MERGED 7** — CPE **23–26** (skupina **B**) |
| 27 | **PAK** | **MERGED 8** — CPE **27–30** (skupina **C**) |
| 28 | **PAK** | **MERGED 9** — Telegram **WebView** acceptance |
| 29 | **PAK** | **MERGED 10** — Architektura **2–5** |

---

## 6. SRD import tranche vocabulary

| Téma | Rozhodnutí |
|------|------------|
| **Číslování** | **Tranche 2** = damage, **3** = equipment, **4** = monsters (`61ce4fd`), **5+** = classes → spells — viz glossary; ne přejmenovávat monstra na „tranche 3“. |
| **Pořadí vs billing** | SRD block **5–10** před **backbone closeout** řádky **19**; billing (**25**) a CPE **23–30** (**26–27**) před WebView (**28**); structural master **12** zůstává **PARTIAL** až do billing důkazu — viz [`NORTH_STAR.md`](NORTH_STAR.md). |
| **Kouzla** | Tranche **10** jen **vertikální dávky** — GDD zastavil samostatný spell-only lead bez scény; MERGED **4** uzavřel scoped Ch1 katalog. |
| **Monstra** | Tranche **4** scoped Ch1 encounter šablony — **ne** bulk **334** v jednom řezu. |
| **Inventář / priority** | Entity tabulka: [`ENGINE_EXTENSION_MAP.md`](ENGINE_EXTENSION_MAP.md) — align s tranche pořadím, ne paralelní bulk fronta. |

---

## 7. Gap inventory (owner 2025-12-12 — cross-check)

Kroky, které MERGED/STATE zmiňují, ale dříve **nebyly** v lineárním § **5** (nyní zařazeny výše):

| Owner bucket | EXECUTION_SEQUENCE kotva | Poznámka |
|--------------|---------------------------|----------|
| **(a)** service.py push **3–8** | § **5** řádky **14–17** | Na origin (`9f2b06e`–`a140b63`); MERGED § backbone tabulka může říkat „lokálně“ — ověř `git merge-base --is-ancestor` vs tip |
| **(b)** service **9+** | § **5** řádek **18** | `65fced4` na origin; closeout řádek **19** |
| **(c)** Mobile **320–430** | § **5** řádek **24** | Baseline **MERGED 3** hotovo; řádek = regression / polish |
| **(d)** SRD Ch1 scoped **5–10** | § **5** řádky **8–13** | Ne bulk monstra/kouzla; tranche vzor data → parity → engine |
| **(e)** Assembly long journey | § **5** řádek **23** | Local marathon **HOTOVO**; CI tip maraton odděleně |
| **(f)** Bell Warden + Second Wind | § **5** řádky **20–21** | MERGED § položka **1** historická P0 tabulka |
| **(g)** Narrator | § **5** řádek **22** | Po engine/backbone řezech; před Assembly resume |
| **(h)** Billing + CPE **23–30** | § **5** řádky **25–27** | Billing před skupinou **B** dle `queue-dod-contracts.json` |
| **(i)** Telegram WebView | § **5** řádek **28** | **MERGED 9**; Playwright ≠ WebView |

---

## 8. Zakázané

- Psát **„další práce“ / „next“** odstavce v GDD, STATE, MERGED, NORTH_STAR nebo GLOSSARY **bez odkazu** na tento soubor pro **pořadí exekuce**.
- Zavádět **druhou číslovanou frontu** (P0–P4 jako exekuce, „SRD vrstva 3 = monstra“, paralelní Produktová pořadí) — legacy štítky jen s explicitním mapováním v glossary.
- Leadovat **MERGED 6** billing **před** dokončením plánovaných SRD tranches **5–10** a řádků **19–22** (bez owner override).
- Bulk import **319** kouzel nebo **334** monsterů v jednom řezu místo tranche vzoru + dávek.

---

## Changelog

| Date | Change |
|------|--------|
| 2025-12-12 | Owner expansion — § **5** řádky **1–29**: SRD **5–10** → backbone audit push **3–11** → closeout → P0 Warden/Second Wind → narrator → Assembly CI → mobile regression → billing → CPE **23–30** → WebView; tranche **4** hotovo `61ce4fd`; TEĎ = tranche **5**; § **7** gap inventory. |
| 2025-12-12 | Owner reorder — SRD tranches **4–10** (monsters→spells) před **MERGED 6** billing; tranche 4 head; parallel **MERGED 2**; §5 lineární seznam 7–18. |
| 2025-12-12 | Initial EXECUTION_SEQUENCE — owner directive; billing head; SRD tranches 2–3 hotovo; MERGED index subordinate (audits `5d721180`, `9410a61e`, rebuild `f2a54359` lineage). |
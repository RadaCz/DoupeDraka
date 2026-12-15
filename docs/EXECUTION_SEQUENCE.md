# Execution sequence (teď → pak)

**Jediná autorita** pro lineární pořadí práce na větvi `agent/nightly-development`. Čtěte tento soubor, když potřebujete vědět **co je hotové**, **co dělat teď** a **co následuje** — bez paralelního číslování v GDD, STATE ani MERGED.

---

## 1. Authority

This sequence sets product priority, not commit or push boundaries. Related rows that complete one player experience may be implemented together, locally verified as an integrated stage, and batch-pushed as atomically classified commits.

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

## 2. Závazná fronta

Každý řádek = **číslo**, **název**, **Kdy** (závislost), **Proč**, **stav**. Po uzavření řádku pokračuj **shora dolů** (žádné přeskakování bez owner override).

| # | Název | Kdy | Proč | Stav |
|---|--------|-----|------|------|
| 1 | **SRD tranche 2** — damage types | Po MERGED **1** (zelené CI) | Pin + hooks pro rezistence a damage v combat path | **HOTOVO** (`e1b1bcf`) |
| 2 | **SRD tranche 3** — equipment | Po řádku **1** | Vybavení + AC/attack hooks pro Ch1 loot a combat | **HOTOVO** (`6d52158`) |
| 3 | **SRD tranche 4** — monsters | Po řádku **2** | Encounter šablony + traits (scoped Ch1, ne bulk 334) | **HOTOVO** (`61ce4fd`) |
| 4 | **SRD tranche 5** — classes / třídy | Po řádku **3** | MVP class hooks (4/12 hratelné dnes); sloty pro class features | **HOTOVO** (`8f4edcf`) |
| 5 | **SRD tranche 6** — races / rasy | Po řádku **4** | MVP rasy + trait hooks (4/9 hratelné dnes) | **HOTOVO** (`fa84d78`) |
| 6 | **SRD tranche 7** — skills / skilly | Po řádku **5** | `srd51_skills` + DC / proficiency parity | **HOTOVO** (`8b9eecc`) |
| 7 | **SRD tranche 8** — combat / boj | Po řádku **6** | Action economy, attacks, saves na pin | **HOTOVO** (`6d254dc`) |
| 8 | **SRD tranche 9** — spellcasting | Po řádku **7** | Sloty, příprava, koncentrace (cast pipeline metadata) | **HOTOVO** (`18509d0`) |
| 9 | **SRD tranche 10** — spells / kouzla | Po řádku **8** | Vertikální dávky podle scény/journey; **ne** bulk 319 kouzel | **HOTOVO** (`c1d9e04`) |
| 10 | **(d)** SRD Kapitola 1 — scoped closure only | Po řádcích **4–9** (celý SRD blok damage→kouzla) | Finální Ch1 SRD surface (`chapter_one_srd_scoped_closure_ready`); [`ENGINE_EXTENSION_MAP.md`](ENGINE_EXTENSION_MAP.md) | **HOTOVO** (tip commit) |
| 11 | **(a)** `service.py` push řezy **3–8** | Po řádku **10** | MERGED **2** / master **26** — enemy turn, spellcasting, inventory, progression, exploration, roll_facts | **HOTOVO** origin (`9f2b06e` … `a140b63`) |
| 12 | **(b)** `service.py` push **9+** — shop, movement, router, checks, player combat, player text | Po řádku **11** | Dokončit extrakci routing/combat surfaces bez druhého action enginu | **HOTOVO** origin (`65fced4`) |
| 13 | **(b′)** Backbone **closeout** — zbytek monolitu + master **26** DoD | Po řádku **12** | MERGED **2** uzavření; `service.py` **559** LOC bez změny chování | **HOTOVO** (`23a0af1`, CI **#911**) |
| 14 | **(f)** Bell Warden + Fighter **Second Wind** | Po řádku **13** | P0 gameplay bugy; ne snižovat vault/Warden gate | **PAK** |
| 15 | **(g)** Narrator | Po řádku **14** | Normal/Lite narrace vs Action Outcome; `log_offline_builtin` dedupe; billing hranice | **PAK** |
| 16 | **(e)** Assembly — dlouhé E2E (`critical` + `journeys`) | Po řádku **15** | Friend journey maraton na **zeleném tip CI** (ne jen lokální batch) | **PAK** |
| 17 | **(c)** Mobilní layout Kapitola 1 — **320–430 px** | Po řádku **16** | Scene-first Ch1 na úzkých šířkách; SOT [`frontend-layout-stacking.md`](frontend-layout-stacking.md) | **PAK** |
| 18 | **(h)** Billing — CPE **23–30** | Po řádku **17** | MERGED **6–8**; settlement **37.4** v `backend-postgres` na pushi | **PAK** |
| 19 | **(i)** Telegram WebView acceptance | Po řádku **18** | MERGED **9**; Railway SHA + W1–W11; blokuje owner merge `main`, ne kódování **18** | **PAK** |
| 20 | Architektura fáze **2–5** | Po řádku **19** | MERGED **10**; journal SSOT | **PAK** |

**Vzor SRD řádků 1–9:** (1) SRD record / manifest → (2) generated parity pytest → (3) engine `app/engine/srd_*` **až po** zelené parity.

---

## 3. Hotovo (infrastruktura mimo §2 čísla)

| Co | Důkaz / poznámka |
|-----|------------------|
| **MERGED 1** — zelené CI na tipu | Tip `a587311` — owner-green 2025-12-12 (**10** checks event) |
| **MERGED 3** — mobilní Ch1 baseline | Lineage `f6b5b88` / `700556a`; řádek **17** = regression/polish |
| **MERGED 4** — historický scoped Ch1 katalog | Gate + pytest; řádek **10** = finální SRD Ch1 scope po tranches |
| **MERGED 5** — Assembly lokální marathon | Lineage `bbdc2b0` / `28f2c6b`; řádek **16** = dlouhé E2E na CI tipu |
| Backbone **1–2** | `13a3dc8`, `82fc2c6` |
| CPE skupina **A** (master **17–22**) | DONE — [`queue-dod-contracts.json`](queue-dod-contracts.json) |

---

## 4. Aktuální krok

### Owner binding — player-first spine (post-backbone řádek **14** **odloženo**)

**Autorita:** Owner voice **2025-12-13** — combat feel, Telegram UX a explore d6 před dalším engine/backend spine. § **2** řádky **14–20** beze změny čísel; **exekuce** běží interim player blok, dokud není splněn.

#### 0 — TEĎ — P0 Guidance CI (blokuje vše)

| Co | Detail |
|----|--------|
| **Lineage** | `6442b38` — CI **#994** / **#995** **`failure`**; fix-forward `37a74ae` (`ci-fix-only: restore legacy quiet vault free without engine`) |
| **Důkaz** | Workflow CI na tipu — **#996** / `49075264425` nebo novější — **`success`** na přesném `head_sha` `37a74ae…` |
| **Pravidlo** | Dokud tip není zelený: jen `ci-fix-only` / harness / STATE — **žádné** nové `engine-backend` ani feature engine edits |

#### 1–3 — PAK (po zeleném tipu) — player-facing pouze

| Pořadí | Slice | Scope |
|--------|-------|--------|
| **1** | **Combat loop tightness** | Feel, pacing, UI↔engine feedback — **ne** nové mechaniky |
| **2** | **Telegram feed pacing** | Narration/chronicle density; mobil **320–430 px** |
| **3** | **Explore die polish** | Pinned d6 chip UX (`8354cd1` / `8c2d9bf`); spin → beat; existující exploration resolvery |

**HALT:** Po kroku **0** zeleném **nespouštět** nové backend/engine feature řezy (řádek **14** Bell Warden, další SRD, backbone) dokud **1–3** nejsou uzavřené (commit + lokální proof každý).

#### Resume § **2**

Po interim **1–3** → řádek **14** **(f)** Bell Warden + Fighter Second Wind (neznižovat vault/Warden gate).

**Backbone:** řádek **13** **HOTOVO** (`23a0af1`, CI **#911** / `48974942701`, master **26** DoD).

---

## 5. SRD import tranche vocabulary

| Téma | Rozhodnutí |
|------|------------|
| **Číslování** | **2** damage, **3** equipment, **4** monsters, **5** classes, **6** races, **7** skills, **8** boj, **9** spellcasting, **10** kouzla. |
| **Pořadí vs billing** | Řádky **1–17** před **(h)** billing (**18**); master **12** **PARTIAL** až po billing důkazu. |
| **Kouzla** | Řádek **9** jen vertikální dávky — ne bulk **319**. |
| **Backbone** | **(a)(b)(b′)** **HOTOVO** (`23a0af1`) — řádek **14** **(f)** Bell Warden / Second Wind. |
| **Game design CI gates** | Hook FK graph + Ch1 encounter budget 2024 + mechanical registry — [`agent-skills/game-design-contract-gates.md`](agent-skills/game-design-contract-gates.md) (research `695f7ab0-2c98-486e-b828-e4d28a99a3b0`). |

---

## 6. Zakázané

- Psát **„další práce“ / „next“** bez odkazu na § **2**.
- Druhá číslovaná fronta (P0–P4 jako exekuce) bez mapování v glossary.
- Leadovat **(h)** billing před řádky **1–17** (bez owner override).
- Bulk **319** kouzel / **334** monsterů v jednom řezu; snižovat Bell Warden gate.

---

## Changelog

| Date | Change |
|------|--------|
| 2025-12-12 | **Ruleset Step 2** closed (docs + `validate_ruleset_doc_sync.py` + `test_ruleset_authority_contract.py`); **no** engine behavior change; § **4** unchanged — řádek **14** Bell Warden + Second Wind **PAK**. |
| 2025-12-12 | Řádek **13** backbone closeout **HOTOVO** (`23a0af1`, CI **#911**); master **26** DoD; § **4** → řádek **14** Bell Warden + Second Wind. |
| 2025-12-12 | Řádek **10** Ch1 scoped closure HOTOVO (tip commit); § **4** → řádek **13** backbone closeout. |
| 2025-12-12 | SRD tranche **10** spells HOTOVO (`c1d9e04`, řádek **9**); § **4** → řádek **10** Ch1 scoped closure. |
| 2025-12-12 | SRD tranche **9** spellcasting HOTOVO (řádek **8**); § **4** → tranche **10** spells. |
| 2025-12-12 | SRD tranche **8** combat HOTOVO (řádek **7**); § **4** → tranche **9** spellcasting. |
| 2025-12-12 | SRD tranche **7** skills HOTOVO (řádek **6**); § **4** → tranche **8** combat. |
| 2025-12-12 | Owner binding **závázná fronta** § **2** řádky **1–20**; SRD **2–4** HOTOVO; **TEĎ** řádek **4** classes; post-SRD **(d)(a)(b)(f)(g)(e)(c)(h)(i)**; tip `a587311` green. |
| 2025-12-12 | Gap expansion §5 řádky 1–29 + backbone audit (superseded tabulkou §2). |
| 2025-12-12 | Initial EXECUTION_SEQUENCE — SRD před billing; MERGED subordinate. |

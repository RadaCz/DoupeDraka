# Sloučená pracovní fronta (pro lidi i agenty)

> **Pořadí exekuce (teď → pak):** Jediná lineární autorita je [`EXECUTION_SEQUENCE.md`](EXECUTION_SEQUENCE.md). Tento soubor je **index položek 1–10** (popisy, závislosti, § detaily) — nepište zde paralelní „next work“ bez odkazu na SEQUENCE.

**Co je tohle:** Referenční **tabulka a kapitoly** pro MERGED **1–10** na větvi `agent/nightly-development`. Živý tip a CI: [`NIGHTLY_DEVELOPMENT_STATE.md`](NIGHTLY_DEVELOPMENT_STATE.md) Snapshot.

**Důležité pořadí (čtěte jako příběh):**

1. Nejdřív musí být **zelené automatické testy na posledním commitu** — jinak se nepřidávají velké změny hry.
2. Pak **rozdělit obří serverový soubor** (`service.py`), aby byl kód bezpečnější na údržbu (viz § **Rozdělení backbone — průběh**).
3. Současně nebo hned potom **opravit rozbité rozložení na mobilu** (úzké displeje 320–430 px) v Kapitole 1.
4. **SRD import tranches 4–10** (monstra → kouzla po dávkách) — vzor data → parity test → engine; viz [`EXECUTION_SEQUENCE.md`](EXECUTION_SEQUENCE.md) § **3–5**.
5. Assembly / friend journey — **HOTOVO** (položka **5**).
6. **MERGED 6** fakturace **až po** SRD bloku; pak CPE **23–30**, lidská acceptance v **Telegram WebView**.

**Pro agenty:** Po dokončení úkolu vezmi **další krok** z [`EXECUTION_SEQUENCE.md`](EXECUTION_SEQUENCE.md) § **4** (*Aktuální krok*) nebo § **2** (závazná fronta); detaily řádku zde. **Jeden** aktivní zápis na větvi. Viz [`.cursor/rules/queue-auto-advance.mdc`](../.cursor/rules/queue-auto-advance.mdc).

**Mapa pojmů (slovníček)** — plná autorita: [`TERMINOLOGY_GLOSSARY.md`](TERMINOLOGY_GLOSSARY.md). **North star:** [`NORTH_STAR.md`](NORTH_STAR.md).

| Termín | Co to znamená jednou větou |
|--------|----------------------------|
| **CI** | Automatické kontroly na GitHubu po každém pushi — musí projít, než říkáme „je to v pořádku“. |
| **CPE** | *Complete Player Experience* — cíl, aby kapitola byla hratelná od začátku do konce s důsledky ve světě. |
| **Friend journey** | Referenční cesta přátelského hráče Kapitolou 1 (bez „podvádění“ stavu přes API). |
| **Slice / řez** | Malý hotový kousek práce (jedna logická změna + test), ne obří přepis najednou. |
| **Slice acceptance** | Hráčský pocit + mechanika + uložení stavu — ne jen zelené testy. |
| **Playwright** | Robot v Chromu, který klikačí Mini App jako hráč; **není** to skutečný Telegram. |
| **Telegram WebView** | Skutečná Mini App uvnitř Telegramu — finální lidská kontrola před release. |
| **Assembly 1** | Balík dlouhých E2E testů celé kapitoly; část assertů už je hotová, běhy čekají na položky **1–4**. |
| **SRD 5.1** | Oficiální pravidla D&D 5e — u nás jen to, co Kapitola 1 potřebuje. |
| **Backbone / monolith** | Centrální serverový modul (~3500 řádků), který rozdělujeme na menší soubory bez změny chování hry. |
| **Journal SSOT** | Deník událostí má jednu autoritu (server + uložená data), UI jen zobrazuje. |
| **CPE skupina A / B / C** | **Jen** master položky **17–30** v STATE (viz níže) — **ne** acceptance vrstvy machine/human. |
| **Machine acceptance** | Strojový friend spine (gate **16**, journey E2E) — **není** skupina A. |
| **Human acceptance** | WebView + Railway SHA + owner **30** — mapuje na **CPE skupinu C** (položky **27–30**), ne na skupinu B. |

### CPE skupiny A / B / C (master **17–30**)

Autoritativní mapa: [`queue-dod-contracts.json`](queue-dod-contracts.json) pole `cpe_release_groups`. Acceptance **machine/human** = jiná osa (STATE § Acceptance vrstvy).

| Skupina | Master # | Stav (2025-12-12) | Obsah |
|---------|----------|-------------------|--------|
| **A** | **17–22** | **DONE** | Definition, assertions, engine nav, scene contract, Caldus coda, boss-as-scene |
| **B** | **23–26** | **DONE** | Scene-first Play UI (**23**), plates (**24**), EN paths (**25**), `service.py` split (**26**) |
| **C** | **27–30** | **QUEUED** (lead **27**) | Human playtest, triage, invite gate, friends vertical slice (owner) |

**Architektura (technický odkaz):** [`ENGINE_EXTENSION_MAP.md`](ENGINE_EXTENSION_MAP.md), [`AI_DUNGEON_MASTER_ARCHITECTURE_V1.md`](AI_DUNGEON_MASTER_ARCHITECTURE_V1.md).

---

## Rozdělení backbone — průběh (`service.py`) — **HOTOVO** (closeout `23a0af1`)

**Co děláme:** Postupně přesouváme části logiky z `app/engine/service.py` do menších modulů `app/engine/service_*.py`. **Chování hry se nemění** — jen pořádek v kódu. Navigace Continue / Map / Quests zůstává pod autoritou enginu.

| Řez | Stav | Commit / poznámka |
|-----|------|-------------------|
| **1** | **Na origin** | `13a3dc8` — turn resolution (`service_combat_turn` apod.) |
| **2** | **Na origin** | `82fc2c6` — sdílené konstanty enginu |
| **3** | **Lokálně, nepushed** | `9f2b06e` — enemy combat turn (`CombatEnemyTurn`) |
| **4** | **Lokálně, nepushed** | `be12908` — spellcasting pipeline |
| **5** | **Lokálně, nepushed** | `f055b3b` — inventory surface |
| **6–8** | **Lokálně, nepushed** | `a140b63` — progression, exploration, roll_facts |
| **9+** | **V pracovní kopii (necommit)** | `service_shop`, `service_combat_movement`, `service_action_router`, `service_checks`, `service_player_combat`, `service_player_text` — dokončit, pytest, pak push jako další backbone commity |

**Closeout:** `23a0af1` — remainder split landed; `service.py` **559** LOC; CI **#911**; master **26** DoD **DONE** (viz STATE). EXECUTION_SEQUENCE řádek **13** **HOTOVO**; **next** řádek **14** (Bell Warden / Second Wind).

**Legacy štítky (deprecated v nových docs):** Položka **1** = **P0**; **2** = **P1**; **3** = **P2**; **4** = **P3**; **5** = **P4** — viz [`TERMINOLOGY_GLOSSARY.md`](TERMINOLOGY_GLOSSARY.md).

---

## Pořadí exekuce (index — kanonické pořadí v EXECUTION_SEQUENCE)

Lineární **teď / pak** a číslované **Hotovo:** [`EXECUTION_SEQUENCE.md`](EXECUTION_SEQUENCE.md). Tabulka níže = závislosti a odkazy na §.

**Tip větve (coding):** `8c4fcad` (docs) / engine `6d52158` — CI evidence viz STATE Snapshot (`e1b1bcf` last verified green local `gh_with_env`; tip CI per STATE).

*Předpoklady v changelogu (SRD-A, ARCH-1.x, beat batches) — nejsou samostatné řádky fronty.*

| Item | Status | Blocks | Next |
|------|--------|--------|------|
| **1** | **DONE** | — | SRD tranche **4** nebo paralelně **2** (backbone) |
| **2** | **DONE** | — | EXECUTION_SEQUENCE řádek **14** **(f)** |
| **3** | **DONE** | — | — |
| **4** | **DONE** | — | SRD tranche **4** (exekuce) |
| **5** | **DONE** | — | — |
| **6** | **DONE** | — | **7** landed on tip (`0fa410b6` postgres **37.4**) |
| **7** | **DONE** | — | CPE skupina **C** (**27–30**) |
| **8** | **QUEUED** (human **ACTIVE**) | — | **9** WebView acceptance |
| **9** | **QUEUED** | **8** (CPE skupina **C** + green tip) | owner merge `main` |
| **10** | **QUEUED** | po plánu položky **2** | architektura fáze 2–5 |

**Popis řádků (jednou větou):**

| Item | Co to je | **Proč** |
|------|----------|----------|
| **1** | CI zelené na tipu (owner-green 2025-12-12) | Bez zeleného tipu se regrese schová pod novými řezy a stability gate blokuje produkt; viz úvod bod **1**. |
| **2** | Rozdělit `app/engine/service.py` — plán + řezy (§ backbone) | Monolit ~3500 řádků zvyšuje riziko chybné opravy a koliduje s DoD master **26**; bez řezů zůstává každý engine commit „vše nebo nic“. |
| **3** | Mobilní layout 320–430 px, Ch1 scene-first (`f6b5b88` tap authority) | Na reálném telefonu musí být scéna čitelná a akce klikatelné; překryvy ≠ hrátelná Kapitola 1 — SOT [`frontend-layout-stacking.md`](frontend-layout-stacking.md). |
| **4** | SRD closure gate `chapter_one_srd_item4_closure_ready` | Ch1 mechaniky bez uzavřeného scoped katalogu vedou k nelegálním akcím nebo tichým mezerám v pravidlech; bulk import záměrně odložen. |
| **5** | Assembly / friend journey — `critical` + `journeys` lokálně zelené (lineage `28f2c6b` / `bbdc2b0`) | Dlouhý friend spine ověřuje data path journal → persistence → UI; bez předpokladů **1–4** je maraton diagnostický šum, ne důkaz CPE. |
| **6** | Billing #4 — Normal narrace beze změny smlouvy | **DONE** — settlement **37.4** na `backend-postgres` (`0fa410b6` / **50093389317**); master **12** **DONE**. |
| **7** | CPE master **23–26** (skupina **B**) | **DONE** — **23–25** registry/pytest on tip; **26** backbone (`23a0af1`). |
| **8** | Quality / release gates **27–30** (skupina **C**) | Release dráha po skupině **B** — playtest, triage, invite SHA, owner **30**; viz detail § položka **8**. |
| **9** | Human acceptance — Telegram WebView + Railway SHA | Finální vrstva mimo CI; blokuje owner merge `main` — viz STATE § Acceptance vrstvy (human). |
| **10** | Architektura fáze 2–5 | Po journal SSOT (**1.x**) musí následovat audit scén, persistence a narrator hranice bez druhého enginu — až po plánu položky **2**. |

---

### Poznámky k pivotu (2025-12-11, stále platí)

- **Zamítnuto:** oslabovat asserty; importovat celý SRD dřív než Kapitola 1; pouštět journey maraton při červeném CI.
- **Assembly:** asserty batche **hotové** (`eb8bcab`); **běhy** čekají na backbone + mobil + scoped SRD — ne na chybějící batche.
- **P2 důkazy layoutu:** vizuální kontrola screenshotů lineage `7c47b66` (`docs/pr-screenshots/alpha-chapter-ui/`, `chapter-one-spine/`) — překrytí composer vs narativ, Scene karty, quest pills, vodorovný overflow.

---

## Položka 1 — Opravy rozjetého CI (**DONE**)

**Proč:** GitHub Actions je jediný opakovatelný důkaz, že tip větve nezlomil backend, harness ani journey shardy; bez toho by další řezy maskovaly regrese a agentní pravidla by zastavily novou produktovou práci ([`NIGHTLY_DEVELOPMENT_STATE.md`](NIGHTLY_DEVELOPMENT_STATE.md) — owner-green 2025-12-12).

**Cíl:** Zelený CI na tipu `agent/nightly-development` — **splněno** (owner-green 2025-12-12). Historická tabulka P0 témat níže.

**Pravidlo před pushem journey speců:** Každý dotčený Playwright spec lokálně na **plný timeout**; zapsat příkaz + exit **0** + délku. Neclaimovat „opraveno“ v docs dřív než lokální zelená.

| Téma | Kde se to typicky řeší | Poznámka |
|------|------------------------|----------|
| ~~Cleric channel Bell Warden UI~~ | `cleric-channel-finish.spec.ts` | **HOTOVO** harness: správná cleric deck; lokálně exit 0 |
| Fighter complete-ui + hub rest | `chapter-one-complete-ui.spec.ts`, helpers | Warden přes UI deck; hub rest bez duplicit |
| Fighter Second Wind v deníku | `fighter-dueling-finish.spec.ts` | Assert na autoritativní beaty / reload |
| Wizard sklep Bell Warden | `alpha-chapter-ui-stage-cellar.spec.ts` | `defeatBellWardenViaUiOnly` — engage / End turn ([`SPRINT_P0_2_BELL_WARDEN_COMPLETE.md`](archive/sprints/SPRINT_P0_2_BELL_WARDEN_COMPLETE.md)) |
| Critical journey fighter path | `chapter-one-complete-ui.spec.ts` | Po `captive_free`: heal + Warden v budgetu |
| Narrator billing log | `fallback_logging.py`, pytest | `log_offline_builtin` **jednou** na tier |

**Typ commitu:** `ci-fix-only` / `harness-ci` vs `engine-backend` dle clean-commits; opravy pokračují podle příčiny a důkazů, bez limitu počtu commitů.

---

## Položka 2 — Serverový backbone (**DONE** — `23a0af1` / CI **#911**)

**Proč:** Centrální `service.py` koncentruje combat, inventory i navigaci — každá oprava sahá na celý svět; rozdělení bez změny chování je předpoklad bezpečných řezů CPE **26** i dalšího engine vývoje. Přeskočení = vyšší riziko nekonzistentních resolverů a zablokovaného split DoD.

**Cíl:** Snížit riziko obřího souboru; nejdřív **plán**, pak **řezy**. Žádný druhý action engine.

1. Potvrdit hlavní monolith (`service.py` vs `api.py`) — evidence řádků a importů.
2. Dokument split plánu (hranice modulů).
3. Continue / Map / Quests — jen engine; UI čte kontrakt z API.

**Aktuální práce:** viz § **Rozdělení backbone — průběh** výše.

**Typ commitu:** `engine-backend` nebo `docs-rules` pro plán; nemíchat UI + harness ve stejném commitu jako split.

**Gate:** Po zelené položce **1**; může se **vrstvit** s plánováním položky **3**, ale položka **3** musí být hotová před prohlášením SRD closure a před odblokováním položky **5**.

---

## Položka 3 — Mobilní layout 320–430 px (**DONE**)

**Proč:** Mini App cílí na Telegram na úzkých viewportech; překrytý composer, horizontální overflow nebo neklikovatelné decky znamenají, že hráč nedojde friend spine i při zeleném CI na desktopu. Opravy musí jít přes layout SOT, ne jen E2E záplaty.

**Jednou větou:** Na úzkém telefonu musí hráč číst scénu a mačkat akce bez překrývání.

**Důkazy:** Alpha chapter + spine screenshoty na lineage **`7c47b66`** — composer/action deck vs narativ, Scene karty, quest pills, horizontální overflow; režimy immersive + journal (320/375/430 px v `docs/pr-screenshots/`).

**Zdroj pravdy:** [`frontend-layout-stacking.md`](frontend-layout-stacking.md) (SOT layer — vrstvení, z-index, scroll, spodní akční lišta) — opravy přímo v SOT, ne záplaty jen v E2E. **Uzavření:** lineage `700556a` / `f6b5b88` tap authority — viz STATE handoff 2025-12-12.

### Cílová vize (metafora knihy)

Ovládání na okrajích; scéna je „stránka“, ne dashboard soupeřících panelů.

| UI layout stratum | Cíl | Co nechceme |
|--------|-----|-------------|
| **Scéna** | Téměř celá výška viewportu; jeden hlavní scroll pro příběh | Více scrollů bojujících o výšku |
| **Hero stats** | Tenký pruh nahoře (HP, klíčové readouty) | Tlustý panel krade místo ilustraci |
| **Ilustrace + text** | Vedle sebe nebo pod sebou tak, aby byly obě vidět | Deck překrývá obrázek |
| **Střed** | Journal, karty scény, quest pills ve flow bez horizontálního přetečení | Pills rozbíjejí šířku |
| **Akce** | Malý **pevný** řádek dole — composer, bojová deck | Rostoucí akční zóna žere střed |

**Rozsah (Kapitola 1, ne full redesign):**

| Rodina obrazovek | Zaměření |
|------------------|----------|
| Shop / market | Pills dole; vendor + text ve scrollu středu |
| Shrine | Karty a volby ve středu; tenký pruh nahoře |
| Boj | Tenký pruh; log ve scrollu; deck pevně dole |

**Mimo rozsah:** celý fantasy P4 redesign, nové lokace, z-index bez update SOT, oslabení assertů.

**Typ commitu:** `product-ui` po rodině obrazovek; Playwright ≠ WebView.

---

## Položka 4 — SRD 5.1 pro Kapitolu 1 (**DONE**)

**Proč:** Hráč v Ch1 používá konkrétní povolání a kouzla — engine musí mít scoped data a pytest closure (`chapter_one_srd_item4_closure_ready`), jinak UI slibuje akce, které resolver neumí, nebo naopak tiše selhávají. Hromadný SRD import by oddálil dokončení kapitoly bez hráčského přínosu.

**Jednou větou:** Dokončit pravidla jen pro Fighter, Rogue, Cleric, Wizard a kouzla, která Kapitola 1 používá — ne 319 kouzel / 334 monster najednou.

- Staví na **SRD-A** (`b464827`, `eede4db`) a **SRD-B** inventáři.
- Vertikální **SRD-C** řezy jen když scéna potřebuje mechaniku (GDD CONTRADICTIONS respektovat).

**Odloženo:** bulk pin import, třídy mimo Ch1, katalog magic items.

### SRD stopa (landed + položka 4)

| Krok | Stav | Co obsahuje |
|------|------|-------------|
| **SRD-A** | **LANDED** `b464827` | monstra, třídy, vybavení, conditions, saves, rasa, zbraně, indexy v `app/engine/srd_*`, `data/srd/srd51_*` |
| **SRD-B** | **LANDED** docs | ENGINE_EXTENSION_MAP + STATE inventář — bez hromadného importu |
| **SRD-C** | **HOTOVO** (položka **4**) | `chapter_one_srd_data` closure catalog + pytest gate; bulk pin **deferred** |
| **SRD tranche — damage** | **LANDED** | `srd_damage_facts`, `srd51_damage_type_hooks.json`, `test_srd_damage_type_layer.py` (`e1b1bcf` ci-fix lineage) |
| **SRD tranche — equipment** | **LANDED** | `srd_equipment_facts`, `srd51_equipment_hooks.json`, `test_srd_equipment_layer.py` (`6d52158`) |
| **SRD tranche 4 — monsters** | **HOTOVO** (`61ce4fd`) | data → generated parity test → `srd_monster_*` / encounters hooks — [`EXECUTION_SEQUENCE.md`](EXECUTION_SEQUENCE.md) |
| **SRD tranche 5 — classes** | **HOTOVO** (`8f4edcf`) | stejný vzor |
| **SRD tranche 6 — races** | **HOTOVO** (`fa84d78`) | stejný vzor |
| **SRD tranche 7 — skills** | **HOTOVO** (`8b9eecc`) | stejný vzor |
| **SRD tranche 8 — combat** | **HOTOVO** (`6d254dc`) | stejný vzor |
| **SRD tranche 9 — spellcasting** | **HOTOVO** (`18509d0`) | stejný vzor |
| **SRD tranche 10 — spells** | **HOTOVO** (`c1d9e04`) | Ch1 vertical batch; ne bulk 319 |
| **Ch1 scoped closure (řádek 10)** | **HOTOVO** (tip commit) | `chapter_one_srd_scoped_closure_ready()` + hook graph FK |

**Execution head:** [`EXECUTION_SEQUENCE.md`](EXECUTION_SEQUENCE.md) řádek **13** — backbone closeout; billing (**položka 6**) po backbone — viz [`TERMINOLOGY_GLOSSARY.md`](TERMINOLOGY_GLOSSARY.md).

---

## Architektura — deník (fáze 1.x, hotovo)

Backendové řádky deníku a `resolution_json` jsou autorita; klient nesmí zahazovat beaty při SSE refreshi.

| Krok | Název | Stav | Výstup |
|------|-------|------|--------|
| **1.1** | Smlouva autority deníku | **LANDED** `0495041` | [`journal-authority-contract.md`](journal-authority-contract.md) + Vitest 10/10 |
| **1.2** | Engine → API parita | **LANDED** `46a477b` | `events.resolution_json`, GET `/events`, idempotentní finalize |
| **1.3** | Audit Play UI | **LANDED** `2258e84` | chronicle helpers, Vitest journal 29 |

### Položka 10 — Architektura fáze 0–5 (deštník)

**Proč:** Journal SSOT (**fáze 1.x**) je landed; fáze **2–5** drží hranice architektury — ScenePackage audit, persistence reload smlouvy, narrator vs engine autorita, campaign memory bez druhého store — aby další CPE řezy nezavedly paralelní pravidla. Spouští se **po plánu položky 2** (backbone), ne místo něj; přeskočení = technický dluh, který rozbije AGENTS neměnné zásady (jeden engine, žádná druhá paměť).

| Fáze | Zaměření | Stav |
|------|----------|------|
| 0 | Oddělení engine vs obsah (standing) | ONGOING |
| 1 | Journal / event SSOT (1.1–1.3) | **LANDED** |
| 2 | ScenePackage + Open Intent audit | QUEUED (po plánu položky **2**) |
| 3 | Persistence reload smlouvy | QUEUED |
| 4 | Narrator / billing hranice | QUEUED (položka **1** jen log dedupe) |
| 5 | Campaign memory fakta (bez druhého store) | QUEUED |

---

## Položka 5 — Assembly 1 / friend journey E2E (**HOTOVO**)

**Proč:** Strojová **machine acceptance** vyžaduje celou primary friend cestu bez API seedů — journal autorita, reload a scene-first přechody ([`NIGHTLY_DEVELOPMENT_STATE.md`](NIGHTLY_DEVELOPMENT_STATE.md) § Acceptance vrstvy). Bez splněných **1–4** by dlouhý běh neprokázal integraci, jen by flaky harness málil zeleně.

**Předpoklady:** položky **1–4** splněny (CI zelené, backbone rozjetý, mobil layout Ch1, scoped SRD). **Maraton lokálně ověřen 2025-12-12** na tipu `bbdc2b0` — bez změny harnessu (A1.a–c již na tipu).

**Beat-rewrite batche — LANDED** do `eb8bcab`:

| Batch | SHA | Téma |
|-------|-----|------|
| 1 | `4cac1e7` | spine + vault pit beat-first asserty |
| 2–6 | `4b036b6`…`eb8bcab` | API combat, market, aftermath, Appendix B |

**Uzavření (2025-12-12):** journey shardy **A1.a → A1.b → A1.c** prošly v rámci `critical` + `journeys` — data path ([`journal-authority-contract.md`](journal-authority-contract.md)); asserty beze změny.

**Lokální důkaz (exit 0):**

- `cd frontend && node e2e/run-tests.mjs --suite=critical` — **330s** (5/5 fází vč. `chapter-one-complete-ui`)
- `cd frontend && node e2e/run-tests.mjs --suite=journeys` — **884s** (10/10 shardů spine + třídy + alt)

| Podkrok | Třída chyby | Typické soubory |
|---------|-------------|-----------------|
| **A1.a** | Bell Chorus / hybrid Warden journal | `chapter-one-complete-ui-helpers.ts` |
| **A1.b** | Stream refresh / pending merge | `chapter-one-e2e-helpers.ts` |
| **A1.c** | Residual shard (`captive_free`, cellar spine) | `chapter-one-complete-ui.spec.ts`, `run-tests.mjs` |

---

## Položka 6 — Billing #4

**DONE** — settlement **37.4** evidenced on `backend-postgres` each push (`0fa410b6`, CI **50093389317**); master **12** **DONE** per STATE § **#4**.

**Proč:** Placená **Normal** narrace je produktová závazek ([`AGENTS.md`](../AGENTS.md) — Lite zdarma, billing kontrakt nesmí tiše driftovat). Structural gate **12** zůstává **PARTIAL**, dokud job `backend-postgres` neprokáže settlement **37.4** **na každém pushi**, ne jen na historickém běhu #745 — dokončení mapuje STATE § Produktová fronta **#4**. Bez uzavření položky **6** hrozí dvojité účtování, tiché selhání placeného tieru v produkci nebo náhodná změna narrator hranice; paralelní CPE skupina **B** (položka **7**) má v [`queue-dod-contracts.json`](queue-dod-contracts.json) explicitní závislost na billing smlouvě.

**Rozsah:** Normal narration billing beze změny smlouvy; žádné GEN-1 settlement bez schválení vlastníka.

---

## Položka 7 — CPE master fronta 23–26

**Proč:** Skupina **B** (`cpe_release_groups.B`) převádí kontrakt ze skupiny **A** do hráčské hloubky — scene-first Play UI na 320–430 px, minimální desky lokací friend path, EN kritické cesty a dokončení modulárního splitu `service.py` (master **26**). Přeskočení znamená „definition hotová“, ale Play pořád působí jako dashboard, EN větev je neověřená a monolit blokuje další engine řezy. Pořadí MERGED: až po položce **6**, aby placená narrace a Postgres billing nebyly rozestavěné během UI/engine hloubky.

Detailní Definition of Done zůstává v STATE § Master queue a [`queue-dod-contracts.json`](queue-dod-contracts.json). Zde jen **pořadí v rámci položky 7**:

| Master # | Téma | Stav |
|----------|------|------|
| **23** | Scene-first Play UI (320–430) | **DONE** |
| **24** | Location plates (minimum) | **DONE** |
| **25** | English critical paths | **DONE** |
| **26** | `service.py` modular split | **DONE** (`23a0af1`) |

*(Položka **26** se technicky překrývá s backbone položkou **2** — obojí musí splnit DoD bez druhého enginu.)*

---

## Položka 8 — CPE skupina **C** (master 27–30)

**Proč:** Skupina **C** je **release candidate** dráha — ne další engine feature, ale důkazy před pozvánkou přátel: neřízený human playtest (**27**), zápis triáže do STATE (**28**), tabulka invite gate (Railway runtime SHA = CI-green tip, WebView checklist — **29**) a owner north star **30** (friends vertical slice accepted). [`queue-dod-contracts.json`](queue-dod-contracts.json) blokuje **C** na dokončení skupiny **B** (**23–26**). Bez položky **8** může být strojový spine zelený, ale chybí commitnuté playtest notes, SHA parita a formaální uzavření před mergem `main`.

Strukturální / quality gates **27–30** per `queue-dod-contracts.json` (`cpe_release_groups.C`) a STATE § Definition of Done. **QUEUED** — skupina **B** **DONE**; **TEĎ** human lead po machine MERGED **6–7** na tipu `73e07ee6`.

---

## Položka 9 — Human acceptance (WebView)

**Proč:** **Acceptance B** (lidská osa) je jediná vrstva, která ověří Telegram shell — gesta, scroll, latency, restart Mini App — na stejném Railway SHA jako zelený tip ([`NIGHTLY_DEVELOPMENT_STATE.md`](NIGHTLY_DEVELOPMENT_STATE.md) § Acceptance vrstvy; checklist W1–W11 v playtest guide). Playwright je Chrom bez Telegramu; zelené journey joby nejsou náhrada WebView PASS. Položka **9** neblokuje kódování **6–8**, ale **blokuje owner release a merge `main`** — bez ní hrozí invite přátel na buildu, který v CI prošel, ve WebView ale padá. **Není** to CPE skupina **B** (master **23–26**); mapuje na skupinu **C** spolu s položkou **8**.

**Jednou větou:** Lidé hrají na produkčním Railway buildu v **Telegram WebView**; Playwright tuto vrstvu nenahrazuje. **Není** CPE skupina **B** (ta = master **23–26**).

**QUEUED** — neblokuje kódování položek **6–8**; blokuje owner release / merge `main`.

---

## Changelog

| Datum | Změna |
|-------|--------|
| 2025-12-11 | Vytvoření merged queue; SRD-A **LANDED** `eede4db`; ARCH-1.1 **LANDED** `0495041`; Assembly re-queued. |
| 2025-12-11 | ARCH-1.3 **LANDED** `2258e84`; Assembly blocked na **ARCH-1.2**. |
| 2025-12-11 | Pivot: SRD-A `b464827`; ARCH-1.2; Assembly **LAST** do journal + SRD skeleton. |
| 2025-12-11 | **ARCH-1.2 LANDED** `46a477b`; beat batches odblokovány. |
| 2025-12-11 | Owner priority reorder: CI fixes ACTIVE; backbone; layout; SRD; Assembly BLOCKED do 1–4. |
| 2025-12-11 | Mobilní layout vložen (320–430px); SRD → položka 4; Assembly → položka 5. |
| 2025-12-11 | Ideal layout vision v položce 3 (`ea6eb95` lineage). |
| 2025-12-11 | Worker auto-advance bez owner ping; `queue-auto-advance.mdc`. |
| 2025-12-12 | Přepsáno pro netechnické čtení; jednotné číslování **1–10** + legacy P0–P4 alias; § backbone slices 1–2 origin, 3–8+ lokální. |
| 2025-12-12 | Položka **5** **DONE**, **6** **QUEUED**; tip `f6b5b88`; tabulka **Item / Status / Blocks / Next**; CPE skupiny A/B/C oddělené od machine/human acceptance; oprava sprint archiv linku. |
| 2025-12-12 | Položky **1–10** — pole **Proč** v popisné tabulce a v § detailech (priorita hloubka **6–9**: billing, CPE B/C, human WebView). |
| 2025-12-12 | SRD tranches **4–10** v SRD stopě před billing; položka **6** za SRD blokem; head = tranche **4** monsters. |
| 2025-12-12 | Položky **3–4** hlavičky **DONE**; SRD tranche damage+equipment; backbone honesty; glossary/NORTH_STAR odkazy; tip `8c4fcad` / `6d52158`. |
| 2025-12-17 | Položky **6–7** **DONE**; položka **8** human lead (CPE **27–30**); EXECUTION_SEQUENCE row **18** machine half closed. |

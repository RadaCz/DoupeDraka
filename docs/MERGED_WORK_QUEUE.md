# Sloučená pracovní fronta (pro lidi i agenty)

**Co je tohle:** Jednoduchý **seznam kroků shora dolů** — co má tým na větvi `agent/nightly-development` dělat **v tomto pořadí**. Živý stav (poslední commit, CI) je v [`NIGHTLY_DEVELOPMENT_STATE.md`](NIGHTLY_DEVELOPMENT_STATE.md); tento dokument říká **prioritu a závislosti**.

**Důležité pořadí (čtěte jako příběh):**

1. Nejdřív musí být **zelené automatické testy na posledním commitu** — jinak se nepřidávají velké změny hry.
2. Pak **rozdělit obří serverový soubor** (`service.py`), aby byl kód bezpečnější na údržbu (viz § **Rozdělení backbone — průběh**).
3. Současně nebo hned potom **opravit rozbité rozložení na mobilu** (úzké displeje 320–430 px) v Kapitole 1.
4. Pak **dodělat pravidla hry (SRD)** jen pro to, co hráč v Kapitole 1 skutečně potřebuje — ne celý obří katalog.
5. Teprve potom **spustit dlouhé „celá cesta hráče“ testy** v prohlížeči (Assembly / friend journey).
6. Nakonec fakturace, hlubší CPE položky **23–30**, lidská acceptance v **Telegram WebView**.

**Pro agenty:** Po dokončení úkolu hned vezmi **další řádek tabulky** bez čekání na schválení vlastníka. Na této větvi běží **jen jeden** aktivní zápis; dokud nejsou uzavřené chyby CI (položka **1**), nezačínej rozdělování serveru (položka **2**), mobilní layout (**3**) ani hromadný import SRD (**4**). Viz [`.cursor/rules/queue-auto-advance.mdc`](../.cursor/rules/queue-auto-advance.mdc).

**Mapa pojmů (slovníček)**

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
| **B** | **23–26** | **QUEUED** (lead **23**) | Scene-first Play UI, plates, EN paths, `service.py` split |
| **C** | **27–30** | **QUEUED** | Human playtest, triage, invite gate, friends vertical slice (owner) |

**Architektura (technický odkaz):** [`ENGINE_EXTENSION_MAP.md`](ENGINE_EXTENSION_MAP.md), [`AI_DUNGEON_MASTER_ARCHITECTURE_V1.md`](AI_DUNGEON_MASTER_ARCHITECTURE_V1.md).

---

## ⚠️ Rozdělení backbone — průběh (`service.py`) — AKTIVNÍ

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

**Tip větve origin:** `82fc2c6` (řezy **1–2**). **Lokální HEAD:** `a140b63` + necommitnuté soubory výše. **Součást fronty:** položka **2** níže; plán splitu může být docs-rules commit před dalšími engine-backend řezy.

**Legacy štítky (starší docs):** Položka **1** = dříve **P0**; **2** = **P1**; **3** = **P2**; **4** = **P3**; **5** = **P4**.

---

## Pořadí exekuce (shora dolů — nic nepřeskakovat)

**Tip větve (coding):** `f6b5b88` — CI na tom SHA viz STATE (neclaimovat green, dokud workflow neskončí success).

*Předpoklady v changelogu (SRD-A, ARCH-1.x, beat batches) — nejsou samostatné řádky fronty.*

| Item | Status | Blocks | Next |
|------|--------|--------|------|
| **1** | **DONE** | — | **6** (billing) nebo paralelně **2** (backbone) |
| **2** | **QUEUED** | — | další backbone řez po plánu |
| **3** | **DONE** | — | — |
| **4** | **DONE** | — | — |
| **5** | **DONE** | — | **6** |
| **6** | **QUEUED** | — | **7** |
| **7** | **QUEUED** | dokud **6** neuzavře billing smlouvu dle STATE **#4** | master **23** (CPE skupina **B**) |
| **8** | **QUEUED** | **7** (skupina **B**) | **9** |
| **9** | **QUEUED** | **8** (CPE skupina **C** + green tip) | owner merge `main` |
| **10** | **QUEUED** | po plánu položky **2** | architektura fáze 2–5 |

**Popis řádků (jednou větou):**

| Item | Co to je |
|------|----------|
| **1** | CI zelené na tipu (owner-green 2025-12-12) |
| **2** | Rozdělit `app/engine/service.py` — plán + řezy (§ backbone) |
| **3** | Mobilní layout 320–430 px, Ch1 scene-first (`f6b5b88` tap authority) |
| **4** | SRD closure gate `chapter_one_srd_item4_closure_ready` |
| **5** | Assembly / friend journey — `critical` + `journeys` lokálně zelené (lineage `28f2c6b` / `bbdc2b0`) |
| **6** | Billing #4 — Normal narrace beze změny smlouvy |
| **7** | CPE master **23–26** (skupina **B**) |
| **8** | Quality / release gates **27–30** (skupina **C**) |
| **9** | Human acceptance — Telegram WebView + Railway SHA |
| **10** | Architektura fáze 2–5 |

---

### Poznámky k pivotu (2025-12-11, stále platí)

- **Zamítnuto:** oslabovat asserty; importovat celý SRD dřív než Kapitola 1; pouštět journey maraton při červeném CI.
- **Assembly:** asserty batche **hotové** (`eb8bcab`); **běhy** čekají na backbone + mobil + scoped SRD — ne na chybějící batche.
- **P2 důkazy layoutu:** vizuální kontrola screenshotů lineage `7c47b66` (`docs/pr-screenshots/alpha-chapter-ui/`, `chapter-one-spine/`) — překrytí composer vs narativ, Scene karty, quest pills, vodorovný overflow.

---

## Položka 1 — Opravy rozjetého CI (**DONE**)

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

**Typ commitu:** `ci-fix-only` / `harness-ci` vs `engine-backend` dle clean-commits; max **2** opravy na jednu třídu chyby.

---

## Položka 2 — Serverový backbone (**QUEUED**)

**Cíl:** Snížit riziko obřího souboru; nejdřív **plán**, pak **řezy**. Žádný druhý action engine.

1. Potvrdit hlavní monolith (`service.py` vs `api.py`) — evidence řádků a importů.
2. Dokument split plánu (hranice modulů).
3. Continue / Map / Quests — jen engine; UI čte kontrakt z API.

**Aktuální práce:** viz § **Rozdělení backbone — průběh** výše.

**Typ commitu:** `engine-backend` nebo `docs-rules` pro plán; nemíchat UI + harness ve stejném commitu jako split.

**Gate:** Po zelené položce **1**; může se **vrstvit** s plánováním položky **3**, ale položka **3** musí být hotová před prohlášením SRD closure a před odblokováním položky **5**.

---

## Položka 3 — Mobilní layout 320–430 px (**QUEUED**)

**Jednou větou:** Na úzkém telefonu musí hráč číst scénu a mačkat akce bez překrývání.

**Důkazy:** Alpha chapter + spine screenshoty na lineage **`7c47b66`** — composer/action deck vs narativ, Scene karty, quest pills, horizontální overflow; režimy immersive + journal (320/375/430 px v `docs/pr-screenshots/`).

**Zdroj pravdy:** [`frontend-layout-stacking.md`](frontend-layout-stacking.md) (vrstvení, z-index, scroll, spodní akční lišta) — opravy přímo v SOT, ne záplaty jen v E2E.

### Cílová vize (metafora knihy)

Ovládání na okrajích; scéna je „stránka“, ne dashboard soupeřících panelů.

| Vrstva | Cíl | Co nechceme |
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

## Položka 4 — SRD 5.1 pro Kapitolu 1 (**QUEUED**)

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

---

## Architektura — deník (fáze 1.x, hotovo)

Backendové řádky deníku a `resolution_json` jsou autorita; klient nesmí zahazovat beaty při SSE refreshi.

| Krok | Název | Stav | Výstup |
|------|-------|------|--------|
| **1.1** | Smlouva autority deníku | **LANDED** `0495041` | [`journal-authority-contract.md`](journal-authority-contract.md) + Vitest 10/10 |
| **1.2** | Engine → API parita | **LANDED** `46a477b` | `events.resolution_json`, GET `/events`, idempotentní finalize |
| **1.3** | Audit Play UI | **LANDED** `2258e84` | chronicle helpers, Vitest journal 29 |

### Položka 10 — Architektura fáze 0–5 (deštník)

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

**QUEUED** (produktové zaměření po gate **1–4**; ve STATE strukturální **12 PARTIAL**).

**Rozsah:** Normal narration billing beze změny smlouvy; žádné GEN-1 settlement bez schválení vlastníka.

---

## Položka 7 — CPE master fronta 23–26

Detailní Definition of Done zůstává v STATE § Master queue a [`queue-dod-contracts.json`](queue-dod-contracts.json). Zde jen **pořadí v rámci položky 7**:

| Master # | Téma | Stav |
|----------|------|------|
| **23** | Skill challenges / persistence důkazů | dle STATE |
| **24** | Background features | dle STATE |
| **25** | Action economy | dle STATE |
| **26** | Racial traits (+ v STATE také dokončení rozdělení `service.py` v owner scope) | dle STATE |

*(Položka **26** se technicky překrývá s backbone položkou **2** — obojí musí splnit DoD bez druhého enginu.)*

---

## Položka 8 — CPE skupina **C** (master 27–30)

Strukturální / quality gates **27–30** per `queue-dod-contracts.json` (`cpe_release_groups.C`) a STATE § Definition of Done. **QUEUED** po položce **7** (skupina **B**).

---

## Položka 9 — Human acceptance (WebView)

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
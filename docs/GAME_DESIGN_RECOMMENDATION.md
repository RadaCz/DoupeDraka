# Doporučení architektury pro položky 17–30

**Pro:** Rada (cca 2 minuty čtení)  
**Vazba:** [`design/GDD.md`](../design/GDD.md), fronta v [`NIGHTLY_DEVELOPMENT_STATE.md`](NIGHTLY_DEVELOPMENT_STATE.md), kontrakty v [`queue-dod-contracts.json`](queue-dod-contracts.json)  
**Stav:** architektonický výzkum (12/2025) — ne mění kód ani mechaniky

## Shrnutí

Kapitola pro přátele stojí na třech vzorcích, které už projekt částečně má. Úkolem položek **17–30** není nový engine, ale **sjednotit kontrakt mezi serverem a Play UI**, doplnit důkazy (E2E/pytest) a doručit scene-first zážitek s destičkami a Caldus kodou. Strukturální CI **11–16** zůstává před produktem **17+** (gate v STATE).

---

## Tři vzorce k adoptaci

### 1. Autoritativní server + snapshot scény (DTO)

**Co to je:** Po každé akci server vrací (nebo stream doplní) **jediný balíček pravdy** pro obrazovku: místo, fáze, legální akce, chips, combat tactics, quest/map projekce, journal — ne duplicitní stav v Reactu.

**Proč u nás:** Položky **19** (Continue / Map / Quests), **20–23** (situace + chips + composer), **21** (Caldus z příznaků), **22** (boss fáze). Otevřené textové RPG a MUD to dělají stejně: příkaz dovnitř, snapshot ven.

**Riziko:** Nafouknutí schématu — držet **hráčská pole** stabilní; vnitřní engine detaily neexportovat.

### 2. Intent pipeline (záměr → validace → resolver → outcome)

**Co to je:** Hráčský text nebo chip → `StructuredActionProposal` → validace scény → **existující** resolver → Action Outcome + persist → vypravěč jen popisuje.

**Proč u nás:** GDD a AGENTS to už zakotvují; položky **17–18** musí mapovat beaty na testy, které **selžou**, když záměr obchází resolver. Chips jsou zkratky, ne paralelní pravidla.

**Riziko:** Nová „paměť“ nebo druhý action engine — explicitně mimo scope.

### 3. Pevný prezentační shell + režimová obrazovka (destička / situace / affordance)

**Co to je:** Jedna mobilní Play vrstva se **stabilními regiony**: destička (ilustrace), situace (ORIENT → STAKES), affordance (chips + composer), tichá navigace. **Režim** (dobrodružství / boj / boss) mění obsah regionů podle snapshotu, ne novou „aplikaci v aplikaci“. Přechod scény = zavřít předchozí vrstvu (journal, boj, intro) před zobrazením další — už v GDD.

**Proč u nás:** Položky **20**, **23**, **24** (destičky vázané na `location_id` / beat z **17**), **22** (Pit / Bell Warden jako scény na Play). Godot open-RPG a CRPG UI dělají totéž: pravidla v controlleru, layout v shellu.

**Riziko:** UI práce bez uzavřeného kontraktu z **20** → rework; proto kontrakt před velkým **23**.

---

## Co se nemění ve frontě

Pořadí **17 → 18 → 19 → 20 → 21 → 22 → 23 → 24 → 25 → 26 → 27 → 28 → 29 → 30** odpovídá závislostem výzkumu — **neměnit pořadí**.

| Oblast | Rozhodnutí |
|--------|------------|
| **11–16** | Beze změny — žádný produkt **17+** dokud není **16** (quality layers gate). |
| **26** (`service.py` split) | Zůstává za **19–22** — refaktor až po vertikálách nav/boss/coda, ne před nimi. |
| **27** (playtest) | Paralelně s **23–26** po existenci **21**; před **28** — beze změny. |
| Nové položky | **Nepřidávat** — destičky jsou **24**, architektura je tento dokument + GDD. |

**Jediná nová prerekvizita (dokumentace):** před startem **17** přečíst tento soubor a § scene-first v GDD; implementace stále začíná položkou **17** (definice friend journey), ne novým technickým řezem.

---

## Konkrétní krok po uzavření položky 10

1. **Uzavřít 10:** zelený `backend-postgres` na tipu s `pytest -q -m "not slow"` (včetně oprav concurrency testů / E2E shardu, pokud tip červený) — CI run # + `head_sha` v STATE.
2. **Hned další práce ve frontě:** položka **11** (live HTTP integrace — uvicorn, httpx, auth / create / action + SSE do `event: complete`).
3. **Nepřeskakovat na 17:** dokud **16** není hotová — produktové řezy až po strukturálním CI a podpisu testovacích vrstev.
4. **První produktový krok po gate 16:** položka **17** — podsekce ve STATE: friend beaty (primární + alternativa, captive/bandit, Bell Warden → Caldus, reload, scene-first, lite) každý → název E2E spec nebo dokumentovaná mezera.

---

## Odkazy (inspirace, ne kopírovat stack)

- Textové engine: [Smashing Magazine — game engine server](https://www.smashingmagazine.com/2019/10/multiplayer-text-adventure-engine-node-js-part-2/), [mudproto](https://github.com/WilliamSmithEdward/mudproto)
- Snapshot z DB: [Gamentic GameState](https://github.com/hec-ovi/gamentic/blob/64f586ba/docs/guide/engine/index.md)
- Bojový FSM + oddělení UI: [Godot JRPG battle states](https://jorge-d-robles.github.io/gemini-fantasy/19-part-iv-review.html), [GDQuest Open RPG combat](https://deepwiki.com/gdquest-demos/godot-open-rpg/3-combat-system)
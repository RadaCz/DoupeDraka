# TEST STRATEGY & GAMEPLAY DIAGNOSIS

**Datum:** 2026-11-13  
**CI run:** [43403097064](https://github.com/RadaCz/DoupeDraka/actions/runs/43403097064) · HEAD `38aa768` · job **e2e** FAIL (~5m 37s)  
**Lokální pracovní strom:** dirty (helper/BW/P1 změny **nejsou** v `38aa768`)  
**Zákaz:** žádná implementace v tomto dokumentu — jen diagnostika.

---

## 1. Přesná příčina posledního CI failu

### Co je dokázané z metadat CI

| Fakt | Důkaz |
|------|--------|
| Selhal jen job **e2e**; backend/frontend/postgres/slow PASS | GitHub Actions API jobs pro run `43403097064` |
| Krok **Playwright E2E** FAIL (~09:39:45–09:44:47 UTC, ~5 min) | stejný job |
| Artifact `playwright-report` má **0 artifacts** | API `/actions/runs/43403097064/artifacts` → `total_count: 0` |
| Job log API vrací **403** bez tokenu; `gh` není na stroji | nelze stáhnout raw log z této session |

**Bez raw CI logu nelze citovat přesný assertion text z runu 43403097064.** Níže je nejsilnější doložitelná příčina z kódu na `38aa768` + shodné lokální/historické selhání.

### Co je dokázané z kódu na `38aa768` (to, co CI skutečně spustilo)

1. **První fáze suite** je `chapter-one-quest.spec.ts` (`run-tests.mjs` `FULL_SUITE_PHASES`, timeout **300 s**). Suite fail-fast: po FAIL/TIMEOUT další fáze **NOT RUN**.
2. Spec po UI bell questu volá **`completeVaultDescentViaEngine`** a pak **`completeBossViaEngine`** — boss **není** UI boj (`chapter-one-quest.spec.ts` ř. 87–103).
3. V **`38aa768`** `completeBossViaEngine` (helpers ř. 984–1035):
   - smyčka **`for (round < 200)`**;
   - při **low HP + in_combat**: `drink potion` → pokud se HP nezvedne → **`defend`** a `continue` (**bez útoku**);
   - při **low HP + !in_combat**: `drink potion` / `rest` a `continue` (**nikdy `attack the Bell Warden`**);
   - **žádné** `stabilizeForBellWardenFight` / `long rest` / `bossLoopSnapshot` (ty jsou jen v **uncommitted** working tree).
4. Commit `38aa768` je **jen harness** (8 souborů: `run-tests.mjs`, `playwright.config.ts`, …). **Helper bug z bodu 3 CI neopravil** — potvrzeno `git show --stat 38aa768` a absencí `stabilizeForBellWardenFight` v committed helpers.

### Shodný historický / lokální důkaz (stejný helper)

Lokální log `.e2e-sprint3731-full.txt`:

```text
Error: Bell Warden loop ended without chapter_one_complete after 200 turns (level 3, hp 1, in_combat false).
  at completeBossViaEngine (...chapter-one-e2e-helpers.ts…)
  at chapter-one-quest.spec.ts:103
```

Stejná kauzalita popsána v `docs/SPRINT_37_3_1_BELL_WARDEN_E2E_REPORT.md` (CI `43280564667`): hrdina L3, HP 1, mimo boj / heal-stall, boss bez `chapter_one_complete`.

**Závěr (s rezervou na chybějící raw log 43403097064):**  
Nejpravděpodobnější a kódem podložená příčina failu první fáze je **`completeBossViaEngine` na `38aa768` — 200 kol bez postupu při low HP**, ne selhání samotného engine finále (pytest `test_chapter_one_boss.py` / `test_sprint37_3_1_bell_warden_e2e.py` v CI backend **PASS**).

### Odpovědi na otázky Fáze 1

| # | Otázka | Odpověď |
|---|--------|---------|
| 1 | Který krok `chapter-one-quest` se zasekl? | **Po `vault_descent_l3` / pit ready — uvnitř `completeBossViaEngine`** (spec ř. 103). UI quest+mapa typicky doběhnou; zaseknutí je hybridní boss loop. *Přesný phase mark z CI logu není k dispozici* (marks se tisknou až na konci úspěchu). |
| 2 | Proč až ~200 journal událostí? | Každé `postGameAction` / stream = turn + `EventRecord`. Boss smyčka max **200** kol; plus vault ≤40. Po prahu `maybe_archive_journal` loguje `Archived journal events 1-N` (`app/memory_summarizer.py`). **200 ≈ strop boss loopu**, ne „hráč napsal 200 tahů“. |
| 3 | Opakované akce bez postupu? | **Ano, v `completeBossViaEngine` @ 38aa768:** low-HP větev dělá potion/defend/rest a `continue` bez útoku / bez engage. `completeVaultDescentViaEngine` má strop 40 a assert L3+flag — spíš failne assert než nekonečno; historicky L1 problém byl combat distance (Sprint 28.1), ne 200 eventů. |
| 4 | Poslední stav postavy | Z CI **neznámý** (žádný artifact/log). Z shodného failu: **level 3, hp 1, in_combat false**, bez `chapter_one_complete`. Combatant HP / přesné flags z runu 43403097064 **nedoloženy**. |
| 5 | Uvicorn PID na 8001 po timeoutu | Runner killuje jen **owned Playwright PID tree** (`killOwnedTree`); webServer Uvicorn spouští Playwright (`detached: true` na non-Windows). Po phase TIMEOUT/kill může Uvicorn **zůstat orphan** → `assertPortsFree('after phase')` → `ports_busy_after_owned_cleanup`. PID **2317** je runner-specifický — bez logu neověříme číslo, mechanismus ano. |
| 6 | Chybí `test.step` / diagnostika; CI retry | Spec má jen `phase()` marks + `console.info` **na úspěchu**. **Žádné `test.step`**. Playwright `retries: process.env.CI ? 1 : 0` → po FAIL se **celý 300s hybridní test opakuje**. Step timeout 15 min to dovolí. |

### Co zaznamenat při jednom cíleném běhu (pokud CI log stále chybí)

```text
cd frontend && npm run test:e2e -- --project=chapter-journey e2e/chapter-one-quest.spec.ts
```

Na fail dumpovat: `location`, `hp`, `level`, `in_combat`, `combat_turn`, `combatant.{name,hp,max_hp}`, `quest_flags`, `round`, `lastAction`, počet `EventRecord`, timing fází **i při faili**, a zda doběhl Playwright retry.

---

## 2. Audit kvality testů

### A. Engine / unit / integration

| Oblast | Příklady | Dokazuje | Obchází |
|--------|----------|----------|---------|
| Boss flag / rewards | `tests/test_chapter_one_boss.py`, `test_sprint37_3_1_bell_warden_e2e.py` | Engine umí zabít BW a nastavit `chapter_one_complete` | UI, Telegram, mapa |
| Vault XP / story | `test_sprint15_story_progression.py`, `test_sprint28_1_vault_e2e_combat_parity.py` | Story XP, distance/advance | Hráčský UI |
| Chapter chain | `test_sprint22_chapter_one_completion.py` | Quest flags v enginu | Mini App |

**Verdikt:** Engine kapitola je **testovaná a v CI zelená**. Problém E2E není „engine neumí boss“.

### B. UI Playwright (skutečné klikání)

| Spec | Dokazuje | Obchází / riziko |
|------|----------|------------------|
| `player-journey-hub.spec.ts` | Navigace More→Map/Quests, Adventure, travel composer, anti double-submit | EN locale labels; ne quest chain |
| Část `adventure.spec.ts` / wizard specs | Create + základní play | — |

### C. Hybridní (UI + přímé API) — pozor na marketing assertionů

| Spec | Co tvrdí název / komentář | Co skutečně dělá |
|------|---------------------------|------------------|
| **`chapter-one-quest.spec.ts`** | „through UI chips and map travel“ | UI: wizard, mapa, Caldus/Nib/return/vault unlock. **Vault L3 + Bell Warden = API engine loops.** **Nedokazuje**, že hráč porazil bosse v UI. |
| **`bell-warden-ui.spec.ts`** | Boss přes UI deck | Quest/vault přes **engine**; boss smyčka UI + API soft-lock/revive. `sawDamage` může být true i po kliknutí Útok bez poklesu HP. Stav: **OPEN** (timeout). |
| **`spell-save-combat.spec.ts`** | Saving throw v UI journal | Combat start + cast přes **API**; UI jen sync + text journal. Journal visibility **OPEN**. |
| **`inventory-gameplay.spec.ts`** | Hub equip + potion | Unequip UI; gold/shop/potion/combat setup přes **API helpers**. |
| **`combat-reactions.spec.ts`** | Disengage / OA | Boj a akce přes **API**; na konci jen visibility Disengage button. |

**Pravidlo:** Test nesmí tvrdit „hráč dokončil X v UI“, pokud X šlo přes `postGameAction` / `complete*ViaEngine`.

---

## 3. Cílová testovací architektura (návrh — bez implementace)

| # | Suite | Co | Assertiony | Limity |
|---|-------|----|------------|--------|
| 1 | **Engine chapter-one integration** | Pytest/API: cellar→bell→vault→L3→BW→`chapter_one_complete` + gold/xp | Přesné flags, rewards, persistence encode/decode | Max ~30 engine tahů; fail dump state; **bez UI** |
| 2 | **First-session Playwright** | Wizard → Overview → Hra → chip travel → Caldus accept → první explore/combat deck | Lokace, `bell_quest_accepted`, deck visible, CS/EN no-op text | ≤90s; **žádný** vault/boss |
| 3 | **Bell Warden UI** | Fixture: L3, vault done, v Pit, HP stabilní | Jen UI deck; foe HP klesá; flag; journal victory | ≤20 kol s progress check; fixture přes API OK pokud pojmenováno |
| 4 | **Defeat recovery UI** | `__e2e/fallen` nebo reálný pád → modal → Revive → Hra hratelná | Modal, gold cost, HP>0, composer/deck | ≤60s |
| 5 | **Smoke** | Auth home, nav tabs, reload persistence | Žádné 200-smyčky | ≤8 min celkem |

**Zákaz smyček 200 bez progress:** každá smyčka ≤ N, assert změnu (HP foe / flag / location) každých k kol, jinak fail + snapshot.

**CI:** `retries: 0` pro long hybrid; retry jen smoke. Oddělit engine job od UI job. Artifact vždy uploadnout i při timeout runneru.

---

## 4. Produktová priorita (vs `PRODUCT_REALITY_CHECK.md`)

### Skutečné herní nedostatky
- Free-text travel/NPC mimo graf/lokaci → EN odmítnutí.
- Early combat / revive na 1 HP; Přehled s 0 HP + „Pokračovat“.
- Finále kapitoly hratelné v enginu, ale **neprokázané čistým UI**.

### UI/UX první session
- Mapa/Quests/Deník pod **Více**.
- Chip-first cesta sklep→chodba→svatyně není vynucená.
- Mix CS UI + EN engine eventů.

### Chyby testů (ne hry)
- Hybrid `chapter-one-quest` maskuje boss jako „UI chapter complete“.
- `completeBossViaEngine` @ `38aa768` heal-stall (test harness bug).
- CI retry × dlouhý test; orphan Uvicorn; prázdné artifacty.
- Harness checkpoint **neobsahuje** helper fix (stále uncommitted).

### Odložit (neblokuje Chapter One first session)
- Billboardy, invite rewards, Pro/OpenRouter, platby, nové questy/třídy/kouzla, Misty README sync.

---

## 5. Minimální testovací plán + produktové opravy

### Minimální test plán (pořadí)

1. Spolehnout se na **pytest chapter/boss** jako důkaz pravidel (už CI zelené).  
2. Zúžit Playwright CI na **first-session + smoke + 1× BW UI fixture** (až bude krátký).  
3. Přesunout full chapter na **engine integration** — pryč z UI jobu.  
4. Až potom řešit harness polish (port orphan) — ne dřív než testy přestanou být 200-kolové.

### Nejvýše 5 prioritních produktových oprav

1. **Chip-first first session** (sklep → chodba → Caldus) bez EN free-textu.  
2. **České systémové hlášky** pro travel/NPC/combat no-op.  
3. **1-tap travel** z Hry na první skok.  
4. **Defeat recovery** srozumitelný i z Přehledu.  
5. **Hratelné finále** Bell Warden bez API grind (produktový proof; test až po zkrácení).

### Pořadí další práce

1. **Přestat opravovat harness jako hlavní frontu.**  
2. Jedna diagnostika `chapter-one-quest` s fail dumpem (ne full 7-phase).  
3. Rozdělit testy: engine chapter vs first-session UI (implementace až po schválení).  
4. Produktový sprint first-session (body 1–4 výše).  
5. Až first-session sedí → krátký BW UI test + closed-beta readiness.

---

## 6. Shrnutí jednou větou

**CI na `38aa768` spadl v e2e, protože harness commit nechal v suite hybridní `chapter-one-quest` s buggy `completeBossViaEngine` (až 200 API tahů / journal eventů bez postupu při low HP); engine kapitola je v pytest zelená — problém je architektura testů a first-session UX, ne „chybějící boss v enginu“.**

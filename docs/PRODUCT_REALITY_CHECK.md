# PRODUCT REALITY CHECK — Doupě Draka

> **HISTORICAL audit (2026-11-13).** Do **not** treat HEAD/CI/verdicts below as current product truth. Prefer [`REPO_STATUS_CURRENT.md`](REPO_STATUS_CURRENT.md) + [`CLOSED_ALPHA_PLAYTEST_NOTES.md`](CLOSED_ALPHA_PLAYTEST_NOTES.md) + [`DOC_TRUTH_MAP.md`](DOC_TRUTH_MAP.md).  
> **Living visual gate:** the folder `docs/product-reality-check-screenshots/` remains a **MANDATORY** baseline for UI work — agents must open the images on every UI change (alongside `docs/pr-screenshots/`).

**Datum:** 2026-11-13  
**Baseline Git:** `clean-main` @ `8dc78d1` (zadání) · **aktuální HEAD:** `38aa768` (E2E harness checkpoint) · **pracovní strom:** dirty (P1/P2 + BW helper/spec změny + audit artefakty) — vše zahrnuto, nic necommitnuto.  
**Metoda:** dokumenty + kód + izolovaná temp SQLite (`…/doupedraka-product-audit-6370610a`) + živé screenshoty 390×844.  
**Screenshoty:** `docs/product-reality-check-screenshots/` (reálný Vite+API běh, Telegram `initData` mock). Full JSON state dumps (`_*.json`) were removed from the repo — regenerate locally if needed for debug only.

**Verdikt (historical):** Nový hráč tehdy dostal **mobilní Mini App s RPG shell**; closed beta **nebyla** připravená. For 2026-12 RC status see Closed Alpha notes (automated Mini App green; human WebView + Railway still open).

---

## 2. Mapa skutečné hry

| # | Krok | Status | Důkaz / poznámka |
|---|------|--------|------------------|
| 1 | Otevření aplikace | **VERIFIED** | `01-overview.png` — brand, kredity, hub |
| 2 | Přihlášení | **VERIFIED** | Telegram `initData` → `/auth/telegram`; bez TG browser gate v kódu |
| 3 | Tvorba postavy | **IMPLEMENTED** | Wizard/presety v UI+API; audit seed přes API (stejná pravidla) |
| 4 | Přehled / Overview | **VERIFIED** | Quest card, HP, „Pokračovat v dobrodružství“ |
| 5 | Vstup do Adventure | **VERIFIED** | Tab **Hra**; composer + čipy |
| 6 | První akce / průzkum | **VERIFIED** | Journal + explore; discovery track flag |
| 7 | Cestování po mapě | **PARTIAL** | Mapa ukáže „jsi tady“ + další uzel (`06-map.png`). Z sklepa jen `The Sunken Corridor`. Free-text `Jdi do The Goblin Market` / přímý travel na Market → *„That route is not open…“* |
| 8 | NPC a hlavní quest | **PARTIAL** | Quest UI od startu (`07-quests.png`). Nib/Caldus jen na správné lokaci; ve sklepě talk → EN *„Name an NPC…“* / *„cannot be resolved here“* |
| 9 | První souboj | **VERIFIED** | Combat deck vs Goblin scout (`02`/`04`) — distance, Útok, Druhý dech, Obrana… |
| 10 | Inventář a vybavení | **PARTIAL** | Postava ukáže zbraň/zbroj/štít (`05-character.png`); mix EN/CS; `item_instances.equipped` nesedí vždy s UI/AC |
| 11 | Kouzla a třídní schopnosti | **PARTIAL** | Fighter: Druhý dech v decku. Kouzla greyed (správně). Rogue/Cleric/Wizard identity v enginu/E2E, ne v této live session |
| 12 | Odpočinek a léčení | **IMPLEMENTED** | Engine rest/potion; v této session neprocházeno end-to-end UI |
| 13 | Level-up | **IMPLEMENTED** | XP → L2–L5, `MAX_MVP_LEVEL=5`; Bell Warden access min L3 (separate gate); první session typicky L1 |
| 14 | Vault | **IMPLEMENTED** | Gate `vault_unlocked`; mimo první přirozenou session |
| 15 | Bell Warden | **PARTIAL** | Engine + UI cesta existuje; plný UI E2E **OPEN** (timeout combat-loop) |
| 16 | Porážka / pokračování | **VERIFIED** | `10-defeat-modal.png` — „Padl jsi“ + Obnovit; na Přehledu lze vidět 0 HP + stále „Pokračovat“ |
| 17 | Deník / obnovení | **VERIFIED** | `08-journal.png` filtry + zápisy; reload drží postavu/session |

---

## 3. Skutečný vzhled (screenshoty)

Spuštěno bezpečně: API `:8000` + Vite `:5173`, temp DB, žádný zásah do produkčních dat.

| Obrazovka | Soubor | Stav |
|-----------|--------|------|
| Overview | `01-overview.png` | OK |
| Adventure / combat | `02-adventure-explore.png`, `03-…`, `04-combat.png` | OK (aktivní Goblin scout) |
| Character | `05-character.png` | OK |
| Map | `06-map.png` | OK (pod **Více**) |
| Quests | `07-quests.png` | OK |
| Journal | `08-journal.png` | OK |
| More / Settings | `09-more-settings.png`, `09b-settings.png` | OK |
| Defeat | `10-defeat-modal.png`, `10b-…` | OK na tabu Hra |

Bottom nav ve skutečnosti: **Přehled · Hra · Postava · Více**. Mapa / Quests / Deník / Nastavení jsou **vnořené pod Více** (ne samostatné taby).

---

## 4. Porovnání s původní vizí

| Otázka | Odpověď podle kódu + UI |
|--------|-------------------------|
| Mobilní RPG, nebo chatbot s UI? | **Hybrid:** RPG shell + combat deck + mapa/questy; mimo boj stále free-text composer + čipy. |
| Veden světem a úkoly? | **Ano na hubu** (hlavní úkol od startu); ve světě spíš **čipy a přesné anglické intent fráze**. |
| Mapa srozumitelná? | **Ano lokálně** (aktuální uzel + další + zámek). Celá kapitola najednou ne. |
| 4 třídy s identitou? | **V enginu ano** (L2 features); hráč Fighter vidí Druhý dech. Ostatní třídy v této session neověřeny vizuálně. |
| Boj zajímavý? | **Deck je víc než spam Útok** (pohyb, obrana, class akce). Typický tah ale stále Útok. |
| Průzkum smysluplný? | **Částečně** — discoveries/flagy; často EN systémový výstup + d6. |
| Levelování přirozené? | **Ano v kapitole** (combat/quest XP → L3 cap). |
| Česká narace? | **UI CS silné; engine eventy často EN**; narrace CS při `narration_language=cs` (Lite fallback). |
| Inventář intuitivní? | **Základ ano**; vybavení/EN názvy a equipped flagy matoucí. |
| První session bez dev pomoci? | **Hub ano; volný text ne.** Hráč musí stisknout „Cesta do Potopené chodby“, ne „jdi na trh“. |
| Katalog / kosmetika? | Invite bez odměn; Tools/Campaign hub; část reference SRD; Pro tier off; billboardy ne. |

**Rozpory dokumentů (nevybíráme hezčí verzi):**

- `PROJECT_BRAIN.md` stále „Sprint 16 / HEAD 50a8890“ vs skutečný `38aa768` + Sprint 37 docs.
- `README.md` Misty Step „ukončí střet“ vs `SPELLCASTING_CONTRACT` / aktuální spell kód (teleport, combat neukončí) — **kontrakt+kód ≠ README**.
- `SPRINT_37_CLOSED_BETA_READINESS.md` střídá PARTIAL/CLOSED pro Bell Warden UI podle podsekce — **aktuální harness checkpoint: BW UI OPEN**.

---

## 5. E2E G-19 / `bell-warden-ui.spec.ts` — co dokazuje

**Spec** (`bell-warden-ui.spec.ts`): po helperu jen  
`chapter_one_complete === true` a `in_combat` falsy.

**Helper** `completeBellWardenBossViaUI` navíc:

| Assertion | Co opravdu měří | Co nedokazuje |
|-----------|-----------------|---------------|
| Quest+Vault před bosem | `completeBellQuestViaEngine` + `completeVaultDescentViaEngine` | Hráčský UI průchod questem/vaultem |
| Boss start chip | UI chip „Face the Bell Warden…“ | — |
| `chapter_one_complete` | Flag po smyčce | — |
| `!in_combat` | Stav po flagu | — |
| `sawDamage` | `true` i při **pouhém kliknutí Útok** (ř. ~973), nejen při poklesu HP bosse | Skutečné poškození bosse / změnu HP |
| gold/xp `>=` before | Nekleslo | Přesné odměny |
| Journal victory regex | Text v adventure logu | Kvalitu narace |
| Reload + flag/gold | Persistence | Defeat→continue bez API |
| Soft-lock / fall | API `end turn`, `reviveIfFallen`, engine stabilize/travel | Čistě UI recovery |

**Stav běhu:** po Sprint 37.4 harness checkpoint zůstává **Bell Warden UI combat-loop OPEN** (timeout). Assertiony výše tedy **existují v kódu, ale nejsou aktuálně zeleným důkazem**.

---

## A–H Výsledek

### A. Co hráč dnes dostane
Český Telegram Mini App hub: postava Fighter v Šeptajícím sklepě, hlavní úkol o chrámovém zvonu, kredity Lite 100, vstup do Hry s čipy/composerem, při explore souboj s combat deckem, Postava se staty/inventářem, pod Více mapa/questy/deník/nastavení, při pádu obrazovka Obnovit hrdinu.

### B. Co je skutečně funkční
Auth, character create (engine rules), overview+quest framing, adventure stream, explore discoveries, location graph + gated vault, combat deck, class akce (aspoň Fighter), journal filtry, defeat revive na Hra, persistence po reloadu.

### C. Co je částečné / kosmetické
Free-text cestování/NPC; EN engine hlášky; mapa/questy schované pod Více; equipped flag vs UI; invite bez reward; Tools/campaign depth; BW UI E2E; staging/Telegram device QA; Normal/Pro narrace.

### D. Odchylka od vize
Vize „vést hráče světem“ je silná na hubu, slabá ve free-text layeru. Boj je UI-RPG, průzkum pořád blízko chatovacímu intent parseru. Dokumentace (Brain/README/Sprint 37) předbíhá nebo si protiřečí vůči pracovnímu stromu a zelenosti E2E.

### E. Pět největších herních problémů
1. **Volný text často lže** — špatná destinace / NPC mimo lokaci → anglické odmítnutí.  
2. **CS UI + EN engine** na kritické cestě.  
3. **Mapa/questy pod Více** — snadné minout oproti hub CTA.  
4. **Tvrdý early combat / revive** (session na 1 HP, Přehled s 0 HP + Pokračovat).  
5. **Finále kapitoly neověřené zeleným UI E2E** — hráčský důkaz Bell Wardena chybí.

### F. Hotové — nevracet se
4-tab shell; Telegram auth; Character Creation V2 struktura; chapter-one location graph + vault gate; combat deck layout; overview quest card; journal + defeat revive screen; Lite offline narrace pipeline.

### G. Příští produktový sprint (max 5)
1. **First-session chip path** — sklep → chodba → svatyně/Caldus bez nutnosti správného EN free-textu.  
2. **Hráčsky viditelné CS systémové hlášky** na travel/NPC/combat no-op.  
3. **Travel z Hry na 1 tap** (chip/mapa) pro první skok.  
4. **Defeat recovery srozumitelný i z Přehledu** (ne 0 HP + „Pokračovat“ bez revive).  
5. **Dokázat finále kapitoly hratelně** (Bell Warden) bez API grind — produktový proof, ne nový obsah.

### H. Vědomě odložit
Nové questy/kouzla/třídy; Pro/OpenRouter; real money; multiplayer; kosmetický polish/billboardy; Misty README sync jako samostatný doc sprint; optional crypt/bandit rozšíření; staging deploy až po first-session srozumitelnosti.

---

*Žádné herní opravy, refaktory, nové E2E ani commity v tomto auditu.*

# Telegram Mini App — telefonní QA (Etapa 6)

Otestuj na **Android** a **iOS** v oficiálním Telegramu (ne jen prohlížeč).

**Closed Alpha RC baseline (2026-12-06):** `origin/main` = `ba247ab` (PR #52 merge). Merge CI green [#47679217900](https://github.com/RadaCz/DoupeDraka/actions/runs/47679217900).  
**Railway runtime SHA:** **NOT VERIFIED** — before phone QA, record the SHA Railway is actually serving; do not assume it equals `ba247ab`.  
**Canonical RC smoke:** also [`CLOSED_ALPHA_PLAYTEST_NOTES.md`](CLOSED_ALPHA_PLAYTEST_NOTES.md) (W1–W11).  
**Friends invite (CS+EN short):** [`FRIENDS_PLAYTEST_GUIDE.md`](FRIENDS_PLAYTEST_GUIDE.md).  
**Checklist V1 (obrazovky 1–11):** [`docs/PHYSICAL_TELEGRAM_QA_V1.md`](PHYSICAL_TELEGRAM_QA_V1.md).  
**Checklist V2 (UX POLISH V1 + 15–20 min scénář):** [`docs/PHYSICAL_TELEGRAM_QA_V2.md`](PHYSICAL_TELEGRAM_QA_V2.md).  
**Stav tohoto dokumentu:** šablona pro reálný playtest — sloupce níže jsou **prázdné**, dokud tester nevyplní výsledek na zařízení. Playwright ≠ Telegram WebView.

**Lokální UX sprint (necommitnutý):** `--app-safe-top` = max(device, content safe area); bottom-nav aktivní stav = pilulka (`::after` jen v `polish/layout.css`); redundantní search nadpis v Play deníku skrytý, pokud akce opakuje lokaci.

## Před testem

- Bot má nastavené `MINI_APP_URL` a Web App tlačítko v BotFather.
- API běží s platným `BOT_TOKEN` (po rotaci).
- Facilitátor: výchozí **Lite** pro closed beta; **Normal** jen pokud je nakonfigurovaný placený LLM provider (viz `tests/test_billing_contract.py`).
- Pro testy Normal s kredity: facilitator `POST /economy/topup` s `X-Admin-Token` (`ADMIN_API_KEY`) — ne pro hráče, jen pro přípravu účtu.
- Screenshoty u bugů: čas, platforma (Android/iOS), `git rev-parse --short HEAD`.

## Platformy (hodnotit zvlášť)

| Platforma | Stav | Tester | Datum | Build (short SHA) | Poznámka |
|-----------|------|--------|-------|-------------------|----------|
| Android | **NOT TESTED** | | | | |
| iOS | **NOT TESTED** | | | | |

Jeden úspěšný běh na Androidu **ne** znamená PASS na iOS.

## Scénáře — společná miniapka

| # | Scénář | Očekávání | Android | iOS |
|---|--------|-----------|---------|-----|
| 1 | `/start` → Otevřít DoupeDraka | Mini App se načte, Telegram theme, `WebApp.ready()` | | |
| 2 | Vytvoření postavy | Wizard dokončí, uloží se aktivní postava | | |
| 3 | Tah + MainButton | MainButton jednou odešle; po chybě retry se stejným idempotency klíčem (`pendingTurn`) | | |
| 5 | Klávesnice | Input nezakrývá composer; safe-area OK (`viewport-fit=cover`) | | |
| 6 | CS jazyk | Chips a UI česky; engine řádky mohou být EN | | |
| 7 | Mapa / quest | 9 uzlů (6 hlavních + 3 vedlejší); vault hint → Caldus po zvonu | | |
| 8 | Fallen + revive | 409 fallen, revive obnoví hru | | |
| 9 | Inventář → Equip / lektvar | Character → inventář → Equip nebo Use potion; stav po reload | | |
| 10 | Deník po tahu | Akce / vyprávění / mechanika vizuálně oddělené (P3 journal) | | |
| 11 | Boj | Banner „Tvůj tah“; HP nepřítele; ⚡ ≠ mana kouzel | | |

Vyplňuj **PASS** / **FAIL** / **BLOCKED** / **NOT TESTED** — nikoli předem.

## Scénáře — Lite vs Normal a SSE (povinné na telefonu)

Backend refund při přerušení placené narace je pokryt testem `tests/test_stream_cancellation.py` (simulace `CancelledError`). **To není náhrada** za chování Telegram WebView.

| # | Scénář | Očekávání | Android | iOS |
|---|--------|-----------|---------|-----|
| N1 | **Normal** + dostupný provider | Tier Normal v Settings, tah dokončí, `narration_status` narrated, ⚡ klesne podle tieru | | |
| N2 | **Normal** bez dostupného providera | Efektivní tier downshift (offline/fallback), žádná „tichá“ ztráta tahu | | |
| N3 | Přerušení streamu během generování | Tah v deníku zachován; u Normal refund ⚡ pokud narace nedokončena (backend); UI recovery / refresh | | |
| N4 | Znovuotevření Mini App po přerušení | Pending turn hint; retry se stejným klíčem; žádný dvojitý commit | | |
| N5 | Kontrola idempotence | Stejná akce po recovery neprovede mechaniku dvakrát | | |
| N6 | Konečný zůstatek ⚡ | Shodný s headerem a Settings po N1–N5 | | |

Scénář **4** (zavření během SSE) v původní tabulce = kombinace **N3–N6** — vyhodnoť explicitně na obou platformách.

### N3–N6 — přesný postup na telefonu (owner / facilitator)

Předpoklad: postava už existuje, jsi na záložce **Hra / Adventure**, kompozer viditelný. Zapiš **short SHA** z Railway (viz výše) do tabulky platforem.

| Scénář | Kroky (Android / iOS stejné, kromě gest) | PASS když |
|--------|-------------------------------------------|-----------|
| **N3** Přerušení streamu | 1) V **Settings** přepni na **Normal** jen pokud máš placený provider (jinak Lite a zapiš SKIP Normal). 2) Odešli akci s delší narací (např. průzkum v marketu). 3) **Během** „odesílám / narrating“ zavři Mini App (swipe dolů / back) **nebo** vypni obrazovku 5 s. 4) Otevři bota znovu → **Pokračovat v dobrodružství**. | Deník obsahuje výsledek tahu nebo viditelná recovery (zkusit znovu); u Normal klesne ⚡ jen pokud narace doběhla; žádná „ztracená“ akce bez stopy |
| **N4** Znovuotevření po kill | 1) V **Hře** poznamenej lokaci + poslední beat v deníku + HP z hlavičky. 2) **Úplně ukonči Telegram** (force-stop Android / swipe-away iOS multitasking). 3) Otevři Telegram → bot → Mini App. 4) **Pokračovat** nebo záložka Hra. | Stejná postava, stejná lokace, stejné HP/inventář; deník beze ztráty beatů |
| **N5** Idempotence | 1) Vyvolej recovery (N3 nebo vypni síť u 1. pokusu o akci). 2) Klepni **Zkusit znovu** / odešli **stejný** text akce znovu. 3) Sleduj HP, XP, gold, inventář, quest flags. | Mechanika se **neaplikuje dvakrát** (stejné HP po retry, žádný druhý loot) |
| **N6** ⚡ po N1–N5 | Settings → zbývající kredity vs header ⚡ po všech předchozích scénářích | Shoda header = Settings; žádný „tichý“ propad |

**W7 (CLOSED_ALPHA):** zkrácená varianta N4 — zavři Mini App bez force-stopu Telegramu, otevři znovu, ověř lokaci.

**W9 (CLOSED_ALPHA):** po odemknutí vault / u zvonu zopakuj N4 — `chapter_one_complete` a gold zůstanou.

### Co Playwright **nemůže** dokázat (ruční gate zůstává)

- Skutečný Telegram `initData` podpis a WebView lifecycle (gesta, safe-area od OS, klávesnice nad kompozerem).
- Force-stop Telegramu, background kill zařízení, iOS vs Android rozdíly v `sessionStorage` při OOM.
- Normal SSE přes produkční provider + refund ⚡ v reálné síti (backend: `tests/test_stream_cancellation.py` jen simulace).
- Haptika / MainButton / BackButton chování mimo mock.

### Co Playwright **pokrývá** (mock Telegram + API; **≠ WebView**)

| Test / oblast | Soubor | Ověřuje |
|---------------|--------|---------|
| Reload + resume cellar | `e2e/alpha-chapter-ui-stage-cellar.spec.ts` | Lokace + quest flag po `page.reload()` |
| Mid-chapter reload → market | `e2e/chapter-one-complete-ui-helpers.ts` | `vault_unlocked` stav, journal IDs, travel |
| Idempotency + retry UI | `e2e/playtest-4-action-retry.spec.ts` | Stejný `idempotency-key` po chybě streamu |
| Kill simulace + pending | `e2e/telegram-webview-resume.spec.ts` | `about:blank` → návrat; `sessionStorage` pending; fresh context + Telegram user |
| Vitest | `pendingTurn.test.ts`, `telegramWebApp.test.ts` | Klíče, MainButton mock |

## Automatické vs ruční důkazy

| Oblast | AUTO (CI/lokálně) | CODE | PHONE |
|--------|-------------------|------|-------|
| Telegram `initData` HMAC | `tests/test_telegram_auth.py` | `app/auth/telegram.py` | 1 |
| Idempotency / pending | Vitest `pendingTurn.test.ts` | `frontend/src/pendingTurn.ts` | 3, N4–N5 |
| Journal merge P3 | Vitest `journalFormat.test.ts` | `journalFormat.ts` | 10 |
| Lite/Normal billing | `test_billing_contract.py` | `app/narrator.py`, gateway | N1–N2 |
| SSE cancel + refund | `test_stream_cancellation.py` | `app/api.py` `reconcile_narrator_billing` | N3–N6 |
| WebView kill / resume (mock) | `e2e/telegram-webview-resume.spec.ts` | `pendingTurn.ts`, `App.tsx` bootstrap | N4–N5 (částečně) |
| MainButton / Back | Vitest `telegramWebApp.test.ts` | `telegramWebApp.ts` | 3, navigace |

- Funkční E2E: `npm run test:e2e` (syntetické `initData`, ne Telegram).
- Postgres migrace v005: v CI jobu `backend-postgres` (lokálně jen s `PYTEST_DATABASE_URL`).

## Poznámky

- Closed beta: výchozí **Lite**; **Pro** blokováno v economy.
- Nová postava při `cs` UI dostane `narration_language=cs` (lze změnit v Settings).
- ⚡ = **kredity vypravěče**, ne mana kouzel ani pay-to-win.

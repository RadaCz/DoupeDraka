# Doupě Draka

Telegram Mini App, solo RPG. The engine resolves the turn. The narrator only describes it.

**Design** (vision, scope, content, development order): [`design/GDD.md`](design/GDD.md).  
**Live tip and CI:** [`docs/NIGHTLY_DEVELOPMENT_STATE.md`](docs/NIGHTLY_DEVELOPMENT_STATE.md). **Queue + vocabulary:** [`docs/MERGED_WORK_QUEUE.md`](docs/MERGED_WORK_QUEUE.md), [`docs/TERMINOLOGY_GLOSSARY.md`](docs/TERMINOLOGY_GLOSSARY.md), [`docs/NORTH_STAR.md`](docs/NORTH_STAR.md).  
**Where to look:** [`PROJECT_BRAIN.md`](PROJECT_BRAIN.md).

This file is how to run and build. It is not the spell list and not the product order. Modeled spells are whatever `app/engine/spells.py` actually resolves.

**Branch:** `main` is the stable line (human merge). Agent work is `agent/nightly-development`.

## Interface languages

English by default. **Settings → Language** switches to Czech with diacritics and stores the choice in this browser. Engine ids and some journal mechanic lines stay English. Narration language follows the character.

## Narration billing

**Lite** uses the offline narrator and costs 0. **Normal** debits 1.0 ⚡ only when a paid external narration is delivered. New accounts start at 100.0 ⚡. Spell slots are not Adventure Mana. Pro is off. No payment gateway is connected. Terms: [`CANONICAL.md`](CANONICAL.md) §2.

## Lokální spuštění

### Chapter One v prohlížeči (doporučeno pro hraní)

Jeden příkaz spustí API, Mini App a otevře hru v prohlížeči — **Telegram není potřeba**
(registrace přes uživatelské jméno a heslo na přihlašovací obrazovce). Postup: vytvoř
účet → vytvoř postavu (čtyři hratelné rasy a čtyři třídy) → projdi Kapitolu 1 až k
souboji s Bell Wardenem. Uložený postup je v `data/local-chapter-one.db`.

```powershell
cd DoupeDraka
# první spuštění: .venv + python -m pip install --require-hashes -r requirements.lock, pak ve frontend: npm ci
.\tools\play-chapter-one-local.bat
# nebo: npm run play:chapter-one   (ze složky frontend)
```

### Nejrychlejší hra bez instalace

Python 3.11+ stačí pro malou lokální textovou ukázku:

```powershell
cd DoupeDraka
python -m app.play
```

Vytvoří se nabídka hotových hrdinů (tank, skirmisher, support, healer) nebo
vlastní postava, poté volba obtížnosti. Hraje se příkazy `attack`, `cast`,
`flee`, `rest`, `travel to <connected location>` a `/sheet`, `/spells`, `/bestiary`,
`/tools`, `/settings`.
`cast <spell> [at target]` sesílá dostupná modelovaná kouzla; nepodporované efekty
slot nespotřebují. `/sheet` zobrazuje kouzla a sloty.
Každý tah, který nic nezměnil, je zdarma.
Příkaz `/quit` hru ukončí.

### API, bot a Mini App

Pro tento plný vývojový režim jsou nutné Python 3.12 a Node.js 24.24.0 (LTS, npm 11.21.3).
Před `npm ci`, spuštěním aplikace, testy nebo buildem aktivujte verze z `.nvmrc` (například `nvm use 24.24.0`). Frontendové příkazy pro vývoj, testy, typecheck a build odmítnou jiný Node/npm ještě před spuštěním.

```powershell
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
python -m venv .venv
.\\.venv\\Scripts\\Activate.ps1
python -m pip install --require-hashes -r requirements.lock
python -m uvicorn app.api:app --reload
```

API poběží na `http://127.0.0.1:8000/docs`.

Mini App ověřuje uživatele přes Telegram `initData` a vyžaduje nastavený
`BOT_TOKEN`. Přímé API účty nadále používají registrační a přihlašovací endpointy
uvedené níže.

**Ověření:** Pro přístup k API potřebujete token. Vytvořte účet přes `POST /auth/register` s tělesem `{"username":"...","password":"..."}` a přihlaste se přes `POST /auth/login` se stejným datem. Oba endpointy vrátí token, který použijte v hlavičce `Authorization: Bearer <token>`.

Pro bota doplňte `BOT_TOKEN` a `BOT_API_TOKEN` (token pro bota, který získáte po registraci a přihlášení) a spusťte `python -m app.bot`.

### Browser end-to-end tests

The Playwright suite starts an isolated FastAPI server with a temporary SQLite
database and a Vite frontend. It uses synthetic, correctly signed Telegram
`initData`; no real bot token or Telegram account is needed.

```powershell
cd DoupeDraka/frontend
npm ci
npx playwright install chromium
npm run test:e2e
```

The tests cover the outside-Telegram auth gate and a full browser journey:
Telegram sign-in, custom character creation, a real engine action and journal
restoration after reload. The E2E API uses port 8001 and Vite uses 5174 so the
usual local development ports remain untouched. Its runner removes the isolated
temporary database after both test servers have shut down.

### Ověření backendu

```powershell
cd DoupeDraka
python -m pytest -q
```

Which SHA is green is in [`docs/NIGHTLY_DEVELOPMENT_STATE.md`](docs/NIGHTLY_DEVELOPMENT_STATE.md). Do not treat an old baseline commit in this file as the current tip. Deploy notes: [`docs/DEPLOYMENT.md`](docs/DEPLOYMENT.md).

### Volitelný LLM chain (vývoj / budoucí DM)

V closed beta Mini App používá **Lite** vždy vestavěný offline vypravěč. **Normal** volá jen
nakonfigurované **externí** API (NVIDIA NIM, Groq, Cerebras, …) — ne lokální Ollama.

Ollama zůstává v řetězci `narration_gateway_for` pro testy a budoucí serverové nasazení; po
nastavení `LLM_PROVIDER=ollama` v `.env` ji lze použít mimo placený Normal tier. Pokud žádný
provider neodpoví, hra nespadne: engine výsledek zůstane a prose doplní offline vypravěč.

**Databázové migrace:** Po aktualizaci modelu stačí spustit `alembic upgrade head`. Pro vytvoření nové migrace použijte `alembic revision --autogenerate -m "Popis"`.

Pro PostgreSQL nastavte `DATABASE_URL` ve tvaru
`postgresql+asyncpg://user:password@host:5432/database` a spusťte
`alembic upgrade head` se stejnou proměnnou prostředí před spuštěním API.
Databázový soubor ani databázové přihlašovací údaje nejsou součástí image.

V druhém PowerShellu spusťte Mini App:

```powershell
cd DoupeDraka/frontend
npm ci
npm run dev
```

Vite proxy předává `/api/*` backendu na stejném počítači, takže nedochází ke
konfliktu adresy `localhost` při otevření aplikace v telefonu.

**Náhled na tomto počítači:** otevři `http://localhost:5173` (nebo spusť
`tools/play-chapter-one-local.bat`). Mimo Telegram Mini App použij **Create account**
na přihlašovací obrazovce; Telegram můžeš propojit později v nastavení. Lokální
SQLite a API běží bez Dockeru/PostgreSQL.

**Hraní v Telegramu (odpovídá pohledu hráče):**

1. Do kořenového `.env` vlož platný `BOT_TOKEN` od BotFather a spusť API výše.
   Token nikomu neposílej a nevkládej ho do URL.
2. Spusť `npm run dev` ve `frontend` a nech oba procesy běžet.
3. V dalším PowerShellu spusť ngrok na frontend: `ngrok http 5173`. Zkopíruj
   přidělenou HTTPS adresu; její hostname bude například
   `abc123.ngrok-free.dev`.
4. V `frontend` uprav lokální soubor **`.env`**, nikoli `.env.example`.
   `.env.example` je pouze šablona a Vite ji nenačítá. Do `.env` nastav
   `NGROK_HOST=abc123.ngrok-free.dev` — pouze hostname, bez `https://` a bez
   koncového lomítka. Restartuj Vite, aby načetl povolený hostname.
5. V BotFather nastav tlačítko Mini App (např. `/setmenubutton`) na HTTPS adresu
   pro svého bota. V Telegramu otevři chat s botem a stiskni tlačítko — obyčejné
   otevření URL v prohlížeči `initData` neposkytne.
6. Backend ověří Telegram `initData` pomocí `BOT_TOKEN`; přes stejnou HTTPS adresu
   se API požadavky bezpečně proxyují zpět na lokální server.

Tímto zveřejníš svůj vývojový frontend přes tunel. Používej dočasnou adresu jen
pro vlastní testování, nesdílej ji a po hraní tunel ukonči. Hráč po přihlášení
vytvoří postavu a po obnovení Mini App se aktivní postava obnoví.

## Docker

```powershell
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
# Doplňte BOT_TOKEN a BOT_API_TOKEN; databáze zůstává mimo image.
docker compose up --build
```

API: http://localhost:8000
Frontend: http://localhost:5173

## Railway (jedna služba)

Produkční image z kořenového `Dockerfile` buildí Mini App i API v jednom kontejneru.
Při startu proběhne `alembic upgrade head` a pak `uvicorn` na `0.0.0.0:${PORT}`.
Kořenová URL (`GET /`) servíruje statický frontend; API zůstává na stejných cestách
(`/health`, `/auth/telegram`, …). Klienti s prefixem `/api` (Vite dev proxy) fungují díky
přepisu cesty v middleware.

**Proměnné prostředí (typické):**

| Proměnná | Poznámka |
|----------|----------|
| `DATABASE_URL` | Railway Postgres často `postgres://…` — aplikace převede na `postgresql+asyncpg://…` |
| `PORT` | Nastavuje Railway; výchozí `8000` lokálně |
| `DB_BOOTSTRAP` | V produkci `none` (schéma jen přes Alembic) |
| `BOT_TOKEN` | Ověření Telegram `initData` v Mini App |
| `LLM_PROVIDER`, API klíče | Volitelné; výchozí offline vypravěč |

Ověření po nasazení: `GET /health` (JSON), `GET /` (HTML Mini App), `GET /docs` (OpenAPI).

Projekt má **Railway** deployment napojený na GitHub (`main`). Aktuální běžící commit na
Railway v tomto repozitáři **neověřujeme** — potvrď v Railway dashboardu. Playwright E2E a
lokální vývoj nevyžadují fyzické Telegram QA; WebView na telefonu je samostatná kontrola
(viz [`docs/REPO_STATUS_CURRENT.md`](docs/REPO_STATUS_CURRENT.md)).

## Production Deployment

Full stack (PostgreSQL 16, API, static frontend, Telegram bot) with persistent DB
storage on the named volume `pgdata`:

```powershell
Copy-Item .env.docker.example .env.docker
# Edit .env.docker: POSTGRES_PASSWORD, DATABASE_URL (same password), BOT_TOKEN, LLM keys
docker compose --env-file .env.docker run --rm api alembic upgrade head
docker compose --env-file .env.docker up -d --build
```

- **Liveness:** `GET http://localhost:8000/health` (returns **503** with
  `{"status":"unhealthy","db":"disconnected"}` if the database is down).
- **Readiness:** `GET http://localhost:8000/ready` after migrations.
- Local SQLite without Postgres: see `docker-compose.override.yml.example`.

Details: [docs/DEPLOYMENT.md](./docs/DEPLOYMENT.md).

## Architektura

`app/engine/` nikdy nevolá LLM. Orchestrátor nejprve vyhodnotí a uloží tah a až
poté předá neměnný kontext narátorovi. Model tak nemůže měnit herní stav.

### Placená měna vs. spell pool

Kouzla používají pravidlové sloty postavy (`spell_slots`), nikoli
`CharacterState.mana`. Placené tahy se odečítají z `users.energy_tenths` (celé
desetiny, žádné floaty) a každý pohyb se zapisuje do tabulky `energy_transactions`.
Adventure Mana, spell sloty a historická mana postavy jsou oddělené zdroje.

### Doplňování many

`POST /economy/topup` je záměrně zamčené na `ADMIN_TOKEN`. Bez nastaveného tokenu
vrátí 403. Reálné platební brány (YooMoney, Telegram Stars) tu nejsou zapojené:
zapnutí peněz je rozhodnutí při nasazení, ne výchozí stav kódu.

### Nové endpointy

- `GET /characters` — postavy přihlášeného uživatele (nejnověji změněné první)
- `POST /characters/{id}/actions/stream` — provede a uloží tah, poté posílá naraci jako SSE
- `GET /characters/presets`, `POST /characters/presets/{key}` — hotoví hrdinové
- `PATCH /characters/{id}/settings` — obtížnost, tón, humor, délka prózy
- `GET /reference`, `GET /reference/spells` — tooltipy, feat/background a knihovna kouzel
- `POST /tools/combat-calculator` — obtížnost střetu podle 5e
- `GET /economy`, `POST /economy/topup` — zůstatek, tiery, balíčky

Na tierech Normal a Pro dostane hráč bez dostatku Adventure Many při změněném tahu
**402 Payment Required**; Lite je zdarma.

## Licence a atribuce

Katalog pravidel používá materiál ze SRD 5.1 pod licencí CC BY 4.0. Kouzla,
feat Grappler a další SRD backgroundy mimo šest MVP vycházejí z oficiálního SRD jako reference;
API nabízí stručný text kouzel a další katalogová metadata.

This work includes material taken from the System Reference Document 5.1 (“SRD 5.1”) by Wizards of the Coast LLC and available at https://dnd.wizards.com/resources/systems-reference-document. The SRD 5.1 is licensed under the Creative Commons Attribution 4.0 International License available at https://creativecommons.org/licenses/by/4.0/legalcode.

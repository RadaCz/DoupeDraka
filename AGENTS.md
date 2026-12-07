# AGENTS.md — Doupě Draka

Canonical rules for any coding agent (local or Cursor Cloud).

**Orientation (≈10 min):** `docs/DOC_TRUTH_MAP.md` → `docs/CORE_LOOP.md` → `docs/NIGHTLY_DEVELOPMENT_STATE.md`.  
Past milestones → `docs/HISTORY_INDEX.md` or `git log` / a concrete commit — **not** every `docs/SPRINT_*`.  
Product snapshot: `docs/REPO_STATUS_CURRENT.md` + nightly handoff under `docs/NIGHTLY_*`.  
**Code + CI + STATE beat every other markdown.**

## Produktový cíl

Doupě Draka je plnohodnotná sólo RPG hra v Telegram Mini App, ne chatbot s několika tlačítky.

Hráč musí moci:

- číst atmosférickou a kontextovou scénu
- jednat vlastními slovy v češtině i angličtině
- mluvit s NPC, prozkoumávat objekty, řešit překážky, bojovat a cestovat
- vidět skutečné výsledky svých akcí
- pokračovat po reloadu
- dokončit dobrodružství a vidět následky svých rozhodnutí

## Neměnné architektonické zásady

1. Engine je jedinou autoritou mechaniky.
2. AI/DM nesmí samostatně měnit HP, XP, inventory, questy, hody, DC, dosah ani svět.
3. Interpretace hráčského záměru musí vést k existujícím engine resolverům.
4. Nejasný záměr musí vést ke smysluplnému upřesnění, ne k náhodné akci.
5. Action Outcome, EventRecord, uložený stav, journal a další scéna musí být konzistentní.
6. Rejected/clarification akce nesmí způsobit nechtěnou mutaci stavu.
7. Lite režim musí zůstat dostupný a bezplatný.
8. Normal placená narrace a její současný billing kontrakt musí zůstat zachované.
9. Nepřidávat druhou paralelní vrstvu paměti, pravidel ani action engine.
10. Neimplementovat existující mechaniky znovu.

Open Intent pipeline (reuse only):

```text
player text → StructuredActionProposal → ScenePackage validation
  → existing engine resolver → Action Outcome + persisted state
  → narrator describes only
```

Canonical modules: `app/director/*`, `app/engine/service.py`, specialized handlers (`cellar_passage`, `npc_interactions`, `quests`, `skill_challenges`, …). Do **not** invent a parallel `OpenActionEngine`.

## Pravidla práce

- Před úpravou nejprve zjisti skutečný stav implementace (kód + testy + `docs/REPO_STATUS_CURRENT.md` + `docs/NIGHTLY_DEVELOPMENT_STATE.md`).
- Používej existující architekturu a existující resolvery.
- Pracuj po malých vertikálních řezech.
- Každá změna musí mít konkrétní hráčský přínos.
- Preferuj několik hodnotných testů před nafukováním počtu testů.
- U UI změn ověř reálný browser flow a mobilní šířky (320–430 px).
- U každé UI změny **povinně otevři a prohlédni** obrázky v `docs/product-reality-check-screenshots/` a relevantní podsložku `docs/pr-screenshots/` (+ fantasy target JPG) — viz `docs/DOC_TRUTH_MAP.md`. Cesta v markdownu nestačí.
- Nikdy nevydávej Playwright za skutečný Telegram WebView.
- Neprováděj dokumentační sprint bez návaznosti na skutečnou změnu produktu.
- Po souvislém řezu pokračuj hned dalším. Na CI mezi řezy nečekej. Červené CI zastaví jen ten řez, ne celou linii.

## Git a CI (nightly / cloud)

- Stabilní základ: `main` (žádný agentní commit ani force-push na `main`).
- Vývojová větev: `agent/nightly-development` only.
- Po každém souvislém řezu na `agent/nightly-development` hned další řez. Na CI mezi řezy nečekej, mezi řezy se neptej a relaci neukončuj. Červené CI pozastaví jen ten řez (oprava, max 2), ne celou linii. Konec jen když je Chapter One handoff hotový, nebo blocker nejde obejít. Owner dává nápady; agent třídí. Scéna → wiring → jeden test. Hratelná kapitola je jediná linie. Žádný denní cron.
- Jen **jeden** aktivní agentní běh; ignoruj starší CI, `main` a cizí workflow.
- **Single-writer limit:** Only one worker may edit or commit on branch `agent/nightly-development` at a time. Any other agent must stop and report rather than touch the same files. No agent may start a new parallel stream without the owner explicitly asking. Section: `docs/NIGHTLY_DEVELOPMENT_STATE.md` § Single-writer limit.
- Neopakuj stejnou práci na SHA, které už je ověřeně zelené.
- Žádné prázdné commity jen kvůli retriggeru CI.
- Jeden reviewable úkol = jeden commit; CI fix = samostatný commit.
- Push na vývojovou větev. Další řez začíná hned; CI téhož SHA běží na pozadí.
- Maximálně 2 opravné iterace na jedno CI selhání; pak stop + report.
- **Nikdy** automaticky neslučuj do `main`. **Nikdy** nenasazuj produkci.
- Kvalita: testy ≠ kvalita hry; zelené CI ≠ acceptance; API ≠ Mini App playpass; Playwright ≠ Telegram WebView; docs ≠ produkt.
- Playwright ≠ Telegram WebView; fyzické QA zůstává manuální gate.

### Kanonické produktové pořadí (po zeleném tipu)

**Coding agents — sole lead:** the six-item order in `design/chapter-1-requirements.md` (inventory crafting → Chapter One journey → distinct play styles → consequences and Open Intent on the existing chapter → combat → visual identity). Reuse engine/director only. The older Bandit-echo / four-class / spell-catalog / Nib queue is not the active order.

**Humans — sole lead before closed invites:** Android + iOS Telegram WebView smoke + Railway runtime SHA confirm (`docs/CLOSED_ALPHA_PLAYTEST_NOTES.md`, `docs/TELEGRAM_PHONE_QA.md`). WebView/Railway **must not** block the next coding tasks.

**Freeze (rooms/non-goals only):** STOP new locations, further Open Intent room modules, GEN-1, parallel engines — **not** class/spell/economy/inventory MVP playability on the existing Chapter One path.

**Then:** fantasy Mini App visual polish from `design/visual-reference/play-screen-fantasy-target.jpg` — **only** as Alpha-path / friends-feel blockers → Lite invites → Normal DM monetization.

Chapter One Mini App Stages A–C are **DONE** on `main` — do not re-implement the journey; only fix proven regressions.

**Already DONE (do not reopen without proven regression):** Combat ↔ exploration continuity; Bandit/altar moral aftermaths; Mara→River; Cellar/Bandit/Mara Open Intent; Corridor/Market/Crypt/Vault/River Open Intent (**STOP further rooms**); Fantasy Play/Combat/Character chrome; Alpha Stage A–C Mini App slices (verify tip CI in STATE).

Podrobnosti: `docs/DOC_TRUTH_MAP.md`, `docs/NIGHTLY_AGENT_PROMPT.md`, `docs/NIGHTLY_CLOUD_AGENT_SETUP.md`, `docs/NIGHTLY_DEVELOPMENT_BACKLOG.md`, `docs/NIGHTLY_DEVELOPMENT_STATE.md`, `docs/CLOSED_ALPHA_PLAYTEST_NOTES.md`.

## HTTP rate limits (same-change rule)

New or changed HTTP endpoints/routes must ship **in the same PR/commit** with:

1. SlowAPI registration matching the existing pattern in `app/api.py` / `app/settings.py`, **and**
2. An inventory entry in `app/rate_limit_policy.py`, **and**
3. Contract coverage in `tests/test_api_rate_limits.py`.

Incomplete vertical slices (tests without API parity, or routes without limits) are forbidden. CI gate: `tests/test_rate_limit_route_gate.py` (fails when a required route lacks a SlowAPI entry, when a new route is unclassified, or when the named contract test is missing). Intentional exemptions belong only in the narrow `RATE_LIMIT_ALLOWLIST`.

PR reviewers: use `.github/PULL_REQUEST_TEMPLATE.md` blast-radius + rate-limit checkboxes (inventory, spells, classes, telemetry, rate limits / billing / Open Intent).

## Zakázané zkratky

- Měnit produkční secrets / Railway konfiguraci z agentního běhu
- Mazat nebo přepisovat uživatelské `docs/pr-screenshots/**` mimo explicitní CI/`E2E_WRITE_PR_SCREENSHOTS`
- `git reset --hard`, `git clean`, stash jako „uklid“, force push
- Oslabovat test assertions jen kvůli zelenému CI
- Spouštět GEN-1 / nový action engine / billing settlement 37.4 bez výslovného schválení
- Shipovat nové HTTP route bez rate-limit inventory + contract test ve stejném commitu (viz výše)

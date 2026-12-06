# AGENTS.md — Doupě Draka

Canonical rules for any coding agent (local or Cursor Cloud). Product truth also lives in `docs/REPO_STATUS_CURRENT.md` and the nightly handoff files under `docs/NIGHTLY_*`.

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
- Nikdy nevydávej Playwright za skutečný Telegram WebView.
- Neprováděj dokumentační sprint bez návaznosti na skutečnou změnu produktu.
- Nepokračuj na další úkol, dokud není aktuální commit ověřený zeleným CI na **přesném SHA**.

## Git a CI (nightly / cloud)

- Stabilní základ: `main` (žádný agentní commit ani force-push na `main`).
- Vývojová větev: `agent/nightly-development` only.
- Autonomní běh je **CI-event-driven** (dokončení workflow CI na `agent/nightly-development`): při FAILURE jen oprava; při SUCCESS **přesného tip SHA** jeden produktový úkol → push → **stop**. Žádný denní cron / čekání na 02:00.
- Jen **jeden** aktivní agentní běh; ignoruj starší CI, `main` a cizí workflow.
- Neopakuj stejnou práci na SHA, které už je ověřeně zelené.
- Žádné prázdné commity jen kvůli retriggeru CI.
- Jeden reviewable úkol = jeden commit; CI fix = samostatný commit.
- Push na vývojovou větev; další běh spouští až zelené/červené CI **stejného** `head_sha`.
- Maximálně 2 opravné iterace na jedno CI selhání; pak stop + report.
- **Nikdy** automaticky neslučuj do `main`. **Nikdy** nenasazuj produkci.
- Kvalita: testy ≠ kvalita hry; zelené CI ≠ acceptance; API ≠ Mini App playpass; Playwright ≠ Telegram WebView; docs ≠ produkt.
- Playwright ≠ Telegram WebView; fyzické QA zůstává manuální gate.

### Kanonické produktové pořadí (po zeleném tipu)

**Sole lead = Alpha 1.0.** Do not expand Open Intent into more rooms for coverage.

1. **MAIN — Alpha 1.0** — continuous Mini App Chapter One: create → Cellar → explore/talk/free-text → lasting decisions → combat → important Ch1 locations → save/reload → Bell Warden → meaningful chapter end (no API journey faking; reuse existing systems).  
2. Closed alpha playtest readiness (notes + human Telegram WebView + Railway SHA) → then Normal DM monetization (Lite free unchanged).  
3. Fantasy Mini App visual polish from `design/visual-reference/play-screen-fantasy-target.jpg` — only as blockers on the Alpha path (not a parallel room-expansion track).

**Already DONE (do not reopen without proven regression):** Combat ↔ exploration continuity; Bandit/altar moral aftermaths; Mara→River; Cellar/Bandit/Mara Open Intent; Corridor/Market/Crypt/Vault/River Open Intent (**STOP further rooms**); Fantasy Play/Combat/Character chrome; Alpha Stage A–C Mini App slices (verify tip CI in STATE).

Podrobnosti: `docs/NIGHTLY_AGENT_PROMPT.md`, `docs/NIGHTLY_CLOUD_AGENT_SETUP.md`, `docs/NIGHTLY_DEVELOPMENT_BACKLOG.md`, `docs/NIGHTLY_DEVELOPMENT_STATE.md`, `docs/CLOSED_ALPHA_PLAYTEST_NOTES.md`.

## Zakázané zkratky

- Měnit produkční secrets / Railway konfiguraci z agentního běhu
- Mazat nebo přepisovat uživatelské `docs/pr-screenshots/**` mimo explicitní CI/`E2E_WRITE_PR_SCREENSHOTS`
- `git reset --hard`, `git clean`, stash jako „uklid“, force push
- Oslabovat test assertions jen kvůli zelenému CI
- Spouštět GEN-1 / nový action engine / billing settlement 37.4 bez výslovného schválení

# E2E (Playwright)

## Spuštění

```powershell
cd DoupeDraka/frontend
npm run test:e2e
```

`e2e/run-tests.mjs` starts an isolated FastAPI process (SQLite temp DB, port **8001**) and
Vite (port **5174**), then runs Playwright. Synthetic signed Telegram `initData` — no real bot.

## Full suite phases (current runner)

`npm run test:e2e` **without** a spec filter walks the phase list built in `run-tests.mjs`.
Read the source in two layers — **configured entries** vs **actual runner invocations**.

### Configured: 8 phase entries (before `expandCombatSavesPhases`)

The non-visual array passed into `expandCombatSavesPhases` has **8** items:

| # | Config entry |
|---|----------------|
| 1 | `chapter-journey` + `first-session.spec.ts` |
| 2 | `chapter-journey` + `chapter-one-quest.spec.ts` |
| 3 | `chapter-journey` + `fallen.spec.ts` |
| 4 | `chapter-journey` + `bell-warden-ui.spec.ts` |
| 5 | `combat-saves` (**whole project**, no `.spec.` path — expands at runtime) |
| 6 | `combat-screenshots` + `combat-units-metres-screenshots.spec.ts` |
| 7 | `combat-screenshots` + `combat-tiles-320-screenshots.spec.ts` |
| 8 | `e2e-smoke` (deduped remaining specs) |

The exported `FULL_SUITE_PHASES` constant is **already expanded** (see below).

### Executed: 11 Playwright runs (after combat-saves split)

`expandCombatSavesPhases` replaces the single `combat-saves` entry with **four** isolated
runs (each fresh API + temp DB + `E2E_RNG_SEED=27`):

1. `combat-reactions.spec.ts`
2. `ghoul-paralysis-combat.spec.ts`
3. `saving-throw-combat.spec.ts`
4. `spell-save-combat.spec.ts`

So the default full suite performs **11** sequential runner phases: **8 − 1 + 4**.

Order after expansion:

1–4. Same four `chapter-journey` dedicated specs as in the table above
5–8. The four `combat-saves` specs listed above
9. `combat-units-metres-screenshots.spec.ts`
10. `combat-tiles-320-screenshots.spec.ts`
11. `e2e-smoke`

Scoped runs (`npx playwright test path/to.spec.ts`, `--grep`, `--project=…`) execute **one**
phase only.

Visual baseline: `npm run test:e2e:visual` (`E2E_SUITE=visual`).

## Canonical helper layers (`lib/`)

Shared E2E behavior lives in `lib/` so specs do not grow a second resume or retry path:

| Layer | Module | Owns |
|-------|--------|------|
| timeouts | `lib/timeouts.ts` | Resume, nav, and pending-turn budgets |
| labels | `lib/labels.ts` | Continue / Map / Quests / composer labels |
| navigation | `lib/navigation.ts` | `clickOverviewResume`, `resumeAdventureAfterReload`, Continue→Map→Quests |
| waits | `lib/waits.ts` | Composer and game-screen idle waits |
| pending-turn | `lib/pending-turn.ts` | Stream wait + retry button label |
| mobile-layout | `lib/mobile-layout.ts` | Retry hit-testing and mobile layout asserts |

`telegram-webview-resume.spec.ts` and `playtest-4-action-retry.spec.ts` import those layers only (Telegram sign-in stays in `telegram.ts`). `chapter-one-complete-ui-helpers.ts` re-exports the resume API from `lib/navigation.ts` and must not define another copy.

## Brittle UI selectors (do not regress)

Overview resume labels **change with world state** (Continue adventure ↔ Return to the fight ↔
Continue to revive). Specs must **not** hardcode one EN/CS label or a sole
`data-action="continue-adventure"`.

Use the shared map/helpers in `lib/navigation.ts` (re-exported from `chapter-one-complete-ui-helpers.ts`):

- `OVERVIEW_RESUME_ACTION` / `OVERVIEW_RESUME_NAME` / `OVERVIEW_RESUME_OR_ENTER_NAME`
- `clickOverviewResume` / `tryClickOverviewResume` / `clickOverviewResumeOrEnter` /
  `resumeAdventureAfterReload`

Prefer `data-testid` / `data-action` / role+shared constants over raw Czech/English copy.
CI gate: `tests/test_e2e_brittle_selector_gate.py` (fails the suite if specs reintroduce the
incomplete Continue regex or sole continue-adventure action).

## Screenshot / visual specs

Specs such as `playtest-*-screenshots.spec.ts` and `combat-*-screenshots.spec.ts` (including
the two **combat-screenshots** phases in the full suite) drive **synthetic** scenarios:
isolated E2E API, mocked Telegram `initData`, and often fixture-backed or seeded state.
They write PNGs under `docs/pr-screenshots/` (and similar).

Those captures show **UI layout at capture time** in Chromium only. They are **not** physical
Telegram WebView QA on Android/iOS, and they do **not** prove production or Railway engine data
matched the screenshot scenario.

## Instalace browseru (jednou na stroji)

```powershell
cd DoupeDraka/frontend
npx playwright install chromium
```

CI (`/.github/workflows/ci.yml`, job `e2e`) caches Chromium and runs the same `npm run test:e2e`.

## Kde leží cache (Windows)

| Prostředí | Typická cesta |
|-----------|----------------|
| Běžný shell / npm | `%USERPROFILE%\AppData\Local\ms-playwright` |
| Cursor sandbox (agent) | `%LOCALAPPDATA%\Temp\cursor-sandbox-cache\<id>\playwright\` |

Pokud agent hlásí `Executable doesn't exist at ... cursor-sandbox-cache ...`, je to **izolované sandbox prostředí**, ne chyba `test:e2e`. Řešení: v tom prostředí jednou `npx playwright install chromium`, nebo spouštět E2E mimo sandbox.

Proměnná `PLAYWRIGHT_BROWSERS_PATH` může cache přesměrovat; **nemaž** ji bez důvodu.

## Konfigurace

- `e2e/playwright.config.ts` — iPhone 13 viewport, jeden worker, lokální API + Vite dev server.
- Dedicated specs and phase timeouts: `e2e/run-tests.mjs` (`DEDICATED_SPECS`, `PHASE_TIMEOUT_MS`).
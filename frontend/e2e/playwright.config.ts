import { defineConfig, devices } from '@playwright/test';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';

const frontendRoot = fileURLToPath(new URL('..', import.meta.url));
const repositoryRoot = fileURLToPath(new URL('../..', import.meta.url));
const visualOnly = process.env.E2E_SUITE === 'visual';

if (!process.env.E2E_DATABASE_DIRECTORY) {
  throw new Error('Run the E2E suite with npm run test:e2e to manage its temporary database.');
}
if (!process.env.E2E_PYTHON) {
  throw new Error('E2E_PYTHON must be set by frontend/e2e/run-tests.mjs (pinned interpreter).');
}

const databasePath = join(process.env.E2E_DATABASE_DIRECTORY, 'e2e.db').replace(/\\/g, '/');
const e2ePython = process.env.E2E_PYTHON;
// Playwright owns this process directly — no nested Node wrapper that orphans Uvicorn on Windows.
const apiCommand = process.platform === 'win32'
  ? `"${e2ePython}" -m uvicorn app.api:app --host 127.0.0.1 --port 8001`
  : `${e2ePython} -m uvicorn app.api:app --host 127.0.0.1 --port 8001`;

/** Specs with their own runner phase — must not also execute under e2e-smoke. */
const DEDICATED_SMOKE_IGNORE = [
  '**/first-session.spec.ts',
  '**/chapter-one-quest.spec.ts',
  '**/chapter-one-complete-ui.spec.ts',
  '**/bell-warden-ui.spec.ts',
  '**/fallen.spec.ts',
  '**/combat-reactions.spec.ts',
  '**/ghoul-paralysis-combat.spec.ts',
  '**/saving-throw-combat.spec.ts',
  '**/spell-save-combat.spec.ts',
  '**/combat-units-metres-screenshots.spec.ts',
  '**/combat-tiles-320-screenshots.spec.ts',
  '**/adventure-chronicle-screenshots.spec.ts',
  '**/play-fantasy-visual-slice.spec.ts',
  '**/fantasy-combat-character-visual-slice.spec.ts',
  '**/fantasy-hub-feel.spec.ts',
  '**/open-intent-cellar-ui-playpass.spec.ts',
  '**/visual-baseline.spec.ts',
];

export default defineConfig({
  testDir: '.',
  testMatch: visualOnly ? ['**/visual-baseline.spec.ts'] : undefined,
  testIgnore: visualOnly ? [] : ['**/visual-baseline.spec.ts'],
  fullyParallel: false,
  workers: 1,
  forbidOnly: Boolean(process.env.CI),
  timeout: 120_000,
  // Sprint 38: do not silently re-run long chapter/BW failures on CI.
  retries: 0,
  reporter: [['list'], ['line']],
  outputDir: join(frontendRoot, '.playwright-results'),
  projects: visualOnly
    ? [{ name: 'visual', testMatch: ['**/visual-baseline.spec.ts'] }]
    : [
        {
          name: 'chapter-journey',
          testMatch: [
            '**/first-session.spec.ts',
            '**/chapter-one-quest.spec.ts',
            '**/chapter-one-complete-ui.spec.ts',
            '**/bell-warden-ui.spec.ts',
            '**/fallen.spec.ts',
            // Opt-in Open Intent UI playpass (not in required FULL_SUITE_PHASES).
            '**/open-intent-cellar-ui-playpass.spec.ts',
          ],
          // Per-spec budgets are enforced by run-tests.mjs.
          timeout: 720_000,
        },
        {
          name: 'combat-saves',
          testMatch: [
            '**/spell-save-combat.spec.ts',
            '**/saving-throw-combat.spec.ts',
            '**/combat-reactions.spec.ts',
          ],
          timeout: 120_000,
        },
        {
          name: 'combat-saves',
          testMatch: ['**/ghoul-paralysis-combat.spec.ts'],
          // Matches test.setTimeout(180_000) in ghoul-paralysis-combat.spec.ts.
          timeout: 180_000,
        },
        {
          name: 'combat-screenshots',
          testMatch: [
            '**/combat-units-metres-screenshots.spec.ts',
            '**/combat-tiles-320-screenshots.spec.ts',
          ],
          timeout: 720_000,
        },
        {
          name: 'adventure-visuals',
          testMatch: [
            '**/adventure-chronicle-screenshots.spec.ts',
            '**/play-fantasy-visual-slice.spec.ts',
            '**/fantasy-combat-character-visual-slice.spec.ts',
            '**/fantasy-hub-feel.spec.ts',
          ],
          timeout: 240_000,
        },
        {
          name: 'e2e-smoke',
          testIgnore: DEDICATED_SMOKE_IGNORE,
          timeout: 120_000,
        },
      ],
  use: {
    ...devices['iPhone 13'],
    browserName: 'chromium',
    baseURL: 'http://127.0.0.1:5174',
    trace: 'retain-on-failure',
    screenshot: 'only-on-failure',
  },
  webServer: [
    {
      command: apiCommand,
      cwd: repositoryRoot,
      url: 'http://127.0.0.1:8001/health',
      timeout: 60_000,
      reuseExistingServer: false,
      env: {
        BOT_TOKEN: '123456:e2e-test-token',
        E2E_HOOKS_ENABLED: 'true',
        APP_ENVIRONMENT: 'test',
        DATABASE_URL: `sqlite+aiosqlite:///${databasePath}`,
        LLM_PROVIDER: 'fallback',
        AUTH_RATE_LIMIT: '240/minute',
        ACTION_RATE_LIMIT: '2000/minute',
        READ_RATE_LIMIT: '2000/minute',
        ECONOMY_TIER_RATE_LIMIT: '2000/minute',
        CHARACTER_CREATE_RATE_LIMIT: '2000/minute',
        PLAYTEST_FEEDBACK_RATE_LIMIT: '2000/minute',
        E2E_RNG_SEED: '27',
        E2E_DATABASE_DIRECTORY: process.env.E2E_DATABASE_DIRECTORY,
      },
    },
    {
      command: 'npm run dev -- --host 127.0.0.1 --port 5174 --strictPort',
      cwd: frontendRoot,
      url: 'http://127.0.0.1:5174',
      timeout: 60_000,
      reuseExistingServer: false,
      env: {
        VITE_API_URL: '/api',
        VITE_API_PROXY_TARGET: 'http://127.0.0.1:8001',
      },
    },
  ],
});

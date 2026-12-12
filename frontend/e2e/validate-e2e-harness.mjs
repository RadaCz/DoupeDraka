/**
 * Pre-flight audit: spec declarations vs runner phases vs Playwright config vs CI contract.
 * Run before any E2E suite (CI step + run-tests.mjs main). Errors fail the process.
 */
import { existsSync, readFileSync } from 'node:fs';
import { basename, dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import {
  CI_E2E_MATRIX_SUITES,
  DEFAULT_PHASE_TIMEOUT_MS,
  DEDICATED_SPECS,
  E2E_API_PORT,
  E2E_EXPECTED_APP_ENV,
  E2E_EXPECTED_BOT_TOKEN,
  E2E_EXPECTED_LLM_PROVIDER,
  E2E_EXPECTED_RNG_SEED,
  E2E_PORTS,
  E2E_VITE_PORT,
  LONG_JOURNEY_SPEC_MS,
  PHASE_TIMEOUT_MS,
  PLAYWRIGHT_DEDICATED_SMOKE_IGNORE_GLOBS,
  PLAYWRIGHT_E2E_DEDICATED_PROJECT,
  PLAYWRIGHT_ARTIFACTS_PATH,
  PLAYWRIGHT_OUTPUT_DIR,
  RUNNER_PHASE_TEARDOWN_BUFFER_MS,
  SUITE_HARD_LIMIT_MS,
  SUITE_PHASES,
  expandCombatSavesPhases,
  phaseTimeoutMs,
} from './e2e-harness-config.mjs';

const e2eDir = dirname(fileURLToPath(import.meta.url));
const frontendRoot = resolve(e2eDir, '..');
const repoRoot = resolve(frontendRoot, '..');
const playwrightConfigPath = join(e2eDir, 'playwright.config.ts');
const testConfigPath = join(e2eDir, 'test-config.ts');
const ciWorkflowPath = join(repoRoot, '.github', 'workflows', 'ci-verify.yml');

const PLAYWRIGHT_DEFAULT_TEST_TIMEOUT_MS = 120_000;

function parseNumericMs(raw) {
  return Number(String(raw).replace(/_/g, ''));
}

/** Highest test.setTimeout in a spec file (Playwright applies the nearest enclosing scope). */
export function parseSpecPlaywrightBudgetMs(specRelPath) {
  const abs = join(frontendRoot, specRelPath);
  if (!existsSync(abs)) {
    return { maxTimeoutMs: PLAYWRIGHT_DEFAULT_TEST_TIMEOUT_MS, serial: false, missing: true };
  }
  const src = readFileSync(abs, 'utf8');
  const timeouts = [...src.matchAll(/test\.setTimeout\(([\d_]+)/g)].map(m => parseNumericMs(m[1]));
  const serial = /test\.describe\.configure\(\s*\{\s*mode:\s*['"]serial['"]/s.test(src);
  const maxTimeoutMs = timeouts.length > 0 ? Math.max(...timeouts) : PLAYWRIGHT_DEFAULT_TEST_TIMEOUT_MS;
  return { maxTimeoutMs, serial, missing: false, timeouts };
}

function parsePlaywrightConfig() {
  const src = readFileSync(playwrightConfigPath, 'utf8');
  const projectNames = [...src.matchAll(/name:\s*['"]([^'"]+)['"]/g)].map(m => m[1]);
  if (!src.includes('PLAYWRIGHT_DEDICATED_SMOKE_IGNORE_GLOBS')) {
    throw new Error('playwright.config.ts must import PLAYWRIGHT_DEDICATED_SMOKE_IGNORE_GLOBS from e2e-harness-config.mjs');
  }
  if (!src.includes('PLAYWRIGHT_E2E_DEDICATED_TEST_MATCH') || !src.includes(`name: '${PLAYWRIGHT_E2E_DEDICATED_PROJECT}'`)) {
    throw new Error(
      `playwright.config.ts must declare project "${PLAYWRIGHT_E2E_DEDICATED_PROJECT}" with PLAYWRIGHT_E2E_DEDICATED_TEST_MATCH`,
    );
  }
  const ignoreGlobs = PLAYWRIGHT_DEDICATED_SMOKE_IGNORE_GLOBS;
  const outputDirMatch = src.match(/outputDir:\s*join\([^,]+,\s*['"]([^'"]+)['"]\)/);
  const globalTimeout = src.match(/^\s*timeout:\s*([\d_]+)/m);
  const globalRetries = src.match(/^\s*retries:\s*(\d+)/m);
  const baseUrl = src.match(/baseURL:\s*['"]http:\/\/127\.0\.0\.1:(\d+)/);
  const apiPort = src.match(/--port\s+8001/);
  const vitePort = src.match(/--port\s+5174/);
  const workers = src.match(/workers:\s*(\d+)/);

  const apiServerBlock = src.match(
    /\{\s*command:\s*apiCommand[\s\S]*?env:\s*\{([\s\S]*?)\}\s*,\s*\}/,
  );
  let apiEnv = {};
  if (apiServerBlock) {
    const block = apiServerBlock[1];
    const bot = block.match(/BOT_TOKEN:\s*['"]([^'"]+)['"]/);
    const llm = block.match(/LLM_PROVIDER:\s*['"]([^'"]+)['"]/);
    const rng = block.match(/E2E_RNG_SEED:\s*['"]([^'"]+)['"]/);
    const appEnv = block.match(/APP_ENVIRONMENT:\s*['"]([^'"]+)['"]/);
    const hooks = block.match(/E2E_HOOKS_ENABLED:\s*['"]([^'"]+)['"]/);
    if (bot) apiEnv.BOT_TOKEN = bot[1];
    if (llm) apiEnv.LLM_PROVIDER = llm[1];
    if (rng) apiEnv.E2E_RNG_SEED = rng[1];
    if (appEnv) apiEnv.APP_ENVIRONMENT = appEnv[1];
    if (hooks) apiEnv.E2E_HOOKS_ENABLED = hooks[1];
  }

  const projectTimeouts = new Map();
  for (const match of src.matchAll(
    /name:\s*['"]([^'"]+)['"][\s\S]*?timeout:\s*([\d_]+)/g,
  )) {
    projectTimeouts.set(match[1], parseNumericMs(match[2]));
  }

  return {
    projectNames: [...new Set(projectNames)],
    ignoreGlobs,
    outputDir: outputDirMatch?.[1] ?? null,
    globalTimeoutMs: globalTimeout ? parseNumericMs(globalTimeout[1]) : PLAYWRIGHT_DEFAULT_TEST_TIMEOUT_MS,
    globalRetries: globalRetries ? Number(globalRetries[1]) : 0,
    baseUrlPort: baseUrl ? Number(baseUrl[1]) : null,
    apiPortInCmd: Boolean(apiPort),
    vitePortInCmd: Boolean(vitePort),
    workers: workers ? Number(workers[1]) : 1,
    apiEnv,
    projectTimeouts,
    src,
  };
}

function globToBasename(glob) {
  const part = glob.replace(/^\*\*\//, '');
  return part;
}

function specInPlaywrightDedicatedProject(pwSrc, specBase) {
  const esc = specBase.replace('.', '\\.');
  return new RegExp(`\\*\\/${esc}`).test(pwSrc);
}

function collectAllPhases() {
  const rows = [];
  for (const [suite, phases] of Object.entries(SUITE_PHASES)) {
    if (suite === 'full') continue;
    const expanded = expandCombatSavesPhases(phases);
    for (const phaseArgs of expanded) {
      rows.push({ suite, phaseArgs });
    }
  }
  return rows;
}

function phaseProject(phaseArgs) {
  const hit = phaseArgs.find(a => a.startsWith('--project='));
  return hit ? hit.slice('--project='.length) : null;
}

function phaseSpecs(phaseArgs) {
  return phaseArgs.filter(a => a.includes('.spec.'));
}

function phaseRetries(phaseArgs) {
  const hit = phaseArgs.find(a => a.startsWith('--retries='));
  return hit ? Number(hit.slice('--retries='.length)) : null;
}

function parseTestConfigApiBase() {
  const src = readFileSync(testConfigPath, 'utf8');
  const m = src.match(/E2E_API_BASE\s*=\s*['"]http:\/\/127\.0\.0\.1:(\d+)['"]/);
  return m ? Number(m[1]) : null;
}

export function parseCiMatrixSuites() {
  if (!existsSync(ciWorkflowPath)) return null;
  const src = readFileSync(ciWorkflowPath, 'utf8');
  const includeBlock = src.match(/matrix:\s*\n\s*include:\s*([\s\S]*?)\n\s*steps:/);
  if (includeBlock) {
    const suites = [...includeBlock[1].matchAll(/suite:\s*([\w-]+)/g)].map(m => m[1]);
    if (suites.length > 0) return suites;
  }
  const m = src.match(/suite:\s*\[([^\]]+)\]/);
  if (!m) return null;
  return m[1].split(',').map(s => s.trim().replace(/['"]/g, '')).filter(Boolean);
}

/** Dual-end contract: harness source list vs consumer (ci-verify.yml matrix). */
export function harnessMatrixContract() {
  const ciSuites = parseCiMatrixSuites() ?? [];
  const missing = CI_E2E_MATRIX_SUITES.filter(s => !ciSuites.includes(s));
  const extra = ciSuites.filter(s => !CI_E2E_MATRIX_SUITES.includes(s));
  return {
    harnessSuites: [...CI_E2E_MATRIX_SUITES],
    ciYmlSuites: ciSuites,
    inSync: missing.length === 0 && extra.length === 0,
    missing,
    extra,
  };
}

function explicitPhaseTimeoutForSpec(specPath) {
  if (PHASE_TIMEOUT_MS[specPath] != null) return PHASE_TIMEOUT_MS[specPath];
  return null;
}

/**
 * @returns {{ ok: boolean, errorCount: number, warningCount: number, errors: string[], warnings: string[], report: string[], printReport: () => void }}
 */
export function runE2eHarnessValidation() {
  const errors = [];
  const warnings = [];
  const pushError = (code, msg) => errors.push(`[${code}] ${msg}`);
  const pushWarn = (code, msg) => warnings.push(`[${code}] ${msg}`);

  const pw = parsePlaywrightConfig();
  const testApiPort = parseTestConfigApiBase();
  const ciSuites = parseCiMatrixSuites();

  if (JSON.stringify(E2E_PORTS) !== JSON.stringify([E2E_API_PORT, E2E_VITE_PORT])) {
    pushError('ports.runner', `E2E_PORTS ${E2E_PORTS} must match API ${E2E_API_PORT} + Vite ${E2E_VITE_PORT}`);
  }
  if (testApiPort !== E2E_API_PORT) {
    pushError('ports.test-config', `test-config E2E_API_BASE port ${testApiPort} !== ${E2E_API_PORT}`);
  }
  if (!pw.apiPortInCmd || !pw.vitePortInCmd) {
    pushError('ports.playwright-cmd', 'playwright webServer commands must pin --port 8001 and --port 5174');
  }
  if (pw.baseUrlPort !== E2E_VITE_PORT) {
    pushError('ports.base-url', `playwright baseURL port ${pw.baseUrlPort} !== ${E2E_VITE_PORT}`);
  }

  if (pw.outputDir !== PLAYWRIGHT_OUTPUT_DIR) {
    pushError('artifacts.output-dir', `playwright outputDir "${pw.outputDir}" !== "${PLAYWRIGHT_OUTPUT_DIR}"`);
  }
  if (!PLAYWRIGHT_ARTIFACTS_PATH.endsWith(PLAYWRIGHT_OUTPUT_DIR)) {
    pushWarn('artifacts.path', `PLAYWRIGHT_ARTIFACTS_PATH should live under frontend/${PLAYWRIGHT_OUTPUT_DIR}`);
  }

  if (pw.apiEnv.BOT_TOKEN !== E2E_EXPECTED_BOT_TOKEN) {
    pushError('env.bot-token', `playwright BOT_TOKEN "${pw.apiEnv.BOT_TOKEN}" !== test-config E2E_BOT_TOKEN`);
  }
  if (pw.apiEnv.LLM_PROVIDER !== E2E_EXPECTED_LLM_PROVIDER) {
    pushError(
      'env.llm-provider',
      `playwright LLM_PROVIDER "${pw.apiEnv.LLM_PROVIDER}" !== expected "${E2E_EXPECTED_LLM_PROVIDER}" `
        + '(E2E uses offline/builtin narration; logs should show narration_offline_builtin billing_tier=lite)',
    );
  }
  if (pw.apiEnv.E2E_RNG_SEED !== E2E_EXPECTED_RNG_SEED) {
    pushError('env.rng-seed', `playwright E2E_RNG_SEED "${pw.apiEnv.E2E_RNG_SEED}" !== "${E2E_EXPECTED_RNG_SEED}"`);
  }
  if (pw.apiEnv.APP_ENVIRONMENT !== E2E_EXPECTED_APP_ENV) {
    pushError('env.app-environment', `playwright APP_ENVIRONMENT "${pw.apiEnv.APP_ENVIRONMENT}" !== "${E2E_EXPECTED_APP_ENV}"`);
  }
  if (pw.apiEnv.E2E_HOOKS_ENABLED !== 'true') {
    pushWarn('env.hooks', 'E2E_HOOKS_ENABLED should be "true" for harness fixture routes');
  }

  if (ciSuites) {
    const missing = CI_E2E_MATRIX_SUITES.filter(s => !ciSuites.includes(s));
    const extra = ciSuites.filter(s => !CI_E2E_MATRIX_SUITES.includes(s));
    if (missing.length) pushError('ci.matrix-missing', `ci-verify.yml matrix missing suites: ${missing.join(', ')}`);
    if (extra.length) pushWarn('ci.matrix-extra', `ci-verify.yml matrix has extra suites: ${extra.join(', ')}`);
  }
  const ciHardLimitMin = 23;
  if (SUITE_HARD_LIMIT_MS > ciHardLimitMin * 60 * 1000) {
    pushWarn(
      'ci.suite-hard-limit',
      `SUITE_HARD_LIMIT_MS ${SUITE_HARD_LIMIT_MS}ms approaches GitHub e2e job timeout (${ciHardLimitMin}m step)`,
    );
  }

  const ignoredBasenames = new Set(pw.ignoreGlobs.map(globToBasename));
  for (const specPath of Object.values(DEDICATED_SPECS)) {
    const base = basename(specPath);
    const inChapterJourney = /chapter-journey[\s\S]*?\*\*\/${base.replace('.', '\\.')}/.test(pw.src);
    if (!ignoredBasenames.has(base) && !inChapterJourney) {
      pushWarn(
        'playwright.smoke-ignore',
        `${base} is in DEDICATED_SPECS but not playwright DEDICATED_SMOKE_IGNORE (unsafe bare --project=e2e-smoke)`,
      );
    }
  }

  const seenSpecsInCi = new Set();
  for (const { suite, phaseArgs } of collectAllPhases()) {
    const project = phaseProject(phaseArgs);
    if (project && !pw.projectNames.includes(project) && project !== 'visual') {
      pushError('phase.unknown-project', `suite=${suite} uses unknown Playwright project "${project}"`);
    }

    const specs = phaseSpecs(phaseArgs);
    const outerMs = phaseTimeoutMs(phaseArgs);
    const retries = phaseRetries(phaseArgs);

    for (const specPath of specs) {
      seenSpecsInCi.add(specPath);
      const specBase = basename(specPath);
      if (project === 'e2e-smoke' && ignoredBasenames.has(specBase)) {
        pushError(
          'phase.smoke-project-ignore',
          `suite=${suite} runs ${specPath} on e2e-smoke but that project testIgnores it `
            + `(use ${PLAYWRIGHT_E2E_DEDICATED_PROJECT}, chapter-journey, combat-saves, or adventure-visuals)`,
        );
      }
      if (project === PLAYWRIGHT_E2E_DEDICATED_PROJECT && !Object.values(DEDICATED_SPECS).includes(specPath)) {
        pushError(
          'phase.dedicated-unknown',
          `suite=${suite} runs ${specPath} on ${PLAYWRIGHT_E2E_DEDICATED_PROJECT} but it is not in DEDICATED_SPECS`,
        );
      }
      const budget = parseSpecPlaywrightBudgetMs(specPath);
      if (budget.missing) {
        pushError('spec.missing', `suite=${suite} lists missing file ${specPath}`);
        continue;
      }

      const explicit = explicitPhaseTimeoutForSpec(specPath);
      if (explicit == null && budget.maxTimeoutMs > DEFAULT_PHASE_TIMEOUT_MS) {
        pushError(
          'phase.timeout-map-missing',
          `${specPath} declares Playwright ${budget.maxTimeoutMs}ms but has no PHASE_TIMEOUT_MS entry (runner default ${DEFAULT_PHASE_TIMEOUT_MS}ms)`,
        );
      }

      const requiredOuter = budget.maxTimeoutMs + RUNNER_PHASE_TEARDOWN_BUFFER_MS;
      if (outerMs < requiredOuter) {
        pushError(
          'phase.timeout-cap',
          `suite=${suite} phase outer ${outerMs}ms < spec ${specPath} Playwright ${budget.maxTimeoutMs}ms + `
            + `${RUNNER_PHASE_TEARDOWN_BUFFER_MS}ms teardown (would SIGKILL like CI #720)`,
        );
      }

      if (project && pw.projectTimeouts.has(project)) {
        const projectCap = pw.projectTimeouts.get(project);
        if (budget.maxTimeoutMs > projectCap) {
          pushWarn(
            'playwright.project-timeout',
            `${specPath} test.setTimeout ${budget.maxTimeoutMs}ms exceeds Playwright project "${project}" ${projectCap}ms `
              + '(rely on per-test override — verify)',
          );
        }
      }

      const effectiveRetries = retries ?? pw.globalRetries;
      if (budget.maxTimeoutMs >= LONG_JOURNEY_SPEC_MS && effectiveRetries !== 0) {
        pushWarn(
          'phase.retries',
          `suite=${suite} ${specPath} is a long journey (${budget.maxTimeoutMs}ms) but phase retries=${retries ?? 'default'} (expect --retries=0)`,
        );
      }
    }

    if (specs.length > 1) {
      const sumBudget = specs.reduce((acc, specPath) => {
        const b = parseSpecPlaywrightBudgetMs(specPath);
        return acc + b.maxTimeoutMs;
      }, 0);
      if (outerMs < sumBudget + RUNNER_PHASE_TEARDOWN_BUFFER_MS) {
        pushWarn(
          'phase.chunk-sum',
          `suite=${suite} multi-spec phase outer ${outerMs}ms may be tight vs sum of spec budgets ${sumBudget}ms `
            + `(chunk has ${specs.length} files)`,
        );
      }
    }
  }

  for (const specPath of Object.keys(PHASE_TIMEOUT_MS)) {
    if (specPath === 'e2e-smoke' || specPath === 'visual') continue;
    if (!specPath.includes('.spec.')) continue;
    const abs = join(frontendRoot, specPath);
    if (!existsSync(abs)) {
      pushWarn('phase.timeout-orphan', `PHASE_TIMEOUT_MS key ${specPath} has no file on disk`);
    }
  }

  for (const specPath of Object.values(DEDICATED_SPECS)) {
    if (seenSpecsInCi.has(specPath)) continue;
    const base = basename(specPath);
    if (specInPlaywrightDedicatedProject(pw.src, base)) continue;
    pushWarn('suite.coverage', `${specPath} in DEDICATED_SPECS but not scheduled in any SUITE_PHASES job`);
  }

  if (pw.globalRetries !== 0) {
    pushWarn('playwright.retries', `playwright.config global retries=${pw.globalRetries} (long journeys expect 0)`);
  }
  if (pw.workers !== 1) {
    pushError('playwright.workers', `playwright workers=${pw.workers}; harness requires workers: 1`);
  }

  const report = [
    `[e2e-harness] validation: ${errors.length} error(s), ${warnings.length} warning(s)`,
    ...errors.map(e => `  ERROR ${e}`),
    ...warnings.map(w => `  WARN  ${w}`),
  ];

  return {
    ok: errors.length === 0,
    errorCount: errors.length,
    warningCount: warnings.length,
    errors,
    warnings,
    report,
    printReport() {
      for (const line of report) console.error(line);
    },
  };
}

if (process.argv[1] && basename(process.argv[1]) === 'validate-e2e-harness.mjs') {
  if (process.argv.includes('--matrix-contract-json')) {
    const contract = harnessMatrixContract();
    console.log(JSON.stringify(contract));
    process.exit(contract.inSync ? 0 : 1);
  }
  const result = runE2eHarnessValidation();
  result.printReport();
  process.exit(result.ok ? 0 : 1);
}
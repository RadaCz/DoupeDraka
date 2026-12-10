/** Type declarations for `e2e-harness-config.mjs` (used by playwright.config.ts typecheck:e2e). */

export const DEFAULT_PHASE_TIMEOUT_MS: number;
export const PLAYWRIGHT_OUTPUT_DIR: string;
export const PLAYWRIGHT_ARTIFACTS_PATH: string;
export const E2E_API_PORT: number;
export const E2E_VITE_PORT: number;
export const E2E_EXPECTED_BOT_TOKEN: string;
export const E2E_EXPECTED_LLM_PROVIDER: string;
export const E2E_EXPECTED_RNG_SEED: string;
export const E2E_EXPECTED_APP_ENV: string;
export const CI_E2E_MATRIX_SUITES: readonly string[];
export const LONG_JOURNEY_SPEC_MS: number;

export const DEDICATED_SPECS: Readonly<Record<string, string>>;

export const PLAYWRIGHT_DEDICATED_SMOKE_IGNORE_GLOBS: string[];
export const PLAYWRIGHT_E2E_DEDICATED_PROJECT: 'e2e-dedicated';
export const PLAYWRIGHT_E2E_DEDICATED_TEST_MATCH: string[];

export function dedicatedSpecPhase(specPath: string, ...extra: string[]): string[];

export const GHOUL_PLAYWRIGHT_TEST_TIMEOUT_MS: number;
export const CHAPTER_ONE_COMPLETE_PLAYWRIGHT_MS: number;
export const RUNNER_PHASE_TEARDOWN_BUFFER_MS: number;

export const PHASE_TIMEOUT_MS: Readonly<Record<string, number>>;

export const SUITE_HARD_LIMIT_MS: number;
export const E2E_PORTS: readonly number[];

export function expandCombatSavesPhases(phases: string[][]): string[][];
export const CRITICAL_PHASES: readonly string[][];
export const JOURNEY_SPINE_PHASES: readonly string[][];
export const JOURNEY_ROGUE_PHASES: readonly string[][];
export const JOURNEY_FIGHTER_PHASES: readonly string[][];
export const JOURNEY_CLERIC_PHASES: readonly string[][];
export const JOURNEY_WIZARD_PHASES: readonly string[][];
export const JOURNEY_ALT_PHASES: readonly string[][];
export const JOURNEY_PHASES: readonly string[][];
export const REGRESSION_COMBAT_PHASES: readonly string[][];
export const REGRESSION_OPEN_INTENT_PHASES: readonly string[][];
export const REGRESSION_CLASS_SLICES_PHASES: readonly string[][];
export const REGRESSION_COUPLING_SMOKE_PHASES: readonly string[][];
export const REGRESSION_PHASES: readonly string[][];
export const RESPONSIVE_PHASES: readonly string[][];
export const VISUAL_PHASES: readonly string[][];
export const EXTENDED_PHASES: readonly string[][];
export const SUITE_PHASES: Readonly<Record<string, readonly string[][]>>;

export function phaseTimeoutMs(phaseArgs: string[]): number;
export function phaseSpecLabel(phaseArgs: string[]): string[];
export function listSmokeSpecs(): string[];
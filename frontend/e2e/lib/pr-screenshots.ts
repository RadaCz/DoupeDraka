import { mkdirSync } from 'node:fs';
import { join } from 'node:path';

/**
 * Opt-in writes under docs/pr-screenshots/.
 * Intentional PR screenshot runs set E2E_WRITE_PR_SCREENSHOTS=1 (e.g. GHA visual job).
 * Normal CI/local E2E rely on Playwright screenshot: 'only-on-failure' — not implicit CI=true.
 */
export function mayWritePrScreenshots(): boolean {
  return process.env.E2E_WRITE_PR_SCREENSHOTS === '1';
}

/** Absolute path for a PR screenshot file, or null when writes are disabled. */
export function prScreenshotPath(absoluteDir: string, fileName: string): string | null {
  if (!mayWritePrScreenshots()) {
    return null;
  }
  mkdirSync(absoluteDir, { recursive: true });
  return join(absoluteDir, fileName);
}
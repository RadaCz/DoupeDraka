/**
 * Overview resume + Continue / Map / Quests navigation.
 * Single implementation. chapter-one-complete-ui-helpers.ts re-exports the resume API.
 */
import { expect, type Page } from '@playwright/test';
import {
  dismissTurnMomentIfPresent,
  expectAdventurePlaySurface,
  openMap,
} from '../chapter-one-e2e-helpers.ts';
import {
  ADVENTURE_NAV,
  JOURNAL_CARD,
  MAIN_NAV,
  MAP_HEADING,
  MORE_NAV,
  MORE_HEADING,
  OVERVIEW_NAV,
  OVERVIEW_RESUME_ACTION,
  OVERVIEW_RESUME_OR_ENTER_NAME,
  QUESTS_HEADING,
  QUESTS_NAV,
} from './labels.ts';
import {
  JOURNAL_AFTER_RESUME_MS,
  NAV_HEADING_MS,
  OVERVIEW_RESUME_AFTER_RELOAD_MS,
  OVERVIEW_RESUME_OR_ENTER_MS,
  OVERVIEW_RESUME_VISIBLE_MS,
} from './timeouts.ts';

export async function clickOverviewResume(page: Page, timeout = OVERVIEW_RESUME_VISIBLE_MS) {
  const resume = page.locator(OVERVIEW_RESUME_ACTION).first();
  await expect(resume).toBeVisible({ timeout });
  await resume.click();
}

export async function clickOverviewResumeOrEnter(page: Page, timeout = OVERVIEW_RESUME_OR_ENTER_MS) {
  const btn = page.getByRole('button', { name: OVERVIEW_RESUME_OR_ENTER_NAME }).first();
  await expect(btn).toBeVisible({ timeout });
  await btn.click();
}

export async function tryClickOverviewResume(page: Page, timeout = OVERVIEW_RESUME_VISIBLE_MS): Promise<boolean> {
  const resume = page.locator(OVERVIEW_RESUME_ACTION).first();
  if (!(await resume.isVisible({ timeout }).catch(() => false))) return false;
  await resume.click();
  return true;
}

/** After Mini App reload: Overview → Continue / Return to the fight (or Adventure nav). */
export async function resumeAdventureAfterReload(page: Page) {
  await dismissTurnMomentIfPresent(page);
  if (!(await tryClickOverviewResume(page, OVERVIEW_RESUME_AFTER_RELOAD_MS))) {
    const nav = page.getByRole('navigation', { name: MAIN_NAV });
    await nav.getByRole('button', { name: ADVENTURE_NAV }).click();
  }
  await expectAdventurePlaySurface(page, JOURNAL_AFTER_RESUME_MS);
}

export async function openQuestsFromNav(page: Page) {
  const nav = page.getByRole('navigation', { name: MAIN_NAV });
  await nav.getByRole('button', { name: MORE_NAV }).click();
  await page.getByRole('button', { name: QUESTS_NAV }).click();
  await expect(page.getByRole('heading', { name: QUESTS_HEADING })).toBeVisible({
    timeout: NAV_HEADING_MS,
  });
}

/** Use the persistent app navigation to open Journal on both desktop and mobile. */
export async function openJournalFromNav(page: Page) {
  const nav = page.getByRole('navigation', { name: MAIN_NAV });
  const adventureLocation = page.getByTestId('play-world-location');

  await nav.getByRole('button', { name: MORE_NAV }).click();
  await expect(page.getByRole('heading', { name: MORE_HEADING })).toBeVisible({
    timeout: NAV_HEADING_MS,
  });
  await expect(adventureLocation).toHaveCount(0);

  await page.getByRole('button', { name: JOURNAL_CARD }).click();
  await expect(page.getByTestId('journal-fantasy-screen')).toBeVisible({
    timeout: NAV_HEADING_MS,
  });
  await expect(page.getByRole('heading', { name: MORE_HEADING })).toHaveCount(0);
  await expect(adventureLocation).toHaveCount(0);
}

/**
 * Continue stays available on Overview; Map and Quests each replace the previous
 * screen; Adventure comes back with the journal.
 */
export async function assertContinueMapQuestsNav(page: Page) {
  const nav = page.getByRole('navigation', { name: MAIN_NAV });
  await nav.getByRole('button', { name: OVERVIEW_NAV }).click();
  const resume = page.locator(OVERVIEW_RESUME_ACTION).first();
  await expect(resume).toBeVisible({ timeout: OVERVIEW_RESUME_VISIBLE_MS });
  await expect(resume).toBeEnabled();

  await openMap(page);
  await expect(page.getByRole('heading', { name: MAP_HEADING })).toBeVisible({ timeout: NAV_HEADING_MS });
  await expect(page.getByTestId('play-world-location')).toHaveCount(0);

  await openQuestsFromNav(page);
  await expect(page.getByRole('heading', { name: MAP_HEADING })).toHaveCount(0);
  await expect(page.getByTestId('map-fantasy-screen')).toHaveCount(0);

  await nav.getByRole('button', { name: ADVENTURE_NAV }).click();
  await expectAdventurePlaySurface(page, JOURNAL_AFTER_RESUME_MS);
  await expect(page.getByRole('heading', { name: QUESTS_HEADING })).toHaveCount(0);
  await expect(page.getByTestId('play-world-location')).toBeVisible({ timeout: NAV_HEADING_MS });
}

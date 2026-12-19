import { expect, test } from '@playwright/test';
import {
  apiTelegramToken,
  bossLoopSnapshot,
  fetchCharacterState,
} from './chapter-one-e2e-helpers.ts';
import { playChapterOneCompleteUiJourney } from './chapter-one-complete-ui-journey.ts';
import { signedTelegramInitData } from './telegram.ts';
import { E2E_TELEGRAM_ID } from './test-config.ts';

const ADVENTURE_JOURNAL = /adventure journal|dobrodru[zž]n[yýií]?\s*den[ií]k|den[ií]k dobrodru[zž]stv/i;

/**
 * Continuous Mini App Chapter One journey — primary vertical-slice proof.
 *
 * For Ch1 → GH → Echo in one session see `campaign-continuous-same-hero-ui.spec.ts`.
 */
test.describe.configure({ mode: 'serial' });
test.setTimeout(300_000);

test('UI journey: fresh character to chapter_one_complete', async ({ page, request }, testInfo) => {
  const marks: Record<string, number> = {};
  const dump = (reason: string) => {
    const order = Object.keys(marks);
    const timings = order.map((key, index) => {
      const end = index + 1 < order.length ? marks[order[index + 1]!]! : Date.now();
      return `${key}=${((end - marks[key]!) / 1000).toFixed(1)}s`;
    });
    console.error(`[chapter-one-complete-ui] FAIL ${reason} | ${timings.join(' ')}`);
  };

  const telegramId = E2E_TELEGRAM_ID.chapterOneComplete + testInfo.workerIndex;
  const initData = signedTelegramInitData(telegramId);
  marks.start = Date.now();

  try {
    await playChapterOneCompleteUiJourney(page, request, {
      telegramId,
      includeResponsiveMapWidths: true,
      onPhase: (label) => {
        marks[label] = Date.now();
      },
    });

    const journalAfterReload = page.getByRole('log', { name: ADVENTURE_JOURNAL });
    await expect(journalAfterReload).toContainText(
      /shrine bells quiet|Caldus was told the Warden|Caldus knows the Bell Warden|Warden fell/i,
      { timeout: 15_000 },
    );

    const order = Object.keys(marks);
    const timings = order.map((key, index) => {
      const end = index + 1 < order.length ? marks[order[index + 1]!]! : Date.now();
      return `${key}=${((end - marks[key]!) / 1000).toFixed(1)}s`;
    });
    console.info(`[chapter-one-complete-ui] ${timings.join(' ')}`);
  } catch (error) {
    dump(error instanceof Error ? error.message : String(error));
    const characterId = await page.evaluate(() => localStorage.getItem('active_character_id'));
    if (characterId) {
      try {
        const token = await apiTelegramToken(request, initData);
        const snap = await fetchCharacterState(request, token, characterId);
        console.error(`[chapter-one-complete-ui] ${bossLoopSnapshot(snap, 0, 'fail')}`);
      } catch (diagErr) {
        console.error(`[chapter-one-complete-ui] state dump failed: ${diagErr}`);
      }
    }
    throw error;
  }
});
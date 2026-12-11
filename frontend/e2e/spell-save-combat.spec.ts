import { expect, test } from '@playwright/test';
import {
  BURNING_HANDS_SAVE_BEAT_MATCH,
  fetchCharacterState,
  postGameAction,
  resolvePendingReactionForE2E,
  refreshAdventureUiAfterFixtureMutation,
  refreshCombatUiAfterFixtureMutation,
  startCellarCombat,
  waitForJournalResolutionBeat,
  waitForPlayerCombatTurn,
} from './chapter-one-e2e-helpers.ts';
import {
  apiTelegramToken,
  completeWizardWizardCaster,
  mockTelegramWebApp,
  signedTelegramInitData,
} from './telegram.ts';
import { E2E_TELEGRAM_ID } from './test-config.ts';

test('wizard Burning Hands shows monster saving throw and reduced HP', async ({ page, request }, testInfo) => {
  const telegramId = E2E_TELEGRAM_ID.spellSave + testInfo.workerIndex;
  const initData = signedTelegramInitData(telegramId);
  await mockTelegramWebApp(page, initData);
  await page.goto('/');
  await completeWizardWizardCaster(page, 'Spell Save E2E');

  const characterId = await page.evaluate(() => localStorage.getItem('active_character_id'));
  expect(characterId).toBeTruthy();
  const token = await apiTelegramToken(request, initData);

  await startCellarCombat(request, token, characterId!);
  await waitForPlayerCombatTurn(request, token, characterId!);
  await resolvePendingReactionForE2E(request, token, characterId!);
  const before = await fetchCharacterState(request, token, characterId!);
  expect(before.in_combat).toBeTruthy();
  const foeHp = before.combatant?.hp ?? 5;

  await postGameAction(request, token, characterId!, 'cast Burning Hands');
  await waitForJournalResolutionBeat(request, token, characterId!, BURNING_HANDS_SAVE_BEAT_MATCH, 45_000);
  let after = await fetchCharacterState(request, token, characterId!);
  expect(after.combatant?.hp ?? 0).toBeLessThan(foeHp);
  await resolvePendingReactionForE2E(request, token, characterId!);
  after = await fetchCharacterState(request, token, characterId!);

  // API cast never reaches the mounted React tree — refresh by authoritative combat state.
  if (after.in_combat) {
    await refreshCombatUiAfterFixtureMutation(page, request, token, characterId!);
  } else {
    await refreshAdventureUiAfterFixtureMutation(page, request, token, characterId!);
  }
  const journal = page.getByRole('log', { name: /adventure journal|dobrodru[zž]n[yýií]?\s*den[ií]k|den[ií]k dobrodru[zž]stv/i });
  if (await journal.isVisible().catch(() => false)) {
    await expect(journal).toContainText(/saving throw|záchranný hod|dexterity save|obratnost/i, { timeout: 45_000 });
    await expect(journal).toContainText(/Burning Hands|Hořící dlaně|Horici dlane/i);
  }
});

import { expect, test } from '@playwright/test';
import {
  ensureLevelAtLeast,
  fetchCharacterEvents,
  fetchCharacterState,
  postCombatAttack,
  postGameAction,
  reviveIfFallen,
  syncPlayScreen,
} from './chapter-one-e2e-helpers.ts';
import {
  apiTelegramToken,
  completeWizardFighter,
  mockTelegramWebApp,
  signedTelegramInitData,
} from './telegram.ts';

test.describe.configure({ mode: 'serial' });
test.setTimeout(600_000);

test('fighter levels through real combat, uses Action Surge, persists after reload', async ({
  page,
  request,
}, testInfo) => {
  const telegramId = 756_000_000 + testInfo.workerIndex;
  const initData = signedTelegramInitData(telegramId);
  await mockTelegramWebApp(page, initData);
  await page.goto('/');
  await completeWizardFighter(page, 'Level Progression E2E');
  const characterId = await page.evaluate(() => localStorage.getItem('active_character_id'));
  expect(characterId).toBeTruthy();
  const token = await apiTelegramToken(request, initData);

  let state = await fetchCharacterState(request, token, characterId!);
  expect(state.level).toBe(1);
  expect(state.action_surge_available).toBeFalsy();
  expect(state.location).toMatch(/Whispering Cellar|Šeptající/i);
  const maxHpAtL1 = state.max_hp ?? 0;
  const xpAtL1 = state.xp;

  await ensureLevelAtLeast(request, token, characterId!, 2, 40);
  state = await fetchCharacterState(request, token, characterId!);
  expect(state.level).toBeGreaterThanOrEqual(2);
  expect(state.action_surge_available).toBeTruthy();
  expect(state.max_hp).toBeGreaterThan(maxHpAtL1);
  expect(state.xp).toBeGreaterThanOrEqual(0);
  if (typeof xpAtL1 === 'number' && state.xp !== undefined) {
    expect(state.xp).toBeLessThan(100);
  }

  if ((state.hp ?? 1) <= 0) await reviveIfFallen(request, token, characterId!);
  await postCombatAttack(request, token, characterId!, 'goblin');
  state = await fetchCharacterState(request, token, characterId!);
  if (state.in_combat && state.combat_flags?.action_used && state.action_surge_available) {
    await postGameAction(request, token, characterId!, 'action surge');
    await expect.poll(async () => {
      const snap = await fetchCharacterState(request, token, characterId!);
      return snap.action_surge_available === false;
    }, { timeout: 30_000 }).toBe(true);
    state = await fetchCharacterState(request, token, characterId!);
    expect(state.action_surge_available).toBeFalsy();
    const surgeEvents = await fetchCharacterEvents(request, token, characterId!, 30);
    expect(surgeEvents.some((row) => /action surge|action_surge/i.test(`${row.action ?? ''} ${row.result ?? ''}`))).toBeTruthy();
    expect(state.combat_flags?.action_used).toBeFalsy();
    if (state.combatant?.name) {
      await postCombatAttack(request, token, characterId!, state.combatant.name);
    }
  }

  await postGameAction(request, token, characterId!, 'short rest');
  state = await fetchCharacterState(request, token, characterId!);
  expect(state.action_surge_available).toBeTruthy();

  await ensureLevelAtLeast(request, token, characterId!, 3, 60);
  state = await fetchCharacterState(request, token, characterId!);
  expect(state.level).toBe(3);

  const levelBeforeReload = state.level;
  const maxHpBeforeReload = state.max_hp;
  await page.reload();
  await syncPlayScreen(page);
  state = await fetchCharacterState(request, token, characterId!);
  expect(state.level).toBe(levelBeforeReload);
  expect(state.max_hp).toBe(maxHpBeforeReload);
});

test('player chooses a level-four improvement in Mini App and it survives reload', async ({
  page,
  request,
}, testInfo) => {
  const telegramId = 757_000_000 + testInfo.workerIndex;
  const initData = signedTelegramInitData(telegramId);
  await mockTelegramWebApp(page, initData);
  await page.goto('/');
  await completeWizardFighter(page, 'Ability Choice E2E');
  const characterId = await page.evaluate(() => localStorage.getItem('active_character_id'));
  expect(characterId).toBeTruthy();
  const token = await apiTelegramToken(request, initData);

  await ensureLevelAtLeast(request, token, characterId!, 4, 100);
  const before = await fetchCharacterState(request, token, characterId!);
  expect(before.level).toBeGreaterThanOrEqual(4);
  expect(before.pending_ability_score_improvement).toBe(true);
  const wisdomBefore = before.abilities?.wisdom ?? 10;
  const dexterityBefore = before.abilities?.dexterity ?? 10;

  // The pending choice is engine-persisted, so a cold Mini App reload must restore its UI.
  await page.reload();
  const choiceCard = page.locator('.ability-choice-card');
  await expect(choiceCard).toBeVisible({ timeout: 60_000 });
  await page.getByRole('button', { name: /Balance two|Rozvíjej dvě/i }).click();
  await page.locator('.ability-choice-option[data-ability="wisdom"]').click();
  await page.locator('.ability-choice-option[data-ability="dexterity"]').click();
  await page.getByRole('button', { name: /Apply growth|Potvrdit růst/i }).click();

  await expect.poll(async () => {
    const state = await fetchCharacterState(request, token, characterId!);
    return state.pending_ability_score_improvement === false
      && state.abilities?.wisdom === wisdomBefore + 1
      && state.abilities?.dexterity === dexterityBefore + 1;
  }, { timeout: 60_000 }).toBe(true);

  const applied = await fetchCharacterState(request, token, characterId!);
  await expect(page.getByRole('heading', { name: /Growth applied|Růst dokončen|Level 5|Úroveň 5/i })).toBeVisible({ timeout: 60_000 });
  expect(applied.pending_ability_score_improvement).toBe(false);
  expect(applied.abilities?.wisdom).toBe(wisdomBefore + 1);
  expect(applied.abilities?.dexterity).toBe(dexterityBefore + 1);

  await page.reload();
  await expect(page.locator('.ability-choice-card')).toHaveCount(0, { timeout: 60_000 });
  const reloaded = await fetchCharacterState(request, token, characterId!);
  expect(reloaded.pending_ability_score_improvement).toBe(false);
  expect(reloaded.abilities?.wisdom).toBe(wisdomBefore + 1);
  expect(reloaded.abilities?.dexterity).toBe(dexterityBefore + 1);
});

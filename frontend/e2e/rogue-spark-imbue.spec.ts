/**
 * Reed, a level-1 human rogue, fuses one green from the kit she can reach,
 * kills the shadow the failed crypt relic raises, and imbues the shortsword
 * she is wearing. The residue and the green are both spent. Reload keeps the
 * enchantment. The character sheet shows Attack bonus +1, which is Magic Weapon
 * on that shortsword. She enchants it from the pack card, then short-rests
 * and swings at the crypt skeleton.
 * The combat turn outcome names weapon +1 on that swing. The skeleton
 * still wins the fight. She leaves for the underground river, which she can
 * reach without the vault, and the same bonus is on the kobold swing.
 * She then walks to the shrine and takes the bell errand. Caldus still
 * names Nib, and the same journal entry says the magic weapon is still
 * on her shortsword. She asks Nib for the bell. He still hands it over, and
 * the same journal entry says the magic weapon is still on her shortsword.
 * She returns the bell. Caldus still pays the same gold, and that entry
 * ends with the same sentence. She asks about the vault. He still warns
 * that the Warden guards the pit, and that entry ends with the same
 * sentence. She travels into the Vault of Echoes. The first descent still
 * raises the kobold scout, and that entry says the magic weapon catches
 * the bell-light. She finishes that scout, searches, and the stones still fall.
 * She frees the chained captive. That entry still pays the same 30 XP, and
 * it says the magic weapon is still in her hand beside the captive. The
 * scout's combat card is gone. She surveys the vault. That entry says the
 * magic weapon is still at her side. She walks to the pit rim. That entry
 * names the sword. She does not attack. The Echo shard stays unspent. The
 * Warden's level gate is unchanged.
 * Reload keeps the enchantment.
 * Five greens are still required for a catalog weapon. No encounter drops a
 * green shard. The Echo shard is never claimed.
 * This telegram id is the e2e dice identity for that relic failure and that
 * kill when she Attacks and ends the turn. Auth and character reads only.
 * No shard hooks. Playwright ≠ Telegram WebView.
 */
import { expect, test, type Page } from '@playwright/test';
import { fetchCharacterState, syncPlayScreen } from './chapter-one-e2e-helpers.ts';
import {
  dismissTurnMomentIfPresent,
  mapTravelHandlingCombat,
  resolveOpenCombatViaUi,
  submitAdventureAction,
} from './chapter-one-complete-ui-helpers.ts';
import {
  apiTelegramToken,
  completeCharacterWizard,
  mockTelegramWebApp,
  playStreamResponse,
  signedTelegramInitData,
  waitForAdventureComposerIdle,
  waitForAdventureComposerReady,
  waitForCharacterInventoryIdle,
} from './telegram.ts';
import { E2E_TELEGRAM_ID } from './test-config.ts';

const ROGUE_NAME = 'Reed';
const JOURNAL = /adventure journal|dobrodru[zž]n[yýií]?\s*den[ií]k|den[ií]k dobrodru[zž]stv/i;
const SPARES = ['dagger', 'shortbow', 'shortsword', 'leather armor', 'handaxe', 'spear'] as const;

type GearRow = {
  name?: string;
  equipped?: boolean;
  attack_bonus?: number;
  crafted_from_green?: boolean;
  enchantment?: { spell?: string; attack_bonus?: number };
};

function countItem(inventory: string[] | undefined, label: string): number {
  const needle = label.toLowerCase();
  return (inventory ?? []).filter(item => item.toLowerCase() === needle).length;
}

function shortsword(state: object): GearRow | undefined {
  const rows = (state as { item_instances?: GearRow[] }).item_instances ?? [];
  return rows.find(row => row.name?.toLowerCase() === 'shortsword');
}

async function clickChipOrSubmit(page: Page, interactionId: string, text: string) {
  const chip = page.locator(`[data-interaction-id="${interactionId}"]`);
  if (await chip.isVisible().catch(() => false)) {
    await dismissTurnMomentIfPresent(page);
    const stream = playStreamResponse(page);
    await chip.click();
    await stream;
    await waitForAdventureComposerIdle(page);
    return;
  }
  await submitAdventureAction(page, text);
}

/** Combat replaces the adventure composer, so the relic chip must not wait for Send. */
async function clickChipIntoCombat(page: Page, interactionId: string, text: string) {
  const chip = page.locator(`[data-interaction-id="${interactionId}"]`);
  await dismissTurnMomentIfPresent(page);
  if (await chip.isVisible().catch(() => false)) {
    const stream = playStreamResponse(page);
    await chip.click();
    await stream;
  } else {
    await submitAdventureAction(page, text);
  }
  await dismissTurnMomentIfPresent(page);
  await syncPlayScreen(page);
}

test('Rogue: one green, the first shadow spark, and Magic Weapon on the worn shortsword', async ({ page, request }) => {
  test.setTimeout(300_000);
  const initData = signedTelegramInitData(E2E_TELEGRAM_ID.rogueSparkImbue);
  await mockTelegramWebApp(page, initData);
  await page.goto('/');
  await completeCharacterWizard(page, {
    name: ROGUE_NAME,
    race: 'Human',
    characterClass: 'Rogue',
    background: 'Criminal',
  });
  await waitForAdventureComposerReady(page);

  const characterId = await page.evaluate(() => localStorage.getItem('active_character_id'));
  expect(characterId).toBeTruthy();
  const token = await apiTelegramToken(request, initData);

  let state = await fetchCharacterState(request, token, characterId!);
  expect(state.character_class).toBe('rogue');
  expect(state.name).toBe(ROGUE_NAME);
  expect(state.level).toBe(1);
  expect(/Whispering Cellar|Šeptající/i.test(state.location ?? '')).toBeTruthy();
  expect(shortsword(state)?.equipped).toBe(true);
  expect(countItem(state.inventory, 'Echo shard')).toBe(0);
  expect(countItem(state.inventory, 'Green shard')).toBe(0);
  expect(countItem(state.inventory, 'spark residue')).toBe(0);

  await mapTravelHandlingCombat(page, request, token, characterId!, /Goblin Market|Gobliní trh/i);
  await submitAdventureAction(page, 'prohledej harampádí');
  const journal = page.getByRole('log', { name: JOURNAL });
  await expect(journal).toContainText(/you find a handaxe/i);

  await mapTravelHandlingCombat(page, request, token, characterId!, /Underground River|Podzemní/i);
  await mapTravelHandlingCombat(page, request, token, characterId!, /Forgotten Crypt|Zapomenut/i);
  await submitAdventureAction(page, 'search the collapsed biers');
  await expect(journal).toContainText(/spear lies across a collapsed bier/i);
  state = await fetchCharacterState(request, token, characterId!);
  expect(countItem(state.inventory, 'spear')).toBe(1);
  expect(countItem(state.inventory, 'Echo shard')).toBe(0);
  expect(state.in_combat).toBeFalsy();

  await clickChipOrSubmit(page, 'crypt.inspect_sarcophagus', 'inspect the cracked sarcophagus');
  await clickChipIntoCombat(page, 'crypt.investigate_relic', 'investigate the relic');
  state = await fetchCharacterState(request, token, characterId!);
  expect(state.quest_flags?.crypt_echo_shadow_spawned).toBe(true);
  expect(state.quest_flags?.crypt_relic_claimed).toBeFalsy();
  expect(state.in_combat).toBe(true);
  expect(state.combatant?.name ?? '').toMatch(/Shadow/i);
  expect(countItem(state.inventory, 'Echo shard')).toBe(0);

  await resolveOpenCombatViaUi(page, request, token, characterId!);
  state = await fetchCharacterState(request, token, characterId!);
  expect(state.in_combat).toBeFalsy();
  expect(state.hp ?? 0).toBeGreaterThan(1);
  expect(/Forgotten Crypt|Zapomenut/i.test(state.location ?? '')).toBeTruthy();
  expect(countItem(state.inventory, 'spark residue')).toBe(1);
  expect(countItem(state.inventory, 'Echo shard')).toBe(0);
  expect(state.quest_flags?.shadow_spark_residue).toBe(true);
  await expect(journal).toContainText(/spark residue/i);
  await expect(journal).toContainText(/Attack roll: \d+ \(d20 \+\d+\)/i);

  await submitAdventureAction(page, 'take off the leather armor');
  await expect(journal).toContainText(/remove your armor/i);

  for (const label of SPARES) {
    state = await fetchCharacterState(request, token, characterId!);
    if (countItem(state.inventory, 'White shard') >= 5) break;
    await submitAdventureAction(page, `dismantle the ${label}`);
  }

  state = await fetchCharacterState(request, token, characterId!);
  expect(countItem(state.inventory, 'White shard')).toBe(5);
  expect(countItem(state.inventory, 'Green shard')).toBe(0);
  expect(countItem(state.inventory, 'spark residue')).toBe(1);
  expect(countItem(state.inventory, 'Echo shard')).toBe(0);
  expect(shortsword(state)?.equipped).toBe(true);

  await submitAdventureAction(page, 'fuse the white shards');
  await expect(journal).toContainText(/five white shards fuse into one green shard/i);
  state = await fetchCharacterState(request, token, characterId!);
  expect(countItem(state.inventory, 'Green shard')).toBe(1);
  expect(countItem(state.inventory, 'spark residue')).toBe(1);

  const nav = page.getByRole('navigation', { name: /Main navigation|Hlavní navigace/i });
  await nav.getByRole('button', { name: /^Character$|^Postava$/i }).click();
  await waitForCharacterInventoryIdle(page);
  const pack = page.getByTestId('inventory-fantasy-pack');
  await pack.getByRole('button', { name: /shortsword|krátký meč/i }).click();
  await page.getByRole('button', { name: /^Imbue magic weapon$|^Očarovat magickou zbraň$/i }).click();
  await waitForCharacterInventoryIdle(page);
  await expect(pack.getByRole('button', { name: /Green shard|zelený střep/i })).toHaveCount(0);
  await expect(pack.getByRole('button', { name: /spark residue|jiskřiv/i })).toHaveCount(0);
  state = await fetchCharacterState(request, token, characterId!);
  expect(countItem(state.inventory, 'Green shard')).toBe(0);
  expect(countItem(state.inventory, 'spark residue')).toBe(0);
  expect(countItem(state.inventory, 'Echo shard')).toBe(0);
  expect(shortsword(state)?.enchantment?.spell).toBe('magic weapon');
  expect(shortsword(state)?.attack_bonus).toBe(1);
  expect(shortsword(state)?.crafted_from_green).toBeFalsy();

  await nav.getByRole('button', { name: /^Adventure$|^Hra$/i }).click();
  await waitForAdventureComposerReady(page);
  await expect(journal).toContainText(/imbue shortsword with magic weapon/i);

  await submitAdventureAction(page, 'take a short rest');
  await expect(journal).toContainText(/short rest and recover/i);
  await submitAdventureAction(page, 'attack the skeleton');
  await expect(page.locator('.combat-result-chip', { hasText: /weapon \+1|zbraň \+1/i })).toBeVisible({
    timeout: 15_000,
  });
  await resolveOpenCombatViaUi(page, request, token, characterId!);
  await dismissTurnMomentIfPresent(page);
  const revive = page.getByRole('button', { name: /Revive hero|Obnovit hrdinu/i });
  if (await revive.isVisible().catch(() => false)) {
    await revive.click();
  }
  await dismissTurnMomentIfPresent(page);
  await expect(journal).toContainText(/\(d20 \+6, weapon \+1\)/i);
  state = await fetchCharacterState(request, token, characterId!);
  expect(state.in_combat).toBeFalsy();
  expect(shortsword(state)?.enchantment?.spell).toBe('magic weapon');
  expect(countItem(state.inventory, 'Echo shard')).toBe(0);

  await mapTravelHandlingCombat(page, request, token, characterId!, /Underground River|Podzemní/i);
  state = await fetchCharacterState(request, token, characterId!);
  expect(/Underground River|Podzemní/i.test(state.location ?? '')).toBeTruthy();
  expect(shortsword(state)?.enchantment?.spell).toBe('magic weapon');
  expect(shortsword(state)?.attack_bonus).toBe(1);
  expect(shortsword(state)?.equipped).toBe(true);
  await submitAdventureAction(page, 'attack the kobold');
  const koboldEntry = journal.locator('article').filter({ hasText: /attack the kobold/i }).last();
  await expect(koboldEntry).toContainText(/weapon \+1|zbraň \+1/i);
  await expect(page.getByTestId('turn-delta-strip')).toContainText(/weapon \+1|zbraň \+1/i);
  state = await fetchCharacterState(request, token, characterId!);
  if (state.in_combat) {
    await resolveOpenCombatViaUi(page, request, token, characterId!);
    await dismissTurnMomentIfPresent(page);
    if (await revive.isVisible().catch(() => false)) {
      await revive.click();
    }
    await dismissTurnMomentIfPresent(page);
  }
  state = await fetchCharacterState(request, token, characterId!);
  expect(/Underground River|Podzemní/i.test(state.location ?? '')).toBeTruthy();
  expect(shortsword(state)?.enchantment?.spell).toBe('magic weapon');

  await mapTravelHandlingCombat(page, request, token, characterId!, /Sunken Corridor|Potopen/i);
  const shrineTrip = page.getByRole('button', {
    name: /Travel to The Shrine of the Forgotten|Cesta ke Svatyni zapomenutých/i,
  });
  if (await shrineTrip.isVisible().catch(() => false)) {
    const streamDone = playStreamResponse(page);
    await shrineTrip.click();
    await streamDone;
  } else {
    await submitAdventureAction(page, 'travel to The Shrine of the Forgotten');
  }
  await dismissTurnMomentIfPresent(page);
  state = await fetchCharacterState(request, token, characterId!);
  if (state.in_combat) {
    await resolveOpenCombatViaUi(page, request, token, characterId!);
    await dismissTurnMomentIfPresent(page);
    const downed = page.getByRole('button', { name: /Revive hero|Obnovit hrdinu/i });
    if (await downed.isVisible().catch(() => false)) await downed.click();
    await dismissTurnMomentIfPresent(page);
  }
  state = await fetchCharacterState(request, token, characterId!);
  expect(/Shrine|Svatyn/i.test(state.location ?? '')).toBeTruthy();
  expect(state.quest_flags?.vault_unlocked).toBeFalsy();
  expect(shortsword(state)?.enchantment?.spell).toBe('magic weapon');
  expect(shortsword(state)?.equipped).toBe(true);
  await submitAdventureAction(page, 'talk to Caldus about the shrine bell');
  const bellTalk = journal.locator('article').filter({ hasText: /talk to Caldus about the shrine bell/i }).last();
  await expect(bellTalk).toContainText(/stolen shrine bell/i);
  await expect(bellTalk).toContainText(/magic weapon still resting on your shortsword/i);
  state = await fetchCharacterState(request, token, characterId!);
  expect(state.quest_flags?.bell_quest_accepted).toBe(true);
  expect(state.quest_flags?.vault_unlocked).toBeFalsy();
  expect(shortsword(state)?.enchantment?.spell).toBe('magic weapon');

  const marketTrip = page.getByRole('button', {
    name: /Travel to The Goblin Market|Cesta na Gobliní trh/i,
  });
  if (await marketTrip.isVisible().catch(() => false)) {
    const streamDone = playStreamResponse(page);
    await marketTrip.click();
    await streamDone;
  } else {
    await mapTravelHandlingCombat(page, request, token, characterId!, /Goblin Market|Gobliní trh/i);
  }
  await dismissTurnMomentIfPresent(page);
  state = await fetchCharacterState(request, token, characterId!);
  if (state.in_combat) {
    await resolveOpenCombatViaUi(page, request, token, characterId!);
    await dismissTurnMomentIfPresent(page);
    const downed = page.getByRole('button', { name: /Revive hero|Obnovit hrdinu/i });
    if (await downed.isVisible().catch(() => false)) await downed.click();
    await dismissTurnMomentIfPresent(page);
  }
  state = await fetchCharacterState(request, token, characterId!);
  expect(/Goblin Market|Gobliní trh/i.test(state.location ?? '')).toBeTruthy();
  expect(shortsword(state)?.enchantment?.spell).toBe('magic weapon');
  await submitAdventureAction(page, 'ask Nib about the shrine bell');
  const nibTalk = journal.locator('article').filter({ hasText: /ask Nib about the shrine bell/i }).last();
  await expect(nibTalk).toContainText(/hands you the shrine bell/i);
  await expect(nibTalk).toContainText(/magic weapon still resting on your shortsword/i);
  state = await fetchCharacterState(request, token, characterId!);
  expect(state.quest_flags?.bell_acquired).toBe(true);
  expect(state.quest_flags?.vault_unlocked).toBeFalsy();
  expect(shortsword(state)?.enchantment?.spell).toBe('magic weapon');

  const homeTrip = page.getByRole('button', {
    name: /Travel to The Shrine of the Forgotten|Cesta ke Svatyni zapomenutých/i,
  });
  if (await homeTrip.isVisible().catch(() => false)) {
    const streamDone = playStreamResponse(page);
    await homeTrip.click();
    await streamDone;
  } else {
    await submitAdventureAction(page, 'travel to The Shrine of the Forgotten');
  }
  await dismissTurnMomentIfPresent(page);
  state = await fetchCharacterState(request, token, characterId!);
  if (state.in_combat) {
    await resolveOpenCombatViaUi(page, request, token, characterId!);
    await dismissTurnMomentIfPresent(page);
    const downed = page.getByRole('button', { name: /Revive hero|Obnovit hrdinu/i });
    if (await downed.isVisible().catch(() => false)) await downed.click();
    await dismissTurnMomentIfPresent(page);
  }
  state = await fetchCharacterState(request, token, characterId!);
  expect(/Shrine|Svatyn/i.test(state.location ?? '')).toBeTruthy();
  await submitAdventureAction(page, 'return the shrine bell to Caldus');
  const returned = journal.locator('article').filter({ hasText: /return the shrine bell/i }).last();
  await expect(returned).toContainText(/gold pieces/i);
  await expect(returned).toContainText(/magic weapon still resting on your shortsword/i);
  state = await fetchCharacterState(request, token, characterId!);
  expect(state.quest_flags?.bell_quest_complete).toBe(true);
  expect(state.quest_flags?.vault_unlocked).toBeFalsy();
  expect(shortsword(state)?.enchantment?.spell).toBe('magic weapon');

  await submitAdventureAction(page, 'talk to Caldus about the vault of echoes');
  const vaultTalk = journal.locator('article').filter({ hasText: /vault of echoes/i }).last();
  await expect(vaultTalk).toContainText(/Bell Warden still guards the pit/i);
  await expect(vaultTalk).toContainText(/need experience before the pit/i);
  await expect(vaultTalk).toContainText(/magic weapon still resting on your shortsword/i);
  state = await fetchCharacterState(request, token, characterId!);
  expect(state.quest_flags?.vault_unlocked).toBe(true);
  expect(shortsword(state)?.enchantment?.spell).toBe('magic weapon');

  await submitAdventureAction(page, 'travel to The Sunken Corridor');
  await dismissTurnMomentIfPresent(page);
  state = await fetchCharacterState(request, token, characterId!);
  if (state.in_combat) {
    await resolveOpenCombatViaUi(page, request, token, characterId!);
    await dismissTurnMomentIfPresent(page);
    const downed = page.getByRole('button', { name: /Revive hero|Obnovit hrdinu/i });
    if (await downed.isVisible().catch(() => false)) await downed.click();
    await dismissTurnMomentIfPresent(page);
    state = await fetchCharacterState(request, token, characterId!);
  }
  expect(/Sunken Corridor|Potopen/i.test(state.location ?? '')).toBeTruthy();

  await submitAdventureAction(page, 'travel to The Vault of Echoes');
  const descentCard = page.getByRole('region', { name: /Latest combat beat|Poslední bojový moment|Poslední moment boje/i });
  await expect(descentCard).toContainText(/Vault of Echoes|Komnat/i);
  await expect(descentCard).toContainText(/magic weapon still resting on your shortsword/i);
  await expect(descentCard).toContainText(/catches the bell-light/i);
  await expect(descentCard).not.toContainText(/Underground River|Podzemní řeka/i);
  await expect(descentCard).not.toContainText(/takes it without wasted words/i);
  state = await fetchCharacterState(request, token, characterId!);
  expect(state.location).toBe('The Vault of Echoes');
  expect(state.location).not.toBe("The Bell Warden's Pit");
  expect(state.in_combat).toBe(true);
  expect(shortsword(state)?.enchantment?.spell).toBe('magic weapon');

  await resolveOpenCombatViaUi(page, request, token, characterId!);
  await dismissTurnMomentIfPresent(page);
  const scoutDown = page.getByRole('button', { name: /Revive hero|Obnovit hrdinu/i });
  if (await scoutDown.isVisible().catch(() => false)) await scoutDown.click();
  await dismissTurnMomentIfPresent(page);
  state = await fetchCharacterState(request, token, characterId!);
  expect(state.in_combat).toBe(false);
  expect(state.location).toBe('The Vault of Echoes');

  await submitAdventureAction(page, 'search the vault');
  const stones = journal.locator('article').filter({ hasText: /loose stones shake free/i }).last();
  await expect(stones).toBeVisible();
  const combatCard = page.getByRole('region', { name: /Latest combat beat|Poslední bojový moment|Poslední moment boje/i });
  await expect(combatCard).toBeHidden();

  await submitAdventureAction(page, 'free the prisoner');
  const freed = journal.locator('article').filter({ hasText: /chains give way/i }).last();
  await expect(freed).toContainText(/30 XP/i);
  await expect(freed).toContainText(/magic weapon still resting on your shortsword/i);
  await expect(freed).toContainText(/still in your hand beside the captive/i);
  await expect(combatCard).toBeHidden();
  state = await fetchCharacterState(request, token, characterId!);
  expect(state.quest_flags?.vault_falling_stones_triggered).toBe(true);
  expect(state.quest_flags?.mc_freed_prisoner).toBe(true);
  expect(state.location).toBe('The Vault of Echoes');
  expect(state.location).not.toBe("The Bell Warden's Pit");
  expect(shortsword(state)?.enchantment?.spell).toBe('magic weapon');

  await submitAdventureAction(page, 'search The Vault of Echoes');
  state = await fetchCharacterState(request, token, characterId!);
  if (state.in_combat) {
    const surveyCard = page.getByRole('region', { name: /Latest combat beat|Poslední bojový moment|Poslední moment boje/i });
    await expect(surveyCard).toContainText(/on this survey/i);
    await expect(surveyCard).toContainText(/magic weapon still resting on your shortsword/i);
    await expect(surveyCard).not.toContainText(/Underground River|Podzemní řeka/i);
    await resolveOpenCombatViaUi(page, request, token, characterId!);
    await dismissTurnMomentIfPresent(page);
  } else {
    const survey = journal.locator('article').filter({ hasText: /on this survey/i }).last();
    await expect(survey).toContainText(/reveals nothing new/i);
    await expect(survey).toContainText(/magic weapon still resting on your shortsword/i);
    await expect(survey).toContainText(/still at your side/i);
    await expect(combatCard).toBeHidden();
  }
  state = await fetchCharacterState(request, token, characterId!);
  expect(countItem(state.inventory, 'Echo shard')).toBe(0);
  expect(state.location).toBe('The Vault of Echoes');
  expect(state.location).not.toBe("The Bell Warden's Pit");
  expect(shortsword(state)?.enchantment?.spell).toBe('magic weapon');

  await submitAdventureAction(page, "travel to The Bell Warden's Pit");
  const pit = journal.locator('article').filter({ hasText: /on the pit's rim/i }).last();
  await expect(pit).toContainText(/magic weapon still resting on your shortsword/i);
  await expect(pit).toContainText(/still at your side/i);
  await expect(pit).toContainText(/Bell Warden stirs/i);
  await expect(combatCard).toBeHidden();
  state = await fetchCharacterState(request, token, characterId!);
  expect(state.in_combat).toBe(false);
  expect(state.location).toBe("The Bell Warden's Pit");
  expect(countItem(state.inventory, 'Echo shard')).toBe(0);
  expect(shortsword(state)?.enchantment?.spell).toBe('magic weapon');

  await page.reload();
  const continueBtn = page.locator('[data-action="continue-adventure"]');
  await expect(continueBtn).toBeVisible({ timeout: 20_000 });
  await continueBtn.click();
  await waitForAdventureComposerReady(page);
  await expect(page.getByRole('region', { name: /Latest combat beat|Poslední bojový moment|Poslední moment boje/i })).toBeHidden();
  const kept = await fetchCharacterState(
    request,
    await apiTelegramToken(request, initData),
    characterId!,
  );
  expect(kept.name).toBe(ROGUE_NAME);
  expect(countItem(kept.inventory, 'Green shard')).toBe(0);
  expect(countItem(kept.inventory, 'spark residue')).toBe(0);
  expect(countItem(kept.inventory, 'Echo shard')).toBe(0);
  expect(shortsword(kept)?.enchantment?.spell).toBe('magic weapon');
  expect(shortsword(kept)?.attack_bonus).toBe(1);
  expect(shortsword(kept)?.equipped).toBe(true);
  expect(kept.quest_flags?.vault_unlocked).toBe(true);
  expect(kept.quest_flags?.mc_freed_prisoner).toBe(true);
  expect(kept.location).toBe("The Bell Warden's Pit");
  expect(await page.evaluate(() => localStorage.getItem('active_character_id'))).toBe(characterId);

  await nav.getByRole('button', { name: /^Character$|^Postava$/i }).click();
  await waitForCharacterInventoryIdle(page);
  await expect(page.getByText(/Attack bonus:\s*\+1|Bonus k útoku:\s*\+1/)).toBeVisible();
});

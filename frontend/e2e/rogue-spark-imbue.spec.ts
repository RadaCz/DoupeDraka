/**
 * Phase 1 primary Mini App journey (Complete Player Experience Stage A+).
 *
 * Reed: fresh Human Rogue → gameplay craft (no API story/inventory/flag seeds) →
 * Bandit choice + Caldus briefing → natural bell/vault progression → free captive →
 * Bell Warden with the real +1 weapon, Rogue Sneak Attack, and DC 11 Chorus →
 * Caldus report → reload keeps the complete campaign state.
 *
 * Supporting craft-to-pit narration checks stay. Warden/vault gates unchanged.
 * Echo shard unspent. Auth + read-only state only. Playwright ≠ Telegram WebView.
 *
 * Telegram id `rogueSparkImbue` is the e2e dice identity for the crypt relic
 * failure and the Attack / End turn shadow kill. Name must stay Reed.
 */
import { expect, test, type Page } from '@playwright/test';
import { fetchCharacterEvents, fetchCharacterState, syncPlayScreen } from './chapter-one-e2e-helpers.ts';
import {
  completeBanditEvidenceAndRefuseViaUi,
  defeatBellWardenViaUiOnly,
  dismissTurnMomentIfPresent,
  mapTravelHandlingCombat,
  presentLedgerToCaldusViaUi,
  recoverAtSafeHubViaUi,
  resolveOpenCombatViaUi,
  resumeAdventureAfterReload,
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
  enchantment?: { spell?: string; attack_bonus?: number; damage_bonus?: number };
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

test('Rogue primary: craft through chapter_one_complete, Caldus report, reload', async ({ page, request }) => {
  test.setTimeout(600_000);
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
  expect(shortsword(state)?.enchantment?.damage_bonus).toBe(1);
  expect(shortsword(state)?.crafted_from_green).toBeFalsy();

  await nav.getByRole('button', { name: /^Adventure$|^Hra$/i }).click();
  await waitForAdventureComposerReady(page);
  await expect(journal).toContainText(/imbue shortsword with magic weapon/i);

  await submitAdventureAction(page, 'take a short rest');
  await expect(journal).toContainText(/short rest/i);
  await expect(journal).toContainText(/short rest and recover|already at full health/i);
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
  expect(shortsword(state)?.enchantment?.damage_bonus).toBe(1);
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
  await submitAdventureAction(page, 'inspect the brass token in the silt');
  state = await fetchCharacterState(request, token, characterId!);
  expect(state.quest_flags?.disc_clue_sunken_corridor).toBe(true);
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
  await submitAdventureAction(page, 'confront Nib with the broken-moon brass token');
  state = await fetchCharacterState(request, token, characterId!);
  expect(state.quest_flags?.corridor_brass_moon_pressed_on_nib).toBe(true);
  await submitAdventureAction(page, 'ask Nib about the shrine bell');
  const nibTalk = journal.locator('article').filter({ hasText: /ask Nib about the shrine bell/i }).last();
  await expect(nibTalk).toContainText(/recognizes .*broken.moon token as proof.*hands it over/i);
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

  // Keep the bandit decision inside the same campaign path: refusal opens the IOU/Nib
  // aftermath, while the recovered ledger gives Caldus a real Warden Chorus preparation.
  await completeBanditEvidenceAndRefuseViaUi(page, request, token, characterId!);
  state = await fetchCharacterState(request, token, characterId!);
  expect(state.quest_flags?.bandit_shrine_evidence).toBe(true);
  expect(state.quest_flags?.mc_refused_bandit).toBe(true);
  expect(state.quest_flags?.mc_bandit_refuse_iou_collected).toBe(true);

  await presentLedgerToCaldusViaUi(page, request, token, characterId!);
  state = await fetchCharacterState(request, token, characterId!);
  expect(state.quest_flags?.vault_briefed_bandits).toBe(true);
  await expect(journal).toContainText(/Bell Chorus|bandit ledger|shrine goods ledger/i);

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

  await clickChipOrSubmit(page, 'vault.free_prisoner', 'free the prisoner');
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
  expect(state.level, 'Bell return, ledger resolution, descent, and captive rescue must reach level 3 naturally').toBeGreaterThanOrEqual(3);
  expect(state.quest_flags?.vault_first_descent_story_awarded).toBe(true);
  expect(state.quest_flags?.story_xp_bandit_evidence_awarded).toBe(true);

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
  expect(state.quest_flags?.mc_freed_prisoner).toBe(true);
  expect(state.quest_flags?.vault_briefed_bandits).toBe(true);
  expect(state.quest_flags?.chapter_one_complete).toBeFalsy();

  // Mid-path reload: craft + captive still true before the Warden.
  await page.reload();
  await resumeAdventureAfterReload(page);
  await waitForAdventureComposerReady(page);
  await expect(page.getByRole('region', { name: /Latest combat beat|Poslední bojový moment|Poslední moment boje/i })).toBeHidden();
  let activeToken = await apiTelegramToken(request, initData);
  let kept = await fetchCharacterState(request, activeToken, characterId!);
  expect(kept.name).toBe(ROGUE_NAME);
  expect(countItem(kept.inventory, 'Green shard')).toBe(0);
  expect(countItem(kept.inventory, 'spark residue')).toBe(0);
  expect(countItem(kept.inventory, 'Echo shard')).toBe(0);
  expect(shortsword(kept)?.enchantment?.spell).toBe('magic weapon');
  expect(shortsword(kept)?.attack_bonus).toBe(1);
  expect(shortsword(kept)?.equipped).toBe(true);
  expect(kept.quest_flags?.vault_unlocked).toBe(true);
  expect(kept.quest_flags?.mc_freed_prisoner).toBe(true);
  expect(kept.quest_flags?.bandit_shrine_evidence).toBe(true);
  expect(kept.quest_flags?.mc_refused_bandit).toBe(true);
  expect(kept.quest_flags?.mc_bandit_refuse_iou_collected).toBe(true);
  expect(kept.quest_flags?.vault_briefed_bandits).toBe(true);
  expect(kept.level, 'The same saved campaign must still meet the Warden gate').toBeGreaterThanOrEqual(3);
  expect(kept.location).toBe("The Bell Warden's Pit");
  expect(await page.evaluate(() => localStorage.getItem('active_character_id'))).toBe(characterId);

  expect(shortsword(kept)?.enchantment?.spell).toBe('magic weapon');
  expect(kept.quest_flags?.mc_freed_prisoner).toBe(true);

  await recoverAtSafeHubViaUi(page, request, activeToken, characterId!);
  activeToken = await apiTelegramToken(request, initData);
  const beforeWardenEvents = await fetchCharacterEvents(request, activeToken, characterId!, 100);
  const beforeWardenEventIds = new Set(beforeWardenEvents.map(event => event.id));
  activeToken = await defeatBellWardenViaUiOnly(page, request, activeToken, characterId!, initData);
  kept = await fetchCharacterState(request, activeToken, characterId!);
  expect(kept.quest_flags?.chapter_one_complete).toBe(true);
  expect(kept.quest_flags?.mc_freed_prisoner).toBe(true);
  expect(shortsword(kept)?.enchantment?.spell).toBe('magic weapon');
  expect(shortsword(kept)?.attack_bonus).toBe(1);
  expect(countItem(kept.inventory, 'Echo shard')).toBe(0);
  expect(kept.quest_flags?.vault_briefed_bandits_spent).toBe(true);

  // Read the engine's persisted combat beats, not narrator prose: the ledger changed
  // the Chorus DC, the imbued weapon landed a +1 hit, and Rogue Hide enabled Sneak Attack.
  const afterWardenEvents = await fetchCharacterEvents(request, activeToken, characterId!, 100);
  const wardenEvents = afterWardenEvents.filter(event => !beforeWardenEventIds.has(event.id));
  const wardenBeats = wardenEvents.flatMap(event => {
    const resolution = (event.resolution ?? {}) as Record<string, unknown>;
    const beats = Array.isArray(resolution.beats) ? resolution.beats as Record<string, unknown>[] : [];
    return beats;
  });
  expect(
    wardenBeats.some(beat =>
      beat.kind === 'attack'
      && beat.actor === 'hero'
      && Number(beat.item_attack_bonus) === 1
      && Number(beat.item_damage_bonus) === 1
      && typeof beat.attack_roll === 'object'
      && beat.attack_roll !== null
      && Number((beat.attack_roll as Record<string, unknown>).total) >= Number(beat.target_ac)
      && String(beat.outcome).toLowerCase().includes('hit')),
    'A real Warden hit must use Magic Weapon’s +1 in the engine attack roll',
  ).toBe(true);
  const chorusSave = wardenBeats.find(beat =>
    beat.kind === 'saving_throw'
    && beat.source_id === 'bell_warden_bell_chorus'
    && Number(beat.dc) === 11);
  expect(chorusSave, 'Bandit evidence briefed by Caldus must resolve the Warden Chorus at DC 11').toBeTruthy();
  const chorusRoll = chorusSave?.roll as Record<string, unknown> | undefined;
  expect(chorusRoll, 'Chorus save must carry the resolver roll').toBeTruthy();
  expect(Number(chorusRoll!.modifier)).toBe(Number(chorusRoll!.total) - Number(chorusRoll!.natural));
  const chorusBreakdown = Array.isArray(chorusRoll!.modifier_breakdown)
    ? chorusRoll!.modifier_breakdown as Array<{ source?: string; value?: number }>
    : [];
  expect(chorusBreakdown.some(part => part.source === 'bless')).toBe(false);
  expect(chorusBreakdown.some(part => part.source === 'ability')).toBe(true);
  const chorusNatural = Number(chorusRoll!.natural);
  const chorusTotal = Number(chorusRoll!.total);
  const chorusOk = Boolean(chorusSave?.success);
  // The play screen intentionally shows only its newest beat. Verify older mechanics
  // through the full saved Journal screen instead of hidden feed DOM.
  const chorusRollLine = new RegExp(
    `(?:wisdom|WIS|Záchranný hod).*${chorusNatural}.*${chorusTotal}.*(?:vs DC 11|vs OČ 11).*(?:${chorusOk ? 'success|úspěch' : 'failure|neúspěch'})`,
    'i',
  );
  await nav.getByRole('button', { name: /More|Více/i }).click();
  await page.getByRole('button', { name: /Journal|Deník/i }).click();
  await expect(page.getByRole('heading', { name: /Journal|Deník/i })).toBeVisible();
  const historyJournal = page.getByRole('log', { name: JOURNAL });
  await expect(historyJournal).toBeVisible();
  const chorusRollDisclosure = historyJournal
    .locator('details.journal-mechanics-fold')
    .filter({ hasText: chorusRollLine });
  await expect(
    chorusRollDisclosure,
    'The saved Chorus roll must remain available in the journal mechanics disclosure',
  ).toHaveCount(1);
  await expect(chorusRollDisclosure).toBeVisible();
  await chorusRollDisclosure.locator('summary').click();
  await expect(historyJournal).toContainText(chorusRollLine);
  await nav.getByRole('button', { name: /^Adventure$|^Hra$/i }).click();
  await expect(journal).toBeVisible();
  expect(
    wardenBeats.some(beat =>
      beat.kind === 'damage'
      && beat.source === 'sneak_attack'
      && Number(beat.damage) > 0
      && typeof beat.roll === 'object'
      && beat.roll !== null
      && String((beat.roll as Record<string, unknown>).dice).includes('d6')),
    'Rogue Hide must resolve Sneak Attack as engine-recorded damage on a Warden hit',
  ).toBe(true);
  await expect(journal).toContainText(/(?:Sneak Attack|Kradmý útok): \+\d+ (?:damage|poškození)/);
  await expect(journal).toContainText(/(?:Magic Weapon|Magická zbraň) \(\+1 (?:damage|poškození)\)/);

  await expect(journal).toContainText(
    /cannot use a reaction in round one|gratitude still echoes|cannot marshal a reaction|scribe you freed/i,
    { timeout: 60_000 },
  );

  await mapTravelHandlingCombat(page, request, activeToken, characterId!, /Shrine|Forgotten|Svatyn/i);
  await syncPlayScreen(page);
  let reported = Boolean(
    (await fetchCharacterState(request, activeToken, characterId!)).quest_flags?.caldus_warden_victory_reported,
  );
  if (!reported) {
    const reportChip = page.locator('[data-interaction-id="shrine.report_warden_victory"]');
    if (await reportChip.isVisible().catch(() => false)) {
      const stream = playStreamResponse(page);
      await reportChip.click();
      await stream;
      await waitForAdventureComposerIdle(page);
    } else {
      await submitAdventureAction(page, 'talk to Caldus about the Bell Warden');
    }
  }
  await expect.poll(async () => {
    const snap = await fetchCharacterState(request, activeToken, characterId!);
    return Boolean(snap.quest_flags?.caldus_warden_victory_reported);
  }, { timeout: 30_000 }).toBe(true);
  kept = await fetchCharacterState(request, activeToken, characterId!);
  expect(kept.quest_flags?.caldus_warden_victory_reported).toBe(true);
  expect(kept.quest_flags?.chapter_one_complete).toBe(true);
  expect(kept.quest_flags?.mc_freed_prisoner).toBe(true);
  await expect(journal).toContainText(
    /chained scribe|freeing the Vault|mercy that blunted|Warden's first strike|osvobo/i,
    { timeout: 20_000 },
  );

  // Final reload: chapter complete + craft + moral fork still true.
  const beforeHp = kept.hp;
  const beforeLevel = kept.level;
  await page.reload();
  await resumeAdventureAfterReload(page);
  await waitForAdventureComposerReady(page);
  activeToken = await apiTelegramToken(request, initData);
  const finished = await fetchCharacterState(request, activeToken, characterId!);
  expect(finished.name).toBe(ROGUE_NAME);
  expect(finished.quest_flags?.chapter_one_complete).toBe(true);
  expect(finished.quest_flags?.caldus_warden_victory_reported).toBe(true);
  expect(finished.quest_flags?.mc_freed_prisoner).toBe(true);
  expect(finished.quest_flags?.bandit_shrine_evidence).toBe(true);
  expect(finished.quest_flags?.mc_refused_bandit).toBe(true);
  expect(finished.quest_flags?.mc_bandit_refuse_iou_collected).toBe(true);
  expect(finished.quest_flags?.vault_unlocked).toBe(true);
  expect(finished.quest_flags?.vault_briefed_bandits_spent).toBe(true);
  expect(finished.quest_flags?.bell_quest_complete).toBe(true);
  const finishedEvents = await fetchCharacterEvents(request, activeToken, characterId!, 100);
  const persistedChorusSave = finishedEvents
    .flatMap(event => {
      const resolution = (event.resolution ?? {}) as Record<string, unknown>;
      return Array.isArray(resolution.beats) ? resolution.beats as Record<string, unknown>[] : [];
    })
    .find(beat => beat.kind === 'saving_throw' && beat.source_id === 'bell_warden_bell_chorus');
  const persistedChorusRoll = persistedChorusSave?.roll as Record<string, unknown> | undefined;
  expect(persistedChorusRoll, 'Reloaded chorus save must keep the resolver roll').toBeTruthy();
  expect(Number(persistedChorusRoll!.modifier)).toBe(
    Number(persistedChorusRoll!.total) - Number(persistedChorusRoll!.natural),
  );
  expect(Number(persistedChorusRoll!.natural)).toBe(chorusNatural);
  expect(Number(persistedChorusRoll!.total)).toBe(chorusTotal);
  expect(Number(persistedChorusRoll!.modifier)).toBe(Number(chorusRoll!.modifier));
  await expect(journal).toContainText(new RegExp(
    `(?:wisdom|WIS|Záchranný hod).*${chorusNatural}.*${chorusTotal}.*(?:vs DC 11|vs OČ 11)`,
    'i',
  ));
  expect(finished.hp).toBe(beforeHp);
  expect(finished.level).toBe(beforeLevel);
  expect(countItem(finished.inventory, 'Green shard')).toBe(0);
  expect(countItem(finished.inventory, 'spark residue')).toBe(0);
  expect(countItem(finished.inventory, 'Echo shard')).toBe(0);
  expect(shortsword(finished)?.enchantment?.spell).toBe('magic weapon');
  expect(shortsword(finished)?.enchantment?.damage_bonus).toBe(1);
  expect(shortsword(finished)?.attack_bonus).toBe(1);
  expect(shortsword(finished)?.equipped).toBe(true);
  expect(await page.evaluate(() => localStorage.getItem('active_character_id'))).toBe(characterId);
  await expect(journal).toContainText(/Bell Warden|Strážce|chapter|kapitol|complete|dokončen|victory|vítěz/i, {
    timeout: 60_000,
  });

  await nav.getByRole('button', { name: /^Character$|^Postava$/i }).click();
  await waitForCharacterInventoryIdle(page);
  await expect(page.getByText(/Attack bonus:\s*\+1|Bonus k útoku:\s*\+1/)).toBeVisible();
});

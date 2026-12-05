/**
 * UI-only Chapter One journey helpers.
 *
 * Read-only API (auth / fetchCharacterState / waitForQuestFlag) is allowed.
 * No postGameAction travel, no __e2e seeds, no inventory/flag mutation, no forced rolls.
 */
import { expect, type APIRequestContext, type Page } from '@playwright/test';
import {
  apiTelegramToken,
  backToAdventure,
  bossLoopSnapshot,
  combatProgressSignature,
  fetchCharacterState,
  isCombatReactionPending,
  isMvpCombatDefeatRecovery,
  mapTravelTo,
  openMap,
  syncPlayScreen,
  waitForQuestFlag,
  type CharacterSnapshot,
} from './chapter-one-e2e-helpers.ts';
import { playStreamResponse, waitForAdventureComposerReady } from './telegram.ts';

const ADVENTURE_JOURNAL = /adventure journal|dobrodružn[yý] den[ií]k|den[ií]k dobrodružstv/i;
const COMBAT_DECK = /combat actions|bojové akce/i;
const ATTACK_BTN = /^Attack\b|^Útok\b/i;
const ADVANCE_BTN = /^Advance\b|^Přiblížit|^Priblizit/i;
const END_TURN_BTN = /^End turn\b|^Konec tahu\b/i;
const DEFEND_BTN = /^Defend\b|^Obrana\b|^Bránit se\b/i;
const ITEMS_HUB = /^Items\b|^Předměty\b/i;
const ABILITIES_HUB = /^Combat abilities\b|^Schopnosti\b/i;
const POTION_BTN = /healing potion|léčivý lektvar|Lecivy lektvar/i;
const DECLINE_REACTION = /decline reaction|odmítnout reakci/i;
const MELEE_REACH_FT = 5;

function distanceFt(state: CharacterSnapshot): number {
  return state.combat_tactics?.distance_ft ?? state.combat_distance_ft ?? 0;
}

function moveLeftFt(state: CharacterSnapshot): number {
  return state.combat_tactics?.movement_remaining_ft ?? state.combat_movement_remaining_ft ?? 0;
}

/** Dismiss combat victory / defeat turn-moment overlays that intercept chip clicks. */
export async function dismissTurnMomentIfPresent(page: Page) {
  const overlay = page.locator('.turn-moment-overlay');
  if (!(await overlay.first().isVisible().catch(() => false))) return;
  const continueBtn = overlay.getByRole('button', {
    name: /Continue adventure|Pokračovat v dobrodružství|Continue|Pokračovat/i,
  });
  if (await continueBtn.first().isVisible().catch(() => false)) {
    await continueBtn.first().click();
  } else {
    await page.keyboard.press('Escape');
  }
  await expect(overlay.first()).toBeHidden({ timeout: 15_000 }).catch(() => undefined);
}

/** Prefer stream + idle over journal prose (offline narration can cost ~25s/turn). */
async function waitForUiActionSettled(page: Page) {
  await expect(page.locator('button.composer-send[aria-busy="true"]')).toHaveCount(0, {
    timeout: 45_000,
  }).catch(() => undefined);
  const screen = page.locator('section.game-screen, section.combat-screen').first();
  await expect(screen).not.toHaveAttribute('aria-busy', 'true', { timeout: 20_000 }).catch(() => undefined);
  await dismissTurnMomentIfPresent(page);
}

async function clickChipFast(page: Page, pattern: RegExp) {
  await dismissTurnMomentIfPresent(page);
  const chip = page.locator('.suggested-actions-row button').filter({ hasText: pattern });
  await expect(chip.first()).toBeVisible({ timeout: 20_000 });
  const streamDone = playStreamResponse(page);
  await chip.first().click();
  await streamDone;
  await waitForUiActionSettled(page);
}

export async function submitAdventureAction(page: Page, text: string) {
  await waitForAdventureComposerReady(page);
  const composer = page.getByRole('textbox', { name: /Your action|tvoje akce|Co uděláš/i });
  await composer.fill(text);
  const streamDone = playStreamResponse(page);
  await page.getByRole('button', { name: /send action|odeslat akci/i }).click();
  await streamDone;
  await waitForUiActionSettled(page);
}

async function openCombatHub(page: Page, hub: RegExp, hubId: string) {
  const deck = page.getByRole('group', { name: COMBAT_DECK });
  const btn = deck.locator(`[data-combat-action-id="${hubId}"]`);
  if ((await btn.count()) > 0) {
    if ((await btn.getAttribute('aria-expanded')) !== 'true') await btn.click();
    return;
  }
  const labeled = deck.getByRole('button', { name: hub });
  if ((await labeled.getAttribute('aria-expanded')) !== 'true') await labeled.click();
}

async function clickDeck(
  page: Page,
  name: RegExp,
  hub?: RegExp,
) {
  const deck = page.getByRole('group', { name: COMBAT_DECK });
  await expect(deck).toBeVisible({ timeout: 20_000 });
  if (hub === ITEMS_HUB) await openCombatHub(page, hub, 'items');
  if (hub === ABILITIES_HUB) await openCombatHub(page, hub, 'abilities');
  const button = deck.getByRole('button', { name }).first();
  await expect(button).toBeEnabled({ timeout: 10_000 });
  const streamDone = page.waitForResponse(
    response => response.url().includes('/actions/stream')
      && response.request().method() === 'POST'
      && response.status() === 200,
    { timeout: 30_000 },
  );
  await button.click();
  await streamDone;
  const screen = page.locator('section.game-screen, section.combat-screen').first();
  await expect(screen).not.toHaveAttribute('aria-busy', 'true', { timeout: 10_000 });
}

/** Fight until out of combat or chapter complete. Returns whether still alive enough to continue. */
export async function resolveOpenCombatViaUi(
  page: Page,
  request: APIRequestContext,
  token: string,
  characterId: string,
  maxRounds = 48,
): Promise<{ token: string; completedChapter: boolean }> {
  let activeToken = token;
  let priorSig: string | undefined;
  let stall = 0;

  for (let round = 0; round < maxRounds; round += 1) {
    const state = await fetchCharacterState(request, activeToken, characterId);
    if (state.quest_flags?.chapter_one_complete) {
      return { token: activeToken, completedChapter: true };
    }
    if (!state.in_combat) {
      await dismissTurnMomentIfPresent(page);
      return { token: activeToken, completedChapter: false };
    }
    if ((state.hp ?? 1) <= 0 || isMvpCombatDefeatRecovery(state)) {
      return { token: activeToken, completedChapter: false };
    }

    const continueAdventure = page.getByRole('button', { name: /Continue adventure|Pokračovat/i });
    if (await continueAdventure.isVisible().catch(() => false)) {
      await continueAdventure.click();
      return { token: activeToken, completedChapter: false };
    }

    const sig = combatProgressSignature(state);
    stall = priorSig === sig ? stall + 1 : 0;
    priorSig = sig;
    expect(stall, `UI combat stall. ${bossLoopSnapshot(state, round, 'stall')}`).toBeLessThan(14);

    const deck = page.getByRole('group', { name: COMBAT_DECK });
    await expect(deck).toBeVisible({ timeout: 15_000 });

    if (state.combat_turn !== 'player') {
      if (isCombatReactionPending(state)) {
        const decline = deck.getByRole('button', { name: DECLINE_REACTION });
        if (await decline.isEnabled().catch(() => false)) {
          await clickDeck(page, DECLINE_REACTION);
          continue;
        }
      }
      await expect.poll(async () => {
        const probe = await fetchCharacterState(request, activeToken, characterId);
        return probe.combat_turn === 'player'
          || !probe.in_combat
          || Boolean(probe.quest_flags?.chapter_one_complete)
          || isCombatReactionPending(probe);
      }, { timeout: 12_000, intervals: [200, 400, 800] }).toBeTruthy();
      continue;
    }

    if (isCombatReactionPending(state)) {
      const decline = deck.getByRole('button', { name: DECLINE_REACTION });
      if (await decline.isEnabled().catch(() => false)) {
        await clickDeck(page, DECLINE_REACTION);
        continue;
      }
    }

    const flags = state.combat_flags ?? {};
    const dist = distanceFt(state);
    const move = moveLeftFt(state);
    const maxHp = state.max_hp ?? 12;
    const lowHp = (state.hp ?? maxHp) < Math.max(8, Math.floor(maxHp * 0.4));

    await openCombatHub(page, ITEMS_HUB, 'items');
    const potion = deck.getByRole('button', { name: POTION_BTN });
    if (lowHp && await potion.isEnabled().catch(() => false)) {
      await clickDeck(page, POTION_BTN, ITEMS_HUB);
      continue;
    }

    await openCombatHub(page, ABILITIES_HUB, 'abilities');
    const secondWind = deck.getByRole('button', { name: /Second Wind|Druhý dech/i });
    if (lowHp && flags.action_used && !flags.bonus_action_used && await secondWind.isEnabled().catch(() => false)) {
      await clickDeck(page, /Second Wind|Druhý dech/i, ABILITIES_HUB);
      continue;
    }

    if (flags.action_used) {
      const end = deck.getByRole('button', { name: END_TURN_BTN });
      if (await end.isEnabled().catch(() => false)) {
        await clickDeck(page, END_TURN_BTN);
        continue;
      }
    }

    if (dist > MELEE_REACH_FT && move > 0) {
      const advance = deck.getByRole('button', { name: ADVANCE_BTN });
      if (await advance.isEnabled().catch(() => false)) {
        await clickDeck(page, ADVANCE_BTN);
        continue;
      }
    }

    const attack = deck.getByRole('button', { name: ATTACK_BTN });
    if (await attack.isEnabled().catch(() => false)) {
      await clickDeck(page, ATTACK_BTN);
      const after = await fetchCharacterState(request, activeToken, characterId);
      if (after.in_combat && after.combat_turn === 'player' && after.combat_flags?.action_used) {
        const end = page.getByRole('group', { name: COMBAT_DECK }).getByRole('button', { name: END_TURN_BTN });
        if (await end.isEnabled().catch(() => false)) await clickDeck(page, END_TURN_BTN);
      }
      continue;
    }

    const end = deck.getByRole('button', { name: END_TURN_BTN });
    if (await end.isEnabled().catch(() => false)) {
      await clickDeck(page, END_TURN_BTN);
      continue;
    }

    const defend = deck.getByRole('button', { name: DEFEND_BTN });
    if (await defend.isEnabled().catch(() => false)) {
      await clickDeck(page, DEFEND_BTN);
      continue;
    }

    throw new Error(`UI combat: no legal deck button. ${bossLoopSnapshot(state, round, 'no_btn')}`);
  }

  const final = await fetchCharacterState(request, activeToken, characterId);
  throw new Error(`UI combat exceeded ${maxRounds} rounds. ${bossLoopSnapshot(final, maxRounds, 'timeout')}`);
}

export async function recoverAtSafeHubViaUi(page: Page, request: APIRequestContext, token: string, characterId: string) {
  let state = await fetchCharacterState(request, token, characterId);
  if (state.in_combat) {
    await resolveOpenCombatViaUi(page, request, token, characterId, 24);
    state = await fetchCharacterState(request, token, characterId);
  }

  const revive = page.getByRole('button', { name: /Revive hero|Obnovit hrdinu/i });
  if (await revive.isVisible().catch(() => false)) {
    await revive.click();
    await page.waitForTimeout(400);
  }
  const continueAdventure = page.getByRole('button', { name: /Continue adventure|Pokračovat/i });
  if (await continueAdventure.isVisible().catch(() => false)) {
    await continueAdventure.click();
  }

  state = await fetchCharacterState(request, token, characterId);
  // Prefer an on-site short rest before forcing a hub trek (real product path).
  if ((state.hp ?? 0) < (state.max_hp ?? 1)) {
    const shortRestChip = page.locator('.suggested-actions-row button').filter({
      hasText: /^Short rest$|^Krátký odpočinek$|^Kratky odpocinek$/i,
    });
    if (await shortRestChip.first().isVisible().catch(() => false)) {
      await clickChipFast(page, /^Short rest$|^Krátký odpočinek$|^Kratky odpocinek$/i);
      state = await fetchCharacterState(request, token, characterId);
    }
  }

  const safe = /Whispering Cellar|Shrine of the Forgotten|Goblin Market|Šeptající|Svatyn|Goblin/i;
  if ((state.hp ?? 0) < (state.max_hp ?? 1) && !safe.test(state.location ?? '')) {
    await openMap(page);
    await mapTravelTo(page, /Whispering Cellar|Šeptající/i);
    await backToAdventure(page);
    state = await fetchCharacterState(request, token, characterId);
  }

  if ((state.hp ?? 0) < (state.max_hp ?? 1) && safe.test(state.location ?? '')) {
    const restChip = page.locator('.suggested-actions-row button').filter({
      hasText: /Long rest|Rest|Recover|Odpoc|Odpoč|sílu|Dlouh/i,
    });
    if (await restChip.first().isVisible().catch(() => false)) {
      await clickChipFast(page, /Long rest|Rest|Recover|Odpoc|Odpoč|sílu|Dlouh/i);
    } else {
      await submitAdventureAction(page, 'rest');
    }
  }
  await syncPlayScreen(page);
}

/** Mirrors app/engine/locations.py connections — used only to choose legal map hops. */
const LOCATION_GRAPH: Record<string, string[]> = {
  'The Whispering Cellar': ['The Sunken Corridor'],
  'The Sunken Corridor': [
    'The Shrine of the Forgotten',
    'The Whispering Cellar',
    'The Vault of Echoes',
    'The Underground River',
  ],
  'The Shrine of the Forgotten': ['The Goblin Market', 'The Sunken Corridor'],
  'The Goblin Market': ['The Shrine of the Forgotten', 'The Bandit Camp'],
  'The Bandit Camp': ['The Goblin Market'],
  'The Vault of Echoes': ['The Sunken Corridor', "The Bell Warden's Pit", 'The Forgotten Crypt'],
  "The Bell Warden's Pit": ['The Vault of Echoes'],
  'The Forgotten Crypt': ['The Vault of Echoes', 'The Underground River'],
  'The Underground River': ['The Sunken Corridor', 'The Forgotten Crypt'],
};

const LOCATION_BUTTON: Record<string, RegExp> = {
  'The Whispering Cellar': /Whispering Cellar|Šeptající/i,
  'The Sunken Corridor': /Sunken Corridor|Potopen/i,
  'The Shrine of the Forgotten': /Shrine|Forgotten|Svatyn/i,
  'The Goblin Market': /Goblin Market|Gobliní trh/i,
  'The Bandit Camp': /Bandit Camp|Tábor bandit/i,
  'The Vault of Echoes': /Vault of Echoes|Krypt echa/i,
  "The Bell Warden's Pit": /Bell Warden|Jáma strážce|Pit/i,
  'The Forgotten Crypt': /Forgotten Crypt|Zapomenut/i,
  'The Underground River': /Underground River|Podzemní/i,
};

function matchLocationName(location: string): string | null {
  for (const name of Object.keys(LOCATION_GRAPH)) {
    if (location === name || LOCATION_BUTTON[name]!.test(location)) return name;
  }
  return null;
}

function resolveDestinationName(place: RegExp): string | null {
  for (const [name, pattern] of Object.entries(LOCATION_BUTTON)) {
    if (pattern.source === place.source || place.test(name)) return name;
  }
  return null;
}

function shortestPath(from: string, to: string): string[] | null {
  if (from === to) return [];
  const queue: string[][] = [[from]];
  const seen = new Set([from]);
  while (queue.length) {
    const path = queue.shift()!;
    const here = path[path.length - 1]!;
    for (const next of LOCATION_GRAPH[here] ?? []) {
      if (seen.has(next)) continue;
      const nextPath = [...path, next];
      if (next === to) return nextPath.slice(1);
      seen.add(next);
      queue.push(nextPath);
    }
  }
  return null;
}

async function mapHopToNamed(
  page: Page,
  request: APIRequestContext,
  token: string,
  characterId: string,
  destName: string,
) {
  const place = LOCATION_BUTTON[destName]!;
  await openMap(page);
  const destination = page.getByRole('button', { name: place }).first();
  await expect(destination).toBeVisible({ timeout: 45_000 });
  await destination.click();
  const setOut = page.getByRole('button', { name: /Set out|Vydat se|Vyrazit/i });
  const unreachable = page.getByText(/cannot reach this place|nelze se sem dostat|connected location/i);
  if (await unreachable.isVisible().catch(() => false)) {
    const close = page.getByRole('button', { name: /Close|Zavřít/i }).first();
    if (await close.isVisible().catch(() => false)) await close.click();
    await backToAdventure(page);
    throw new Error(`Map hop unreachable for ${destName}`);
  }
  await expect(setOut).toBeVisible({ timeout: 45_000 });
  const streamDone = playStreamResponse(page);
  await setOut.click();
  await streamDone;
  await waitForUiActionSettled(page);

  // Authoritative state first: vault/scripted arrivals can open combat before the
  // adventure journal remounts. Never require journal while in_combat.
  let state = await fetchCharacterState(request, token, characterId);
  if (state.in_combat) {
    await syncPlayScreen(page);
    await resolveOpenCombatViaUi(page, request, token, characterId);
    state = await fetchCharacterState(request, token, characterId);
    if ((state.hp ?? 1) <= 0 || isMvpCombatDefeatRecovery(state)) {
      // Parent travel loop handles hub recovery; do not assert journal here.
      return;
    }
    expect(
      state.in_combat,
      `Combat still open after UI resolve. ${bossLoopSnapshot(state, 0, 'map_hop_combat')}`,
    ).toBeFalsy();
    await syncPlayScreen(page);
    return;
  }

  await backToAdventure(page);
}

export async function mapTravelHandlingCombat(
  page: Page,
  request: APIRequestContext,
  token: string,
  characterId: string,
  place: RegExp,
) {
  const destName = resolveDestinationName(place);
  if (!destName) {
    throw new Error(`Unknown UI travel destination pattern: ${place}`);
  }

  for (let attempt = 0; attempt < 5; attempt += 1) {
    let state = await fetchCharacterState(request, token, characterId);
    if (state.in_combat) {
      await resolveOpenCombatViaUi(page, request, token, characterId);
      state = await fetchCharacterState(request, token, characterId);
    }
    if ((state.hp ?? 1) <= 0 || isMvpCombatDefeatRecovery(state)) {
      await recoverAtSafeHubViaUi(page, request, token, characterId);
      continue;
    }
    const here = matchLocationName(state.location ?? '');
    if (!here) {
      throw new Error(`Unknown current location: ${state.location}`);
    }
    if (here === destName) return;

    const hops = shortestPath(here, destName);
    if (!hops) {
      throw new Error(`No map path from ${here} to ${destName}`);
    }
    try {
      for (const hop of hops) {
        state = await fetchCharacterState(request, token, characterId);
        if (matchLocationName(state.location ?? '') === destName) return;
        await mapHopToNamed(page, request, token, characterId, hop);
        state = await fetchCharacterState(request, token, characterId);
        if ((state.hp ?? 1) <= 0 || isMvpCombatDefeatRecovery(state)) {
          await recoverAtSafeHubViaUi(page, request, token, characterId);
          break;
        }
      }
      state = await fetchCharacterState(request, token, characterId);
      if (matchLocationName(state.location ?? '') === destName && !state.in_combat) return;
    } catch (error) {
      await backToAdventure(page).catch(() => undefined);
      const snap = await fetchCharacterState(request, token, characterId).catch(() => null);
      const detail = error instanceof Error ? error.message : String(error);
      throw new Error(
        `UI travel hop failed toward ${destName}: ${detail}. `
        + (snap ? bossLoopSnapshot(snap, attempt, 'travel_hop') : 'state unavailable'),
      );
    }
  }
  const final = await fetchCharacterState(request, token, characterId);
  throw new Error(`UI travel to ${destName} failed. ${bossLoopSnapshot(final, 0, 'travel')}`);
}

async function travelToPitHandlingCombat(
  page: Page,
  request: APIRequestContext,
  token: string,
  characterId: string,
) {
  let state = await fetchCharacterState(request, token, characterId);
  if (/Bell Warden|Pit|Jáma/i.test(state.location ?? '') && !state.in_combat) return;

  if (!/Vault of Echoes|Krypt echa/i.test(state.location ?? '')) {
    if (!/Sunken Corridor|Potopen/i.test(state.location ?? '')) {
      await mapTravelHandlingCombat(page, request, token, characterId, /Sunken Corridor|Potopen/i);
    }
    await mapTravelHandlingCombat(page, request, token, characterId, /Vault of Echoes|Krypt echa/i);
  }
  await mapTravelHandlingCombat(page, request, token, characterId, /Bell Warden|Jáma strážce|Pit/i);
  state = await fetchCharacterState(request, token, characterId);
  expect(/Bell Warden|Pit|Jáma/i.test(state.location ?? '')).toBeTruthy();
}

/** Bell quest through vault_unlocked using chips + map only (flag waits, not journal prose). */
export async function completeBellQuestViaUi(
  page: Page,
  request: APIRequestContext,
  token: string,
  characterId: string,
) {
  await mapTravelHandlingCombat(page, request, token, characterId, /Sunken Corridor|Potopen/i);
  await mapTravelHandlingCombat(page, request, token, characterId, /Shrine|Forgotten|Svatyn/i);

  await clickChipFast(page, /Caldus|zvon|bell/i);
  await waitForQuestFlag(request, token, characterId, 'bell_quest_accepted');

  await mapTravelHandlingCombat(page, request, token, characterId, /Goblin Market|Gobliní trh/i);
  await clickChipFast(page, /Nib|zvon|bell/i);
  await waitForQuestFlag(request, token, characterId, 'bell_acquired');

  await mapTravelHandlingCombat(page, request, token, characterId, /Shrine|Forgotten|Svatyn/i);
  await clickChipFast(page, /Return|Vratit|Vrátit|bell|zvon/i);
  await waitForQuestFlag(request, token, characterId, 'bell_quest_complete');

  await clickChipFast(page, /Vault|Krypt|Caldus/i);
  await waitForQuestFlag(request, token, characterId, 'vault_unlocked');
}

/** Bandit evidence via UI: bounty → sneak/bluff chips → captain fight if needed; then refuse moral. */
export async function completeBanditEvidenceAndRefuseViaUi(
  page: Page,
  request: APIRequestContext,
  token: string,
  characterId: string,
) {
  await mapTravelHandlingCombat(page, request, token, characterId, /Goblin Market|Gobliní trh/i);
  await mapTravelHandlingCombat(page, request, token, characterId, /Bandit Camp|Tábor bandit/i);

  const bounty = page.locator('.suggested-actions-row button').filter({ hasText: /bounty|odměn|notice|vývěs/i });
  if (await bounty.first().isVisible().catch(() => false)) {
    await clickChipFast(page, /bounty|odměn|notice|vývěs/i);
  } else {
    await submitAdventureAction(page, 'inspect the bounty notice');
  }

  let state = await fetchCharacterState(request, token, characterId);
  for (let attempt = 0; attempt < 12 && !state.quest_flags?.bandit_shrine_evidence; attempt += 1) {
    if (state.in_combat) {
      await resolveOpenCombatViaUi(page, request, token, characterId, 64);
      state = await fetchCharacterState(request, token, characterId);
      continue;
    }
    if ((state.hp ?? 1) <= 0 || isMvpCombatDefeatRecovery(state)) {
      await recoverAtSafeHubViaUi(page, request, token, characterId);
      await mapTravelHandlingCombat(page, request, token, characterId, /Goblin Market|Gobliní trh/i);
      await mapTravelHandlingCombat(page, request, token, characterId, /Bandit Camp|Tábor bandit/i);
      state = await fetchCharacterState(request, token, characterId);
      continue;
    }
    const sneak = page.locator('.suggested-actions-row button').filter({ hasText: /Sneak|Plíž|sentr/i });
    const bluff = page.locator('.suggested-actions-row button').filter({ hasText: /Bluff|Oklam|captain|velitel/i });
    const attackCaptain = page.locator('.suggested-actions-row button').filter({
      hasText: /Attack.*captain|Útok.*velitel|bandit captain/i,
    });
    if (!state.quest_flags?.bandit_stealth_challenge_done && await sneak.first().isVisible().catch(() => false)) {
      await clickChipFast(page, /Sneak|Plíž|sentr/i);
    } else if (!state.quest_flags?.bandit_social_challenge_done && await bluff.first().isVisible().catch(() => false)) {
      await clickChipFast(page, /Bluff|Oklam|captain|velitel/i);
    } else if (await attackCaptain.first().isVisible().catch(() => false)) {
      await clickChipFast(page, /Attack.*captain|Útok.*velitel|bandit captain/i);
    } else {
      await submitAdventureAction(page, 'attack the bandit captain');
    }
    state = await fetchCharacterState(request, token, characterId);
    if (state.in_combat) {
      await resolveOpenCombatViaUi(page, request, token, characterId, 64);
      state = await fetchCharacterState(request, token, characterId);
    }
  }
  expect(
    state.quest_flags?.bandit_shrine_evidence,
    `Bandit evidence missing after UI attempts. ${bossLoopSnapshot(state, 0, 'bandit')}`,
  ).toBeTruthy();

  await dismissTurnMomentIfPresent(page);
  await syncPlayScreen(page);

  const refuse = page.locator('.suggested-actions-row button').filter({
    hasText: /Refuse the wounded|Ignore the wounded|odmít.*raněn|odmit.*ranen/i,
  });
  if (await refuse.first().isVisible().catch(() => false)) {
    await clickChipFast(page, /Refuse the wounded|Ignore the wounded|odmít.*raněn|odmit.*ranen/i);
  } else {
    await submitAdventureAction(page, 'ignore the wounded bandit');
  }
  state = await fetchCharacterState(request, token, characterId);
  expect(state.quest_flags?.mc_refused_bandit).toBeTruthy();
}

export async function presentLedgerToCaldusViaUi(
  page: Page,
  request: APIRequestContext,
  token: string,
  characterId: string,
) {
  await mapTravelHandlingCombat(page, request, token, characterId, /Goblin Market|Gobliní trh/i);
  const toShrine = page.locator('.suggested-actions-row button').filter({
    hasText: /Shrine|Svatyn|Caldus|ledger|Travel/i,
  });
  if (await toShrine.first().isVisible().catch(() => false)) {
    await clickChipFast(page, /Shrine|Svatyn|ledger|Travel to/i);
  } else {
    await mapTravelHandlingCombat(page, request, token, characterId, /Shrine|Forgotten|Svatyn/i);
  }
  let state = await fetchCharacterState(request, token, characterId);
  if (!/Shrine|Svatyn/i.test(state.location ?? '')) {
    await mapTravelHandlingCombat(page, request, token, characterId, /Shrine|Forgotten|Svatyn/i);
  }

  const ledgerChip = page.locator('.suggested-actions-row button').filter({
    hasText: /ledger|Caldus|bandit|doklad/i,
  });
  if (await ledgerChip.first().isVisible().catch(() => false)) {
    await clickChipFast(page, /ledger|Caldus|bandit|doklad/i);
  } else {
    await submitAdventureAction(page, 'talk to Caldus about the bandit ledger');
  }
  await waitForQuestFlag(request, token, characterId, 'vault_briefed_bandits');
}

/** Vault descent via map + combat deck until story award and level 3. */
export async function completeVaultDescentViaUi(
  page: Page,
  request: APIRequestContext,
  token: string,
  characterId: string,
) {
  for (let attempt = 0; attempt < 10; attempt += 1) {
    let state = await fetchCharacterState(request, token, characterId);
    if (
      state.quest_flags?.vault_first_descent_story_awarded
      && state.level >= 3
      && !state.in_combat
    ) {
      return;
    }
    if ((state.hp ?? 1) <= 0 || isMvpCombatDefeatRecovery(state)) {
      await recoverAtSafeHubViaUi(page, request, token, characterId);
      continue;
    }
    if (state.in_combat) {
      await resolveOpenCombatViaUi(page, request, token, characterId);
      continue;
    }
    if (!/Vault of Echoes|Krypt echa/i.test(state.location ?? '')) {
      await mapTravelHandlingCombat(page, request, token, characterId, /Sunken Corridor|Potopen/i);
      await mapTravelHandlingCombat(page, request, token, characterId, /Vault of Echoes|Krypt echa/i);
      continue;
    }
    // First entry should spawn the scripted descent fight; only survey if still underleveled after it.
    if (!state.quest_flags?.vault_first_descent_story_awarded) {
      // Not in combat yet (or fled): leave and re-enter so begin_vault_first_descent can fire.
      await mapTravelHandlingCombat(page, request, token, characterId, /Sunken Corridor|Potopen/i);
      await mapTravelHandlingCombat(page, request, token, characterId, /Vault of Echoes|Krypt echa/i);
      continue;
    }
    if (state.level < 3) {
      const survey = page.locator('.suggested-actions-row button').filter({
        hasText: /Survey|Search|Prozkoum|Prohled/i,
      });
      if (await survey.first().isVisible().catch(() => false)) {
        await clickChipFast(page, /Survey|Search|Prozkoum|Prohled/i);
      } else {
        await submitAdventureAction(page, 'search the vault');
      }
      state = await fetchCharacterState(request, token, characterId);
      if (state.in_combat) {
        await resolveOpenCombatViaUi(page, request, token, characterId);
      }
    }
  }
  const final = await fetchCharacterState(request, token, characterId);
  expect(
    final.level >= 3 && Boolean(final.quest_flags?.vault_first_descent_story_awarded),
    `Vault UI descent incomplete. ${bossLoopSnapshot(final, 0, 'vault')}`,
  ).toBeTruthy();
}

/**
 * Boss fight from Pit using combat deck only.
 * Defeat recovery uses UI Rest + map travel — never API heal/teleport fixtures.
 */
export async function defeatBellWardenViaUiOnly(
  page: Page,
  request: APIRequestContext,
  token: string,
  characterId: string,
  initData: string,
  maxRounds = 64,
): Promise<string> {
  let activeToken = token;
  let defeatRecoveries = 0;
  const victoryPattern = /Chapter complete|bells fall silent|Warden.*defeated|kapitol/i;

  const engage = async () => {
    await syncPlayScreen(page);
    await travelToPitHandlingCombat(page, request, activeToken, characterId);
    const state = await fetchCharacterState(request, activeToken, characterId);
    expect(state.level, 'Bell Warden requires level 3+').toBeGreaterThanOrEqual(3);
    if (state.quest_flags?.chapter_one_complete) return;
    if (!state.in_combat) {
      await clickChipFast(page, /Face the Bell Warden|Bell Warden|Strážce zvonu|Postav se/i);
    }
    await expect.poll(async () => {
      const probe = await fetchCharacterState(request, activeToken, characterId);
      return Boolean(probe.in_combat) || Boolean(probe.quest_flags?.chapter_one_complete);
    }, { timeout: 30_000 }).toBe(true);
  };

  await engage();

  for (let attempt = 0; attempt < 4; attempt += 1) {
    activeToken = await apiTelegramToken(request, initData);
    let state = await fetchCharacterState(request, activeToken, characterId);
    if (state.quest_flags?.chapter_one_complete) break;

    if (
      !state.in_combat
      || (state.hp ?? 1) <= 0
      || isMvpCombatDefeatRecovery(state)
      || await page.getByRole('button', { name: /Continue adventure|Pokračovat/i }).isVisible().catch(() => false)
    ) {
      if (!state.quest_flags?.chapter_one_complete && state.in_combat === false && (state.hp ?? 0) > 1
        && /Bell Warden|Pit|Jáma/i.test(state.location ?? '')) {
        await clickChipFast(page, /Face the Bell Warden|Bell Warden|Strážce zvonu|Postav se/i);
      } else {
        defeatRecoveries += 1;
        expect(defeatRecoveries, 'Too many Bell Warden defeats in UI journey').toBeLessThanOrEqual(3);
        await recoverAtSafeHubViaUi(page, request, activeToken, characterId);
        activeToken = await apiTelegramToken(request, initData);
        await engage();
      }
    }

    const result = await resolveOpenCombatViaUi(page, request, activeToken, characterId, maxRounds);
    activeToken = result.token;
    if (result.completedChapter) break;
    state = await fetchCharacterState(request, activeToken, characterId);
    if (state.quest_flags?.chapter_one_complete) break;
  }

  const final = await fetchCharacterState(request, activeToken, characterId);
  expect(
    final.quest_flags?.chapter_one_complete,
    `UI-only Bell Warden failed. ${bossLoopSnapshot(final, maxRounds, 'boss')}`,
  ).toBeTruthy();
  expect(final.in_combat).toBeFalsy();

  await syncPlayScreen(page);
  await expect(page.getByRole('log', { name: ADVENTURE_JOURNAL })).toContainText(victoryPattern, {
    timeout: 60_000,
  });
  return activeToken;
}

export async function reloadAndAssertChapterComplete(
  page: Page,
  request: APIRequestContext,
  initData: string,
  characterId: string,
) {
  await page.reload();
  const continueBtn = page.getByRole('button', { name: /Continue adventure|Pokračovat/i });
  if (await continueBtn.isVisible({ timeout: 45_000 }).catch(() => false)) {
    await continueBtn.click();
  } else {
    const nav = page.getByRole('navigation', { name: /Main navigation|Hlavní navigace/i });
    await nav.getByRole('button', { name: /^Adventure$|^Hra$/i }).click();
  }
  await expect(page.getByRole('log', { name: ADVENTURE_JOURNAL })).toBeVisible({ timeout: 60_000 });
  const token = await apiTelegramToken(request, initData);
  const reloaded = await fetchCharacterState(request, token, characterId);
  expect(reloaded.quest_flags?.chapter_one_complete).toBe(true);
  return { token, state: reloaded };
}

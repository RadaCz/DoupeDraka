import { expect } from '@playwright/test';
import type { APIRequestContext, Page } from '@playwright/test';
import {
  dismissCombatBasicsCoachIfPresent,
  dismissTurnMomentIfPresent,
  fetchCharacterEvents,
  fetchCharacterState,
  isCombatReactionPending,
  postGameAction,
  refreshAdventureUiAfterFixtureMutation,
  ensureAdventureScreen,
  clickCombatDeckButtonAwaitState,
  closeCombatTurnIfStalled,
  resolveAbilityChoiceIfPresent,
  resolvePendingReactionForE2E,
  travelToLocation,
} from './chapter-one-e2e-helpers.ts';

const ECHO_COMBAT_DECK = /combat actions|bojové akce/i;
const ECHO_COMBAT_ATTACK = /^Attack\b|^Útok\b/i;
const ECHO_COMBAT_END_TURN = /^End turn\b|^Konec tahu\b/i;
const ECHO_COMBAT_DECLINE = /decline reaction|odmítnout reakci/i;

/** Engine `service_checks` suffix on the next Stealth skill_check after pack dust. */
export const MUTED_BRASS_STEALTH_ADVANTAGE_PATTERN = /Muted brass dust\s*[—–-]\s*advantage/i;
import { playStreamResponse, waitForAdventureComposerReady, waitForCharacterInventoryIdle } from './telegram.ts';
import { E2E_API_BASE } from './test-config.ts';

export function countInventoryItem(inventory: string[] | undefined, label: string): number {
  const needle = label.toLowerCase();
  return (inventory ?? []).filter(item => item.toLowerCase() === needle).length;
}

export async function dismissExploreTipIfPresent(page: Page) {
  const tip = page.getByRole('button', { name: /Got it|Rozumím|Rozumim/i });
  if (!(await tip.isVisible().catch(() => false))) return;
  const combatDeck = page.locator('[data-testid="combat-action-deck"]');
  const force = await combatDeck.isVisible().catch(() => false);
  await tip.click({ force });
}

export async function clickSuggestedChip(page: Page, pattern: RegExp) {
  await waitForAdventureComposerReady(page);
  await dismissExploreTipIfPresent(page);
  await dismissTurnMomentIfPresent(page);
  const chip = page.locator('button.suggested-chip').filter({ hasText: pattern });
  await expect(chip.first()).toBeVisible({ timeout: 45_000 });
  // River-seals report / coda chips can grant XP in the prior stream; growth may land after the chip paints.
  await resolveAbilityChoiceIfPresent(page);
  await dismissTurnMomentIfPresent(page);
  const stream = playStreamResponse(page);
  await chip.first().click();
  await stream;
  await waitForAdventureComposerReady(page);
}

/** Shrine accepted → corridor → river → Forgotten Crypt via scene-package chips. */
export async function travelEchoWardGraphToCrypt(
  page: Page,
  request: APIRequestContext,
  token: string,
  characterId: string,
) {
  await clickSuggestedChip(page, /Set out for the Echo Ward|Echo Ward.*corridor|corridor.*Echo Ward/i);
  await expect.poll(async () => {
    const s = await fetchCharacterState(request, token, characterId);
    return s.location ?? '';
  }, { timeout: 90_000 }).toMatch(/Sunken Corridor|Potopen/i);

  await clickSuggestedChip(page, /Take the river route toward the Echo Ward|river route.*Echo/i);
  await expect.poll(async () => {
    const s = await fetchCharacterState(request, token, characterId);
    return s.location ?? '';
  }, { timeout: 90_000 }).toMatch(/Underground River|Podzem/i);

  await clickSuggestedChip(page, /Cross to the Forgotten Crypt|Forgotten Crypt/i);
  await expect.poll(async () => {
    const s = await fetchCharacterState(request, token, characterId);
    return s.location ?? '';
  }, { timeout: 90_000 }).toMatch(/Forgotten Crypt|Zapomenut/i);
  await waitForAdventureComposerReady(page);
}

/** Harness-only: next engine skill_check succeeds (avoids Dex disarm flake on cleric path). */
export async function pinNextE2eSkillSuccess(
  request: APIRequestContext,
  token: string,
  characterId: string,
) {
  const res = await request.post(
    `${E2E_API_BASE}/characters/${characterId}/__e2e/pin-next-skill-success`,
    { headers: { Authorization: `Bearer ${token}` } },
  );
  expect(res.ok(), await res.text()).toBeTruthy();
}

async function ensureEchoCryptAdventureScreen(page: Page) {
  await resolveAbilityChoiceIfPresent(page);
  await dismissTurnMomentIfPresent(page);
  const combatScreen = page.locator('section.combat-screen').first();
  if (await combatScreen.isVisible().catch(() => false)) {
    return;
  }
  await ensureAdventureScreen(page);
}

async function castDetectMagicOnEchoWard(page: Page) {
  await ensureEchoCryptAdventureScreen(page);
  const detectChip = page.locator('button.suggested-chip').filter({
    hasText: /Detect Magic|Odhal.*magi/i,
  });
  if (await detectChip.first().isVisible().catch(() => false)) {
    await clickSuggestedChip(page, /Detect Magic|Odhal.*magi/i);
    return;
  }
  await waitForAdventureComposerReady(page);
  const streamCast = playStreamResponse(page);
  await page.getByRole('textbox').fill('cast Detect Magic');
  await page.getByRole('textbox').press('Enter');
  await streamCast;
  await waitForAdventureComposerReady(page);
}

/** Crypt study step — matches campaign/GH playpass (rest → study chip → Detect Magic fallback). */
export async function studyEchoWardWithDetectMagic(
  page: Page,
  request: APIRequestContext,
  token: string,
  characterId: string,
) {
  await ensureEchoCryptAdventureScreen(page);
  const streamRest = playStreamResponse(page);
  await page.getByRole('textbox').fill('take a short rest');
  await page.getByRole('textbox').press('Enter');
  await streamRest;
  await waitForAdventureComposerReady(page);

  const studyById = page.locator('button.suggested-chip[data-interaction-id="crypt.study_echo_ward"]');
  if (await studyById.first().isVisible().catch(() => false)) {
    await pinNextE2eSkillSuccess(request, token, characterId);
    await clickSuggestedChip(page, /Study the Echo Ward|study the Echo/i);
    await expect.poll(async () => {
      const s = await fetchCharacterState(request, token, characterId);
      return Boolean(s.quest_flags?.echo_ward_studied || s.quest_flags?.echo_ward_study_failed);
    }, { timeout: 90_000 }).toBe(true);
    const afterStudy = await fetchCharacterState(request, token, characterId);
    if (afterStudy.quest_flags?.echo_ward_studied) {
      return;
    }
  }

  await castDetectMagicOnEchoWard(page);
}

/** Mage Hand disarm first (advantage), then generic disarm chip / composer retries. */
export async function castGuidanceForEchoRite(page: Page) {
  const guidanceChip = page.locator('button.suggested-chip').filter({
    hasText: /cast Guidance|Guidance|Vedení/i,
  });
  if (await guidanceChip.first().isVisible().catch(() => false)) {
    await clickSuggestedChip(page, /cast Guidance|Guidance|Vedení/i);
  } else {
    const stream = playStreamResponse(page);
    await page.getByRole('textbox').fill('cast Guidance');
    await page.getByRole('textbox').press('Enter');
    await stream;
    await waitForAdventureComposerReady(page);
  }
}

export async function disarmEchoGlyphTrap(
  page: Page,
  request: APIRequestContext,
  token: string,
  characterId: string,
) {
  const deadline = Date.now() + 120_000;
  while (Date.now() < deadline) {
    await resolveAbilityChoiceIfPresent(page);
    await ensureEchoCryptAdventureScreen(page);
    const s = await fetchCharacterState(request, token, characterId);
    if (s.quest_flags?.echo_ward_trap_disarmed) return;
    if (s.quest_flags?.echo_ward_trap_triggered && s.in_combat) {
      throw new Error('Echo glyph trap triggered combat — bind-path E2E expects a clean disarm.');
    }
    const klass = String(s.character_class ?? '').toLowerCase();
    const mageHandDisarm = klass === 'wizard' || klass === 'sorcerer' || klass === 'warlock';
    const rogueToolsDisarm = klass === 'rogue';
    const clericRite = klass === 'cleric';
    const composerPhrase = mageHandDisarm
      ? 'lift the glyph trap with Mage Hand'
      : rogueToolsDisarm
        ? 'pick the glyph trap with thieves\' tools'
        : 'disarm the echo glyph trap carefully';
    if (!s.quest_flags?.echo_ward_trap_disarmed) {
      if (clericRite) {
        await castGuidanceForEchoRite(page);
      }
      // Mage Hand Dexterity still fails under advantage in CI — trap combat blocks bind E2E.
      await pinNextE2eSkillSuccess(request, token, characterId);
    }
    const mageHandById = page.locator('button.suggested-chip[data-interaction-id="crypt.mage_hand_echo_glyph"]');
    const toolsById = page.locator('button.suggested-chip[data-interaction-id="crypt.pick_echo_glyph_tools"]');
    const mageHand = page.locator('button.suggested-chip').filter({
      hasText: /Mage Hand|Lift the glyph|kouzeln.*ruka/i,
    });
    const thievesTools = page.locator('button.suggested-chip').filter({
      hasText: /thieves' tools|Pick the glyph|zlodějsk/i,
    });
    const disarm = page.locator('button.suggested-chip').filter({
      hasText: /Disarm the Echo|Disarm.*glyph|zneškodnit past/i,
    });
    if (mageHandDisarm && (await mageHandById.first().isVisible().catch(() => false))) {
      const streamMh = playStreamResponse(page);
      await mageHandById.first().click();
      await streamMh;
      await ensureEchoCryptAdventureScreen(page);
    } else if (mageHandDisarm && (await mageHand.first().isVisible().catch(() => false))) {
      await clickSuggestedChip(page, /Mage Hand|Lift the glyph|kouzeln.*ruka/i);
    } else if (
      rogueToolsDisarm
      && (await toolsById.first().isVisible().catch(() => false))
    ) {
      const streamTools = playStreamResponse(page);
      await toolsById.first().click();
      await streamTools;
      await ensureEchoCryptAdventureScreen(page);
    } else if (rogueToolsDisarm && (await thievesTools.first().isVisible().catch(() => false))) {
      await clickSuggestedChip(page, /thieves' tools|Pick the glyph|zlodějsk/i);
    } else if (await disarm.first().isVisible().catch(() => false)) {
      await clickSuggestedChip(page, /Disarm the Echo|Disarm.*glyph|zneškodnit past/i);
    } else {
      const stream = playStreamResponse(page);
      await page.getByRole('textbox').fill(composerPhrase);
      await page.getByRole('textbox').press('Enter');
      await stream;
      await ensureEchoCryptAdventureScreen(page);
    }
    await new Promise(r => setTimeout(r, 400));
  }
  const final = await fetchCharacterState(request, token, characterId);
  expect(final.quest_flags?.echo_ward_trap_disarmed).toBeTruthy();
}

export async function bindEchoWardPreserveWarning(
  page: Page,
  request: APIRequestContext,
  token: string,
  characterId: string,
) {
  const deadline = Date.now() + 120_000;
  while (Date.now() < deadline) {
    const s = await fetchCharacterState(request, token, characterId);
    if (s.quest_flags?.echo_ward_complete || s.quest_flags?.echo_ward_bound) return;
    await pinNextE2eSkillSuccess(request, token, characterId);
    const bindChip = page.locator('button.suggested-chip').filter({
      hasText: /Bind the echo|bind the Echo|svázat ozvěnu|preserve.*warning/i,
    });
    if (await bindChip.first().isVisible().catch(() => false)) {
      await clickSuggestedChip(page, /Bind the echo|bind the Echo|svázat ozvěnu|preserve.*warning/i);
    } else {
      const stream = playStreamResponse(page);
      await page.getByRole('textbox').fill('bind the Echo Ward');
      await page.getByRole('textbox').press('Enter');
      await stream;
      await waitForAdventureComposerReady(page);
    }
    await new Promise(r => setTimeout(r, 400));
  }
  const final = await fetchCharacterState(request, token, characterId);
  expect(final.quest_flags?.echo_ward_complete || final.quest_flags?.echo_ward_bound).toBeTruthy();
}

export async function silenceEchoWardEraseMemory(
  page: Page,
  request: APIRequestContext,
  token: string,
  characterId: string,
) {
  const deadline = Date.now() + 120_000;
  while (Date.now() < deadline) {
    const s = await fetchCharacterState(request, token, characterId);
    if (s.quest_flags?.echo_ward_complete || s.quest_flags?.echo_ward_silenced) return;
    if (s.quest_flags?.echo_ward_silence_failed) {
      throw new Error('Echo silence skill check failed permanently — silence-path E2E needs a clean Arcana success.');
    }
    const silenceChip = page.locator('button.suggested-chip').filter({
      hasText: /Silence the echo|silence the Echo|erase the memory|ztišit ozvěnu/i,
    });
    if (await silenceChip.first().isVisible().catch(() => false)) {
      await clickSuggestedChip(page, /Silence the echo|silence the Echo|erase the memory|ztišit ozvěnu/i);
    } else {
      const stream = playStreamResponse(page);
      await page.getByRole('textbox').fill('silence the Echo Ward');
      await page.getByRole('textbox').press('Enter');
      await stream;
      await waitForAdventureComposerReady(page);
    }
    await new Promise(r => setTimeout(r, 400));
  }
  const final = await fetchCharacterState(request, token, characterId);
  expect(final.quest_flags?.echo_ward_complete).toBeTruthy();
  expect(final.quest_flags?.echo_ward_silenced).toBeTruthy();
}

function echoCombatReactionOpen(state: Awaited<ReturnType<typeof fetchCharacterState>>): boolean {
  return isCombatReactionPending(state) || state.combat_turn === 'reaction';
}

/** Wizards (Shield) and other classes can stall UI combat until the reaction window clears. */
async function clearPendingCombatReactionForEchoFight(
  page: Page,
  request: APIRequestContext,
  token: string,
  characterId: string,
) {
  let state = await fetchCharacterState(request, token, characterId);
  if (!echoCombatReactionOpen(state)) return;

  const decline = page.getByRole('button', { name: ECHO_COMBAT_DECLINE });
  if (await decline.isVisible().catch(() => false)) {
    await expect(decline).toBeEnabled({ timeout: 15_000 });
    const stream = playStreamResponse(page);
    await decline.click();
    await stream;
    await dismissTurnMomentIfPresent(page);
  }
  await resolvePendingReactionForE2E(request, token, characterId);
  state = await fetchCharacterState(request, token, characterId);
  if (echoCombatReactionOpen(state)) {
    const deck = page.getByRole('group', { name: ECHO_COMBAT_DECK });
    if (await deck.isVisible().catch(() => false)) {
      await clickCombatDeckButtonAwaitState(
        page,
        request,
        token,
        characterId,
        ECHO_COMBAT_DECLINE,
        'decline_reaction',
      );
      await dismissTurnMomentIfPresent(page);
    }
    await resolvePendingReactionForE2E(request, token, characterId);
  }
}

/** Wizards burn through GH slots — finish Echo steel via engine posts after UI engage. */
async function resolveEchoWardWizardFightViaEngine(
  request: APIRequestContext,
  token: string,
  characterId: string,
): Promise<string> {
  let activeToken = token;
  for (let round = 0; round < 48; round += 1) {
    await resolvePendingReactionForE2E(request, activeToken, characterId);
    const state = await fetchCharacterState(request, activeToken, characterId);
    if (!state.in_combat) {
      if (state.quest_flags?.echo_ward_complete) return activeToken;
      throw new Error(
        `Echo Ward wizard fight ended without completion. flags=${JSON.stringify(state.quest_flags)} hp=${state.hp}`,
      );
    }
    if (state.quest_flags?.echo_ward_complete) return activeToken;
    if (state.combat_turn !== 'player') {
      await new Promise(r => setTimeout(r, 350));
      continue;
    }
    if (!state.mage_armor_active) {
      const slots = Number(state.spell_slots?.['1'] ?? state.spell_slots?.[1] ?? 0);
      if (slots > 0) {
        await postGameAction(request, activeToken, characterId, 'cast Mage Armor');
        continue;
      }
    }
    const prepared = state.prepared_spells ?? state.known_spells ?? [];
    const levelOneSlots = Number(state.spell_slots?.['1'] ?? state.spell_slots?.[1] ?? 0);
    const strike = levelOneSlots > 0 && prepared.some(s => /Magic Missile/i.test(s))
      ? 'cast Magic Missile'
      : prepared.some(s => /Fire Bolt/i.test(s))
        ? 'cast Fire Bolt'
        : 'attack Shadow';
    await postGameAction(request, activeToken, characterId, strike);
    await resolvePendingReactionForE2E(request, activeToken, characterId);
    const spent = await fetchCharacterState(request, activeToken, characterId);
    if (!spent.in_combat || spent.quest_flags?.echo_ward_complete) return activeToken;
    if (spent.combat_turn === 'player') {
      await postGameAction(request, activeToken, characterId, 'end turn');
    }
    await closeCombatTurnIfStalled(request, activeToken, characterId);
  }
  return activeToken;
}

/** Shadow-only combat loop — avoids generic resolver exiting before echo engage flag lands. */
async function resolveEchoWardShadowFightViaUi(
  page: Page,
  request: APIRequestContext,
  token: string,
  characterId: string,
): Promise<string> {
  await dismissTurnMomentIfPresent(page);
  await dismissCombatBasicsCoachIfPresent(page);

  let activeToken = token;
  for (let round = 0; round < 48; round += 1) {
    await clearPendingCombatReactionForEchoFight(page, request, activeToken, characterId);
    const state = await fetchCharacterState(request, activeToken, characterId);
    if (!state.in_combat) {
      if (state.quest_flags?.echo_ward_complete) return activeToken;
      throw new Error(
        `Echo Ward fight ended without completion. flags=${JSON.stringify(state.quest_flags)} hp=${state.hp}`,
      );
    }
    if ((state.combatant?.hp ?? 1) <= 0) break;
    if (state.quest_flags?.echo_ward_complete) return activeToken;
    if (echoCombatReactionOpen(state)) continue;

    if (state.combat_turn !== 'player') {
      await new Promise(r => setTimeout(r, 400));
      continue;
    }

    const deck = page.getByRole('group', { name: ECHO_COMBAT_DECK });
    const attack = deck.getByRole('button', { name: ECHO_COMBAT_ATTACK });
    if (await attack.isEnabled().catch(() => false)) {
      await clickCombatDeckButtonAwaitState(
        page,
        request,
        activeToken,
        characterId,
        ECHO_COMBAT_ATTACK,
        'attack',
      );
      await dismissTurnMomentIfPresent(page);
    }

    const afterAttack = await fetchCharacterState(request, activeToken, characterId);
    if (!afterAttack.in_combat || afterAttack.quest_flags?.echo_ward_complete) return activeToken;
    if ((afterAttack.combatant?.hp ?? 1) <= 0) break;

    await clearPendingCombatReactionForEchoFight(page, request, activeToken, characterId);
    const mid = await fetchCharacterState(request, activeToken, characterId);
    if (echoCombatReactionOpen(mid)) continue;

    const endTurn = deck.getByRole('button', { name: ECHO_COMBAT_END_TURN });
    if (await endTurn.isEnabled().catch(() => false)) {
      await clickCombatDeckButtonAwaitState(
        page,
        request,
        activeToken,
        characterId,
        ECHO_COMBAT_END_TURN,
        'end_turn',
      );
      await dismissTurnMomentIfPresent(page);
    }
    await clearPendingCombatReactionForEchoFight(page, request, activeToken, characterId);
  }

  await expect.poll(async () => {
    const done = await fetchCharacterState(request, activeToken, characterId);
    return !done.in_combat || Boolean(done.quest_flags?.echo_ward_complete);
  }, { timeout: 90_000 }).toBe(true);
  return activeToken;
}

/** Deliberate steel path — attack chip/composer → full combat UI loop → muted dust (no charm). */
export async function fightEchoWardBrassShadow(
  page: Page,
  request: APIRequestContext,
  token: string,
  characterId: string,
): Promise<string> {
  const engageDeadline = Date.now() + 90_000;
  while (Date.now() < engageDeadline) {
    const snap = await fetchCharacterState(request, token, characterId);
    if (snap.quest_flags?.echo_ward_complete) return token;
    const combatUi = await page.locator('section.combat-screen').first().isVisible().catch(() => false);
    if (snap.in_combat || combatUi) break;

    const fightById = page.locator('button.suggested-chip[data-interaction-id="crypt.fight_echo_ward"]');
    const fightChip = page.locator('button.suggested-chip').filter({
      hasText: /Attack the brass|attack the Echo|zaútoč.*Echo|Útok.*ozvěn/i,
    });
    const stream = playStreamResponse(page);
    if (await fightById.first().isVisible().catch(() => false)) {
      await fightById.first().click();
    } else if (await fightChip.first().isVisible().catch(() => false)) {
      await fightChip.first().click();
    } else {
      await waitForAdventureComposerReady(page);
      await page.getByRole('textbox').fill('attack the Echo Ward');
      await page.getByRole('textbox').press('Enter');
    }
    await stream;
    await expect.poll(async () => {
      const probe = await fetchCharacterState(request, token, characterId);
      const onCombatDeck = await page.locator('section.combat-screen').first().isVisible().catch(() => false);
      return probe.in_combat || onCombatDeck;
    }, { timeout: 60_000 }).toBe(true);
    break;
  }

  await expect.poll(async () => {
    const probe = await fetchCharacterState(request, token, characterId);
    return probe.in_combat;
  }, { timeout: 60_000 }).toBe(true);
  await expect(page.locator('section.combat-screen').first()).toBeVisible({ timeout: 20_000 });
  await expect.poll(async () => {
    const engaged = await fetchCharacterState(request, token, characterId);
    return engaged.in_combat && Boolean(engaged.quest_flags?.echo_ward_fight_engaged);
  }, { timeout: 45_000 }).toBe(true);

  const engagedHero = await fetchCharacterState(request, token, characterId);
  const activeToken = engagedHero.character_class?.toLowerCase() === 'wizard'
    ? await resolveEchoWardWizardFightViaEngine(request, token, characterId)
    : await resolveEchoWardShadowFightViaUi(page, request, token, characterId);

  await expect.poll(async () => {
    const done = await fetchCharacterState(request, activeToken, characterId);
    return Boolean(done.quest_flags?.echo_ward_complete) && !done.in_combat;
  }, { timeout: 90_000 }).toBe(true);
  await expect(page.locator('section.adventure-screen, section.game-screen').first()).toBeVisible({
    timeout: 20_000,
  });
  await resolveAbilityChoiceIfPresent(page);
  return activeToken;
}

export async function assertEchoWarningCharmInInventoryUi(page: Page) {
  const nav = page.getByRole('navigation', { name: /Main navigation|Hlavní navigace/i });
  await nav.getByRole('button', { name: /^Character$|^Postava$/i }).click();
  await waitForCharacterInventoryIdle(page);
  const pack = page.getByTestId('inventory-fantasy-pack');
  await expect(pack.getByRole('button', { name: /Echo warning charm|varovný amulet|varovny amulet/i })).toBeVisible({
    timeout: 30_000,
  });
}

export async function assertMutedBrassDustInInventoryUi(page: Page) {
  const nav = page.getByRole('navigation', { name: /Main navigation|Hlavní navigace/i });
  await nav.getByRole('button', { name: /^Character$|^Postava$/i }).click();
  await waitForCharacterInventoryIdle(page);
  const pack = page.getByTestId('inventory-fantasy-pack');
  await expect(pack.getByRole('button', { name: /Muted brass dust|ztlumený mosazný prach/i })).toBeVisible({
    timeout: 30_000,
  });
}

/** Pack card → sift dust → Stealth advantage flag (silence-path payoff). */
export async function useMutedBrassDustFromPackUi(
  page: Page,
  request: APIRequestContext,
  token: string,
  characterId: string,
) {
  const nav = page.getByRole('navigation', { name: /Main navigation|Hlavní navigace/i });
  await nav.getByRole('button', { name: /^Character$|^Postava$/i }).click();
  await waitForCharacterInventoryIdle(page);
  const pack = page.getByTestId('inventory-fantasy-pack');
  await pack.getByRole('button', { name: /Muted brass dust|ztlumený mosazný prach/i }).click();
  await page.getByTestId('inventory-use-muted-brass-dust').click();
  await waitForCharacterInventoryIdle(page);
  await expect.poll(async () => {
    const s = await fetchCharacterState(request, token, characterId);
    return Boolean(s.quest_flags?.muted_brass_stealth_ready);
  }, { timeout: 45_000 }).toBe(true);
  const after = await fetchCharacterState(request, token, characterId);
  expect(countInventoryItem(after.inventory, 'Muted brass dust')).toBe(0);
}

/** Chapter graph → Bandit Camp (handles Forgotten Crypt via river leg). */
export async function travelGraphToBanditCamp(
  request: APIRequestContext,
  token: string,
  characterId: string,
) {
  const start = await fetchCharacterState(request, token, characterId);
  const startLoc = start.location ?? '';
  if (/Bandit Camp|Tábor banditů/i.test(startLoc)) {
    return;
  }
  if (/Forgotten Crypt|Zapomenut/i.test(startLoc)) {
    await travelToLocation(request, token, characterId, 'The Underground River');
  }
  const mid = await fetchCharacterState(request, token, characterId);
  const midLoc = mid.location ?? '';
  if (/Bandit Camp|Tábor banditů/i.test(midLoc)) {
    return;
  }
  if (/Goblin Market|Gobliní/i.test(midLoc)) {
    await travelToLocation(request, token, characterId, 'The Bandit Camp');
    return;
  }
  if (!/Sunken Corridor|Potopen/i.test(midLoc)) {
    await travelToLocation(request, token, characterId, 'The Sunken Corridor');
  }
  await travelToLocation(request, token, characterId, 'The Shrine of the Forgotten');
  await travelToLocation(request, token, characterId, 'The Goblin Market');
  await travelToLocation(request, token, characterId, 'The Bandit Camp');
}

/**
 * After pack dust (`muted_brass_stealth_ready`), Bandit stealth must show engine advantage
 * text in journal/API and consume the ready flag (success or failure).
 */
export async function proveMutedBrassStealthAdvantageAtBanditCamp(
  page: Page,
  request: APIRequestContext,
  token: string,
  characterId: string,
) {
  const primed = await fetchCharacterState(request, token, characterId);
  expect(primed.quest_flags?.muted_brass_stealth_ready).toBeTruthy();

  await travelGraphToBanditCamp(request, token, characterId);
  await postGameAction(request, token, characterId, 'sneak past the bandit sentries');

  await expect.poll(async () => {
    const snap = await fetchCharacterState(request, token, characterId);
    return !snap.quest_flags?.muted_brass_stealth_ready;
  }, { timeout: 45_000 }).toBe(true);

  const events = await fetchCharacterEvents(request, token, characterId, 32);
  const journalText = events.map(row => `${row.action ?? ''} ${row.result ?? ''}`).join('\n');
  expect(journalText).toMatch(/Stealth check:/i);
  expect(journalText).toMatch(MUTED_BRASS_STEALTH_ADVANTAGE_PATTERN);

  await refreshAdventureUiAfterFixtureMutation(page, request, token, characterId, {
    expectLocation: /Bandit Camp|Tábor banditů/i,
  });
  await waitForAdventureComposerReady(page);
  const nav = page.getByRole('navigation', { name: /Main navigation|Hlavní navigace/i });
  const adventureTab = nav.getByRole('button', { name: /^Adventure$|^Dobrodružství$/i });
  if (await adventureTab.isVisible().catch(() => false)) {
    await adventureTab.click();
  }
  const journal = page.getByRole('log', { name: /Adventure journal|Dobrodružný deník/i });
  await expect(journal).toBeVisible({ timeout: 30_000 });
  const sneakBySeparator = journal.locator('article').filter({
    has: page.getByRole('separator', { name: /sneak past the bandit sentries/i }),
  });
  const sneakByAction = journal.locator('article').filter({
    has: page.locator('.journal-action').filter({ hasText: /sneak past the bandit sentries/i }),
  });
  const sneakArticle = sneakBySeparator.or(sneakByAction).last();
  const rollsFold = sneakArticle.locator('details.journal-mechanics-fold');
  if (await rollsFold.isVisible().catch(() => false)) {
    await expect(rollsFold.locator('summary')).toContainText(/Rolls and outcomes|Hody a výsledky/i);
    await rollsFold.locator('summary').click();
  } else {
    const rollsGroup = sneakArticle.getByRole('group', { name: /Rolls and outcomes|Hody a výsledky/i });
    const summary = rollsGroup.locator('summary');
    if (await summary.isVisible().catch(() => false)) {
      await summary.click();
    }
  }
  await expect(sneakArticle).toContainText(MUTED_BRASS_STEALTH_ADVANTAGE_PATTERN, { timeout: 15_000 });
  await expect(sneakArticle).toContainText(/Stealth check:/i);
}

type EchoAftermathPath = 'bind' | 'silence' | 'fight';

type SceneContinuity = Awaited<ReturnType<typeof fetchCharacterState>> & {
  scene_package?: {
    description_facts?: string[];
    campaign_recall?: Array<{ fact_id?: string; summary?: string }>;
  } | null;
};

/** Crypt → river graph → shrine (API travel — graph return chips optional). */
export async function travelEchoWardGraphToShrine(
  request: APIRequestContext,
  token: string,
  characterId: string,
) {
  await travelToLocation(request, token, characterId, 'The Underground River');
  await travelToLocation(request, token, characterId, 'The Sunken Corridor');
  await travelToLocation(request, token, characterId, 'The Shrine of the Forgotten');
}

export async function assertEchoWardAftermathVisible(
  request: APIRequestContext,
  token: string,
  characterId: string,
  path: EchoAftermathPath,
) {
  const factId =
    path === 'bind'
      ? 'story:hero:echo_ward_bound'
      : path === 'fight'
        ? 'story:hero:echo_ward_fought'
        : 'story:hero:echo_ward_silenced';
  const shrine = (await fetchCharacterState(request, token, characterId)) as SceneContinuity;
  const shrineFacts = (shrine.scene_package?.description_facts || []).join(' ').toLowerCase();
  expect(
    (shrine.scene_package?.campaign_recall || []).some(row => row.fact_id === factId),
  ).toBeTruthy();
  if (path === 'bind') {
    expect(shrineFacts).toMatch(/bound|warning|hum/);
  } else if (path === 'fight') {
    expect(shrineFacts).toMatch(/steel|blade|nick|gouge|warning died/i);
  } else {
    expect(shrineFacts).toMatch(
      /went dark|missing warning|unsettles|oddly mute|warning memory is gone/i,
    );
  }

  await postGameAction(request, token, characterId, 'talk to Caldus');
  const caldusEvents = await fetchCharacterEvents(request, token, characterId, 24);
  const caldusJoined = caldusEvents.map(row => `${row.action ?? ''} ${row.result ?? ''}`).join(' ').toLowerCase();
  if (path === 'bind') {
    expect(caldusJoined).toMatch(/bound/);
    expect(caldusJoined).toMatch(/warning|hum|charm/);
  } else if (path === 'fight') {
    expect(caldusJoined).toMatch(/steel|gouge|blade-work|blade work/i);
  } else {
    expect(caldusJoined).toMatch(/went dark|emptier|missing warning|oddly mute/i);
  }

  await travelToLocation(request, token, characterId, 'The Goblin Market');
  const market = (await fetchCharacterState(request, token, characterId)) as SceneContinuity;
  const marketFacts = (market.scene_package?.description_facts || []).join(' ').toLowerCase();
  if (path === 'bind') {
    expect(marketFacts).toMatch(/warning|bound|charm/);
  } else if (path === 'fight') {
    expect(marketFacts).toMatch(/steel|muted brass|scavenger/i);
  } else {
    expect(marketFacts).toMatch(/mute|muted brass/);
  }

  await postGameAction(request, token, characterId, 'talk to Nib');
  const nibEvents = await fetchCharacterEvents(request, token, characterId, 24);
  const nibJoined = nibEvents.map(row => `${row.action ?? ''} ${row.result ?? ''}`).join(' ').toLowerCase();
  if (path === 'bind') {
    expect(nibJoined).toMatch(/bound|warning charm/);
  } else if (path === 'fight') {
    expect(nibJoined).toMatch(/steel|blade|muted brass/i);
  } else {
    expect(nibJoined).toMatch(/mute|muted brass/);
  }
}

/** Bind reward: present charm at shrine (UI chip) → pilgrim hush at Soft Ledger. */
export async function assertEchoWarningCharmResiduePayoff(
  page: Page,
  request: APIRequestContext,
  token: string,
  characterId: string,
) {
  await clickSuggestedChip(page, /Present the Echo warning charm|present the Echo warning/i);
  await expect.poll(async () => {
    const s = await fetchCharacterState(request, token, characterId);
    return Boolean(s.quest_flags?.echo_charm_shrine_blessing);
  }, { timeout: 90_000 }).toBe(true);
  expect(countInventoryItem((await fetchCharacterState(request, token, characterId)).inventory, 'Echo warning charm')).toBe(
    0,
  );

  await travelToLocation(request, token, characterId, 'The Goblin Market');
  await travelToLocation(request, token, characterId, 'The Soft Ledger Cut');
  await refreshAdventureUiAfterFixtureMutation(page, request, token, characterId, {
    expectLocation: /Soft Ledger|Ledger Cut|Měkký výřez/i,
  });
  await clickSuggestedChip(page, /pilgrim hush|hush-sign/i);
  await expect.poll(async () => {
    const s = await fetchCharacterState(request, token, characterId);
    return Boolean(s.quest_flags?.echo_pilgrim_hush_used && s.quest_flags?.soft_ledger_pilgrim_door);
  }, { timeout: 90_000 }).toBe(true);

  await travelToLocation(request, token, characterId, 'The Goblin Market');
  await travelToLocation(request, token, characterId, 'The Shrine of the Forgotten');
  await travelToLocation(request, token, characterId, 'The Sunken Corridor');
  await refreshAdventureUiAfterFixtureMutation(page, request, token, characterId, {
    expectLocation: /Sunken Corridor|Potopen/i,
  });
  const corridor = (await fetchCharacterState(request, token, characterId)) as SceneContinuity;
  const corridorRecall = new Set(
    (corridor.scene_package?.campaign_recall || []).map(row => row.fact_id),
  );
  expect(corridorRecall.has('story:hero:echo_charm_shrine_blessing')).toBeTruthy();
  expect(corridorRecall.has('story:hero:soft_ledger_pilgrim_door')).toBeTruthy();
  const corridorFacts = (corridor.scene_package?.description_facts || []).join(' ').toLowerCase();
  expect(corridorFacts).toMatch(/pilgrim|mara|ferry|charm|warning/);

  await clickSuggestedChip(page, /pilgrim pier|Ask Mara about the pilgrim/i);
  await expect.poll(async () => {
    const s = await fetchCharacterState(request, token, characterId);
    return Boolean(s.quest_flags?.mara_pilgrim_pier_tip);
  }, { timeout: 90_000 }).toBe(true);

  const afterMara = (await fetchCharacterState(request, token, characterId)) as SceneContinuity;
  const afterMaraRecall = new Set(
    (afterMara.scene_package?.campaign_recall || []).map(row => row.fact_id),
  );
  expect(afterMaraRecall.has('story:hero:mara_pilgrim_pier_tip')).toBeTruthy();

  await travelToLocation(request, token, characterId, 'The Underground River');
  const river = (await fetchCharacterState(request, token, characterId)) as SceneContinuity;
  const riverRecall = new Set((river.scene_package?.campaign_recall || []).map(row => row.fact_id));
  expect(riverRecall.has('story:hero:mara_pilgrim_pier_tip')).toBeTruthy();
  expect(riverRecall.has('story:hero:echo_charm_shrine_blessing')).toBeTruthy();
  const riverFacts = (river.scene_package?.description_facts || []).join(' ').toLowerCase();
  expect(riverFacts).toMatch(/pilgrim|chalk|ferry|charm|warning/);
}
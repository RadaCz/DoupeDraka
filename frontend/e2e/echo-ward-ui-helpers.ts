import { expect } from '@playwright/test';
import type { APIRequestContext, Page } from '@playwright/test';
import {
  fetchCharacterEvents,
  fetchCharacterState,
  postGameAction,
  refreshAdventureUiAfterFixtureMutation,
  travelToLocation,
} from './chapter-one-e2e-helpers.ts';
import { playStreamResponse, waitForAdventureComposerReady, waitForCharacterInventoryIdle } from './telegram.ts';

export function countInventoryItem(inventory: string[] | undefined, label: string): number {
  const needle = label.toLowerCase();
  return (inventory ?? []).filter(item => item.toLowerCase() === needle).length;
}

export async function dismissExploreTipIfPresent(page: Page) {
  const tip = page.getByRole('button', { name: /Got it|Rozumím|Rozumim/i });
  if (await tip.isVisible().catch(() => false)) {
    await tip.click();
  }
}

export async function clickSuggestedChip(page: Page, pattern: RegExp) {
  await waitForAdventureComposerReady(page);
  await dismissExploreTipIfPresent(page);
  const chip = page.locator('button.suggested-chip').filter({ hasText: pattern });
  await expect(chip.first()).toBeVisible({ timeout: 45_000 });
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

export async function studyEchoWardWithDetectMagic(page: Page) {
  const detectChip = page.locator('button.suggested-chip').filter({
    hasText: /Detect Magic|Odhal.*magi|study the Echo|prostuduj.*Echo/i,
  });
  if (await detectChip.first().isVisible().catch(() => false)) {
    await clickSuggestedChip(page, /Detect Magic|Odhal.*magi|study the Echo|prostuduj.*Echo/i);
  } else {
    const streamCast = playStreamResponse(page);
    await page.getByRole('textbox').fill('cast Detect Magic');
    await page.getByRole('textbox').press('Enter');
    await streamCast;
    await waitForAdventureComposerReady(page);
  }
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
    const s = await fetchCharacterState(request, token, characterId);
    if (s.quest_flags?.echo_ward_trap_disarmed) return;
    if (s.quest_flags?.echo_ward_trap_triggered && s.in_combat) {
      throw new Error('Echo glyph trap triggered combat — bind-path E2E expects a clean disarm.');
    }
    const mageHand = page.locator('button.suggested-chip').filter({
      hasText: /Mage Hand|Lift the glyph|kouzeln.*ruka/i,
    });
    const disarm = page.locator('button.suggested-chip').filter({
      hasText: /Disarm the Echo|Disarm.*glyph|zneškodnit past/i,
    });
    if (await mageHand.first().isVisible().catch(() => false)) {
      await clickSuggestedChip(page, /Mage Hand|Lift the glyph|kouzeln.*ruka/i);
    } else if (await disarm.first().isVisible().catch(() => false)) {
      await clickSuggestedChip(page, /Disarm the Echo|Disarm.*glyph|zneškodnit past/i);
    } else {
      const stream = playStreamResponse(page);
      await page.getByRole('textbox').fill('lift the glyph trap with Mage Hand');
      await page.getByRole('textbox').press('Enter');
      await stream;
      await waitForAdventureComposerReady(page);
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
  expect(final.quest_flags?.echo_ward_complete).toBeTruthy();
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

type EchoAftermathPath = 'bind' | 'silence';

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
    path === 'bind' ? 'story:hero:echo_ward_bound' : 'story:hero:echo_ward_silenced';
  const shrine = (await fetchCharacterState(request, token, characterId)) as SceneContinuity;
  const shrineFacts = (shrine.scene_package?.description_facts || []).join(' ').toLowerCase();
  expect(
    (shrine.scene_package?.campaign_recall || []).some(row => row.fact_id === factId),
  ).toBeTruthy();
  if (path === 'bind') {
    expect(shrineFacts).toMatch(/bound|warning|hum/);
  } else {
    expect(shrineFacts).toMatch(/went dark|missing warning|unsettles/);
  }

  await postGameAction(request, token, characterId, 'talk to Caldus');
  const caldusEvents = await fetchCharacterEvents(request, token, characterId, 24);
  const caldusJoined = caldusEvents.map(row => `${row.action ?? ''} ${row.result ?? ''}`).join(' ').toLowerCase();
  if (path === 'bind') {
    expect(caldusJoined).toMatch(/bound/);
    expect(caldusJoined).toMatch(/warning|hum|charm/);
  } else {
    expect(caldusJoined).toMatch(/went dark|emptier|missing warning/);
  }

  await travelToLocation(request, token, characterId, 'The Goblin Market');
  const market = (await fetchCharacterState(request, token, characterId)) as SceneContinuity;
  const marketFacts = (market.scene_package?.description_facts || []).join(' ').toLowerCase();
  if (path === 'bind') {
    expect(marketFacts).toMatch(/warning|bound|charm/);
  } else {
    expect(marketFacts).toMatch(/mute|muted brass/);
  }

  await postGameAction(request, token, characterId, 'talk to Nib');
  const nibEvents = await fetchCharacterEvents(request, token, characterId, 24);
  const nibJoined = nibEvents.map(row => `${row.action ?? ''} ${row.result ?? ''}`).join(' ').toLowerCase();
  if (path === 'bind') {
    expect(nibJoined).toMatch(/bound|warning charm/);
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
}
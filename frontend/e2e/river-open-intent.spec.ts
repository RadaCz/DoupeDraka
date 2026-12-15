/**
 * Underground River Open Intent — natural CS/EN free text → existing handlers via API.
 */
import { expect, test, type Page } from '@playwright/test';
import {
  fetchCharacterEvents,
  fetchCharacterState,
  flattenResolutionBeats,
  HERO_ATHLETICS_CHECK_BEAT_MATCH,
  journalHasResolutionBeat,
  leaveCombatIfNeeded,
  postGameAction,
  syncCombatOrAdventurePlay,
  travelToLocation,
} from './chapter-one-e2e-helpers.ts';
import { clickOverviewResume } from './chapter-one-complete-ui-helpers.ts';
import {
  ACTION_TEXTBOX,
  CELLAR_HEADING,
  HOME_HEADING,
  SEND_ACTION_BTN,
  apiTelegramToken,
  completeWizardFighter,
  mockTelegramWebApp,
  playStreamResponse,
  signedTelegramInitData,
  setPlayLanguage,
  waitForAdventureComposerIdle,
  waitForAdventureComposerReady,
} from './telegram.ts';
import { ADVENTURE_JOURNAL } from './lib/labels.ts';
import { E2E_API_BASE, E2E_TELEGRAM_ID } from './test-config.ts';

type StreamPayload = Record<string, unknown>;

function parseStreamResolution(body: string): StreamPayload {
  const chunks: StreamPayload[] = [];
  for (const line of body.split(/\r?\n/)) {
    const raw = line.trim().replace(/^data:\s*/, '');
    if (!raw || raw === '[DONE]') continue;
    try {
      chunks.push(JSON.parse(raw) as StreamPayload);
    } catch {
      // Partial SSE chunks are not complete turn payloads.
    }
  }
  for (let index = chunks.length - 1; index >= 0; index -= 1) {
    if (chunks[index]?.resolution || chunks[index]?.character || chunks[index]?.events) {
      return chunks[index]!;
    }
  }
  return chunks[chunks.length - 1] || {};
}

async function sendComposer(page: Page, text: string): Promise<StreamPayload> {
  const input = page.getByRole('textbox', { name: ACTION_TEXTBOX });
  await expect(input).toBeEnabled();
  await input.fill(text);
  const pending = playStreamResponse(page);
  await page.getByRole('button', { name: SEND_ACTION_BTN }).click();
  const response = await pending;
  const payload = parseStreamResolution(await response.text());
  await waitForAdventureComposerIdle(page);
  return payload;
}

async function reachCorridorThroughPlay(
  page: Page,
  request: Parameters<typeof fetchCharacterState>[0],
  token: string,
  characterId: string,
) {
  await expect(page.getByTestId('play-world-location').or(
    page.getByRole('heading', { name: CELLAR_HEADING }),
  ).first()).toBeVisible({ timeout: 20_000 });
  await waitForAdventureComposerReady(page);

  const inspectChip = page.locator('[data-interaction-id="cellar.inspect_panel"]');
  await expect(inspectChip).toBeVisible({ timeout: 15_000 });
  const inspectStream = playStreamResponse(page);
  await inspectChip.click();
  await inspectStream;
  await waitForAdventureComposerIdle(page);
  await expect.poll(async () => {
    const state = await fetchCharacterState(request, token, characterId);
    return Boolean(state.quest_flags?.cellar_panel_marked);
  }, { timeout: 30_000 }).toBe(true);

  for (let attempt = 0; attempt < 8; attempt += 1) {
    const state = await fetchCharacterState(request, token, characterId);
    if (state.quest_flags?.cellar_panel_opened) break;
    if (state.in_combat) {
      await leaveCombatIfNeeded(request, token, characterId, 40);
      await syncCombatOrAdventurePlay(page);
      continue;
    }
    const forceChip = page.locator('[data-interaction-id="cellar.panel_force"]');
    if (await forceChip.isVisible().catch(() => false)) {
      const forceStream = playStreamResponse(page);
      await forceChip.click();
      await forceStream;
      await waitForAdventureComposerIdle(page);
    } else {
      await sendComposer(page, 'Zapřu se do kamenného panelu.');
    }
  }

  await expect.poll(async () => {
    const state = await fetchCharacterState(request, token, characterId);
    return Boolean(state.quest_flags?.cellar_panel_opened);
  }, { timeout: 45_000 }).toBe(true);
  await leaveCombatIfNeeded(request, token, characterId, 40);
  await syncCombatOrAdventurePlay(page);

  const corridorChip = page.locator('[data-interaction-id="cellar.passage_to_corridor"]').or(
    page.getByRole('button', { name: /Travel to The Sunken Corridor|Cesta do Potopen/i }),
  );
  await expect(corridorChip.first()).toBeVisible({ timeout: 20_000 });
  const travelStream = playStreamResponse(page);
  await corridorChip.first().click();
  await travelStream;
  await waitForAdventureComposerIdle(page);
  await expect.poll(async () => {
    const state = await fetchCharacterState(request, token, characterId);
    return state.location;
  }, { timeout: 30_000 }).toMatch(/Sunken Corridor|Potopen/i);
}

async function createFighter(request: Parameters<typeof fetchCharacterState>[0], token: string, name: string) {
  const response = await request.post(`${E2E_API_BASE}/characters`, {
    headers: { Authorization: `Bearer ${token}`, 'Content-Type': 'application/json' },
    data: {
      name,
      race: 'human',
      character_class: 'fighter',
      abilities: {
        strength: 15,
        dexterity: 12,
        constitution: 14,
        intelligence: 12,
        wisdom: 12,
        charisma: 10,
      },
    },
  });
  expect(response.ok()).toBeTruthy();
  const body = await response.json() as { id: string };
  return body.id;
}

async function reachRiver(
  request: Parameters<typeof fetchCharacterState>[0],
  token: string,
  characterId: string,
) {
  await travelToLocation(request, token, characterId, 'The Sunken Corridor');
  await travelToLocation(request, token, characterId, 'The Underground River');
  await leaveCombatIfNeeded(request, token, characterId, 40);
  const state = await fetchCharacterState(request, token, characterId);
  expect(/Underground River|Podzemní řeka|Podzemni/i.test(state.location ?? '')).toBeTruthy();
  return state;
}

test('River: natural Czech inspect maps to ferry clue flag', async ({ request }, testInfo) => {
  test.setTimeout(180_000);
  const telegramId = E2E_TELEGRAM_ID.riverOpenIntent + testInfo.workerIndex;
  const token = await apiTelegramToken(request, signedTelegramInitData(telegramId));
  const id = await createFighter(request, token, 'River Open Intent CS');

  await reachRiver(request, token, id);
  await postGameAction(request, token, id, 'Prohlédnu si zlomený řetěz přívozu.');

  await expect.poll(async () => {
    const snap = await fetchCharacterState(request, token, id);
    return Boolean(snap.quest_flags?.disc_clue_underground_river);
  }, { timeout: 30_000 }).toBe(true);
  const state = await fetchCharacterState(request, token, id);
  expect(
    state.quest_flags?.disc_clue_underground_river,
    'Czech ferry inspect should set disc_clue_underground_river',
  ).toBeTruthy();
  const inspectEvents = await fetchCharacterEvents(request, token, id, 30);
  expect(
    inspectEvents.some((row) => /chain|ferry|řetěz|prevoz|převoz/i.test(`${row.action ?? ''} ${row.result ?? ''}`)),
  ).toBeTruthy();

  const verify = await request.get(`${E2E_API_BASE}/characters/${id}`, {
    headers: { Authorization: `Bearer ${token}` },
  });
  expect(verify.ok()).toBeTruthy();
  const reloaded = await verify.json() as typeof state;
  expect(reloaded.quest_flags?.disc_clue_underground_river).toBeTruthy();
});

test('River: English secure-chain hits athletics approach path', async ({ request }, testInfo) => {
  test.setTimeout(180_000);
  const telegramId = E2E_TELEGRAM_ID.riverOpenIntent + 40 + testInfo.workerIndex;
  const token = await apiTelegramToken(request, signedTelegramInitData(telegramId));
  const id = await createFighter(request, token, 'River Open Intent EN');

  await reachRiver(request, token, id);
  await postGameAction(request, token, id, "I'll inspect the broken ferry chain.");
  let state = await fetchCharacterState(request, token, id);
  expect(state.quest_flags?.disc_clue_underground_river).toBeTruthy();

  await leaveCombatIfNeeded(request, token, id, 40);
  await postGameAction(request, token, id, 'Secure the ferry chain.');
  state = await fetchCharacterState(request, token, id);
  const crossingTouched = Boolean(
    state.quest_flags?.river_chain_secured
      || state.quest_flags?.river_chain_slipped
      || state.quest_flags?.river_acrobatics_crossed
      || state.quest_flags?.river_acrobatics_slipped,
  );
  expect(crossingTouched, 'EN secure should resolve the river chain athletics path').toBeTruthy();
  const secureEvents = await fetchCharacterEvents(request, token, id, 40);
  const secureBeats = flattenResolutionBeats(secureEvents);
  if (secureBeats.some((beat) => String(beat.skill ?? '').toLowerCase() === 'athletics')) {
    expect(journalHasResolutionBeat(secureEvents, HERO_ATHLETICS_CHECK_BEAT_MATCH)).toBe(true);
  }
});

test('Mini App: Cellar → Corridor → River shows the stakes, accepts free text, and keeps the outcome on reload', async ({ page, request }, testInfo) => {
  test.setTimeout(300_000);
  await page.setViewportSize({ width: 320, height: 740 });
  const telegramId = E2E_TELEGRAM_ID.riverOpenIntent + 80 + testInfo.workerIndex;
  const initData = signedTelegramInitData(telegramId, { language_code: 'cs' });
  await mockTelegramWebApp(page, initData, { locale: 'cs' });
  await page.goto('/');

  await completeWizardFighter(page, 'River Journey UI');
  const characterId = await page.evaluate(() => localStorage.getItem('active_character_id'));
  expect(characterId).toBeTruthy();
  const token = await apiTelegramToken(request, initData);
  await setPlayLanguage(page, 'cs');

  // The hero is created and advances through each location in the Mini App itself.
  await reachCorridorThroughPlay(page, request, token, characterId!);
  await expect(page.getByTestId('play-world-location').filter({
    hasText: /Sunken Corridor|Potopená chodba|Potopen/i,
  }).first()).toBeVisible();
  await sendComposer(page, 'Zeptám se Mary na nebezpečí ve vodě.');
  await expect.poll(async () => {
    const state = await fetchCharacterState(request, token, characterId!);
    return Boolean(state.quest_flags?.mara_warned || state.quest_flags?.heard_waterway_danger);
  }, { timeout: 30_000 }).toBe(true);

  const waterwayChip = page.locator('[data-interaction-id="corridor.follow_waterway"]');
  if (await waterwayChip.isVisible().catch(() => false)) {
    const travelStream = playStreamResponse(page);
    await waterwayChip.click();
    await travelStream;
    await waitForAdventureComposerIdle(page);
  } else {
    await sendComposer(page, 'Následuju tok vody k Podzemní řece.');
  }
  await expect.poll(async () => {
    const state = await fetchCharacterState(request, token, characterId!);
    return state.location;
  }, { timeout: 30_000 }).toMatch(/Underground River|Podzemní řeka|Podzemni/i);
  await expect(page.getByTestId('play-world-location').filter({
    hasText: /Underground River|Podzemní řeka|Podzemni/i,
  }).first()).toBeVisible();
  await waitForAdventureComposerReady(page);

  const inspectPayload = await sendComposer(page, 'Prohlédnu si zlomený řetěz přívozu.');
  const inspectResolution = (inspectPayload.resolution || {}) as Record<string, unknown>;
  expect(inspectResolution.interaction_id).toBe('river.inspect_chain');
  await expect.poll(async () => {
    const state = await fetchCharacterState(request, token, characterId!);
    return Boolean(state.quest_flags?.disc_clue_underground_river);
  }, { timeout: 30_000 }).toBe(true);

  const riverState = await fetchCharacterState(request, token, characterId!) as Awaited<ReturnType<typeof fetchCharacterState>> & {
    scene_package?: { interactions?: Array<{ interaction_id?: string }> } | null;
  };
  const available = new Set((riverState.scene_package?.interactions || []).map(row => row.interaction_id));
  expect(available.has('river.secure_chain')).toBe(true);
  expect(available.has('river.balance_chain')).toBe(true);
  const sceneContext = page.getByTestId('adventure-scene-context');
  const detailsToggle = sceneContext.getByRole('button', { name: 'Detaily scény' });
  await expect(detailsToggle).toHaveAttribute('aria-expanded', 'false');
  await detailsToggle.click();
  await expect(sceneContext.getByRole('button', { name: 'Skrýt podrobnosti' })).toHaveAttribute('aria-expanded', 'true');

  const approaches = page.getByTestId('scene-context-approaches');
  await expect(approaches).toBeVisible({ timeout: 15_000 });
  await expect(approaches).toHaveAccessibleName('Možnosti postupu');
  await expect(approaches).toContainText('Zajistit přívozní řetěz');
  await expect(approaches).toContainText('Opatrně přejít po řetězu');
  await expect(approaches).toContainText('Neúspěch povolí uzel, ale nevezme životy');
  await expect(approaches).toContainText(/zranění za 1k6/i);
  const secureChip = page.locator('button[data-interaction-id="river.secure_chain"]');
  const balanceChip = page.locator('button[data-interaction-id="river.balance_chain"]');
  await expect(secureChip).toBeVisible();
  await expect(secureChip).toBeEnabled();
  await expect(balanceChip).toBeVisible();
  await expect(balanceChip).toBeEnabled();
  const secureChoice = approaches.getByTestId('scene-approach-river.secure_chain');
  const balanceChoice = approaches.getByTestId('scene-approach-river.balance_chain');
  await expect(secureChoice).toBeVisible();
  await expect(secureChoice).toBeEnabled();
  await expect(balanceChoice).toBeVisible();
  await expect(balanceChoice).toBeEnabled();
  await expect(page.getByRole('textbox', { name: ACTION_TEXTBOX })).toBeVisible();

  const choiceGeometry = await Promise.all([secureChoice, balanceChoice].map(async choice => {
    const box = await choice.boundingBox();
    expect(box, 'each described approach should be a tappable full-width row').not.toBeNull();
    expect(box!.height).toBeGreaterThanOrEqual(44);
    expect(box!.x).toBeGreaterThanOrEqual(0);
    expect(box!.x + box!.width).toBeLessThanOrEqual(320);
    return box;
  }));
  expect(choiceGeometry).toHaveLength(2);
  const approachScreenshot = testInfo.outputPath('river-approaches-320.png');
  await sceneContext.screenshot({ path: approachScreenshot });
  await testInfo.attach('river-approaches-320', {
    path: approachScreenshot,
    contentType: 'image/png',
  });

  const geometry = await approaches.evaluate(element => {
    const node = element as HTMLElement;
    return {
      scrollWidth: node.scrollWidth,
      clientWidth: node.clientWidth,
      documentWidth: document.documentElement.scrollWidth,
      viewportWidth: window.innerWidth,
    };
  });
  expect(geometry.clientWidth).toBeGreaterThan(0);
  expect(geometry.scrollWidth).toBeLessThanOrEqual(geometry.clientWidth);
  expect(geometry.documentWidth).toBeLessThanOrEqual(geometry.viewportWidth);

  const startingHp = riverState.hp ?? 0;
  const crossingStream = playStreamResponse(page);
  await balanceChoice.click();
  const crossingResponse = await crossingStream;
  const crossingPayload = parseStreamResolution(await crossingResponse.text());
  await waitForAdventureComposerIdle(page);
  const crossingResolution = (crossingPayload.resolution || {}) as Record<string, unknown>;
  expect(crossingResolution.interaction_id).toBe('river.balance_chain');
  await expect.poll(async () => {
    const state = await fetchCharacterState(request, token, characterId!);
    return Boolean(state.quest_flags?.river_acrobatics_crossed || state.quest_flags?.river_acrobatics_slipped);
  }, { timeout: 30_000 }).toBe(true);

  const afterCrossing = await fetchCharacterState(request, token, characterId!);
  const crossed = Boolean(afterCrossing.quest_flags?.river_acrobatics_crossed);
  const slipped = Boolean(afterCrossing.quest_flags?.river_acrobatics_slipped);
  expect(crossed || slipped).toBe(true);
  if (slipped) expect(afterCrossing.hp).toBeLessThan(startingHp);
  await expect(sceneContext).toHaveClass(/is-collapsed/);
  await expect(sceneContext.getByTestId('play-situation-risk')).toContainText(/zranění za 1k6/i);
  const journal = page.getByRole('log', { name: ADVENTURE_JOURNAL }).last();
  await expect(journal).toBeVisible();
  await expect(journal).toContainText(/Akrobacie|Akrobacií|řetěz|uklouzn/i);
  await expect(journal).not.toContainText('Acrobatics check');
  const sceneAndOutcome = await Promise.all([
    sceneContext.boundingBox(),
    journal.boundingBox(),
    journal.evaluate(element => {
      const bounds = element.getBoundingClientRect();
      return bounds.bottom > 0 && bounds.top < window.innerHeight
        && bounds.right > 0 && bounds.left < window.innerWidth;
    }),
  ]);
  expect(sceneAndOutcome[0]).not.toBeNull();
  expect(sceneAndOutcome[1]).not.toBeNull();
  expect(sceneAndOutcome[2]).toBe(true);
  const sceneBounds = sceneAndOutcome[0]!;
  const outcomeBounds = sceneAndOutcome[1]!;
  const overlap = sceneBounds.x < outcomeBounds.x + outcomeBounds.width
    && sceneBounds.x + sceneBounds.width > outcomeBounds.x
    && sceneBounds.y < outcomeBounds.y + outcomeBounds.height
    && sceneBounds.y + sceneBounds.height > outcomeBounds.y;
  expect(overlap).toBe(false);

  const eventsBeforeReload = await fetchCharacterEvents(request, token, characterId!, 30);
  await page.reload();
  await expect(page.getByRole('heading', { name: HOME_HEADING })).toBeVisible({ timeout: 20_000 });
  await clickOverviewResume(page);
  await expect(page.getByTestId('play-world-location').filter({
    hasText: /Underground River|Podzemní řeka|Podzemni/i,
  }).first()).toBeVisible({ timeout: 20_000 });
  await waitForAdventureComposerReady(page);

  const afterReload = await fetchCharacterState(request, token, characterId!);
  expect(afterReload.location).toMatch(/Underground River|Podzemní řeka|Podzemni/i);
  expect(Boolean(afterReload.quest_flags?.river_acrobatics_crossed)).toBe(crossed);
  expect(Boolean(afterReload.quest_flags?.river_acrobatics_slipped)).toBe(slipped);
  if (slipped) expect(afterReload.hp).toBe(afterCrossing.hp);
  const eventsAfterReload = await fetchCharacterEvents(request, token, characterId!, 30);
  expect(eventsAfterReload.length).toBeGreaterThanOrEqual(eventsBeforeReload.length);
});

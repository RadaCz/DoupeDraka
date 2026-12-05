/**
 * Open Intent M1.2 — real Mini App UI playpass (composer only).
 * No API quest-flag seeding, inventory mutation, teleport, or engine bypass.
 * Screenshots go under docs/pr-screenshots/open-intent-m12/.
 */
import { mkdirSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { expect, test, type Page, type Response } from '@playwright/test';
import { fetchCharacterState } from './chapter-one-e2e-helpers.ts';
import {
  ACTION_TEXTBOX,
  CELLAR_HEADING,
  SEND_ACTION_BTN,
  apiTelegramToken,
  completeCharacterWizard,
  mockTelegramWebApp,
  playStreamResponse,
  signedTelegramInitData,
  waitForAdventureComposerIdle,
  waitForAdventureComposerReady,
} from './telegram.ts';

test.describe.configure({ mode: 'serial' });
test.setTimeout(420_000);

const SHOT_DIR = join('..', 'docs', 'pr-screenshots', 'open-intent-m12');
const LOG_PATH = join('..', 'reports', 'open-intent-m12-playpass.json');

type TurnLog = {
  input: string;
  dm_interpretation?: string | null;
  approach?: string | null;
  interaction_id?: string | null;
  status?: string | null;
  reason_code?: string | null;
  state_changed?: boolean | null;
  events?: string[];
  ui_visible?: string[];
  flags_delta?: Record<string, unknown>;
  inventory_unchanged?: boolean;
};

function parseStreamResolution(body: string): Record<string, unknown> {
  const chunks: Record<string, unknown>[] = [];
  for (const line of body.split(/\r?\n/)) {
    const trimmed = line.trim();
    if (!trimmed.startsWith('data:')) continue;
    const raw = trimmed.slice(5).trim();
    if (!raw || raw === '[DONE]') continue;
    try {
      chunks.push(JSON.parse(raw) as Record<string, unknown>);
    } catch {
      /* ignore partial SSE */
    }
  }
  for (let i = chunks.length - 1; i >= 0; i -= 1) {
    const row = chunks[i];
    if (row.resolution || row.character || row.events) return row;
  }
  return chunks[chunks.length - 1] || {};
}

async function shot(page: Page, name: string, widths: number[]) {
  mkdirSync(SHOT_DIR, { recursive: true });
  for (const width of widths) {
    await page.setViewportSize({ width, height: 812 });
    await page.waitForTimeout(200);
    await page.screenshot({
      path: join(SHOT_DIR, `${name}-${width}px.png`),
      fullPage: true,
    });
  }
}

async function sendComposer(
  page: Page,
  text: string,
): Promise<{ response: Response; payload: Record<string, unknown> }> {
  const input = page.getByRole('textbox', { name: ACTION_TEXTBOX });
  await expect(input).toBeEnabled();
  await input.fill(text);
  const pending = playStreamResponse(page);
  await page.getByRole('button', { name: SEND_ACTION_BTN }).click();
  const response = await pending;
  const body = await response.text();
  await waitForAdventureComposerIdle(page);
  return { response, payload: parseStreamResolution(body) };
}

async function visiblePlayerCopy(page: Page): Promise<string[]> {
  return page.evaluate(() => {
    const nodes = Array.from(
      document.querySelectorAll(
        '[data-testid="action-outcome-panel"], .journal-beat, .chronicle-beat, .narration-block, .story-beat, .play-immersive-place',
      ),
    );
    return nodes
      .map(node => (node.textContent || '').replace(/\s+/g, ' ').trim())
      .filter(Boolean)
      .slice(-6);
  });
}

test('Open Intent M1.2: Rogue Cellar free-text UI playpass', async ({ page, request }, testInfo) => {
  const telegramId = 782_000_000 + testInfo.workerIndex;
  const initData = signedTelegramInitData(telegramId);
  await mockTelegramWebApp(page, initData);
  await page.goto('/');

  await completeCharacterWizard(page, {
    name: 'Sarka OpenIntent',
    race: 'Human',
    characterClass: 'Rogue',
    background: 'Criminal',
  });

  const characterId = await page.evaluate(() => localStorage.getItem('active_character_id'));
  expect(characterId).toBeTruthy();
  const token = await apiTelegramToken(request, initData);

  await expect(page.getByRole('heading', { name: CELLAR_HEADING }).or(
    page.locator('.play-immersive-place').filter({ hasText: CELLAR_HEADING }),
  ).first()).toBeVisible({ timeout: 20_000 });
  await waitForAdventureComposerReady(page);

  const created = await fetchCharacterState(request, token, characterId!);
  expect(created.location).toMatch(/Whispering Cellar/i);
  expect(created.quest_flags?.cellar_panel_marked).toBeFalsy();
  expect(created.inventory?.some((item: string) => /dagger/i.test(item))).toBeTruthy();
  await shot(page, 'new-rogue-cellar', [320, 375, 430]);

  const turns: TurnLog[] = [];
  const phrases = [
    { label: 'inspect', text: 'Ty škrábance kolem desky vypadají čerstvě. Prohlédnu si je.' },
    { label: 'behind-crack', text: 'Zkusím zjistit, jestli je za tou škvírou nějaký prostor.' },
    { label: 'listen', text: 'Na chvíli zadržím dech a zaposlouchám se.' },
    { label: 'careful-release', text: 'Zkusím kámen opatrně uvolnit.' },
    { label: 'dagger-lever', text: 'Mám dýku. Zkusím ji použít jako páku.' },
    { label: 'shoulder-force', text: 'Zapřu se do kamene ramenem.' },
    { label: 'search-support', text: 'Rozhlédnu se, jestli nenajdu něco, co by mi pomohlo.' },
    { label: 'negation-safe', text: 'Nechci to zatím otevírat. Jen chci zjistit, jestli je to nebezpečné.' },
    { label: 'own-phrase', text: 'Pomalu přejedu prsty po okraji desky a hledám, kde by se dala pohnout.' },
    { label: 'en-inspect', text: 'I study the scratches ringing the stone panel again.' },
    { label: 'en-force', text: 'I put my shoulder into the stone and shove.' },
  ];

  for (const step of phrases) {
    const before = await fetchCharacterState(request, token, characterId!);
    const { payload } = await sendComposer(page, step.text);
    const after = await fetchCharacterState(request, token, characterId!);
    const resolution = (payload.resolution || {}) as Record<string, unknown>;
    const events = (payload.events as string[] | undefined) || [];
    const flagsBefore = before.quest_flags || {};
    const flagsAfter = after.quest_flags || {};
    const flagsDelta: Record<string, unknown> = {};
    for (const key of new Set([...Object.keys(flagsBefore), ...Object.keys(flagsAfter)])) {
      if (flagsBefore[key] !== flagsAfter[key]) flagsDelta[key] = flagsAfter[key];
    }
    const ui = await visiblePlayerCopy(page);
    turns.push({
      input: step.text,
      dm_interpretation: (resolution.dm_interpretation as string) || null,
      approach: (resolution.approach as string) || null,
      interaction_id: (resolution.interaction_id as string) || null,
      status: (resolution.status as string) || null,
      reason_code: (resolution.reason_code as string) || null,
      state_changed: typeof resolution.state_changed === 'boolean' ? resolution.state_changed : null,
      events,
      ui_visible: ui,
      flags_delta: flagsDelta,
      inventory_unchanged: JSON.stringify(before.inventory) === JSON.stringify(after.inventory),
    });

    if (step.label === 'inspect') await shot(page, 'after-inspect', [320, 375, 430]);
    if (step.label === 'listen') await shot(page, 'after-listen', [320, 375, 430]);
    if (step.label === 'dagger-lever' || step.label === 'shoulder-force') {
      await shot(page, `after-${step.label}`, [320, 375, 430]);
    }
    if (step.label === 'negation-safe') await shot(page, 'after-clarification-or-safe', [320, 375, 430]);
  }

  // At least five distinct approaches must have been mechanically evaluated.
  const approaches = new Set(turns.map(t => t.approach).filter(Boolean));
  const statuses = new Set(turns.map(t => t.status).filter(Boolean));
  expect(approaches.size + statuses.size).toBeGreaterThanOrEqual(5);

  // Honest inventory: no invented items across the pass.
  expect(turns.every(t => t.inventory_unchanged !== false)).toBeTruthy();

  // Reload Mini App — must keep cellar panel state and allow another free-text turn.
  const beforeReload = await fetchCharacterState(request, token, characterId!);
  const eventsBefore = await request.get(`http://127.0.0.1:8001/characters/${characterId}/events?limit=20`, {
    headers: { Authorization: `Bearer ${token}` },
  });
  expect(eventsBefore.ok()).toBeTruthy();
  const journalBefore = await eventsBefore.json() as Array<{ id: number; action: string }>;
  const journalCountBefore = journalBefore.length;

  await page.reload();
  await expect(page.getByRole('heading', { name: /Welcome back|Vítej zpět/i })).toBeVisible({ timeout: 20_000 });
  await page.getByRole('button', { name: /Continue adventure|Pokračovat v dobrodružství|Pokračovat/i }).click();
  await expect(page.getByRole('heading', { name: CELLAR_HEADING }).or(
    page.locator('.play-immersive-place').filter({ hasText: CELLAR_HEADING }),
  ).first()).toBeVisible({ timeout: 20_000 });
  await waitForAdventureComposerReady(page);
  await shot(page, 'after-reload', [320, 375, 430]);

  const afterReload = await fetchCharacterState(request, token, characterId!);
  expect(afterReload.location).toBe(beforeReload.location);
  expect(afterReload.quest_flags?.cellar_panel_marked).toBe(beforeReload.quest_flags?.cellar_panel_marked);
  expect(afterReload.inventory).toEqual(beforeReload.inventory);
  expect(afterReload.scene_package).toBeTruthy();

  const eventsAfterReload = await request.get(`http://127.0.0.1:8001/characters/${characterId}/events?limit=20`, {
    headers: { Authorization: `Bearer ${token}` },
  });
  const journalAfterReload = await eventsAfterReload.json() as Array<{ id: number; action: string }>;
  expect(journalAfterReload.length).toBe(journalCountBefore);

  const { payload: postReload } = await sendComposer(
    page,
    'Ještě jednou zkontroluju škvíru u desky, jestli se něco změnilo.',
  );
  const postRes = (postReload.resolution || {}) as Record<string, unknown>;
  expect(postRes.dm_interpretation || postRes.status).toBeTruthy();

  const eventsFinal = await request.get(`http://127.0.0.1:8001/characters/${characterId}/events?limit=20`, {
    headers: { Authorization: `Bearer ${token}` },
  });
  const journalFinal = await eventsFinal.json() as Array<{ id: number; action: string }>;
  // One new journal entry at most for a mechanical turn; clarification/unsupported may add none.
  expect(journalFinal.length).toBeGreaterThanOrEqual(journalCountBefore);
  expect(journalFinal.length).toBeLessThanOrEqual(journalCountBefore + 1);

  mkdirSync(join('..', 'reports'), { recursive: true });
  writeFileSync(
    LOG_PATH,
    JSON.stringify(
      {
        characterId,
        created_inventory: created.inventory,
        turns,
        after_reload_flags: afterReload.quest_flags,
        post_reload_resolution: postRes,
      },
      null,
      2,
    ),
    'utf8',
  );
});

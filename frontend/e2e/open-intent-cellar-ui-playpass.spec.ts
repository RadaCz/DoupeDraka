/**
 * Open Intent M1.3 — Intent Quality & Czech Narration (real Mini App UI).
 * Composer-only; no API quest-flag seeding or inventory mutation.
 * Screenshots: docs/pr-screenshots/open-intent-m13/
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

const SHOT_DIR = join('..', 'docs', 'pr-screenshots', 'open-intent-m13');
const LOG_PATH = join('..', 'reports', 'open-intent-m13-playpass.json');

type TurnLog = {
  input: string;
  dm_interpretation?: string | null;
  approach?: string | null;
  interaction_id?: string | null;
  status?: string | null;
  reason_code?: string | null;
  state_changed?: boolean | null;
  events?: string[];
  narration?: string | null;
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

test('Open Intent M1.3: Czech listen/force/observe + narration playpass', async ({ page, request }, testInfo) => {
  const telegramId = 783_000_000 + testInfo.workerIndex;
  const initData = signedTelegramInitData(telegramId);
  await mockTelegramWebApp(page, initData);
  // mockTelegram forces app_locale=en on every navigation; this flag re-applies CS after that.
  await page.addInitScript(() => {
    const forced = localStorage.getItem('m13_force_locale');
    if (forced === 'cs' || forced === 'en') {
      localStorage.setItem('app_locale', forced);
    }
  });
  // Wizard cards use EN labels in this harness; set CS narration after create.
  await page.goto('/');

  await completeCharacterWizard(page, {
    name: 'Sarka M13',
    race: 'Human',
    characterClass: 'Rogue',
    background: 'Criminal',
  });

  const characterId = await page.evaluate(() => localStorage.getItem('active_character_id'));
  expect(characterId).toBeTruthy();
  const token = await apiTelegramToken(request, initData);

  // Czech Lite narration — persist locale across reload (mockTelegram would otherwise reset EN).
  const settingsResp = await request.patch(`http://127.0.0.1:8001/characters/${characterId}/settings`, {
    headers: { Authorization: `Bearer ${token}` },
    data: { language: 'cs' },
  });
  expect(settingsResp.ok()).toBeTruthy();
  await page.evaluate(() => {
    localStorage.setItem('m13_force_locale', 'cs');
    localStorage.setItem('app_locale', 'cs');
  });
  await page.reload();
  await expect(page.getByRole('heading', { name: /Welcome back|Vítej zpět/i })).toBeVisible({ timeout: 20_000 });
  await page.getByRole('button', { name: /Continue adventure|Pokračovat v dobrodružství|Pokračovat/i }).click();

  await expect(page.getByRole('heading', { name: CELLAR_HEADING }).or(
    page.locator('.play-immersive-place').filter({ hasText: /Šeptající sklep|Whispering Cellar/i }),
  ).first()).toBeVisible({ timeout: 20_000 });
  await waitForAdventureComposerReady(page);
  // Re-assert CS after Continue — App may sync settings from locale on boot.
  const settingsAgain = await request.patch(`http://127.0.0.1:8001/characters/${characterId}/settings`, {
    headers: { Authorization: `Bearer ${token}` },
    data: { language: 'cs' },
  });
  expect(settingsAgain.ok()).toBeTruthy();
  const langCheck = await fetchCharacterState(request, token, characterId!);
  expect((langCheck.narration_language || '').toLowerCase().startsWith('cs')).toBeTruthy();

  const created = await fetchCharacterState(request, token, characterId!);
  expect(created.location).toMatch(/Whispering Cellar/i);
  expect(created.quest_flags?.cellar_panel_marked).toBeFalsy();
  expect(created.inventory?.some((item: string) => /dagger|dýk/i.test(item))).toBeTruthy();
  await shot(page, 'new-rogue-cellar-cs', [375]);

  const turns: TurnLog[] = [];
  const phrases: Array<{ label: string; text: string; expectApproach?: string; expectKind?: string }> = [
    { label: 'inspect', text: 'Prohlédnu si škrábance kolem desky.', expectApproach: 'inspect' },
    {
      label: 'observe-crack',
      text: 'Za škvírou je nějaký prostor.',
      expectApproach: 'observe',
      expectKind: 'clarification',
    },
    { label: 'listen-natural', text: 'Zaposlouchám se.', expectApproach: 'listen' },
    {
      label: 'negation',
      text: 'Nechci otevřít panel',
      expectApproach: 'refuse_open',
      expectKind: 'clarification',
    },
    { label: 'pry-dagger', text: 'Zkusím ji vypáčit dýkou.', expectApproach: 'pry' },
    { label: 'force-shoulder', text: 'Zapřu se do kamene ramenem.', expectApproach: 'force' },
  ];

  for (const step of phrases) {
    const before = await fetchCharacterState(request, token, characterId!);
    const { payload } = await sendComposer(page, step.text);
    const after = await fetchCharacterState(request, token, characterId!);
    const resolution = (payload.resolution || {}) as Record<string, unknown>;
    const events = (payload.events as string[] | undefined) || [];
    const narration = typeof payload.narration === 'string' ? payload.narration : null;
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
      narration,
      ui_visible: ui,
      flags_delta: flagsDelta,
      inventory_unchanged: JSON.stringify(before.inventory) === JSON.stringify(after.inventory),
    });

    if (step.expectApproach) {
      expect(resolution.approach, step.label).toBe(step.expectApproach);
    }
    if (step.expectKind) {
      expect(resolution.dm_interpretation, step.label).toBe(step.expectKind);
    }
    if (step.label === 'listen-natural' || step.label === 'force-shoulder' || step.label === 'pry-dagger') {
      const prose = (narration || '').toLowerCase();
      expect(prose.includes('you try to')).toBeFalsy();
      expect(prose.includes('you try:')).toBeFalsy();
      // Czech character: offline prose must not be English skill-check templates.
      expect(prose.includes('your athletics')).toBeFalsy();
      expect(prose.includes('the attempt does not')).toBeFalsy();
    }
    if (step.label === 'observe-crack') {
      const clarify = `${narration || ''} ${(payload.events as string[] | undefined)?.join(' ') || ''} ${ui.join(' ')}`.toLowerCase();
      expect(clarify.includes('poslouch') || clarify.includes('nahléd') || clarify.includes('nahled')).toBeTruthy();
    }
    if (step.label === 'negation' || step.label === 'observe-crack') {
      // Clarification must not mutate flags/RNG/resources.
      expect(after.quest_flags).toEqual(before.quest_flags);
      expect(after.quest_flags?.cellar_panel_opened).toBeFalsy();
    }

    if (step.label === 'inspect') await shot(page, 'after-inspect', [320, 375, 430]);
    if (step.label === 'observe-crack') await shot(page, 'after-observe-clarify', [320, 375, 430]);
    if (step.label === 'listen-natural') await shot(page, 'after-listen-natural', [320, 375, 430]);
    if (step.label === 'force-shoulder') await shot(page, 'after-force-shoulder', [320, 375, 430]);
    if (step.label === 'negation') await shot(page, 'after-negation', [375]);
  }

  // Switch to English narration for one turn — must stay English, no Czech splice.
  const enSettings = await request.patch(`http://127.0.0.1:8001/characters/${characterId}/settings`, {
    headers: { Authorization: `Bearer ${token}` },
    data: { language: 'en' },
  });
  expect(enSettings.ok()).toBeTruthy();
  await page.evaluate(() => {
    localStorage.setItem('m13_force_locale', 'en');
    localStorage.setItem('app_locale', 'en');
  });
  await page.reload();
  await expect(page.getByRole('heading', { name: /Welcome back|Vítej zpět/i })).toBeVisible({ timeout: 20_000 });
  await page.getByRole('button', { name: /Continue adventure|Pokračovat v dobrodružství|Pokračovat/i }).click();
  await waitForAdventureComposerReady(page);
  await request.patch(`http://127.0.0.1:8001/characters/${characterId}/settings`, {
    headers: { Authorization: `Bearer ${token}` },
    data: { language: 'en' },
  });
  const { payload: enForce } = await sendComposer(page, 'I put my shoulder into the stone and shove.');
  const enRes = (enForce.resolution || {}) as Record<string, unknown>;
  const enNarration = typeof enForce.narration === 'string' ? enForce.narration : '';
  expect(enRes.approach).toBe('force');
  expect(enNarration.toLowerCase().includes('zapřu')).toBeFalsy();
  expect(enNarration.toLowerCase().includes('zkusím')).toBeFalsy();
  await shot(page, 'after-en-force-narration', [320, 375, 430]);
  turns.push({
    input: 'I put my shoulder into the stone and shove.',
    dm_interpretation: (enRes.dm_interpretation as string) || null,
    approach: (enRes.approach as string) || null,
    narration: enNarration,
    events: (enForce.events as string[] | undefined) || [],
  });

  expect(turns.every(t => t.inventory_unchanged !== false)).toBeTruthy();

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
    page.locator('.play-immersive-place').filter({ hasText: /Šeptající sklep|Whispering Cellar/i }),
  ).first()).toBeVisible({ timeout: 20_000 });
  await waitForAdventureComposerReady(page);
  await shot(page, 'after-reload', [320, 375, 430]);

  const afterReload = await fetchCharacterState(request, token, characterId!);
  expect(afterReload.location).toBe(beforeReload.location);
  expect(afterReload.quest_flags?.cellar_panel_marked).toBe(beforeReload.quest_flags?.cellar_panel_marked);
  expect(afterReload.inventory).toEqual(beforeReload.inventory);

  const { payload: postReload } = await sendComposer(
    page,
    'Ještě jednou zkontroluju škvíru u desky, jestli se něco změnilo.',
  );
  const postRes = (postReload.resolution || {}) as Record<string, unknown>;
  expect(postRes.dm_interpretation || postRes.status).toBeTruthy();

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
        journal_count_before_reload: journalCountBefore,
      },
      null,
      2,
    ),
    'utf8',
  );
});

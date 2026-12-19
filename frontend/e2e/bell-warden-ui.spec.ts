import { expect, test, type APIRequestContext, type Page } from '@playwright/test';
import {
  completeBellQuestViaEngine,
  completeBellWardenBossViaUI,
  completeVaultDescentViaEngine,
  fetchCharacterState,
  leaveCombatIfNeeded,
  travelToLocation,
  apiTelegramToken,
  unlockVaultViaCaldusAfterBell,
  bossLoopSnapshot,
  prepareBellWardenUiFight,
  refreshAdventureUiAfterFixtureMutation,
  type CharacterSnapshot,
} from './chapter-one-e2e-helpers.ts';
import {
  completeWizardCleric,
  completeWizardFighter,
  completeCharacterWizard,
  mockTelegramWebApp,
  signedTelegramInitData,
} from './telegram.ts';
import { E2E_TELEGRAM_ID } from './test-config.ts';

/**
 * Bell Warden isolated UI fights — class kits must land before generic attack spam.
 * Fixture (engine) prepares quest/vault/level/location; boss damage comes from the combat deck.
 */
test.describe.configure({ mode: 'serial' });
test.setTimeout(210_000);

const ENGAGE = /Face the Bell Warden|Bell Warden|Strážce zvonu|Postav se/i;

type ClassKit = 'fighter' | 'cleric' | 'wizard';

function assertClassKitChoices(classKit: ClassKit, choices: string[]) {
  const joined = choices.join('|');
  if (classKit === 'fighter') {
    expect(
      joined,
      `fighter kit must include Second Wind and/or Action Surge, got: ${choices.slice(0, 12).join(', ')}`,
    ).toMatch(/second_wind|action_surge/i);
    expect(joined, 'fighter must still press Attack when appropriate').toMatch(/fighter_attack|attack_followup|attack_fallback/i);
  }
  if (classKit === 'cleric') {
    expect(
      joined,
      `cleric must cast kit spells/heals, got: ${choices.slice(0, 16).join(', ')}`,
    ).toMatch(/spell-|preserve_life|healing_word|mage_armor/i);
    expect(joined, 'cleric must not be mace-only').toMatch(
      /Bless|Sacred Flame|Guiding Bolt|Healing Word|Cure Wounds|preserve_life|Inflict Wounds|cleric_damage/i,
    );
  }
  if (classKit === 'wizard') {
    expect(
      joined,
      `wizard must cast spells/cantrips, got: ${choices.slice(0, 16).join(', ')}`,
    ).toMatch(/wizard_damage:|mage_armor|spell-/i);
    expect(joined, 'wizard must not be dagger-only').toMatch(
      /Mage Armor|Magic Missile|Fire Bolt|Ray of Frost|wizard_damage/i,
    );
  }
}

async function runBellWardenClassKitFight(
  page: Page,
  request: APIRequestContext,
  testInfo: { workerIndex: number },
  classKit: ClassKit,
  createHero: (page: Page, name: string) => Promise<void>,
  heroName: string,
  telegramIdOffset: number,
  mobileViewport = false,
) {
  const choices: string[] = [];
  const telegramId = telegramIdOffset + testInfo.workerIndex;
  const initData = signedTelegramInitData(telegramId);

  if (mobileViewport) {
    await page.setViewportSize({ width: 390, height: 844 });
  }

  await mockTelegramWebApp(page, initData);
  await page.goto('/');
  await createHero(page, heroName);

  const characterId = await page.evaluate(() => localStorage.getItem('active_character_id'));
  expect(characterId).toBeTruthy();
  let token = await apiTelegramToken(request, initData);

  await completeBellQuestViaEngine(request, token, characterId!);
  await unlockVaultViaCaldusAfterBell(request, token, characterId!);
  await travelToLocation(request, token, characterId!, 'The Sunken Corridor');
  await completeVaultDescentViaEngine(request, token, characterId!);
  await leaveCombatIfNeeded(request, token, characterId!, 40);

  const preBoss = await fetchCharacterState(request, token, characterId!);
  expect(preBoss.level).toBeGreaterThanOrEqual(3);
  expect(preBoss.character_class).toBe(classKit);

  const prepared = await prepareBellWardenUiFight(request, token, characterId!);
  expect(prepared.location).toBe("The Bell Warden's Pit");

  await refreshAdventureUiAfterFixtureMutation(page, request, token, characterId!, {
    expectLocation: /Bell Warden|Pit|Jáma/i,
    expectChip: ENGAGE,
  });

  let sawOutcomeCard = false;
  token = await completeBellWardenBossViaUI(page, request, token, characterId!, initData, 48, {
    onChoice: (choice, state: CharacterSnapshot) => {
      choices.push(choice);
      if (!mobileViewport) return;
      void state;
    },
    onRound: async (_round, _action, state) => {
      if (!mobileViewport || sawOutcomeCard) return;
      const outcome = page.getByTestId('combat-latest-outcome');
      if (await outcome.isVisible().catch(() => false)) {
        sawOutcomeCard = true;
      }
      if (state.combatant?.hp != null && state.combatant.hp < (state.combatant.max_hp ?? 38)) {
        const modal = page.locator('.combat-spell-modal[aria-hidden="false"], .modal.combat-hub-dead');
        expect(await modal.count(), 'spell modal must not block mobile combat').toBe(0);
      }
    },
  });

  const done = await fetchCharacterState(request, await apiTelegramToken(request, initData), characterId!);
  expect(done.quest_flags?.chapter_one_complete, bossLoopSnapshot(done, 0, 'victory')).toBe(true);
  assertClassKitChoices(classKit, choices);

  if (mobileViewport) {
    expect(sawOutcomeCard, 'mobile combat must surface latest outcome card').toBe(true);
  }

  return { choices, token };
}

test('Bell Warden UI — fighter kit (Second Wind / Action Surge + Attack)', async ({ page, request }, testInfo) => {
  const { choices } = await runBellWardenClassKitFight(
    page,
    request,
    testInfo,
    'fighter',
    completeWizardFighter,
    'Bell Fighter Kit',
    E2E_TELEGRAM_ID.bellWardenUI,
    true,
  );
  expect(choices.length, 'fighter fight should log multiple kit choices').toBeGreaterThan(4);
});

test('Bell Warden UI — cleric kit (heal / spells, not mace-only)', async ({ page, request }, testInfo) => {
  const { choices } = await runBellWardenClassKitFight(
    page,
    request,
    testInfo,
    'cleric',
    completeWizardCleric,
    'Bell Cleric Kit',
    E2E_TELEGRAM_ID.bellWardenUI + 100,
  );
  expect(choices.some(c => /spell-|preserve_life|healing_word/i.test(c))).toBe(true);
});

test('Bell Warden UI — wizard kit (Mage Armor / cantrips)', async ({ page, request }, testInfo) => {
  const { choices } = await runBellWardenClassKitFight(
    page,
    request,
    testInfo,
    'wizard',
    (p, name) => completeCharacterWizard(p, {
      name,
      race: 'Elf',
      characterClass: 'Wizard',
      background: 'Sage',
    }),
    'Bell Wizard Kit',
    E2E_TELEGRAM_ID.bellWardenUI + 200,
  );
  expect(choices.some(c => /wizard_damage:|mage_armor/i.test(c))).toBe(true);
});

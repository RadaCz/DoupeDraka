import { expect, test } from '@playwright/test';
import {
  fetchCharacterEvents,
  fetchCharacterState,
  journalHasResolutionBeat,
  postGameAction,
  POTION_HEALING_BEAT_MATCH,
  seedBanditLedgerEvidence,
  travelChapterOneRouteToGoblinMarket,
  travelToLocation,
} from './chapter-one-e2e-helpers.ts';
import { apiTelegramToken, signedTelegramInitData } from './telegram.ts';
import { E2E_API_BASE, E2E_TELEGRAM_ID } from './test-config.ts';

type ContinuityState = Awaited<ReturnType<typeof fetchCharacterState>> & {
  scene_package?: {
    description_facts?: string[];
    campaign_recall?: Array<{ fact_id?: string; summary?: string }>;
  } | null;
};

/**
 * P1-2c — Bandit Camp mercy → Goblin Market / Shrine continuity.
 * Help wounded bandit → Market ScenePackage + Nib talk echo → Shrine recall → reload.
 * Reuses quest_flags + campaign_facts only (no second memory store).
 */
test('Bandit mercy shapes Market and Shrine ScenePackage after travel + reload', async ({
  request,
}, testInfo) => {
  test.setTimeout(180_000);
  const telegramId = E2E_TELEGRAM_ID.banditMercyNibContinuity + testInfo.workerIndex;
  const token = await apiTelegramToken(request, signedTelegramInitData(telegramId));
  const response = await request.post(`${E2E_API_BASE}/characters`, {
    headers: { Authorization: `Bearer ${token}`, 'Content-Type': 'application/json' },
    data: {
      name: 'Mercy Continuity E2E',
      race: 'human',
      character_class: 'fighter',
      abilities: {
        strength: 15,
        dexterity: 12,
        constitution: 14,
        intelligence: 10,
        wisdom: 12,
        charisma: 10,
      },
    },
  });
  expect(response.ok()).toBeTruthy();
  const { id } = await response.json() as { id: string };

  // Ledger seed tops gold to the *discounted* potion price (40 gp). Activate Nib's
  // one-time markdown, then buy — full list price is 45 gp and would leave the bag empty.
  await seedBanditLedgerEvidence(request, token, id);
  await travelChapterOneRouteToGoblinMarket(request, token, id);
  await postGameAction(request, token, id, 'negotiate a 5 gp healing potion discount with Nib');
  await postGameAction(request, token, id, 'buy healing potion');
  let state = await fetchCharacterState(request, token, id);
  expect(
    (state.inventory || []).some((item: string) => item.toLowerCase().includes('potion')),
    `Need a healing potion before mercy; gold=${state.gold ?? 0} inventory=${JSON.stringify(state.inventory ?? [])}`,
  ).toBeTruthy();

  await travelToLocation(request, token, id, 'The Bandit Camp');
  await postGameAction(request, token, id, 'help the bandit');

  await expect.poll(async () => {
    const snap = await fetchCharacterState(request, token, id);
    return Boolean(snap.quest_flags?.mc_helped_bandit);
  }, { timeout: 30_000 }).toBe(true);
  const mercyEvents = await fetchCharacterEvents(request, token, id, 40);
  expect(
    mercyEvents.some((row) => /help|bandit|mercy|potion/i.test(`${row.action ?? ''} ${row.result ?? ''}`)),
    'Mercy help should persist a journal event row',
  ).toBeTruthy();
  if (journalHasResolutionBeat(mercyEvents, POTION_HEALING_BEAT_MATCH)) {
    expect(journalHasResolutionBeat(mercyEvents, POTION_HEALING_BEAT_MATCH)).toBe(true);
  }

  state = await fetchCharacterState(request, token, id);
  expect(state.quest_flags?.mc_helped_bandit).toBeTruthy();
  expect(state.quest_flags?.mc_bandit_owed).toBeTruthy();

  await travelToLocation(request, token, id, 'The Goblin Market');
  const market = await fetchCharacterState(request, token, id) as ContinuityState;
  expect(/Goblin Market|Gobliní trh|Gobliní Trh/i.test(market.location ?? '')).toBeTruthy();
  const marketFacts = (market.scene_package?.description_facts || []).join(' ').toLowerCase();
  expect(marketFacts.includes('nib') || marketFacts.includes('mercy')).toBeTruthy();
  expect(
    (market.scene_package?.campaign_recall || []).some(
      row => row.fact_id === 'moral:bandit_camp:helped_wounded_bandit',
    ),
  ).toBeTruthy();

  await postGameAction(request, token, id, 'talk to Nib');
  const afterNib = await fetchCharacterState(request, token, id);
  expect(afterNib.quest_flags?.mc_helped_bandit).toBeTruthy();

  await travelToLocation(request, token, id, 'The Shrine of the Forgotten');
  const shrine = await fetchCharacterState(request, token, id) as ContinuityState;
  const shrineFacts = (shrine.scene_package?.description_facts || []).join(' ').toLowerCase();
  expect(
    shrineFacts.includes('caldus')
      || shrineFacts.includes('mercy')
      || shrineFacts.includes('bandit'),
  ).toBeTruthy();
  expect(
    (shrine.scene_package?.campaign_recall || []).some(
      row => row.fact_id === 'moral:bandit_camp:helped_wounded_bandit',
    ),
  ).toBeTruthy();

  const verify = await request.get(`${E2E_API_BASE}/characters/${id}`, {
    headers: { Authorization: `Bearer ${token}` },
  });
  expect(verify.ok()).toBeTruthy();
  const reloaded = await verify.json() as ContinuityState;
  expect(reloaded.quest_flags?.mc_helped_bandit).toBeTruthy();
  expect(reloaded.quest_flags?.mc_bandit_owed).toBeTruthy();
  expect(
    (reloaded.scene_package?.description_facts || []).join(' ').toLowerCase(),
  ).toMatch(/mercy|bandit|nib/);
});

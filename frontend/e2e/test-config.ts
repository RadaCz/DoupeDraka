export const E2E_BOT_TOKEN = '123456:e2e-test-token';

export const E2E_API_BASE = 'http://127.0.0.1:8001';

/** Telegram user ID bands (must not overlap between spec files in one run). */
export const E2E_TELEGRAM_ID = {
  chapterOne: 755_000_000,
  chapterOneComplete: 755_200_000,
  bellWardenUI: 755_500_000,
  adventure: 700_000_000,
  fallen: 710_000_000,
  locale: 720_000_000,
  inventory: 730_000_000,
  savingThrow: 733_000_000,
  spellSave: 734_000_000,
  spellIntegrity: 736_000_000,
  spellGameplay: 737_000_000,
  reactiveSpell: 738_000_000,
  inventoryGameplay: 739_000_000,
  ghoulParalysis: 735_000_000,
  mobileTextFirst: 740_000_000,
  mobileViewports: 750_000_000,
  characterCreation: 760_000_000,
  playerJourney: 760_000_002,
  playLayout: 762_200_000,
  characterToAdventure: 775_000_000,
  classIdentity: 776_000_000,
  banditCamp: 777_000_000,
  backgroundFeatures: 778_000_000,
  rogueCunning: 779_000_000,
  clericChannel: 779_100_000,
  idempotencyRetry: 779_200_000,
  combatUiResolve: 779_300_000,
  combatExplorationContinuity: 779_400_000,
  banditMercyNibContinuity: 779_500_000,
  banditMoralAftermathUi: 779_600_000,
  altarMoralAftermathUi: 779_700_000,
  corridorOpenIntent: 779_800_000,
} as const;

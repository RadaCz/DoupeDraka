import { readdirSync } from 'node:fs';
import { basename, dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const frontendRoot = resolve(dirname(fileURLToPath(import.meta.url)), '..');
export const DEFAULT_PHASE_TIMEOUT_MS = 180_000;
export const PLAYWRIGHT_OUTPUT_DIR = '.playwright-results';
export const PLAYWRIGHT_ARTIFACTS_PATH = join(frontendRoot, PLAYWRIGHT_OUTPUT_DIR);
export const E2E_API_PORT = 8001;
export const E2E_VITE_PORT = 5174;
export const E2E_EXPECTED_BOT_TOKEN = '123456:e2e-test-token';
export const E2E_EXPECTED_LLM_PROVIDER = 'fallback';
export const E2E_EXPECTED_RNG_SEED = '27';
export const E2E_EXPECTED_APP_ENV = 'test';
export const CI_E2E_MATRIX_SUITES = [
  'critical',
  'journey-spine',
  'journey-rogue',
  'journey-fighter',
  'journey-cleric',
  'journey-wizard',
  'journey-alt',
  'regression-combat',
  'regression-open-intent',
  'regression-class-slices',
  'regression-coupling-smoke',
  'responsive',
  'visual',
  'extended',
];
export const LONG_JOURNEY_SPEC_MS = 240_000;

/** Dedicated specs — each runs in its own runner phase; must never also run in e2e-smoke. */
export const DEDICATED_SPECS = {
  firstSession: 'e2e/first-session.spec.ts',
  chapterOne: 'e2e/chapter-one-quest.spec.ts',
  chapterOneComplete: 'e2e/chapter-one-complete-ui.spec.ts',
  bellWarden: 'e2e/bell-warden-ui.spec.ts',
  defeatRecovery: 'e2e/fallen.spec.ts',
  combatReactions: 'e2e/combat-reactions.spec.ts',
  ghoul: 'e2e/ghoul-paralysis-combat.spec.ts',
  savingThrow: 'e2e/saving-throw-combat.spec.ts',
  spellSave: 'e2e/spell-save-combat.spec.ts',
  combatUnitsMetresScreenshots: 'e2e/combat-units-metres-screenshots.spec.ts',
  combatTiles320Screenshots: 'e2e/combat-tiles-320-screenshots.spec.ts',
  adventureChronicleScreenshots: 'e2e/adventure-chronicle-screenshots.spec.ts',
  playFantasyVisualSlice: 'e2e/play-fantasy-visual-slice.spec.ts',
  fantasyCombatCharacterVisualSlice: 'e2e/fantasy-combat-character-visual-slice.spec.ts',
  fantasyHubFeel: 'e2e/fantasy-hub-feel.spec.ts',
  /** Manual/local Open Intent UI playpass — not part of required CI matrix. */
  openIntentCellarUi: 'e2e/open-intent-cellar-ui-playpass.spec.ts',
  /** Phase 3 Mara composer UI — regression suite (wizard → corridor → talk). */
  openIntentMaraUi: 'e2e/open-intent-npc-mara-ui-playpass.spec.ts',
  /** P1-4 combat ↔ exploration continuity (explore → fight → scene + reload). */
  combatExplorationContinuity: 'e2e/combat-exploration-continuity.spec.ts',
  /** P1-2c bandit mercy → Market/Shrine Nib+Caldus continuity. */
  banditMercyNibContinuity: 'e2e/bandit-mercy-nib-continuity.spec.ts',
  /** Bandit Camp help/refuse playable aftermath (UI chips + Scene Context). */
  banditMoralAftermathUi: 'e2e/bandit-moral-aftermath-ui-playpass.spec.ts',
  /** Shrine altar respect/take → Market pilgrim favor / coin wash. */
  altarMoralAftermathUi: 'e2e/altar-moral-aftermath-ui-playpass.spec.ts',
  /** Vault captive free/abandon → distinct Pit Scene Context + reload. */
  vaultCaptivePitUi: 'e2e/vault-captive-pit-ui-playpass.spec.ts',
  /** One session: Crypt → captive clarify/free → Bell Warden → Caldus echo. */
  chapterOneSpine: 'e2e/chapter-one-spine-ui.spec.ts',
  /** Sunken Corridor Open Intent free text (CS listen / EN stalker). */
  corridorOpenIntent: 'e2e/corridor-open-intent.spec.ts',
  /** Goblin Market Open Intent free text (CS ask-bell / EN stall inspect). */
  marketOpenIntent: 'e2e/market-open-intent.spec.ts',
  /** Forgotten Crypt Open Intent free text (CS inspect / EN relic study). */
  cryptOpenIntent: 'e2e/crypt-open-intent.spec.ts',
  /** Human cleric Mini App: crypt shadow, Sacred Flame radiant vulnerability, reload. */
  clericSacredFlameShadow: 'e2e/cleric-sacred-flame-shadow.spec.ts',
  /** Human rogue Mini App: crypt shadow, Hide into Sneak Attack ready, reload. */
  rogueHideShadow: 'e2e/rogue-hide-shadow.spec.ts',
  /** Human rogue Mini App: Hide, then the Sneak Attack strike, reload. */
  rogueSneakAttackShadow: 'e2e/rogue-sneak-attack-shadow.spec.ts',
  /** Human fighter Mini App: crypt shadow wounds him, Second Wind heals, reload. */
  fighterSecondWind: 'e2e/fighter-second-wind-shadow.spec.ts',
  /** Elf wizard creation: Ray of Frost instead of Fire Bolt, then a cellar cast. */
  wizardRayOfFrost: 'e2e/wizard-ray-of-frost.spec.ts',
  /** Human rogue Mini App: cellar free text dismantles the spare dagger. */
  rogueDismantleDagger: 'e2e/rogue-dismantle-dagger.spec.ts',
  /** Human rogue: pack card dismantles the spare dagger into a white shard. */
  rogueDismantlePack: 'e2e/rogue-dismantle-from-pack.spec.ts',
  /** Controlled five white shards, then the player types the fuse. */
  whiteShardFuse: 'e2e/white-shard-fuse.spec.ts',
  /** Pack card fuses five placed white shards into one green. */
  whiteShardFusePack: 'e2e/white-shard-fuse-from-pack.spec.ts',
  /** Human rogue Mini App: five authored spares dismantle and fuse into one green. */
  rogueFiveWhiteFuse: 'e2e/rogue-five-white-fuse.spec.ts',
  /** Controlled green-crafted longsword, then the player types the imbue. */
  greenCraftedImbue: 'e2e/green-crafted-imbue.spec.ts',
  /** Human rogue: one green, the first shadow's spark, imbue the worn shortsword. */
  rogueSparkImbue: 'e2e/rogue-spark-imbue.spec.ts',
  /** Phase 2 Fighter Vertical Finish: Dueling + Second Wind + Action Surge → chapter complete. */
  fighterDuelingFinish: 'e2e/fighter-dueling-finish.spec.ts',
  /** Phase 2 Cleric Vertical Finish: Channel Turn Undead + Sacred Flame → chapter complete. */
  clericChannelFinish: 'e2e/cleric-channel-finish.spec.ts',
  /** Phase 2 Wizard Vertical Finish: Fire Bolt cantrip floor → chapter complete. */
  wizardCantripFinish: 'e2e/wizard-cantrip-finish.spec.ts',
  /** Phase 3A Bandit Open Intent: free-text camp → evidence → Caldus → reload. */
  phase3aBanditOpenIntent: 'e2e/phase3a-bandit-open-intent.spec.ts',
  /** Alternate Ch1: altar take → help bandit → abandon captive → Caldus → reload. */
  chapterOneAlternatePath: 'e2e/chapter-one-alternate-path.spec.ts',
  /** Optional Echo-shard vault spend → first Warden attack advantage in beats/chips. */
  echoShardWardenAdvantage: 'e2e/echo-shard-warden-advantage.spec.ts',
  /** Green Hand post-coda: Soft Ledger → North Brass Yard hush via UI chips. */
  greenHandAdventure: 'e2e/green-hand-adventure-ui.spec.ts',
  /** Main RC: one session UI Ch1 → GH → Echo bind → shrine continue (no story-seed). */
  campaignContinuousSameHero: 'e2e/campaign-continuous-same-hero-ui.spec.ts',
  /** Ch1 natural closure hook → UI GH spine → Echo accept → crypt bind. */
  campaignCh1Entry: 'e2e/campaign-ch1-entry-ui.spec.ts',
  /** Ch1 natural closure → GH spine → Echo silence → Caldus recall + muted brass economy. */
  campaignCh1Silence: 'e2e/campaign-ch1-silence-ui.spec.ts',
  /** Ch1 natural closure → GH spine → Echo fight → Caldus recall + muted brass economy. */
  campaignCh1Fight: 'e2e/campaign-ch1-fight-ui.spec.ts',
  /** Ch1 natural closure (cleric) → GH spine → Echo bind → shrine charm chain. */
  campaignCh1ClericBind: 'e2e/campaign-ch1-cleric-bind-ui.spec.ts',
  /** Ch1 natural closure (cleric) → GH spine → Echo silence → Caldus recall + muted brass economy. */
  campaignCh1ClericSilence: 'e2e/campaign-ch1-cleric-silence-ui.spec.ts',
  /** Ch1 natural closure (cleric) → GH spine → Echo fight → Caldus recall + muted brass economy. */
  campaignCh1ClericFight: 'e2e/campaign-ch1-cleric-fight-ui.spec.ts',
  /** Ch1 natural closure (wizard) → GH spine → Echo bind → shrine charm chain. */
  campaignCh1WizardBind: 'e2e/campaign-ch1-wizard-bind-ui.spec.ts',
  /** Ch1 natural closure (wizard) → GH spine → Echo silence → Caldus recall + muted brass economy. */
  campaignCh1WizardSilence: 'e2e/campaign-ch1-wizard-silence-ui.spec.ts',
  /** Ch1 natural closure (wizard) → GH spine → Echo fight → Caldus recall + muted brass economy. */
  campaignCh1WizardFight: 'e2e/campaign-ch1-wizard-fight-ui.spec.ts',
  /** Echo Ward campaign: accept → crypt → Detect Magic → bind → inventory. */
  echoWardCampaign: 'e2e/echo-ward-campaign-ui.spec.ts',
  echoCharmConsequence: 'e2e/echo-charm-consequence-ui.spec.ts',
  echoFightConsequence: 'e2e/echo-fight-consequence-ui.spec.ts',
  echoSilenceConsequence: 'e2e/echo-silence-consequence-ui.spec.ts',
  /** Echo Ward silence path: crypt → silence → muted brass dust in pack. */
  echoWardSilence: 'e2e/echo-ward-silence-ui.spec.ts',
  /** Echo Ward fight path: crypt → attack shadow → muted brass dust in pack. */
  echoWardFight: 'e2e/echo-ward-fight-ui.spec.ts',
  /** Cleric Echo bind: Guidance + harness skill pin on crypt disarm (no shadow combat). */
  clericEchoWardBind: 'e2e/cleric-echo-ward-bind-ui.spec.ts',
  /** Wizard Echo bind: Mage Hand crypt disarm on echo-ward-offered path + charm pack. */
  wizardEchoWardBind: 'e2e/wizard-echo-ward-bind-ui.spec.ts',
  rogueFighterEchoWardBind: 'e2e/rogue-fighter-echo-ward-bind-ui.spec.ts',
  /** Human cleric creation: Inflict Wounds instead of Healing Word, then a cellar cast. */
  clericInflictWounds: 'e2e/cleric-inflict-wounds.spec.ts',
  /** Elf wizard creation: Sleep instead of Burning Hands, then a cellar cast. */
  wizardSleep: 'e2e/wizard-sleep.spec.ts',
  /** Human cleric: default Bless in a cellar fight, turn outcome names the bonus. */
  clericBless: 'e2e/cleric-bless.spec.ts',
  /** Elf wizard: default Mage Armor in a cellar fight, turn outcome names the AC. */
  wizardMageArmor: 'e2e/wizard-mage-armor.spec.ts',
  /** Human rogue: sheathe the worn shortsword, reload, then draw it again. */
  rogueSheathe: 'e2e/rogue-sheathe-shortsword.spec.ts',
  /** Human rogue: "put away the shortsword" sheathes instead of narrating. */
  roguePutAway: 'e2e/rogue-put-away-shortsword.spec.ts',
  /** Human rogue: sheathe the worn shortsword from the pack card, then reload. */
  rogueSheathePack: 'e2e/rogue-sheathe-from-pack.spec.ts',
  /** Human rogue: sheathe, then the cellar swing names the unarmed strike. */
  rogueUnarmed: 'e2e/rogue-unarmed-strike.spec.ts',
  /** Human cleric: Cure Wounds after a cellar hit names the healing. */
  clericCureWounds: 'e2e/cleric-cure-wounds.spec.ts',
  /** Elf wizard: default Light in a cellar fight names the Perception advantage. */
  wizardLight: 'e2e/wizard-light.spec.ts',
  /** Human cleric: Spare the Dying in a cellar fight names that she is still standing. */
  clericSpareDying: 'e2e/cleric-spare-the-dying.spec.ts',
  /** Vault of Echoes Open Intent free text (CS free / EN abandon captive). */
  vaultOpenIntent: 'e2e/vault-open-intent.spec.ts',
  /** Underground River Open Intent free text (CS inspect / EN secure chain). */
  riverOpenIntent: 'e2e/river-open-intent.spec.ts',
  /** Alpha 1.0 Stage A — real Mini App cellar Play UI + reload. */
  alphaChapterUiStageCellar: 'e2e/alpha-chapter-ui-stage-cellar.spec.ts',
  /** Alpha 1.0 Stage B — Market NPCs + altar moral → vault unlock. */
  alphaChapterUiStageMarket: 'e2e/alpha-chapter-ui-stage-market.spec.ts',
  /** Alpha 1.0 Stage C — Vault → Bell Warden → chapter complete + Caldus ending. */
  alphaChapterUiStageFinale: 'e2e/alpha-chapter-ui-stage-finale.spec.ts',
  /** Mocked Telegram + storage resume (reload / kill); not physical WebView. */
  telegramWebviewResume: 'e2e/telegram-webview-resume.spec.ts',
  /** Continue / Map / Quests nav anchor — one phase per regression shard + extended. */
  continueMapQuestsNav: 'e2e/continue-map-quests-nav.spec.ts',
};

/** Keep in sync with playwright.config.ts e2e-smoke testIgnore (all dedicated + visual-baseline). */
export const PLAYWRIGHT_DEDICATED_SMOKE_IGNORE_GLOBS = [
  ...new Set([
    ...Object.values(DEDICATED_SPECS).map(specPath => `**/${basename(specPath)}`),
    '**/visual-baseline.spec.ts',
  ]),
].sort();

/**
 * Runner phases that target a single DEDICATED_SPECS file must use this project — not e2e-smoke
 * (smoke testIgnore would yield "No tests found").
 */
export const PLAYWRIGHT_E2E_DEDICATED_PROJECT = 'e2e-dedicated';

export const PLAYWRIGHT_E2E_DEDICATED_TEST_MATCH = [
  ...new Set(Object.values(DEDICATED_SPECS).map(specPath => `**/${basename(specPath)}`)),
].sort();

const DEDICATED_SPEC_PATHS = new Set(Object.values(DEDICATED_SPECS));

/** Phase args for one dedicated spec file (correct Playwright project). */
export function dedicatedSpecPhase(specPath, ...extra) {
  if (!DEDICATED_SPEC_PATHS.has(specPath)) {
    throw new Error(`dedicatedSpecPhase: ${specPath} is not in DEDICATED_SPECS`);
  }
  return [`--project=${PLAYWRIGHT_E2E_DEDICATED_PROJECT}`, specPath, ...extra];
}

/** Playwright budget in ghoul-paralysis-combat.spec.ts — runner must outlive it (see tests/test_e2e_runner_phase_timeouts.py). */
export const GHOUL_PLAYWRIGHT_TEST_TIMEOUT_MS = 180_000;
/** Measured ~50–90s locally; CI narration/combat needs headroom for Alpha chapter UI gate. */
export const CHAPTER_ONE_COMPLETE_PLAYWRIGHT_MS = 300_000;
export const RUNNER_PHASE_TEARDOWN_BUFFER_MS = 45_000;

export const PHASE_TIMEOUT_MS = {
  [DEDICATED_SPECS.firstSession]: 120_000,
  [DEDICATED_SPECS.chapterOne]: 180_000,
  [DEDICATED_SPECS.bellWarden]: 210_000,
  // Outer kill must outlive Playwright so failure dumps/traces can flush.
  [DEDICATED_SPECS.chapterOneComplete]: CHAPTER_ONE_COMPLETE_PLAYWRIGHT_MS,
  [DEDICATED_SPECS.defeatRecovery]: 90_000,
  [DEDICATED_SPECS.combatReactions]: 120_000,
  [DEDICATED_SPECS.ghoul]: GHOUL_PLAYWRIGHT_TEST_TIMEOUT_MS,
  [DEDICATED_SPECS.savingThrow]: 120_000,
  [DEDICATED_SPECS.spellSave]: 120_000,
  'e2e/playtest-5-screenshots.spec.ts': 720_000,
  'e2e/playtest-5-mobile-ui.spec.ts': 300_000,
  'e2e/playtest-6-screenshots.spec.ts': 720_000,
  'e2e/playtest-6-mobile-spells.spec.ts': 360_000,
  'e2e/playtest-7-screenshots.spec.ts': 720_000,
  'e2e/combat-p0a-spell-range-screenshots.spec.ts': 720_000,
  'e2e/combat-units-metres-screenshots.spec.ts': 720_000,
  'e2e/combat-tiles-320-screenshots.spec.ts': 720_000,
  'e2e/combat-text-batch-2-screenshots.spec.ts': 720_000,
  'e2e/bandit-ledger-payoff.spec.ts': 300_000,
  'e2e/adventure-chronicle-nib-discount.spec.ts': 300_000,
  'e2e/nib-ledger-bargain.spec.ts': 300_000,
  'e2e/cellar-panel-puzzle.spec.ts': 240_000,
  [DEDICATED_SPECS.openIntentCellarUi]: 420_000,
  [DEDICATED_SPECS.openIntentMaraUi]: 420_000,
  [DEDICATED_SPECS.combatExplorationContinuity]: 300_000,
  [DEDICATED_SPECS.banditMercyNibContinuity]: 300_000,
  [DEDICATED_SPECS.banditMoralAftermathUi]: 420_000,
  [DEDICATED_SPECS.altarMoralAftermathUi]: 420_000,
  [DEDICATED_SPECS.vaultCaptivePitUi]: 420_000,
  [DEDICATED_SPECS.chapterOneSpine]: 420_000,
  [DEDICATED_SPECS.corridorOpenIntent]: 240_000,
  [DEDICATED_SPECS.marketOpenIntent]: 240_000,
  [DEDICATED_SPECS.cryptOpenIntent]: 240_000,
  [DEDICATED_SPECS.clericSacredFlameShadow]: 240_000,
  [DEDICATED_SPECS.rogueHideShadow]: 240_000,
  [DEDICATED_SPECS.rogueSneakAttackShadow]: 240_000,
  [DEDICATED_SPECS.fighterSecondWind]: 240_000,
  [DEDICATED_SPECS.wizardRayOfFrost]: 240_000,
  [DEDICATED_SPECS.rogueDismantleDagger]: 180_000,
  [DEDICATED_SPECS.rogueDismantlePack]: 180_000,
  [DEDICATED_SPECS.whiteShardFuse]: 180_000,
  [DEDICATED_SPECS.whiteShardFusePack]: 180_000,
  [DEDICATED_SPECS.rogueFiveWhiteFuse]: 300_000,
  [DEDICATED_SPECS.greenCraftedImbue]: 180_000,
  [DEDICATED_SPECS.fighterDuelingFinish]: CHAPTER_ONE_COMPLETE_PLAYWRIGHT_MS,
  [DEDICATED_SPECS.clericChannelFinish]: CHAPTER_ONE_COMPLETE_PLAYWRIGHT_MS,
  [DEDICATED_SPECS.wizardCantripFinish]: CHAPTER_ONE_COMPLETE_PLAYWRIGHT_MS,
  [DEDICATED_SPECS.phase3aBanditOpenIntent]: CHAPTER_ONE_COMPLETE_PLAYWRIGHT_MS,
  [DEDICATED_SPECS.chapterOneAlternatePath]:
    // Natural social misses may restart the mercy→social journey (no forced rolls / no captain fight).
    600_000,
  [DEDICATED_SPECS.echoShardWardenAdvantage]: CHAPTER_ONE_COMPLETE_PLAYWRIGHT_MS,
  [DEDICATED_SPECS.greenHandAdventure]: 600_000,
  [DEDICATED_SPECS.campaignContinuousSameHero]: 900_000,
  [DEDICATED_SPECS.campaignCh1Entry]: 660_000,
  [DEDICATED_SPECS.campaignCh1Silence]: 660_000,
  [DEDICATED_SPECS.campaignCh1Fight]: 660_000,
  [DEDICATED_SPECS.campaignCh1ClericBind]: 660_000,
  [DEDICATED_SPECS.campaignCh1ClericSilence]: 660_000,
  [DEDICATED_SPECS.campaignCh1ClericFight]: 660_000,
  [DEDICATED_SPECS.campaignCh1WizardBind]: 660_000,
  [DEDICATED_SPECS.campaignCh1WizardSilence]: 660_000,
  [DEDICATED_SPECS.campaignCh1WizardFight]: 660_000,
  [DEDICATED_SPECS.echoWardCampaign]: 360_000,
  [DEDICATED_SPECS.echoCharmConsequence]: 360_000,
  [DEDICATED_SPECS.echoFightConsequence]: 180_000,
  [DEDICATED_SPECS.echoSilenceConsequence]: 180_000,
  [DEDICATED_SPECS.echoWardSilence]: 480_000,
  [DEDICATED_SPECS.echoWardFight]: 480_000,
  [DEDICATED_SPECS.clericEchoWardBind]: 360_000,
  [DEDICATED_SPECS.wizardEchoWardBind]: 360_000,
  [DEDICATED_SPECS.rogueFighterEchoWardBind]: 360_000,
  [DEDICATED_SPECS.clericInflictWounds]: 240_000,
  [DEDICATED_SPECS.wizardSleep]: 240_000,
  [DEDICATED_SPECS.clericBless]: 240_000,
  [DEDICATED_SPECS.wizardMageArmor]: 240_000,
  [DEDICATED_SPECS.rogueSheathe]: 180_000,
  [DEDICATED_SPECS.roguePutAway]: 180_000,
  [DEDICATED_SPECS.rogueSheathePack]: 180_000,
  [DEDICATED_SPECS.rogueUnarmed]: 240_000,
  [DEDICATED_SPECS.clericCureWounds]: 240_000,
  [DEDICATED_SPECS.wizardLight]: 240_000,
  [DEDICATED_SPECS.clericSpareDying]: 240_000,
  [DEDICATED_SPECS.vaultOpenIntent]: 300_000,
  [DEDICATED_SPECS.alphaChapterUiStageCellar]: 900_000,
  [DEDICATED_SPECS.alphaChapterUiStageMarket]: 420_000,
  [DEDICATED_SPECS.alphaChapterUiStageFinale]: CHAPTER_ONE_COMPLETE_PLAYWRIGHT_MS,
  [DEDICATED_SPECS.riverOpenIntent]: 420_000,
  [DEDICATED_SPECS.telegramWebviewResume]: 240_000,
  [DEDICATED_SPECS.continueMapQuestsNav]: 120_000,
  [DEDICATED_SPECS.rogueSparkImbue]: 600_000,
  'e2e/ac15-screenshots.spec.ts': 180_000,
  'e2e/class-identity.spec.ts': 240_000,
  'e2e/cleric-channel-divinity.spec.ts': 300_000,
  'e2e/combat-action-economy.spec.ts': 240_000,
  'e2e/combat-sprint.spec.ts': 240_000,
  'e2e/first-session-living.spec.ts': 240_000,
  'e2e/level-progression.spec.ts': 600_000,
  'e2e/market-sell-ui.spec.ts': 300_000,
  'e2e/rogue-cunning-action.spec.ts': 300_000,
  'e2e/inventory-gameplay.spec.ts': 300_000,
  'e2e/playtest-4-action-retry.spec.ts': 180_000,
  'e2e/combat-paralyzed-screenshots.spec.ts': 120_000,
  'e2e/combat-flee-failed-turn.spec.ts': 300_000,
  'e2e/bandit-camp-skill.spec.ts': 240_000,
  [DEDICATED_SPECS.adventureChronicleScreenshots]: 240_000,
  [DEDICATED_SPECS.playFantasyVisualSlice]: 120_000,
  [DEDICATED_SPECS.fantasyHubFeel]: 240_000,
  [DEDICATED_SPECS.fantasyCombatCharacterVisualSlice]: 120_000,
  'e2e-smoke': 600_000,
  'e2e-dedicated': 720_000,
  visual: 180_000,
};

/** Stop with a structured matrix before GitHub's e2e job limit (see .github/workflows/ci.yml). */
export const SUITE_HARD_LIMIT_MS = 22 * 60 * 1000;
export const E2E_PORTS = [8001, 5174];

export function expandCombatSavesPhases(phases) {
  const out = [];
  for (const phase of phases) {
    const isWholeCombatSaves =
      phase.includes('--project=combat-saves')
      && !phase.some(arg => arg.includes('.spec.'));
    if (isWholeCombatSaves) {
      out.push(
        ['--project=combat-saves', DEDICATED_SPECS.combatReactions],
        ['--project=combat-saves', DEDICATED_SPECS.ghoul],
        ['--project=combat-saves', DEDICATED_SPECS.savingThrow],
        ['--project=combat-saves', DEDICATED_SPECS.spellSave],
      );
    } else {
      out.push(phase);
    }
  }
  return out;
}

/** Job A — Critical gameplay UI journeys (real Mini App paths). */
export const CRITICAL_PHASES = [
  ['--project=chapter-journey', DEDICATED_SPECS.firstSession],
  ['--project=chapter-journey', DEDICATED_SPECS.chapterOne],
  ['--project=chapter-journey', DEDICATED_SPECS.defeatRecovery],
  ['--project=chapter-journey', DEDICATED_SPECS.bellWarden],
  // Natural UI journey — retries disabled (same failure would only burn budget).
  ['--project=chapter-journey', DEDICATED_SPECS.chapterOneComplete, '--retries=0'],
];

/**
 * Chapter One journey shards — each is its own GHA matrix job (workers:1 per runner VM).
 * Do not fold back into regression (wall-clock).
 */
export const JOURNEY_SPINE_PHASES = [
  dedicatedSpecPhase(DEDICATED_SPECS.campaignContinuousSameHero, '--retries=0'),
  dedicatedSpecPhase(DEDICATED_SPECS.chapterOneSpine, '--retries=0'),
  dedicatedSpecPhase(DEDICATED_SPECS.alphaChapterUiStageCellar, '--retries=0'),
  dedicatedSpecPhase(DEDICATED_SPECS.alphaChapterUiStageMarket, '--retries=0'),
  dedicatedSpecPhase(DEDICATED_SPECS.alphaChapterUiStageFinale, '--retries=0'),
];
export const JOURNEY_ROGUE_PHASES = [
  dedicatedSpecPhase(DEDICATED_SPECS.rogueSparkImbue, '--retries=0'),
  dedicatedSpecPhase(DEDICATED_SPECS.campaignCh1Entry, '--retries=0'),
  dedicatedSpecPhase(DEDICATED_SPECS.campaignCh1Silence, '--retries=0'),
  dedicatedSpecPhase(DEDICATED_SPECS.rogueFighterEchoWardBind, '--retries=0', '--grep=Rogue Echo'),
];
export const JOURNEY_FIGHTER_PHASES = [
  dedicatedSpecPhase(DEDICATED_SPECS.fighterDuelingFinish, '--retries=0'),
  dedicatedSpecPhase(DEDICATED_SPECS.campaignCh1Fight, '--retries=0'),
  dedicatedSpecPhase(DEDICATED_SPECS.rogueFighterEchoWardBind, '--retries=0', '--grep=Fighter Echo'),
];
export const JOURNEY_CLERIC_PHASES = [
  dedicatedSpecPhase(DEDICATED_SPECS.clericChannelFinish, '--retries=0'),
  dedicatedSpecPhase(DEDICATED_SPECS.campaignCh1ClericBind, '--retries=0'),
  dedicatedSpecPhase(DEDICATED_SPECS.campaignCh1ClericSilence, '--retries=0'),
  dedicatedSpecPhase(DEDICATED_SPECS.campaignCh1ClericFight, '--retries=0'),
  dedicatedSpecPhase(DEDICATED_SPECS.clericEchoWardBind, '--retries=0'),
];
export const JOURNEY_WIZARD_PHASES = [
  dedicatedSpecPhase(DEDICATED_SPECS.wizardCantripFinish, '--retries=0'),
  dedicatedSpecPhase(DEDICATED_SPECS.campaignCh1WizardBind, '--retries=0'),
  dedicatedSpecPhase(DEDICATED_SPECS.campaignCh1WizardSilence, '--retries=0'),
  dedicatedSpecPhase(DEDICATED_SPECS.campaignCh1WizardFight, '--retries=0'),
  dedicatedSpecPhase(DEDICATED_SPECS.wizardEchoWardBind, '--retries=0'),
];
export const JOURNEY_ALT_PHASES = [
  dedicatedSpecPhase(DEDICATED_SPECS.chapterOneAlternatePath, '--retries=0'),
  dedicatedSpecPhase(DEDICATED_SPECS.echoShardWardenAdvantage, '--retries=0'),
  dedicatedSpecPhase(DEDICATED_SPECS.greenHandAdventure, '--retries=0'),
  dedicatedSpecPhase(DEDICATED_SPECS.echoWardCampaign, '--retries=0'),
  dedicatedSpecPhase(DEDICATED_SPECS.echoCharmConsequence, '--retries=0'),
  dedicatedSpecPhase(DEDICATED_SPECS.echoFightConsequence, '--retries=0'),
  dedicatedSpecPhase(DEDICATED_SPECS.echoSilenceConsequence, '--retries=0'),
  dedicatedSpecPhase(DEDICATED_SPECS.echoWardSilence, '--retries=0'),
  dedicatedSpecPhase(DEDICATED_SPECS.echoWardFight, '--retries=0'),
];
export const JOURNEY_PHASES = [
  ...JOURNEY_SPINE_PHASES,
  ...JOURNEY_ROGUE_PHASES,
  ...JOURNEY_FIGHTER_PHASES,
  ...JOURNEY_CLERIC_PHASES,
  ...JOURNEY_WIZARD_PHASES,
  ...JOURNEY_ALT_PHASES,
];

/** Continue / Map / Quests — scheduled at the start of each regression GHA shard. */
export const CONTINUE_MAP_QUESTS_NAV_PHASE = dedicatedSpecPhase(
  DEDICATED_SPECS.continueMapQuestsNav,
  '--retries=0',
);

/** Combat saves shard — expanded from whole combat-saves project. */
const REGRESSION_COMBAT_BODY = expandCombatSavesPhases([['--project=combat-saves']]);
export const REGRESSION_COMBAT_PHASES = [CONTINUE_MAP_QUESTS_NAV_PHASE, ...REGRESSION_COMBAT_BODY];

/** Open Intent + moral aftermath + travel corridors. */
const REGRESSION_OPEN_INTENT_BODY = [
  ['--project=e2e-smoke', 'e2e/cellar-panel-puzzle.spec.ts'],
  dedicatedSpecPhase(DEDICATED_SPECS.openIntentMaraUi, '--retries=0'),
  dedicatedSpecPhase(DEDICATED_SPECS.banditMercyNibContinuity),
  dedicatedSpecPhase(DEDICATED_SPECS.banditMoralAftermathUi, '--retries=0'),
  dedicatedSpecPhase(DEDICATED_SPECS.altarMoralAftermathUi, '--retries=0'),
  dedicatedSpecPhase(DEDICATED_SPECS.vaultCaptivePitUi, '--retries=0'),
  dedicatedSpecPhase(DEDICATED_SPECS.corridorOpenIntent),
  dedicatedSpecPhase(DEDICATED_SPECS.marketOpenIntent),
  dedicatedSpecPhase(DEDICATED_SPECS.cryptOpenIntent),
  dedicatedSpecPhase(DEDICATED_SPECS.phase3aBanditOpenIntent, '--retries=0'),
  dedicatedSpecPhase(DEDICATED_SPECS.vaultOpenIntent, '--retries=0'),
  dedicatedSpecPhase(DEDICATED_SPECS.riverOpenIntent),
];
export const REGRESSION_OPEN_INTENT_PHASES = [
  CONTINUE_MAP_QUESTS_NAV_PHASE,
  ...REGRESSION_OPEN_INTENT_BODY,
];

/** Class spell/shadow slices + shard craft regression. */
const REGRESSION_CLASS_SLICES_BODY = [
  dedicatedSpecPhase(DEDICATED_SPECS.clericSacredFlameShadow, '--retries=0'),
  dedicatedSpecPhase(DEDICATED_SPECS.rogueHideShadow, '--retries=0'),
  dedicatedSpecPhase(DEDICATED_SPECS.rogueSneakAttackShadow, '--retries=0'),
  dedicatedSpecPhase(DEDICATED_SPECS.fighterSecondWind, '--retries=0'),
  dedicatedSpecPhase(DEDICATED_SPECS.wizardRayOfFrost, '--retries=0'),
  dedicatedSpecPhase(DEDICATED_SPECS.rogueDismantleDagger, '--retries=0'),
  dedicatedSpecPhase(DEDICATED_SPECS.rogueDismantlePack, '--retries=0'),
  dedicatedSpecPhase(DEDICATED_SPECS.whiteShardFuse, '--retries=0'),
  dedicatedSpecPhase(DEDICATED_SPECS.whiteShardFusePack, '--retries=0'),
  dedicatedSpecPhase(DEDICATED_SPECS.rogueFiveWhiteFuse, '--retries=0'),
  dedicatedSpecPhase(DEDICATED_SPECS.greenCraftedImbue, '--retries=0'),
  dedicatedSpecPhase(DEDICATED_SPECS.clericInflictWounds, '--retries=0'),
  dedicatedSpecPhase(DEDICATED_SPECS.wizardSleep, '--retries=0'),
  dedicatedSpecPhase(DEDICATED_SPECS.clericBless, '--retries=0'),
  dedicatedSpecPhase(DEDICATED_SPECS.wizardMageArmor, '--retries=0'),
  dedicatedSpecPhase(DEDICATED_SPECS.rogueSheathe, '--retries=0'),
  dedicatedSpecPhase(DEDICATED_SPECS.roguePutAway, '--retries=0'),
  dedicatedSpecPhase(DEDICATED_SPECS.rogueSheathePack, '--retries=0'),
  dedicatedSpecPhase(DEDICATED_SPECS.rogueUnarmed, '--retries=0'),
  dedicatedSpecPhase(DEDICATED_SPECS.clericCureWounds, '--retries=0'),
  dedicatedSpecPhase(DEDICATED_SPECS.wizardLight, '--retries=0'),
  dedicatedSpecPhase(DEDICATED_SPECS.clericSpareDying, '--retries=0'),
];
export const REGRESSION_CLASS_SLICES_PHASES = [
  CONTINUE_MAP_QUESTS_NAV_PHASE,
  ...REGRESSION_CLASS_SLICES_BODY,
];

/** Coupling smoke: resume, inventory, playtest retries, functional screenshot specs. */
const REGRESSION_COUPLING_SMOKE_BODY = [
  dedicatedSpecPhase(DEDICATED_SPECS.combatExplorationContinuity, '--retries=0'),
  dedicatedSpecPhase(DEDICATED_SPECS.telegramWebviewResume, '--retries=0'),
  ['--project=e2e-smoke', 'e2e/inventory-gameplay.spec.ts', '--retries=0'],
  ['--project=e2e-smoke', 'e2e/playtest-4-action-retry.spec.ts'],
  ['--project=e2e-smoke', 'e2e/combat-flee-failed-turn.spec.ts'],
  ['--project=e2e-smoke', 'e2e/bandit-camp-skill.spec.ts'],
  ['--project=e2e-smoke', 'e2e/combat-paralyzed-screenshots.spec.ts'],
  dedicatedSpecPhase('e2e/adventure-chronicle-screenshots.spec.ts'),
  dedicatedSpecPhase('e2e/fantasy-combat-character-visual-slice.spec.ts'),
];
export const REGRESSION_COUPLING_SMOKE_PHASES = [
  CONTINUE_MAP_QUESTS_NAV_PHASE,
  ...REGRESSION_COUPLING_SMOKE_BODY,
];

/** Local convenience — one nav anchor, then all shard bodies (GHA runs nav per shard). */
export const REGRESSION_PHASES = [
  CONTINUE_MAP_QUESTS_NAV_PHASE,
  ...REGRESSION_COMBAT_BODY,
  ...REGRESSION_OPEN_INTENT_BODY,
  ...REGRESSION_CLASS_SLICES_BODY,
  ...REGRESSION_COUPLING_SMOKE_BODY,
];

/** Job C — Responsive layout usability 320–430 (+ combat deck tap authority on narrow widths). */
export const RESPONSIVE_PHASES = [
  ['--project=e2e-smoke', 'e2e/play-layout.spec.ts'],
  ['--project=e2e-smoke', 'e2e/mobile-text-first.spec.ts'],
  ['--project=e2e-smoke', 'e2e/ac15-screenshots.spec.ts'],
  ['--project=e2e-dedicated', DEDICATED_SPECS.fantasyCombatCharacterVisualSlice],
];

/**
 * Historical whole-UI screenshot dumps — opt-in local only.
 * Kept out of CI visual + extended so Job D stays scene-first Play / chips only.
 * (Continue resume screenshots live on ac15 in responsive.)
 */
export const SCREENSHOT_ARCHIVE_SPECS = [
  'ac18-before-snapshot.spec.ts',
  'ac18-character-screenshots.spec.ts',
  'ac18-pr-screenshots.spec.ts',
  'combat-p0a-spell-range-screenshots.spec.ts',
  'combat-pr3-screenshots.spec.ts',
  'combat-result-card-screenshots.spec.ts',
  'combat-sprint-screenshots.spec.ts',
  'combat-text-batch-2-screenshots.spec.ts',
  'combat-v2-screenshots.spec.ts',
  'loc-tvorba-screenshots.spec.ts',
  'playtest-5-screenshots.spec.ts',
  'playtest-6-screenshots.spec.ts',
  'playtest-7-screenshots.spec.ts',
  'text-batch-1-screenshots.spec.ts',
];

/** Job D — minimal visual proofs: scene-first Play + chips. */
export const VISUAL_PHASES = [
  ['--project=adventure-visuals', DEDICATED_SPECS.playFantasyVisualSlice],
  ['--project=adventure-visuals', DEDICATED_SPECS.fantasyHubFeel],
];

/** Specs owned by other suites — excluded from extended smoke batch. */
export const SMOKE_OWNED_ELSEWHERE = new Set([
  'cellar-panel-puzzle.spec.ts',
  'inventory-gameplay.spec.ts',
  'playtest-4-action-retry.spec.ts',
  'combat-flee-failed-turn.spec.ts',
  'bandit-camp-skill.spec.ts',
  'play-layout.spec.ts',
  'mobile-text-first.spec.ts',
  'ac15-screenshots.spec.ts',
  'combat-paralyzed-screenshots.spec.ts',
  'adventure-chronicle-screenshots.spec.ts',
  'fantasy-combat-character-visual-slice.spec.ts',
  ...SCREENSHOT_ARCHIVE_SPECS,
]);

export function listSmokeSpecs() {
  const dedicatedBasenames = new Set([
    ...Object.values(DEDICATED_SPECS).map(s => basename(s)),
    'visual-baseline.spec.ts',
    ...SMOKE_OWNED_ELSEWHERE,
  ]);
  return readdirSync(join(frontendRoot, 'e2e'))
    .filter(name => name.endsWith('.spec.ts') && !dedicatedBasenames.has(name))
    .sort();
}

/** Job E — Extended smoke leftovers (not sole coverage of critical paths). */
export function extendedSmokePhases() {
  const leftovers = listSmokeSpecs();
  if (leftovers.length === 0) return [];
  // Chunk so Windows argv / phase budgets stay sane.
  const chunkSize = 6;
  const phases = [];
  for (let i = 0; i < leftovers.length; i += chunkSize) {
    phases.push([
      '--project=e2e-smoke',
      ...leftovers.slice(i, i + chunkSize).map(name => `e2e/${name}`),
      '--retries=0',
    ]);
  }
  return phases;
}

export const EXTENDED_PHASES = [CONTINUE_MAP_QUESTS_NAV_PHASE, ...extendedSmokePhases()];

export const SUITE_PHASES = {
  critical: CRITICAL_PHASES,
  'journey-spine': JOURNEY_SPINE_PHASES,
  'journey-rogue': JOURNEY_ROGUE_PHASES,
  'journey-fighter': JOURNEY_FIGHTER_PHASES,
  'journey-cleric': JOURNEY_CLERIC_PHASES,
  'journey-wizard': JOURNEY_WIZARD_PHASES,
  'journey-alt': JOURNEY_ALT_PHASES,
  // Local convenience — all journey shards in one sequential run.
  journeys: JOURNEY_PHASES,
  'regression-combat': REGRESSION_COMBAT_PHASES,
  'regression-open-intent': REGRESSION_OPEN_INTENT_PHASES,
  'regression-class-slices': REGRESSION_CLASS_SLICES_PHASES,
  'regression-coupling-smoke': REGRESSION_COUPLING_SMOKE_PHASES,
  // Local convenience — full regression in one sequential run.
  regression: REGRESSION_PHASES,
  responsive: RESPONSIVE_PHASES,
  // `--visual` / `--suite=visual` = minimal Play + chips proofs (not whole-UI dump archive).
  visual: VISUAL_PHASES,
  extended: EXTENDED_PHASES,
  full: [
    ...CRITICAL_PHASES,
    ...JOURNEY_PHASES,
    ...REGRESSION_PHASES,
    ...RESPONSIVE_PHASES,
    ...VISUAL_PHASES.filter(phase => !phase.includes('--project=visual')),
    ...EXTENDED_PHASES,
  ],
};

export function phaseTimeoutMs(phaseArgs) {
  const specs = phaseArgs.filter(arg => arg.includes('.spec.'));
  let timeoutMs = 180_000;
  for (const spec of specs) {
    if (PHASE_TIMEOUT_MS[spec]) {
      timeoutMs = Math.max(timeoutMs, PHASE_TIMEOUT_MS[spec]);
    }
  }
  if (specs.length > 1) {
    let sumBudget = 0;
    for (const spec of specs) {
      sumBudget += PHASE_TIMEOUT_MS[spec] ?? DEFAULT_PHASE_TIMEOUT_MS;
    }
    timeoutMs = Math.max(timeoutMs, sumBudget + RUNNER_PHASE_TEARDOWN_BUFFER_MS);
  }
  if (specs.length > 0) {
    return timeoutMs + RUNNER_PHASE_TEARDOWN_BUFFER_MS;
  }
  if (phaseArgs.includes('--project=e2e-smoke')) return PHASE_TIMEOUT_MS['e2e-smoke'];
  if (phaseArgs.includes(`--project=${PLAYWRIGHT_E2E_DEDICATED_PROJECT}`)) {
    return PHASE_TIMEOUT_MS['e2e-dedicated'];
  }
  if (phaseArgs.includes('--project=visual')) return PHASE_TIMEOUT_MS.visual;
  return DEFAULT_PHASE_TIMEOUT_MS + RUNNER_PHASE_TEARDOWN_BUFFER_MS;
}

export function phaseSpecLabel(phaseArgs) {
  const specs = phaseArgs.filter(arg => arg.includes('.spec.'));
  if (specs.length > 0) return specs.map(spec => spec.replace(/^e2e\//, ''));
  if (phaseArgs.includes('--project=e2e-smoke')) return listSmokeSpecs();
  if (phaseArgs.includes('--project=visual')) return ['visual-baseline.spec.ts'];
  return phaseArgs;
}


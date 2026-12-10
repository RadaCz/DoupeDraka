import { spawn, spawnSync } from 'node:child_process';
import { mkdirSync, readdirSync, rmSync, writeFileSync } from 'node:fs';
import { basename, dirname, join, resolve } from 'node:path';
import { tmpdir } from 'node:os';
import { fileURLToPath } from 'node:url';
import { logPythonSelection, resolveProjectPython } from './resolve-python.mjs';

const frontendRoot = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const repoRoot = resolve(frontendRoot, '..');
const playwrightCli = join(frontendRoot, 'node_modules', '@playwright', 'test', 'cli.js');
const reportsDir = join(repoRoot, 'reports');

const argv = process.argv.slice(2);
const visualMode = argv.includes('--visual') || process.env.E2E_SUITE === 'visual';
const continueOnError = argv.includes('--continue-on-error') || process.env.E2E_CONTINUE_ON_ERROR === '1';
const suiteArg = argv.find(arg => arg.startsWith('--suite=')) || (process.env.E2E_JOB_SUITE ? `--suite=${process.env.E2E_JOB_SUITE}` : null);
const suiteName = suiteArg ? suiteArg.slice('--suite='.length) : (visualMode ? 'visual' : 'full');
const forwardedArgs = argv.filter(
  arg => arg !== '--visual' && arg !== '--continue-on-error' && !arg.startsWith('--suite='),
);

const isScopedRun = forwardedArgs.some(
  arg => arg.includes('.spec.') || arg.startsWith('--grep') || arg.startsWith('--project='),
);

/** Dedicated specs — each runs in its own runner phase; must never also run in e2e-smoke. */
const DEDICATED_SPECS = {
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
};

/** Playwright budget in ghoul-paralysis-combat.spec.ts — runner must outlive it (see tests/test_e2e_runner_phase_timeouts.py). */
const GHOUL_PLAYWRIGHT_TEST_TIMEOUT_MS = 180_000;
/** Measured ~50–90s locally; CI narration/combat needs headroom for Alpha chapter UI gate. */
const CHAPTER_ONE_COMPLETE_PLAYWRIGHT_MS = 300_000;
const RUNNER_PHASE_TEARDOWN_BUFFER_MS = 45_000;

const PHASE_TIMEOUT_MS = {
  [DEDICATED_SPECS.firstSession]: 120_000,
  [DEDICATED_SPECS.chapterOne]: 180_000,
  // Outer kill must outlive Playwright so failure dumps/traces can flush.
  [DEDICATED_SPECS.chapterOneComplete]:
    CHAPTER_ONE_COMPLETE_PLAYWRIGHT_MS + RUNNER_PHASE_TEARDOWN_BUFFER_MS,
  [DEDICATED_SPECS.bellWarden]: 240_000,
  [DEDICATED_SPECS.defeatRecovery]: 90_000,
  [DEDICATED_SPECS.combatReactions]: 120_000,
  [DEDICATED_SPECS.ghoul]: GHOUL_PLAYWRIGHT_TEST_TIMEOUT_MS + RUNNER_PHASE_TEARDOWN_BUFFER_MS,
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
  [DEDICATED_SPECS.chapterOneSpine]: 420_000 + RUNNER_PHASE_TEARDOWN_BUFFER_MS,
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
  [DEDICATED_SPECS.rogueSparkImbue]: 420_000,
  [DEDICATED_SPECS.fighterDuelingFinish]:
    CHAPTER_ONE_COMPLETE_PLAYWRIGHT_MS + RUNNER_PHASE_TEARDOWN_BUFFER_MS,
  [DEDICATED_SPECS.clericChannelFinish]:
    CHAPTER_ONE_COMPLETE_PLAYWRIGHT_MS + RUNNER_PHASE_TEARDOWN_BUFFER_MS,
  [DEDICATED_SPECS.wizardCantripFinish]:
    CHAPTER_ONE_COMPLETE_PLAYWRIGHT_MS + RUNNER_PHASE_TEARDOWN_BUFFER_MS,
  [DEDICATED_SPECS.phase3aBanditOpenIntent]:
    CHAPTER_ONE_COMPLETE_PLAYWRIGHT_MS + RUNNER_PHASE_TEARDOWN_BUFFER_MS,
  [DEDICATED_SPECS.chapterOneAlternatePath]:
    // Natural social misses may restart the mercy→social journey (no forced rolls / no captain fight).
    600_000 + RUNNER_PHASE_TEARDOWN_BUFFER_MS,
  [DEDICATED_SPECS.echoShardWardenAdvantage]:
    CHAPTER_ONE_COMPLETE_PLAYWRIGHT_MS + RUNNER_PHASE_TEARDOWN_BUFFER_MS,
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
  [DEDICATED_SPECS.alphaChapterUiStageFinale]:
    CHAPTER_ONE_COMPLETE_PLAYWRIGHT_MS + RUNNER_PHASE_TEARDOWN_BUFFER_MS,
  [DEDICATED_SPECS.riverOpenIntent]: 240_000,
  'e2e/combat-flee-failed-turn.spec.ts': 300_000,
  'e2e/bandit-camp-skill.spec.ts': 240_000,
  [DEDICATED_SPECS.adventureChronicleScreenshots]: 240_000,
  [DEDICATED_SPECS.playFantasyVisualSlice]: 120_000,
  [DEDICATED_SPECS.fantasyHubFeel]: 240_000,
  [DEDICATED_SPECS.fantasyCombatCharacterVisualSlice]: 120_000,
  'e2e-smoke': 600_000,
  visual: 180_000,
};

/** Stop with a structured matrix before GitHub's e2e job limit (see .github/workflows/ci.yml). */
const SUITE_HARD_LIMIT_MS = 22 * 60 * 1000;
const E2E_PORTS = [8001, 5174];

function expandCombatSavesPhases(phases) {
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
const CRITICAL_PHASES = [
  ['--project=chapter-journey', DEDICATED_SPECS.firstSession],
  ['--project=chapter-journey', DEDICATED_SPECS.chapterOne],
  ['--project=chapter-journey', DEDICATED_SPECS.defeatRecovery],
  ['--project=chapter-journey', DEDICATED_SPECS.bellWarden],
  // Natural UI journey — retries disabled (same failure would only burn budget).
  ['--project=chapter-journey', DEDICATED_SPECS.chapterOneComplete, '--retries=0'],
];

/** Job B — Gameplay regression (UI↔engine coupling without repeating Chapter One). */
const REGRESSION_PHASES = expandCombatSavesPhases([
  ['--project=combat-saves'],
  ['--project=e2e-smoke', 'e2e/cellar-panel-puzzle.spec.ts'],
  ['--project=e2e-smoke', DEDICATED_SPECS.openIntentMaraUi],
  ['--project=e2e-smoke', DEDICATED_SPECS.combatExplorationContinuity],
  ['--project=e2e-smoke', DEDICATED_SPECS.banditMercyNibContinuity],
  ['--project=e2e-smoke', DEDICATED_SPECS.banditMoralAftermathUi],
  ['--project=e2e-smoke', DEDICATED_SPECS.altarMoralAftermathUi],
  ['--project=e2e-smoke', DEDICATED_SPECS.vaultCaptivePitUi],
  ['--project=e2e-smoke', DEDICATED_SPECS.chapterOneSpine, '--retries=0'],
  ['--project=e2e-smoke', DEDICATED_SPECS.corridorOpenIntent],
  ['--project=e2e-smoke', DEDICATED_SPECS.marketOpenIntent],
  ['--project=e2e-smoke', DEDICATED_SPECS.cryptOpenIntent],
  ['--project=e2e-smoke', DEDICATED_SPECS.clericSacredFlameShadow, '--retries=0'],
  ['--project=e2e-smoke', DEDICATED_SPECS.rogueHideShadow, '--retries=0'],
  ['--project=e2e-smoke', DEDICATED_SPECS.rogueSneakAttackShadow, '--retries=0'],
  ['--project=e2e-smoke', DEDICATED_SPECS.fighterSecondWind, '--retries=0'],
  ['--project=e2e-smoke', DEDICATED_SPECS.wizardRayOfFrost, '--retries=0'],
  ['--project=e2e-smoke', DEDICATED_SPECS.rogueDismantleDagger, '--retries=0'],
  ['--project=e2e-smoke', DEDICATED_SPECS.rogueDismantlePack, '--retries=0'],
  ['--project=e2e-smoke', DEDICATED_SPECS.whiteShardFuse, '--retries=0'],
  ['--project=e2e-smoke', DEDICATED_SPECS.whiteShardFusePack, '--retries=0'],
  ['--project=e2e-smoke', DEDICATED_SPECS.rogueFiveWhiteFuse, '--retries=0'],
  ['--project=e2e-smoke', DEDICATED_SPECS.greenCraftedImbue, '--retries=0'],
  ['--project=e2e-smoke', DEDICATED_SPECS.rogueSparkImbue, '--retries=0'],
  ['--project=e2e-smoke', DEDICATED_SPECS.fighterDuelingFinish, '--retries=0'],
  ['--project=e2e-smoke', DEDICATED_SPECS.clericChannelFinish, '--retries=0'],
  ['--project=e2e-smoke', DEDICATED_SPECS.wizardCantripFinish, '--retries=0'],
  ['--project=e2e-smoke', DEDICATED_SPECS.phase3aBanditOpenIntent, '--retries=0'],
  ['--project=e2e-smoke', DEDICATED_SPECS.chapterOneAlternatePath, '--retries=0'],
  ['--project=e2e-smoke', DEDICATED_SPECS.echoShardWardenAdvantage, '--retries=0'],
  ['--project=e2e-smoke', DEDICATED_SPECS.clericInflictWounds, '--retries=0'],
  ['--project=e2e-smoke', DEDICATED_SPECS.wizardSleep, '--retries=0'],
  ['--project=e2e-smoke', DEDICATED_SPECS.clericBless, '--retries=0'],
  ['--project=e2e-smoke', DEDICATED_SPECS.wizardMageArmor, '--retries=0'],
  ['--project=e2e-smoke', DEDICATED_SPECS.rogueSheathe, '--retries=0'],
  ['--project=e2e-smoke', DEDICATED_SPECS.roguePutAway, '--retries=0'],
  ['--project=e2e-smoke', DEDICATED_SPECS.rogueSheathePack, '--retries=0'],
  ['--project=e2e-smoke', DEDICATED_SPECS.rogueUnarmed, '--retries=0'],
  ['--project=e2e-smoke', DEDICATED_SPECS.clericCureWounds, '--retries=0'],
  ['--project=e2e-smoke', DEDICATED_SPECS.wizardLight, '--retries=0'],
  ['--project=e2e-smoke', DEDICATED_SPECS.clericSpareDying, '--retries=0'],
  ['--project=e2e-smoke', DEDICATED_SPECS.vaultOpenIntent],
  ['--project=e2e-smoke', DEDICATED_SPECS.riverOpenIntent],
  ['--project=e2e-smoke', DEDICATED_SPECS.alphaChapterUiStageCellar],
  ['--project=e2e-smoke', DEDICATED_SPECS.alphaChapterUiStageMarket],
  ['--project=e2e-smoke', DEDICATED_SPECS.alphaChapterUiStageFinale],
  ['--project=e2e-smoke', DEDICATED_SPECS.telegramWebviewResume],
  ['--project=e2e-smoke', 'e2e/inventory-gameplay.spec.ts'],
  ['--project=e2e-smoke', 'e2e/playtest-4-action-retry.spec.ts'],
  ['--project=e2e-smoke', 'e2e/combat-flee-failed-turn.spec.ts'],
  ['--project=e2e-smoke', 'e2e/bandit-camp-skill.spec.ts'],
  // Functional UI (screenshots removed; not CI visual keep set).
  ['--project=e2e-smoke', 'e2e/combat-paralyzed-screenshots.spec.ts'],
  ['--project=e2e-smoke', 'e2e/adventure-chronicle-screenshots.spec.ts'],
  ['--project=e2e-smoke', 'e2e/fantasy-combat-character-visual-slice.spec.ts'],
]);

/** Job C — Responsive layout usability 320–430 (+ Continue resume visual proof). */
const RESPONSIVE_PHASES = [
  ['--project=e2e-smoke', 'e2e/play-layout.spec.ts'],
  ['--project=e2e-smoke', 'e2e/mobile-text-first.spec.ts'],
  ['--project=e2e-smoke', 'e2e/ac15-screenshots.spec.ts'],
];

/**
 * Historical whole-UI screenshot dumps — opt-in local only.
 * Kept out of CI visual + extended so Job D stays scene-first Play / chips only.
 * (Continue resume screenshots live on ac15 in responsive.)
 */
const SCREENSHOT_ARCHIVE_SPECS = [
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
const VISUAL_PHASES = [
  ['--project=adventure-visuals', DEDICATED_SPECS.playFantasyVisualSlice],
  ['--project=adventure-visuals', DEDICATED_SPECS.fantasyHubFeel],
];

/** Specs owned by other suites — excluded from extended smoke batch. */
const SMOKE_OWNED_ELSEWHERE = new Set([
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

function listSmokeSpecs() {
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
function extendedSmokePhases() {
  const leftovers = listSmokeSpecs();
  if (leftovers.length === 0) return [];
  // Chunk so Windows argv / phase budgets stay sane.
  const chunkSize = 6;
  const phases = [];
  for (let i = 0; i < leftovers.length; i += chunkSize) {
    phases.push([
      '--project=e2e-smoke',
      ...leftovers.slice(i, i + chunkSize).map(name => `e2e/${name}`),
    ]);
  }
  return phases;
}

const EXTENDED_PHASES = extendedSmokePhases();

const SUITE_PHASES = {
  critical: CRITICAL_PHASES,
  regression: REGRESSION_PHASES,
  responsive: RESPONSIVE_PHASES,
  // `--visual` / `--suite=visual` = minimal Play + chips proofs (not whole-UI dump archive).
  visual: VISUAL_PHASES,
  extended: EXTENDED_PHASES,
  full: [
    ...CRITICAL_PHASES,
    ...REGRESSION_PHASES,
    ...RESPONSIVE_PHASES,
    ...VISUAL_PHASES.filter(phase => !phase.includes('--project=visual')),
    ...EXTENDED_PHASES,
  ],
};

if (!SUITE_PHASES[suiteName] && !isScopedRun) {
  throw new Error(
    `[e2e] Unknown suite "${suiteName}". Expected one of: ${Object.keys(SUITE_PHASES).join(', ')}`,
  );
}

const FULL_SUITE_PHASES = SUITE_PHASES[suiteName] || CRITICAL_PHASES;

function phaseTimeoutMs(phaseArgs) {
  const specs = phaseArgs.filter(arg => arg.includes('.spec.'));
  let timeoutMs = 180_000;
  for (const spec of specs) {
    if (PHASE_TIMEOUT_MS[spec]) {
      timeoutMs = Math.max(timeoutMs, PHASE_TIMEOUT_MS[spec]);
    }
  }
  if (specs.length > 1) {
    // One outer kill covers the whole chunk. A 180s cap SIGKILLs a slow CI run
    // before Playwright can flush a trace (extended artifact ~1KB).
    const chunkFloor = specs.length * 60_000 + RUNNER_PHASE_TEARDOWN_BUFFER_MS;
    timeoutMs = Math.max(timeoutMs, chunkFloor);
  }
  if (specs.length > 0) return timeoutMs;
  if (phaseArgs.includes('--project=e2e-smoke')) return PHASE_TIMEOUT_MS['e2e-smoke'];
  if (phaseArgs.includes('--project=visual')) return PHASE_TIMEOUT_MS.visual;
  return 180_000;
}

function phaseSpecLabel(phaseArgs) {
  const specs = phaseArgs.filter(arg => arg.includes('.spec.'));
  if (specs.length > 0) return specs.map(spec => spec.replace(/^e2e\//, ''));
  if (phaseArgs.includes('--project=e2e-smoke')) return listSmokeSpecs();
  if (phaseArgs.includes('--project=visual')) return ['visual-baseline.spec.ts'];
  return phaseArgs;
}

function assertNoDedicatedInSmoke(smokeSpecs) {
  const dedicatedBasenames = Object.values(DEDICATED_SPECS).map(s => basename(s));
  const overlap = smokeSpecs.filter(name => dedicatedBasenames.includes(name));
  if (overlap.length > 0) {
    throw new Error(`e2e-smoke incorrectly includes dedicated specs: ${overlap.join(', ')}`);
  }
}

function listenersOnPort(port) {
  if (process.platform !== 'win32') {
    const out = spawnSync('lsof', ['-ti', `tcp:${port}`], { encoding: 'utf8' });
    return (out.stdout || '')
      .split(/\r?\n/)
      .map(line => line.trim())
      .filter(line => /^\d+$/.test(line))
      .map(Number);
  }
  const listed = spawnSync(
    'powershell.exe',
    [
      '-NoProfile',
      '-Command',
      `Get-NetTCPConnection -LocalPort ${port} -ErrorAction SilentlyContinue |`
        + ' Where-Object { $_.State -eq \'Listen\' } |'
        + ' Select-Object -ExpandProperty OwningProcess -Unique',
    ],
    { encoding: 'utf8' },
  );
  return (listed.stdout || '')
    .split(/\r?\n/)
    .map(line => line.trim())
    .filter(line => /^\d+$/.test(line))
    .map(Number);
}

function describePid(pid) {
  if (process.platform !== 'win32') {
    const probe = spawnSync('ps', ['-p', String(pid), '-o', 'args='], { encoding: 'utf8' });
    const cmd = (probe.stdout || '').trim();
    return `pid=${pid} cmd=${cmd || 'unknown'}`;
  }
  const probe = spawnSync(
    'powershell.exe',
    [
      '-NoProfile',
      '-Command',
      `$p = Get-CimInstance Win32_Process -Filter "ProcessId=${pid}" -ErrorAction SilentlyContinue;`
        + ' if ($p) { $p.CommandLine } else { "missing" }',
    ],
    { encoding: 'utf8' },
  );
  return `pid=${pid} cmd=${(probe.stdout || '').trim() || 'unknown'}`;
}

function portBusyDetail() {
  const busy = [];
  for (const port of E2E_PORTS) {
    const pids = listenersOnPort(port);
    if (pids.length > 0) {
      busy.push({ port, detail: pids.map(describePid).join(' | ') });
    }
  }
  return busy;
}

function assertPortsFree(when) {
  let busy = portBusyDetail();
  if (busy.length > 0) {
    // Reserved 8001/5174 listeners are this runner's uvicorn/vite, including
    // leftovers after a Linux process-group kill (describePid must see argv).
    reapReservedE2eListeners(when);
    busy = portBusyDetail();
  }
  for (const row of busy) {
    throw new Error(
      `[e2e] Port ${row.port} busy ${when}. Refusing to kill foreign processes. ${row.detail}`,
    );
  }
  console.info(`[e2e] Ports ${E2E_PORTS.join('/')} free ${when}`);
}

function killOwnedTree(pid) {
  if (!pid) return;
  if (process.platform === 'win32') {
    spawnSync('taskkill', ['/PID', String(pid), '/T', '/F'], { encoding: 'utf8' });
  } else {
    try {
      process.kill(-pid, 'SIGKILL');
    } catch {
      try {
        process.kill(pid, 'SIGKILL');
      } catch {
        /* already gone */
      }
    }
  }
}

/** Ports 8001/5174 are reserved for this runner — reap leftover uvicorn/vite after owned-tree kill. */
function reapReservedE2eListeners(when) {
  for (const port of E2E_PORTS) {
    for (const pid of listenersOnPort(port)) {
      const detail = describePid(pid);
      const owned =
        /uvicorn\s+app\.api:app/.test(detail)
        || /vite/.test(detail)
        || /--port\s+8001|--port\s+5174/.test(detail);
      if (!owned) {
        console.error(`[e2e] Leaving foreign listener on ${port} ${when}: ${detail}`);
        continue;
      }
      console.info(`[e2e] Reaping reserved listener on ${port} ${when}: ${detail}`);
      killOwnedTree(pid);
    }
  }
}

function rmDatabaseDir(dir) {
  const resolved = resolve(dir);
  if (
    dirname(resolved) !== resolve(tmpdir())
    || !basename(resolved).startsWith('doupedraka-e2e-')
  ) {
    throw new Error(`Refusing to remove unexpected E2E database directory: ${resolved}`);
  }
  rmSync(resolved, { recursive: true, force: true });
}

function runPlaywright(extraArgs, databaseDirectory, e2ePython, timeoutMs) {
  return new Promise(resolvePromise => {
    const playwrightArgs = [playwrightCli, 'test', '--config=e2e/playwright.config.ts', ...extraArgs];
    const child = spawn(process.execPath, playwrightArgs, {
      cwd: frontendRoot,
      env: {
        ...process.env,
        E2E_PYTHON: e2ePython,
        E2E_DATABASE_DIRECTORY: databaseDirectory,
        // visual-baseline project is only registered when E2E_SUITE=visual; screenshot
        // projects need the normal multi-project config (do not set for suite=visual wholesale).
        ...(extraArgs.includes('--project=visual') ? { E2E_SUITE: 'visual' } : {}),
      },
      stdio: 'inherit',
      ...(process.platform === 'win32' ? {} : { detached: true }),
    });

    let settled = false;
    const finish = (result) => {
      if (settled) return;
      settled = true;
      clearTimeout(timer);
      resolvePromise(result);
    };

    const timer = setTimeout(() => {
      console.error(`[e2e] Phase TIMEOUT after ${timeoutMs}ms — killing owned Playwright tree pid=${child.pid}`);
      killOwnedTree(child.pid);
      finish({ code: 1, status: 'TIMEOUT', ownedPid: child.pid });
    }, timeoutMs);

    child.once('error', (error) => {
      console.error('[e2e] Playwright spawn failed:', error);
      killOwnedTree(child.pid);
      finish({ code: 1, status: 'FAIL', ownedPid: child.pid });
    });
    child.once('close', (code, signal) => {
      finish({
        code: code ?? (signal ? 1 : 0),
        status: (code ?? 1) === 0 ? 'PASS' : 'FAIL',
        ownedPid: child.pid,
      });
    });
  });
}

function writeMachineReport(payload) {
  mkdirSync(reportsDir, { recursive: true });
  const stamp = new Date().toISOString().replace(/[:.]/g, '-');
  const path = join(reportsDir, `e2e-matrix-${stamp}.json`);
  writeFileSync(path, `${JSON.stringify(payload, null, 2)}\n`, 'utf8');
  console.info(`[e2e] Wrote ${path}`);
  return path;
}

async function main() {
  const startedAt = Date.now();
  const python = resolveProjectPython();
  logPythonSelection(python);

  const importProbe = spawnSync(
    python.path,
    ['-c', 'import fastapi, uvicorn; import app.api; print("ok")'],
    { cwd: repoRoot, encoding: 'utf8' },
  );
  if (importProbe.status !== 0) {
    throw new Error(`E2E Python cannot import app stack:\n${importProbe.stderr || importProbe.stdout}`);
  }
  console.info('[e2e] Preflight imports: ok');

  const rawPhases = isScopedRun
    ? [forwardedArgs]
    : FULL_SUITE_PHASES.map(phase => [...phase, ...forwardedArgs.filter(a => !a.startsWith('--project='))]);
  const phases = expandCombatSavesPhases(rawPhases);

  console.info(`[e2e] suite=${suiteName} continue-on-error=${continueOnError ? 'yes' : 'no'} phases=${phases.length}`);
  for (let i = 0; i < phases.length; i += 1) {
    const specs = phaseSpecLabel(phases[i]);
    const smokeBatch = phases[i].includes('--project=e2e-smoke')
      && !phases[i].some(arg => arg.includes('.spec.'));
    if (smokeBatch) assertNoDedicatedInSmoke(specs);
    console.info(`[e2e] Phase plan ${i + 1}/${phases.length}: ${phases[i].join(' ')}`);
    console.info(`[e2e]   specs: ${specs.join(', ')}`);
    console.info(`[e2e]   timeout: ${phaseTimeoutMs(phases[i])}ms`);
  }

  let exitCode = 0;
  const phaseResults = [];

  for (let index = 0; index < phases.length; index += 1) {
    if (Date.now() - startedAt > SUITE_HARD_LIMIT_MS) {
      console.error('[e2e] Suite hard limit 22m reached — stopping');
      for (let skipped = index; skipped < phases.length; skipped += 1) {
        phaseResults.push({
          index: skipped + 1,
          label: phases[skipped].join(' '),
          specs: phaseSpecLabel(phases[skipped]),
          status: 'NOT RUN',
          reason: 'suite_hard_limit',
          durationMs: 0,
        });
      }
      exitCode = 1;
      break;
    }

    const databaseDirectory = join(
      tmpdir(),
      `doupedraka-e2e-${process.pid}-${index}-${Date.now().toString(36)}`,
    );
    mkdirSync(databaseDirectory, { recursive: true });
    const phaseArgs = phases[index];
    const phaseLabel = phaseArgs.join(' ');
    const timeoutMs = phaseTimeoutMs(phaseArgs);
    const specs = phaseSpecLabel(phaseArgs);
    console.info(`[e2e] Phase ${index + 1}/${phases.length}: ${phaseLabel}`);

    try {
      assertPortsFree('before phase');
    } catch (error) {
      console.error(String(error.message || error));
      phaseResults.push({
        index: index + 1,
        label: phaseLabel,
        specs,
        status: 'FAIL',
        reason: 'ports_busy_before',
        durationMs: 0,
      });
      exitCode = 1;
      for (let skipped = index + 1; skipped < phases.length; skipped += 1) {
        phaseResults.push({
          index: skipped + 1,
          label: phases[skipped].join(' '),
          specs: phaseSpecLabel(phases[skipped]),
          status: 'NOT RUN',
          reason: 'stopped_after_port_conflict',
          durationMs: 0,
        });
      }
      break;
    }

    const phaseStarted = Date.now();
    let result = { code: 1, status: 'FAIL', ownedPid: null };
    try {
      result = await runPlaywright(phaseArgs, databaseDirectory, python.path, timeoutMs);
    } finally {
      if (result.ownedPid) killOwnedTree(result.ownedPid);
      // Playwright webServer can outlive the killed Node tree on Linux (detached).
      reapReservedE2eListeners(`after phase ${index + 1} cleanup`);
      try {
        rmDatabaseDir(databaseDirectory);
      } catch (error) {
        console.error(error.message);
        exitCode = 1;
      }
    }

    const durationMs = Date.now() - phaseStarted;
    let status = result.status;
    let reason;

    try {
      assertPortsFree('after phase');
    } catch (error) {
      console.error(String(error.message || error));
      status = 'FAIL';
      reason = 'ports_busy_after_owned_cleanup';
      exitCode = 1;
      phaseResults.push({
        index: index + 1,
        label: phaseLabel,
        specs,
        status,
        reason,
        durationMs,
      });
      for (let skipped = index + 1; skipped < phases.length; skipped += 1) {
        phaseResults.push({
          index: skipped + 1,
          label: phases[skipped].join(' '),
          specs: phaseSpecLabel(phases[skipped]),
          status: 'NOT RUN',
          reason: 'stopped_after_unclean_ports',
          durationMs: 0,
        });
      }
      break;
    }

    if (status !== 'PASS') {
      exitCode = 1;
      phaseResults.push({ index: index + 1, label: phaseLabel, specs, status, reason, durationMs });
      if (!continueOnError) {
        for (let skipped = index + 1; skipped < phases.length; skipped += 1) {
          phaseResults.push({
            index: skipped + 1,
            label: phases[skipped].join(' '),
            specs: phaseSpecLabel(phases[skipped]),
            status: 'NOT RUN',
            durationMs: 0,
          });
        }
        break;
      }
      // continue-on-error: FAIL/TIMEOUT may continue only after ports verified free above.
    } else {
      phaseResults.push({ index: index + 1, label: phaseLabel, specs, status: 'PASS', durationMs });
    }
  }

  const totalMs = Date.now() - startedAt;
  console.info('[e2e] Phase summary:');
  for (const row of phaseResults) {
    console.info(
      `  ${row.index}/${phases.length} ${row.status}: ${row.label}`
        + ` (${Math.round((row.durationMs || 0) / 1000)}s)`
        + (row.reason ? ` [${row.reason}]` : ''),
    );
  }

  const anyFail = phaseResults.some(row => row.status === 'FAIL' || row.status === 'TIMEOUT');
  const anyNotRun = phaseResults.some(row => row.status === 'NOT RUN');
  let suiteResult = 'ALL PHASES PASS';
  if (anyFail || anyNotRun) {
    suiteResult = 'NOT GREEN (fail/timeout/skip — do not treat as full-suite pass)';
  }
  console.info(`[e2e] Suite result: ${suiteResult}`);
  console.info(`[e2e] Total duration: ${Math.round(totalMs / 1000)}s exit=${exitCode}`);

  const matrixPath = writeMachineReport({
    headHint: 'local-working-tree',
    continueOnError,
    python: {
      path: python.path,
      version: python.version,
      prefix: python.prefix,
      basePrefix: python.basePrefix,
    },
    suiteResult,
    exitCode,
    totalMs,
    phases: phaseResults,
  });

  const playwrightOut = join(frontendRoot, '.playwright-results');
  try {
    const artifactCount = readdirSync(playwrightOut, { recursive: true }).filter(
      entry => typeof entry === 'string' && !entry.endsWith('/'),
    ).length;
    console.info(`[e2e] Playwright artifacts: ${playwrightOut} (${artifactCount} entries)`);
  } catch {
    console.warn(`[e2e] Playwright artifacts: ${playwrightOut} (directory missing)`);
  }
  console.info(`[e2e] Phase matrix: ${matrixPath}`);

  process.exitCode = exitCode;
}

main().catch(error => {
  console.error('Could not run Playwright:', error);
  process.exitCode = 1;
});

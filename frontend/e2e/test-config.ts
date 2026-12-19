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
  firstSurveyCombatHandoff: 781_120_012,
  banditMercyNibContinuity: 779_500_000,
  banditMoralAftermathUi: 779_600_000,
  altarMoralAftermathUi: 779_700_000,
  corridorOpenIntent: 779_800_000,
  marketOpenIntent: 779_900_000,
  cryptOpenIntent: 780_000_000,
  vaultOpenIntent: 780_100_000,
  riverOpenIntent: 780_200_000,
  alphaChapterUi: 780_300_000,
  alphaChapterUiStageB: 780_400_000,
  alphaChapterUiStageC: 780_500_000,
  vaultCaptivePitUi: 780_600_000,
  chapterOneSpine: 780_700_000,
  /** Wizard opening slice only — not the full chapter journey. */
  chapterOneWizardOpening: 780_800_000,
  /** Human cleric Sacred Flame vs the crypt shadow. Name must stay Cinder. */
  clericSacredFlameShadow: 780_810_000,
  /** Human rogue Hide vs the crypt shadow. Name must stay Nyx. */
  rogueHideShadow: 780_820_003,
  /** Human rogue Hide, then Sneak Attack, vs the crypt shadow. Name must stay Nyx. */
  rogueSneakAttackShadow: 780_840_006,
  /**
   * Human fighter Second Wind vs the crypt shadow. Name must stay Bram.
   * Identity chosen so E2E_RNG_SEED=27 + Disengage/step-back/End turn yields a
   * non-lethal Strength Drain (not a miss and not a 12+ HP drop to the cellar).
   */
  fighterSecondWind: 780_830_016,
  /**
   * Phase 2 Fighter Vertical Finish primary. Human fighter Gareth:
   * Dueling + Second Wind + Action Surge through `chapter_one_complete`.
   * Name must stay Gareth.
   */
  fighterDuelingFinish: 781_060_001,
  /** Elf wizard who replaces Fire Bolt with Ray of Frost at creation. */
  wizardRayOfFrost: 780_850_001,
  /** Human rogue dismantles the spare dagger in the cellar. Name must stay Vesper. */
  rogueDismantleDagger: 780_860_001,
  /** Human rogue who dismantles the spare dagger from the pack card. Name must stay Nell. */
  rogueDismantlePack: 781_040_001,
  /** Controlled pack of five white shards, then the fuse verb. Name must stay Sable. */
  whiteShardFuse: 780_870_001,
  /** Pack card fuses five placed white shards. Name must stay Cress. */
  whiteShardFusePack: 781_050_001,
  /** Human rogue gathers five spare pieces in Chapter One and fuses one green. Name must stay Quill. */
  rogueFiveWhiteFuse: 780_880_001,
  /** Controlled green-crafted longsword, then the player types the imbue. Name must stay Holt. */
  greenCraftedImbue: 780_890_001,
  /**
   * Human rogue Reed. This telegram id is the e2e dice identity whose crypt
   * relic check fails and whose Attack / End turn loop kills that shadow.
   * Name must stay Reed. Also the Phase 1 primary chapter journey id
   * (`rogue-spark-imbue.spec.ts` → craft through `chapter_one_complete`).
   */
  rogueSparkImbue: 780_900_001,
  /** Alias for the Phase 1 primary Reed journey (same dice identity). */
  rogueChapterOnePrimary: 780_900_001,
  /** Human cleric who replaces Healing Word with Inflict Wounds at creation. Name must stay Nessa. */
  clericInflictWounds: 780_910_001,
  /** Elf wizard who replaces Burning Hands with Sleep at creation. Name must stay Maren. */
  wizardSleep: 780_920_001,
  /** Human cleric who casts default Bless in the cellar. Name must stay Sera. */
  clericBless: 780_930_001,
  /** Elf wizard who casts default Mage Armor in the cellar. Name must stay Eland. */
  wizardMageArmor: 780_940_001,
  /** Human rogue who sheathes the worn shortsword, then draws it again. Name must stay Pell. */
  rogueSheathe: 780_950_001,
  /** Human rogue who puts away the worn shortsword. Name must stay Tess. */
  roguePutAway: 781_030_001,
  /** Human rogue who sheathes the shortsword from the pack card. Name must stay Wren. */
  rogueSheathePack: 780_960_001,
  /** Human rogue who swings after sheathing. Name must stay Kitt. */
  rogueUnarmed: 780_970_001,
  /** Human cleric who casts default Cure Wounds after a cellar hit. Name must stay Bryn. */
  clericCureWounds: 780_990_001,
  /** Elf wizard who casts default Light in the cellar. Name must stay Wynn. */
  wizardLight: 781_010_001,
  /** Human cleric who casts default Spare the Dying while standing. Name must stay Nia. */
  clericSpareDying: 781_020_001,
  /**
   * Phase 2 Cleric Vertical Finish primary. Human cleric Heloise:
   * Channel Divinity Turn Undead + Sacred Flame through `chapter_one_complete`.
   * Name must stay Heloise.
   */
  clericChannelFinish: 781_070_001,
  /**
   * Phase 2 Wizard Vertical Finish primary. Elf wizard Aldric:
   * Fire Bolt cantrip floor through `chapter_one_complete`.
   * Name must stay Aldric.
   */
  wizardCantripFinish: 781_080_001,
  /**
   * Phase 3A Bandit Open Intent primary. Halfling rogue Liora:
   * free-text camp approaches → evidence → Caldus vault_briefed → reload.
   * Name must stay Liora.
   */
  phase3aBanditOpenIntent: 781_090_001,
  /**
   * Alternate Chapter One playthrough. Human Soldier fighter Kara:
   * altar → crypt → mercy → green-hand Intimidation (DC 12) → evidence → abandon → Caldus → reload.
   * Name must stay Kara. Telegram id offsets by attempt*17 on social-miss restarts.
   */
  chapterOneAlternatePath: 781_100_001,
  /**
   * Optional Echo-shard vault spend → first Bell Warden attack advantage visible in beats/chips.
   * Human fighter Edda. Name must stay Edda.
   */
  echoShardWardenAdvantage: 781_110_001,
  /** Green Hand post-coda UI playpass through Soft Ledger → North Brass Yard. */
  greenHandAdventure: 781_130_001,
  /** Main RC: UI Ch1 → GH → Echo — one session, no story-seed hooks. */
  campaignContinuousSameHero: 781_131_500,
  /** Ch1 engine-natural closure → UI Green Hand campaign entry (not post-coda seed). */
  campaignCh1Entry: 781_132_001,
  /** Ch1 natural closure → GH spine → Echo silence + Caldus/recall (rogue seed 2). */
  campaignCh1Silence: 781_132_002,
  /** Ch1 natural closure → GH spine → Echo fight + Caldus/recall (fighter seed 2). */
  campaignCh1Fight: 781_132_003,
  /**
   * Ch1 natural closure (cleric) → GH spine → Echo bind + shrine charm payoff.
   * Human cleric Heloise. Name must stay Heloise.
   */
  campaignCh1ClericBind: 781_132_004,
  /**
   * Ch1 natural closure (cleric) → GH spine → Echo silence + Caldus/recall (cleric seed 2).
   * Human cleric Heloise. Name must stay Heloise.
   */
  campaignCh1ClericSilence: 781_132_005,
  /**
   * Ch1 natural closure (cleric) → GH spine → Echo fight + Caldus/recall (cleric seed 2).
   * Human cleric Heloise. Name must stay Heloise.
   */
  campaignCh1ClericFight: 781_132_008,
  /**
   * Ch1 natural closure (wizard) → GH spine → Echo bind + shrine charm payoff.
   * Elf wizard Orin. Name must stay Orin.
   */
  campaignCh1WizardBind: 781_132_006,
  /**
   * Ch1 natural closure (wizard) → GH spine → Echo silence + Caldus/recall (wizard seed 2).
   * Elf wizard Orin. Name must stay Orin.
   */
  campaignCh1WizardSilence: 781_132_007,
  /**
   * Ch1 natural closure (wizard) → GH spine → Echo fight + Caldus/recall (wizard seed 2).
   * Elf wizard Orin. Name must stay Orin.
   */
  campaignCh1WizardFight: 781_132_009,
  /**
   * Echo Ward campaign UI: accept at shrine → Forgotten Crypt → Detect Magic study.
   * Elf wizard. Name must stay Echo Ward UI.
   */
  echoWardCampaign: 781_140_001,
  /** Echo charm pilgrim chain: echo-charm-payoff seed only (no GH marathon). */
  echoCharmConsequence: 781_140_006,
  /** Echo fight chronicle: echo-fight-payoff seed only. */
  echoFightConsequence: 781_140_007,
  /** Echo silence chronicle: echo-silence-payoff seed only. */
  echoSilenceConsequence: 781_140_008,
  /** Echo Ward silence UI: crypt study → silence → muted brass dust pack visibility. */
  echoWardSilence: 781_140_002,
  /** Echo Ward fight UI: crypt attack → combat deck → muted brass dust pack visibility. */
  echoWardFight: 781_140_003,
  /**
   * Cleric Echo Ward bind UI: Heloise → Guidance + pinned crypt disarm → charm pack.
   * Name must stay Heloise.
   */
  clericEchoWardBind: 781_140_004,
  /** Rogue Echo Ward bind: thieves' tools crypt disarm + charm pack. */
  rogueEchoWardBind: 781_140_005,
  /** Fighter Echo Ward bind: Dex disarm pin + charm pack. */
  fighterEchoWardBind: 781_140_006,
  /**
   * Wizard Echo Ward bind UI: Orin → Mage Hand crypt disarm → charm pack.
   * Name must stay Orin.
   */
  wizardEchoWardBind: 781_140_009,
} as const;

# Scene Package & Adventure Director V1 — Implementation Specification

**Repository:** [RadaCz/DoupeDraka](https://github.com/RadaCz/DoupeDraka)  
**Verified baseline:** `e9651fc0f34690cbdae0b99fdbf6e1884a719304` (`git rev-parse HEAD`, 2026-12-04)  
**Status:** Implementation-ready design — **no code in this document**  
**Scope:** Reconcile docs with code; specify ScenePackage V1, resolution pipeline, Chapter One inventory, Lite/Normal, generator compatibility, phased plan.

**Related documents reconciled:**

| Document | Role after reconciliation |
|----------|---------------------------|
| `docs/ADVENTURE_EXPERIENCE_V1_AUDIT.md` | Baseline @ `9fa1001`; **partially obsolete** — see §1.3 |
| `docs/ADVENTURE_EXPERIENCE_V1_DESIGN.md` | Forward design; **many P0/P1 items still open**; some overlap with shipped AE-1/2/3 |
| `docs/AI_DUNGEON_MASTER_ARCHITECTURE_V1.md` | Strategic target; ScenePackage/Director naming **adopted here** as V1 spec |

**Tests:** This task did **not** execute the test suite. Test files are cited from repository inspection only.

---

## 1. Reconciliation — AE-1, AE-2, AE-3 and feature matrix

### 1.1 Sprint commits on `main` (verified)

| Commit | Message | Scope |
|--------|---------|--------|
| `dfc39d0` | Sprint AE-1: consequences that stick for chapter one choices | Altar, bandit mercy, Nib surcharge |
| `c47c08b` | Sprint AE-2: relic and prisoner payoff | Crypt chain, echo shard, prisoner, vault hazard DC |
| `a849344` | Sprint AE-3: Bell Warden two-phase boss encounter | Bell Chorus, dazed, sage lore lines, UI phase |
| `e9651fc` | Fix crypt relic E2E XP assertion | E2E helpers + `crypt_relic` travel deferral + combatant hygiene |

### 1.2 AE feature table (do not reimplement)

| Feature | Actual implementation | Source files | Existing tests | Remaining gap | Status |
|---------|------------------------|--------------|--------------|---------------|--------|
| **AE-1** Altar take / respect moral choice | Prompt on explore; `try_moral_choice` keywords; take +15 gp / respect flag | `moral_choices.py`, `service.py` | `tests/test_ae1_consequences.py` | No dedicated UI chips for altar; discover via explore prompt | **Complete** (engine) |
| **AE-1** Bell return −5 gp if stole altar gold | `resolve_main_quest_step` + `ALTAR_BELL_RETURN_GOLD_PENALTY_GP` | `quests.py`, `economy_balance.py` | `test_bell_return_reduced_after_altar_theft` | — | **Complete** |
| **AE-1** Caldus respect one-time heal (1d4) on talk | `_try_caldus_respect_heal` via NPC talk | `npc_interactions.py` | `test_caldus_respect_heal_once_via_talk` | — | **Complete** |
| **AE-1** Help wounded bandit (consumes potion, +20 XP, `mc_bandit_owed`) | `try_moral_choice` bandit branch + `FLAG_MC_BANDIT_OWED` | `moral_choices.py`, `economy_balance.py` | `test_help_bandit_*`, `test_try_moral_choice_no_potion_*` | No UI chips; player must know phrase from explore prompt | **Complete** (engine) |
| **AE-1** Nib potion +10 gp surcharge while `mc_bandit_owed` | `healing_potion_price_gp`, cleared on `chapter_one_complete` | `shop.py`, `economy_balance.py` | `test_nib_potion_surcharge_*` | — | **Complete** |
| **AE-2** Crypt three-step relic (inspect → skill → rewards) | `try_crypt_relic_action`; shadow on fail once | `crypt_relic.py` | `tests/test_ae2_relic_prisoner.py`, `test_quests_engine.py` | Travel must defer when claimed (`e9651fc`) | **Complete** |
| **AE-2** Echo shard → Bell Warden first attack advantage | `try_echo_shard_vault`, combat flags | `chapter_one_prep.py`, `service.py` | `test_echo_shard_*`, `test_bell_warden_first_attack_advantage` | Shard only from crypt; UI chip at vault | **Complete** |
| **AE-2** Free / abandon vault prisoner moral choice | Third `MoralChoice` at Vault | `moral_choices.py` | `test_moral_prisoner_branches_exclusive` | No UI chips | **Complete** (engine) |
| **AE-2** Freed prisoner blocks Warden reaction round 1 | `spend_enemy_reaction` + `prisoner_freed_blocks_*` | `chapter_one_prep.py`, `combat_reactions.py` | `test_prisoner_freed_blocks_reaction_round_one` | — | **Complete** |
| **AE-2** Abandoned prisoner +2 vault hazard DC | `vault_hazard_dc_bonus` | `chapter_one_prep.py`, `combat_effects.py` | `test_abandoned_prisoner_raises_vault_hazard_dc` | — | **Complete** |
| **AE-2** Vault hazard on search | `try_vault_hazard` in `_explore` | `combat_effects.py`, `service.py` | AE-2 tests | Not in ScenePackage yet | **Complete** (engine) |
| **AE-3** Bell Warden phase II at ≤50% HP once | `maybe_bell_warden_phase_transition` | `bell_warden_boss.py` | `tests/test_ae3_bell_warden_phases.py` | — | **Complete** |
| **AE-3** Bell Chorus WIS DC 13 → dazed on fail | `apply_dazed_on_failed_save` | `conditions.py`, `bell_warden_boss.py` | AE-3 tests (2 ticks, encode/decode) | — | **Complete** |
| **AE-3** Sage / `sage_vault_toll_lore` telegraph in chorus | Journal lines if flag set | `bell_warden_boss.py`, `background_features.py` | AE-3 lore test | — | **Complete** |
| **AE-3** UI boss phase label | `CombatUI.tsx` + i18n | `frontend/src/combat/CombatUI.tsx` | `bell-warden-ui.spec.ts` (E2E, not run here) | — | **Complete** |
| **AE-3** Reset chorus flag on combat exit | `clear_bell_warden_combat_state` in `_exit_combat` | `service.py`, `bell_warden_boss.py` | AE-3 reset test | — | **Complete** |
| **Design** `vault_briefed_bandits` (−2 opening save) | — | — | — | Flag and Caldus hook **not implemented** | **Missing** |
| **Design** Mara talk if `bandit_shrine_evidence` | — | — | — | `npc_interactions` has no evidence branch | **Missing** |
| **Design** Nib ledger bargain | — | — | — | — | **Missing** |
| **Design** Cellar panel 3-path puzzle | Partial: D6 clue `cellar_panel_marked`; journal chip `inspect stone panel` | `discoveries.py`, `gameActions.ts` | D6/discovery tests indirect | No STR/DEX skill paths | **Partial** |
| **Design** Underground River crossing challenge | Hermit bg + D6 only | `locations.py`, `background_features.py` | background tests | No `try_river_crossing` | **Missing** |
| **Design** Moral choice UI chips | Explore appends prompt text only | `service.py` `_explore` | moral tests | `playActionChips` has no moral keywords | **Partial** (UX) |
| **Audit** Crypt via `try_side_quest_explore` | **Superseded** by `crypt_relic.py` (AE-2) | — | — | Update audit doc separately | **Complete** (obsolete doc) |
| **Audit** Bandit help does not consume potion | **False since AE-1** | — | AE-1 tests | Audit §4.8 outdated | **Complete** (doc wrong) |
| **Audit** No downstream for `mc_*` | **Partially false** — altar gold, bandit owed, prisoner prep | AE-1/2/3 | AE tests | `bandit_shrine_evidence` still no main-arc hook | **Partial** |

### 1.3 Resolved conflicts between documents

| Statement | Where | Resolution at `e9651fc` |
|-----------|--------|-------------------------|
| Crypt relic is one-click explore reward | AUDIT §4.7 | **Wrong** — multi-step `crypt_relic.py`; audit predates AE-2 |
| Echo shard has no use handler | AUDIT §4.7 | **Wrong** — `try_echo_shard_vault` (AE-2) |
| Moral choices have no downstream | AUDIT §5–6 | **Wrong for altar, bandit owed, prisoner, echo shard**; still true for `mc_refused_bandit`, `mc_helped_bandit` alone |
| Two-phase Bell Warden is design-only | DESIGN §2.6 | **Wrong** — shipped AE-3 |
| `vault_briefed_bandits` prep modifier | DESIGN §2.6 | **Still design-only** — do not spec as implemented |
| Director / ScenePackage exists | AI_ARCH §2 | **Not implemented** — this spec defines V1 |
| `explore_track:<location>` (D36) | DECISIONS | **Not implemented** — paused E3 |
| Explore is dominant loop | AI_ARCH §1.7, AUDIT §3 | **Still true** — default quick action `search ${location}` |

### 1.4 Existing interaction plumbing to reuse (no duplication)

| Mechanism | Entry | Role in Director V1 |
|-----------|-------|---------------------|
| Regex intent | `intent.parse_action_intent` | Lite path; maps proposal → kind |
| Pre-intent hooks | `try_moral_choice`, `try_crypt_relic_action`, `try_echo_shard_vault`, `try_focused_inspect`, `try_skill_challenge` | **Engine resolvers** referenced by ScenePackage `resolution_id` |
| Quest steps | `resolve_main_quest_step` | Main arc interactions |
| NPC talk | `resolve_npc_talk` | Talk interactions |
| Explore / travel | `_explore`, `_travel` | Fallback survey + navigation |
| Scene dossier (narration) | `scene_dossier_for_character` | **Read-only cousin** — do not conflate with ScenePackage |
| UI chips | `playActionChips`, `resolve*Chips` | **Should consume** ScenePackage suggestions in V1 implementation |

---

## 2. ScenePackage V1 — typed contract

### 2.1 Principles

1. **Pure function of** `(CharacterState, campaign_content_ref, director_state?)` → ScenePackage.  
2. **No side effects** — building a package never mutates character, RNG, or DB.  
3. **Authoritative facts only** — description fields come from engine-owned strings (locations, flags, catalog), not LLM.  
4. **Versioned** — `schema_version` + `content_version` (chapter-one static table version).  
5. **One package per “scene”** — at V1, scene id = `(location, scene_variant)` where variant is derived from flags (e.g. `vault.moral_pending`).

### 2.2 JSON Schema (normative shape)

```json
{
  "schema_version": 1,
  "content_version": "chapter_one_v1",
  "scene_id": "vault_of_echoes.default",
  "location_id": "The Vault of Echoes",
  "variant": "default",

  "description_facts": [
    "Damp stone amplifies every footstep; broken bells hang from rusted chains.",
    "A hooded figure is chained to the wall — if mc_captive_seen is false, they are present."
  ],

  "npcs_present": [
    {
      "npc_id": "mara",
      "display_name": "Mara",
      "role": "scavenger",
      "talk_available": false
    }
  ],

  "objects": [
    {
      "object_id": "vault_prisoner",
      "label": "Chained scribe",
      "visible": true,
      "state_flags": ["mc_captive_seen", "mc_freed_prisoner"]
    },
    {
      "object_id": "rust_bell_chains",
      "label": "Rusted bell-chains",
      "visible": true
    }
  ],

  "interactions": [
    {
      "interaction_id": "vault.free_prisoner",
      "label": "Free the prisoner",
      "category": "manipulate",
      "suggested_action_text": "free the prisoner",
      "preconditions": {
        "quest_flags_absent": ["mc_captive_seen"],
        "not_in_combat": true
      },
      "resolution": {
        "type": "moral_choice",
        "handler": "try_moral_choice",
        "accept_keywords_ref": "moral:mc_captive_seen:accept"
      },
      "consumes_turn": true,
      "requires_roll": false,
      "outcomes_summary": "Sets mc_freed_prisoner or mc_abandoned_prisoner; +30 XP on free."
    }
  ],

  "clues": [
    {
      "clue_id": "warden_toll_carving",
      "text_fact": "Carved: 'The Warden keeps tolls even in death.'",
      "discovered": false,
      "flag": "disc_clue_the_forgotten_crypt"
    }
  ],

  "quest_context": {
    "main_quest_step_id": "vault_first_descent",
    "active_side_quests": ["crypt_relic"],
    "completed_flags": ["bell_quest_complete"]
  },

  "risks": [
    {
      "risk_id": "vault_hazard",
      "description": "Warding magic may lash out when searching the vault.",
      "trigger": "explore_search",
      "severity": "save_dc_13_plus_bonus"
    }
  ],

  "ui_suggestions": [
    {
      "priority": 10,
      "label_key": "Use echo shard on the bells",
      "action": "use echo shard on the bells",
      "interaction_id": "vault.echo_shard_weakness"
    }
  ]
}
```

### 2.3 Type definitions (Python-oriented; mirror in TS for UI)

```text
ScenePackageV1
  schema_version: Literal[1]
  content_version: str                    # e.g. "chapter_one_v1"
  scene_id: str                           # stable id for telemetry + caching
  location_id: str                       # engine LOCATIONS key
  variant: str                            # hash of salient flags or named variant

  description_facts: tuple[str, ...]      # atmosphere + situation (engine text)
  npcs_present: tuple[NpcPresence, ...]
  objects: tuple[SceneObject, ...]
  interactions: tuple[SceneInteraction, ...]
  clues: tuple[ClueContext, ...]
  quest_context: QuestContext
  risks: tuple[RiskHint, ...]
  ui_suggestions: tuple[UiSuggestion, ...]  # ordered; chips are suggestions only

NpcPresence
  npc_id: str
  display_name: str
  role: str
  talk_available: bool
  talk_action_hint: str | None            # e.g. "talk to Caldus about the shrine bell"

SceneObject
  object_id: str
  label: str
  visible: bool
  state_flags: tuple[str, ...]            # quest_flags that describe object state

SceneInteraction
  interaction_id: str                     # globally unique within content_version
  label: str
  category: Literal[
    "inspect", "listen", "track", "investigate", "manipulate",
    "talk", "use_item", "travel", "combat", "explore_survey",
    "quest", "rest", "custom"
  ]
  suggested_action_text: str | None        # canonical engine phrase; null = custom only
  preconditions: InteractionPreconditions
  resolution: ResolutionRef
  consumes_turn: bool                      # V1: always true except clarification
  requires_roll: bool                      # hint only; engine decides actual roll
  roll_hint: RollHint | None
  outcomes_summary: str                    # player-facing spoiler-safe summary for tooling
  idempotent: bool                          # if true, grey out when flags sat

InteractionPreconditions
  quest_flags_required: tuple[str, ...]
  quest_flags_absent: tuple[str, ...]
  quest_flags_any: tuple[str, ...]
  inventory_any: tuple[str, ...]
  inventory_absent: tuple[str, ...]
  min_level: int | None
  not_in_combat: bool
  location_in: tuple[str, ...]            # redundant guard
  moral_choice_pending: str | None        # flag_key from moral_choices

ResolutionRef
  type: Literal[
    "engine_intent",                       # parse_action_intent → resolve_action
    "handler",                             # named pre-hook
    "quest_step",
    "npc_talk",
    "explore_d6",
    "travel",
    "deny"
  ]
  handler: str | None                      # e.g. "try_crypt_relic_action"
  intent_kind: str | None
  quest_step: str | None
  deny_reason_key: str | None

RollHint
  skill: str | None
  dc_display: str | None                  # "engine DC" — never LLM-chosen DC

ClueContext
  clue_id: str
  text_fact: str
  discovered: bool
  flag: str | None

QuestContext
  main_quest_step_id: str | None
  active_side_quests: tuple[str, ...]
  completed_flags: tuple[str, ...]

RiskHint
  risk_id: str
  description: str
  trigger: str
  severity: str

UiSuggestion
  priority: int                           # higher first
  label_key: str
  action: str | null
  interaction_id: str
  mode: Literal["submit", "map", "custom", "focus"]
```

### 2.4 Derivation rules

1. Load **static** chapter-one scene definitions (`ChapterOneSceneCatalog`).  
2. Select `scene_id` = `location_id` + `.` + `variant(location, quest_flags, in_combat)`.  
3. Filter `interactions` where `preconditions` satisfied against `CharacterState`.  
4. Set `npcs_present` from `npc_presence.py` + moral pending NPCs (none — prisoners are objects).  
5. Merge **existing** `ui_suggestions` from the same catalog (replacing ad-hoc `resolve*Chips` logic over time).  
6. Append global **custom action** affordance in UI (not a ScenePackage interaction row) — player can always type free text.

### 2.5 Adventure Director V1 (module responsibility)

| Function | Responsibility |
|----------|----------------|
| `build_scene_package(character) -> ScenePackageV1` | Pure composition |
| `director_state(character) -> DirectorStateV1` | Optional thin view over `quest_flags` + future fields |
| `apply_turn_result_director_updates` | **V1: no-op** or flag mirroring only in engine resolvers (keep single write path) |

Director V1 **does not** schedule new encounters or rewrite flags. It **surfaces** what the engine already supports.

---

## 3. Interaction resolution pipeline

### 3.1 End-to-end flow

```mermaid
sequenceDiagram
  participant P as Player
  participant UI as Mini App
  participant API as FastAPI
  participant DIR as Director build_scene_package
  participant INT as Intent layer
  participant VAL as Validator
  participant ENG as GameEngine
  participant DB as Persistence
  participant DM as Narrator

  P->>UI: text or suggested chip
  UI->>API: POST actions/stream
  API->>DB: load character
  API->>DIR: ScenePackage (read-only)
  alt Normal tier + NL enabled
    API->>INT: interpret(text, ScenePackage)
    INT-->>API: StructuredActionProposal
  else Lite
    API->>INT: parse_action_intent(text)
    INT-->>API: ActionIntent
  end
  API->>VAL: validate(proposal, ScenePackage, character)
  alt clarification only
    VAL-->>API: ClarificationTurn (state_changed=false)
    API-->>UI: events + question
  else valid
    API->>ENG: resolve_action(normalized_text)
    ENG-->>API: TurnResult
    API->>DB: commit if state_changed
    API->>DM: narrate(facts, dossier)
    DM-->>UI: SSE prose
  end
```

### 3.2 StructuredActionProposal (V1)

```text
StructuredActionProposal
  interaction_id: str | null             # link to ScenePackage.interactions
  normalized_action: str                  # text passed to engine
  intent_kind: str | null                  # engine ActionIntent.kind if known
  target_refs: tuple[str, ...]            # npc_id / object_id
  confidence: float
  needs_clarification: bool
  clarification_question: str | null
  narrative_only: bool                     # flavor with no mechanical effect
```

### 3.3 Validator rules (engine-side, deterministic)

| Check | Failure result |
|-------|----------------|
| `in_combat` vs non-combat interactions | `combat_action_denied` / denial TurnResult |
| Interaction not in ScenePackage and not global intent (travel, flee, …) | UNKNOWN or structured denial |
| Preconditions unmet | Denial with **reason code** → localized message |
| Proposal requests reward/inventory/flag change | **Strip** — only `resolve_action` may mutate state |
| Proposal specifies DC or roll outcome | **Ignore** — engine owns DC |
| `narrative_only` | Optional ack event, `state_changed=false` |
| Moral choice keywords without pending choice | Fall through to moral handler or deny |

### 3.4 Clarification turns

- `TurnResult.state_changed = false`, `action_rejected` or dedicated `clarification=True` in resolution metadata (future).  
- **No** `capture_engine_rng` advance unless a roll was actually made (no roll on clarification).  
- **No** narrator billing: `narration_charge_applies(..., state_changed=False)` → false (`billing_policy.py`).

### 3.5 LLM permissions matrix

| LLM may | LLM must NOT |
|---------|----------------|
| Map text → `interaction_id` or `normalized_action` | Set dice totals, HP, XP, gold |
| Ask clarification question | Choose authoritative DC |
| Paraphrase scene in narration | Grant items or quest flags |
| Suggest chip labels (optional) | Declare success without engine `TurnResult` |
| Identify NPC/object targets from ScenePackage list | Invent routes or interactions not in package |

### 3.6 Reuse map (existing resolvers — do not duplicate)

| resolution.handler | Existing symbol |
|--------------------|-----------------|
| moral_choice | `moral_choices.try_moral_choice` |
| crypt_relic | `crypt_relic.try_crypt_relic_action` |
| echo_shard_vault | `chapter_one_prep.try_echo_shard_vault` |
| focused_inspect | `discoveries.try_focused_inspect` |
| skill_challenge | `skill_challenges.try_skill_challenge` |
| quest | `quests.resolve_main_quest_step` |
| npc_talk | `npc_interactions.resolve_npc_talk` |
| explore_d6 | `GameEngine._explore` |
| travel | `GameEngine._travel` |
| combat / intent | `parse_action_intent` + combat paths in `service.py` |

---

## 4. Player experience specification

### 4.1 Contextual actions (chips)

- Chips are built from `ScenePackage.ui_suggestions` **first** (priority order).  
- **Explore survey** chip demoted: label “Survey the area” / lower priority; shown when no higher-priority interactions remain or player opens “More”.  
- Chips **prefill** composer; they do not disable custom input.

### 4.2 Free-form natural language

- Custom text always submitted to API.  
- Lite: regex `parse_action_intent` + validator against ScenePackage (warn if action clearly references unavailable interaction).  
- Normal: optional LLM proposal constrained to **allowed** `interaction_id` list from package; validator still required.

### 4.3 Talk, examine, investigate, creative solutions

| Player goal | V1 behavior |
|-------------|-------------|
| Talk to NPC | `talk_available` + chips; phrases must match `npc_id_from_action` patterns |
| Examine object | `inspect` interactions with keyword routes to `try_focused_inspect` or handlers |
| Investigate clue | Crypt relic pattern; bandit bounty inspect |
| Creative solution | Map to nearest `interaction_id` if confidence high; else clarification or denial with reason |
| Ambiguous | Clarification turn; no state change |
| Impossible | Denial cites precondition (e.g. “You need a healing potion”) |

### 4.4 Skill checks

- `requires_roll` on interactions is **UI hint only**.  
- Engine emits rolls only when handler executes `skill_check` / saves.  
- Director catalogs **which** interactions are roll-backed; does not roll.

---

## 5. Chapter One — scene inventory (nine locations)

Scene ids use `chapter_one_v1` content. **Handlers** = reuse; **Gap** = ScenePackage/Director work or design backlog.

### 5.1 The Whispering Cellar

| Field | Content |
|-------|---------|
| **Identity** | Tutorial hub; sealed threshold to underworld |
| **NPCs / objects** | None stationary; D6 encounters |
| **Main interactions** | Travel to Sunken Corridor; explore survey (D6); rest (long rest allowed) |
| **Optional** | D6 track/clue once; `cellar_panel_marked` on clue; journal chip inspect panel |
| **Handlers** | `_explore`, `_travel`, `discoveries.exploration_discovery_message`, `try_focused_inspect` (generic fail) |
| **Missing** | DESIGN panel puzzle (STR/DEX paths); explore_track variant |
| **After content** | Clue sets panel flag; revisit = “already logged” |

### 5.2 The Sunken Corridor

| Field | Content |
|-------|---------|
| **Identity** | Waterway tension; route hub |
| **NPCs** | Mara (presence for narration; talk via generic talk if implemented) |
| **Main** | Travel (Shrine, Cellar, Vault*, River); explore D6 |
| **Optional** | `listen` + water → `heard_waterway_danger`, `mara_warned` |
| **Handlers** | `try_focused_inspect` (listen branch), `_explore`, `_travel` |
| **Missing** | DESIGN Mara + bandit evidence dialog; waterway hazard save |
| **After** | Listen once; D6 discoveries once per slug |

### 5.3 The Shrine of the Forgotten

| Field | Content |
|-------|---------|
| **Identity** | Sacred trust; bell quest hub |
| **NPCs** | Caldus — accept/return/vault talk |
| **Main** | Quest steps: accept, return bell, vault reveal |
| **Optional** | Moral altar; inspect bowl → map fragment clue; respect → Caldus heal |
| **Handlers** | `resolve_main_quest_step`, `resolve_npc_talk`, `try_moral_choice`, `try_focused_inspect` (bowl) |
| **Missing** | `vault_briefed_bandits`; moral choice chips |
| **After** | Altar choice locks; bell arc progresses flags |

### 5.4 The Goblin Market

| Field | Content |
|-------|---------|
| **Identity** | Stolen brass economy; shop |
| **NPCs** | Nib — bell ask (gated) |
| **Main** | Shop buy; ask Nib about bell |
| **Optional** | Inspect stall/Nib rumor; `bell_market_rumor` |
| **Handlers** | `_shop`, `resolve_npc_talk`, `try_focused_inspect` (stall) |
| **Missing** | Ledger bargain (DESIGN) |
| **After** | Bell acquired; surcharge if `mc_bandit_owed` |

### 5.5 The Vault of Echoes

| Field | Content |
|-------|---------|
| **Identity** | Dungeon descent; prep for boss |
| **NPCs / objects** | Chained prisoner (moral); bell chains |
| **Main** | First descent combat script; travel Pit/Crypt |
| **Optional** | Moral prisoner; echo shard use; vault hazard on search; sage bg lore |
| **Handlers** | `moral_choices`, `try_echo_shard_vault`, `try_vault_hazard`, `begin_vault_first_descent`, `resolveVaultPrepChips` |
| **Missing** | UI moral chips |
| **After** | Prisoner branch affects hazard DC + boss reaction; weakness flag spent after first attack |

### 5.6 The Bell Warden's Pit

| Field | Content |
|-------|---------|
| **Identity** | Chapter finale combat |
| **NPCs** | None |
| **Main** | Attack Bell Warden (level ≥3); phase II chorus |
| **Optional** | Prep flags: weakness advantage, prisoner reaction block, sage lore text |
| **Handlers** | combat + `bell_warden_boss`, `chapter_one_prep`, `resolveQuestBossAction` |
| **Missing** | Non-combat boss outcome (design declined) |
| **After** | `chapter_one_complete`; pit remains reachable |

### 5.7 The Forgotten Crypt

| Field | Content |
|-------|---------|
| **Identity** | Nameless dead; echo relic side content |
| **Main** | Inspect sarcophagus → investigate relic |
| **Optional** | Shadow on skill fail once |
| **Handlers** | `try_crypt_relic_action`, `resolveCryptRelicChips` |
| **Missing** | — (AE-2 complete) |
| **After** | `crypt_relic_claimed`; travel no longer blocked by relic handler |

### 5.8 The Bandit Camp

| Field | Content |
|-------|---------|
| **Identity** | Proof, not grind — best multi-path |
| **Main** | Bounty inspect; stealth/social challenges; captain fight path |
| **Optional** | Moral wounded bandit |
| **Handlers** | `skill_challenges`, `try_focused_inspect`, `try_moral_choice`, `resolveBanditCampChips` |
| **Missing** | Evidence effect on Caldus/Mara (design) |
| **After** | `bandit_shrine_evidence` one-time bundle |

### 5.9 The Underground River

| Field | Content |
|-------|---------|
| **Identity** | Connector Crypt ↔ Corridor |
| **Main** | Travel; explore D6 |
| **Optional** | Hermit background clue; D6 track/clue once |
| **Handlers** | `_explore`, `_travel`, background_features |
| **Missing** | River crossing challenge (DESIGN) |
| **After** | Standard discovery exhaustion |

---

## 6. Lite vs Normal behavior

### 6.1 Lite (fully playable)

| Layer | Behavior |
|-------|----------|
| ScenePackage | Built locally from engine snapshot; same on server |
| Intent | `parse_action_intent` + keyword overlap with `suggested_action_text` |
| Validation | Full deterministic validator |
| Engine | Unchanged |
| Narration | Offline builtin / templates |
| Billing | No ⚡ charge (`billing_tier=lite`) |

### 6.2 Normal

| Layer | Behavior |
|-------|----------|
| Intent | Optional LLM → `StructuredActionProposal` constrained to package |
| Validation | **Identical** to Lite |
| Engine | **Identical** `TurnResult` for equivalent valid actions |
| Narration | External provider when configured; fallback offline |
| Billing | Charge only on `state_changed` + delivered paid narration (existing policy) |

### 6.3 Failure modes

| Failure | Required behavior |
|---------|-------------------|
| Provider timeout | Offline narration; no extra charge (D32 intent) |
| Invalid JSON proposal | Fall back to regex intent |
| Proposal fails validation | Denial turn; offline explains denial |

### 6.4 Separation of concerns

- **Intent interpretation** — optional LLM; cost = inference (operational), not player stats.  
- **Narrator billing** — ⚡ per narrated **committed** turn.  
- **Payment gateway** — not in scope.  
- **Campaign generation** — one-time job; not per-turn.

---

## 7. Procedural generation compatibility

### 7.1 Future artifacts (not implemented)

```text
CampaignBlueprint
  blueprint_id: str
  campaign_seed: int
  generator_version: str
  ruleset_version: str
  location_graph: ...
  scenes: dict[scene_id, StaticSceneDefinition]
  npcs: ...
  arcs: ...

DirectorState
  blueprint_id: str
  mutations: dict[str, Any]          # player-specific deltas
  arc_progress: dict[str, str]
```

### 7.2 ScenePackage with blueprints

1. `content_version` = `generator_version` + blueprint hash for generated adventures.  
2. `build_scene_package` loads **StaticSceneDefinition** from blueprint instead of `ChapterOneSceneCatalog`.  
3. **Same** `SceneInteraction` / `ResolutionRef` types — handlers remain engine modules.  
4. Chapter One catalog remains one blueprint id: `handcrafted_chapter_one_v1`.

### 7.3 RNG separation

| Concern | Field / mechanism |
|---------|-------------------|
| Campaign layout randomness | `campaign_seed` at generation time only |
| Gameplay dice | `CharacterState.rng_state` |
| Prose variety | `variety_seed(context)` — never affects ScenePackage |

### 7.4 Idempotency

- Blueprint immutable after creation.  
- Player changes only `CharacterState` + `DirectorState` overlay.  
- Reload reads blueprint + state; **no** re-generation on load.

---

## 8. Implementation plan (phased)

Prioritize **player-visible** agency before refactors.

### Phase A — Scene catalog for Chapter One (engine-adjacent data)

| | |
|-|-|
| **Player-visible** | None yet (internal) |
| **Files** | **New** `app/director/chapter_one_scenes.py` (data only), `app/director/scene_package.py`, `app/director/__init__.py` |
| **Reuse** | All handlers listed in §3.6; `npc_presence`, `quests.CHAPTER_ONE_STEPS` |
| **Changes** | Encode §5 inventory as static `StaticSceneDefinition` rows |
| **Risks** | Drift vs `gameActions.ts` chips |
| **Acceptance** | Pure function tests: given flag fixtures → expected `interactions` count |
| **Tests** | **New** `tests/test_scene_package_chapter_one.py` (~20 parametrized cases) |

### Phase B — Expose ScenePackage on character read API

| | |
|-|-|
| **Player-visible** | Debug/Quest panel “Situation” (optional); enables UI phase C |
| **Files** | `app/api.py` (GET character or `/scene-package`), `app/schemas.py` |
| **Reuse** | `build_scene_package` |
| **Changes** | Read-only JSON field; no new turn logic |
| **Risks** | Payload size — trim to active interactions only |
| **Acceptance** | API returns package matching pytest fixtures |
| **Tests** | API test one location per request |

### Phase C — UI chips driven by ScenePackage (highest gameplay impact)

| | |
|-|-|
| **Player-visible** | **Primary actions are situational**; Explore demoted |
| **Files** | `frontend/src/game/scenePackage.ts` (types), `gameActions.ts` (`playActionChips` consumes suggestions), optional `PlayScreen` |
| **Reuse** | Keep `resolve*Chips` as fallback behind feature flag until parity |
| **Changes** | Map `ui_suggestions` → chips; add moral choice suggestions when `moral_choice_prompt` would fire |
| **Risks** | i18n label_keys |
| **Acceptance** | Vault + Crypt + Shrine show correct chips without explore-first; custom still works |
| **Tests** | Vitest: fixture characters → chip labels/actions |

### Phase D — Validator + clarification turns

| | |
|-|-|
| **Player-visible** | Clear “what can I do here?” denials |
| **Files** | `app/director/validate_proposal.py`, hook in `api.py` before `resolve_action` (optional path) |
| **Reuse** | `parse_action_intent`, existing denials |
| **Changes** | Clarification response without commit |
| **Risks** | Double-validation with engine |
| **Acceptance** | Clarification `state_changed=false`; no energy debit |
| **Tests** | pytest clarification + denial reason codes |

### Phase E — Normal-tier NL interpreter (optional)

| | |
|-|-|
| **Player-visible** | Better understanding of custom phrases |
| **Files** | `app/intent_interpreter.py`, prompt assets |
| **Reuse** | ScenePackage interaction list as allowlist |
| **Risks** | Latency, cost |
| **Acceptance** | Lite path bit-identical when interpreter disabled |
| **Tests** | Golden files mocked LLM proposals |

### Phase F — Handler precedence refactor (architecture cleanup)

| | |
|-|-|
| **Player-visible** | Fewer stuck actions |
| **Files** | `service.py` → thin router + resolver registry |
| **Reuse** | Existing try_* modules |
| **Risks** | Regression — run chapter E2E |
| **Acceptance** | AE-1/2/3 tests green |
| **Tests** | Existing AE + journey tests |

### Phase G — Generated side dungeon blueprint (future)

| | |
|-|-|
| **Player-visible** | New seed-based annex |
| **Files** | `generator_v1.py`, blueprint storage |
| **Deps** | Phases A–C |
| **Tests** | Graph reachability simulation |

---

## 9. Smallest first implementation slice (recommendation)

**Ship Phase C against a minimal Phase A+B slice**, scoped to **three high-agency locations**:

1. **The Vault of Echoes** — prisoner moral + echo shard + hazard (many interactions, weak discoverability today).  
2. **The Forgotten Crypt** — relic chain (chips exist but buried among explore-first UX).  
3. **The Shrine of the Forgotten** — Caldus quest + altar moral + bowl inspect.

**Concrete slice:**

1. Add `app/director/scene_package.py` + `chapter_one_scenes.py` with definitions **only** for those three locations (copy logic from §5 and existing `resolve*Chips`).  
2. Extend character GET with `scene_package` (Phase B).  
3. Change `playActionChips` to prefer `scene_package.ui_suggestions` and **stop inserting explore before situational chips** (Phase C).

**Why this slice:** Players immediately see **free-the-prisoner**, **use shard**, **inspect sarcophagus**, and **talk to Caldus** without memorizing explore prompts — using **only shipped engine behavior**, no LLM, no generator, no `service.py` router rewrite.

**Do not start with:** full nine-location catalog, NL interpreter, or resolver registry — those follow after the UX proof.

---

## 10. Open decisions for implementation PR

1. Single `scene_package` on GET vs dedicated endpoint (caching)?  
2. Include **hidden** interactions (not meeting preconditions) greyed out vs omit?  
3. Moral choices: auto-surface accept/decline pair as two chips?  
4. Feature flag `SCENE_PACKAGE_CHIPS=1` for gradual rollout?  

---

*End of specification.*
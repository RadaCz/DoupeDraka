# AI Dungeon Master Architecture V1

> **HISTORICAL ARCHITECTURE AUDIT** @ `e9651fc` (2026-12-03).
> Current HEAD/CI/milestones: [`REPO_STATUS_CURRENT.md`](REPO_STATUS_CURRENT.md).
> Since this audit: **DM-1…DM-3** and **DM-4.1** shipped (ScenePackage, Lite/Normal interpret, structured campaign facts, Mara waterway). **GEN-1** (`CampaignBlueprint`) remains **NOT IMPLEMENTED**. Product is still **not** a fully autonomous AI DM.

**Repository:** [RadaCz/DoupeDraka](https://github.com/RadaCz/DoupeDraka)
**Audit baseline (verified):** `e9651fc0f34690cbdae0b99fdbf6e1884a719304` — `Fix crypt relic E2E XP assertion across level-ups`
**Audit date:** 2026-12-03
**Scope:** Architecture and product audit only — no implementation in this document.

---

## Executive summary

Doupe Draka already enforces a **strong mechanical authority boundary** (Decision **D1/D16**): the engine resolves every roll, reward, and flag before narration streams. That invariant must survive any “AI Dungeon Master” pivot.

What was **missing** at audit time — and partially delivered since — is a **campaign cognition layer** (Adventure Director), a **safe free-form intent pipeline**, and eventually **seed-based adventure blueprints**.

**Shipped since audit (see REPO_STATUS_CURRENT):** ScenePackage + Lite/Normal interpretation (DM-1/1.1), living NPCs (DM-2B), structured Campaign Memory facts with provenance (DM-3), Mara waterway vertical slice (DM-4.1). Chapter One location identities are far richer than the 2026-12-03 AE audit claimed. **Still open:** full DM-4 exploration continuity (D6 fallback remains), DM-4.2 waterway alternatives, and GEN-1 blueprints.

**§13 “recommended first phase” (ScenePackage & chips) is HISTORICALLY COMPLETE** on `main`. Next proposed gameplay slice: **DM-4.2** (not GEN-1) — see Roadmap / AE design.

---

## 1. Current-state audit

### 1.1 Verified baseline

| Item | Evidence |
|------|----------|
| HEAD | `e9651fc` (`git rev-parse HEAD`) |
| Prior remote tip (pre-push) | AE-3 `a849344`, AE-2 `c47c08b` per sprint commits |
| PRODUCT_BRAIN staleness | `PROJECT_BRAIN.md` still cites older baseline `1401898` — **documentation drift** |

### 1.2 Backend — rules engine (`app/engine/`)

| Area | Status | Notes |
|------|--------|-------|
| Turn resolution | **Implemented** | `GameEngine.resolve_action` → `_resolve_action_core`; fat router in `service.py` (~3k lines) |
| Intent routing | **Implemented** | `intent.py`: regex kinds, quest-specific patterns, `AMBIGUOUS`/`UNKNOWN`/`REJECTED` |
| Locations & travel | **Implemented** | `locations.py`: 9-node graph, `travel_allowed` gates vault/pit |
| Encounters | **Implemented** | `encounters.py` templates + difficulty profiles; pools per location |
| Exploration | **Implemented, dominant** | `_explore`: 1d6 table (fight / track / gold / clue / flavor); cooldown after combat |
| Discoveries | **Partial** | One-time flags `disc_*`; `try_focused_inspect` for a few location phrases |
| Quests | **Implemented** | `quests.py` chapter-one steps + side quests; flags in `quest_flags` dict |
| Skill challenges | **Implemented (pockets)** | Bandit camp, crypt relic chain (`crypt_relic.py`), flee, vault hazard |
| NPC talk | **Partial** | `npc_interactions.py`: Caldus/Nib/Mara regex home locations; branchy flags |
| Moral choices | **Partial** | `moral_choices.py` prompts on explore |
| Combat economy | **Implemented** | `combat_action_economy.py`, positioning, reactions, Bell Warden phases (AE-3) |
| Character state | **Implemented** | `CharacterState` JSON blob; `quest_flags`, `combat_flags`, conditions |
| RNG | **Implemented** | Per-character `rng_state` persist; `run_seed` field (labeling/settings, not campaign gen) |
| Persistence fields for “campaign” | **Minimal** | No blueprint blob; story = flags + journal + `long_term_memory` text |

**Partial / scattered hooks (not a Director):** `chapter_one_prep.py`, `chapter_one_progression.py`, `discoveries.py`, `skill_challenges.py`, `crypt_relic.py`, `bell_warden_boss.py` — each encodes *local* story logic invoked from `service.py` in **fixed order**. Recent bug class: `crypt_relic.py` intercepted **all** actions at Forgotten Crypt when `crypt_relic_claimed` (fixed in `e9651fc`) — shows **handler precedence risk** as content grows.

**Specified only:** `explore_track:<location>` (D36), differentiated D6 variant B (D34), most rows in `ADVENTURE_EXPERIENCE_V1_DESIGN.md`.

**Missing:** Campaign-level graph editor/runtime, faction model, clue dependency DAG, arc scheduler, general NPC dialogue, NL intent interpretation, procedural blueprint storage.

### 1.3 API & persistence (`app/api.py`)

| Area | Status | Notes |
|------|--------|-------|
| Turn commit fence | **Implemented** | Versioned `CharacterRecord`, idempotency receipts |
| RNG bind/capture | **Implemented** | `bind_engine_rng` before resolve; `capture_engine_rng` on state change |
| E2E deterministic dice | **Implemented** | `e2e_rng.py` + identity hash |
| Narration after commit | **Implemented** | SSE `actions/stream`; offline fallback |
| Scene dossier | **Implemented (read-only)** | `narration_dossier.scene_dossier_for_character` |
| Memory | **Partial at audit; DM-3 since** | Journal LTM remains; structured `campaign_facts` + provenance now on `main` (see REPO_STATUS_CURRENT) |
| Billing | **Implemented** | `energy_tenths`, tier selection; charge on delivered narration |

### 1.4 AI & narration (`app/narrator.py`, `app/ai/`)

| Area | Status | Notes |
|------|--------|-------|
| LLM role | **Prose only** | `FACT_RULE` in narrator prompt; no mechanical authority |
| Providers | **Implemented** | `registry.py`: Ollama, NVIDIA NIM, Groq, Cerebras, OpenRouter (OpenAI-compatible chat) |
| Gateway / fallback | **Implemented** | `gateway.py`, chain order, offline builtin |
| Intent / DM reasoning | **Partial since audit** | Normal tier may propose one allowed ScenePackage `interaction_id`; still not open-ended mechanical authority |
| `variety_seed()` | **Implemented** | `offline_variety.py` — hashes events/memories for **phrase variation only** |
| Pro tier | **Disabled in product** | D33; API/UI reject until OpenRouter adapter trusted |

### 1.5 Frontend

| Area | Status | Notes |
|------|--------|-------|
| Action model | **Chip-driven** | `gameActions.ts`: Explore / Talk / Travel / Custom; quest chips from flags |
| Custom action | **Implemented** | Free text → same API as parser phrases |
| Map & quests | **Implemented** | Chapter-one map, timeline, travel chips |
| Combat UI | **Rich V2** | `CombatUI.tsx`, economy strips, battlefield track, tactical hints |
| Exploration affordances | **Weak** | Default Explore submits `search ${location}` → D6; contextual chips mostly journal-regex heuristics |
| Mobile combat | **Partial** | P0 issues documented in `docs/COMBAT_FEEL_P0_REPORT.md`; some fixes may be local WIP vs HEAD |

### 1.6 Documentation vs code

| Document | Relationship to `e9651fc` |
|----------|-------------------------|
| `DECISIONS.md` D1–D37 | **Authoritative product law**; largely aligned |
| `docs/ARCHITECTURE.md` | Accurate on turn transaction |
| `docs/ADVENTURE_EXPERIENCE_V1_AUDIT.md` | Solid inventory; predates AE-2/3 commits |
| `docs/ADVENTURE_EXPERIENCE_V1_DESIGN.md` | **Design only**; minority implemented |
| `PROJECT_BRAIN.md` | **Stale** on HEAD and deploy state |

### 1.7 What will not scale (critical)

1. **`service.py` as story router** — every new beat adds another early-return chain; ordering bugs block travel, shop, combat (proven in crypt relic).
2. **`quest_flags` flat dict** — no schema, no clue dependencies, hard to generate or validate campaigns.
3. **Regex intent as primary UX** — works for MVP chapter chips; fails open-world phrasing and DM clarifications.
4. **D6 Explore as default loop** — players repeat one verb; discoveries are one-time but **feel slot-machine**, not scene-based investigation.
5. **LLM disconnected from agency** — players type custom text but engine still classifies with regex → **feels like command line**, not DM conversation (narration is vivid but **cannot interpret**).
6. **No campaign blueprint** — `run_seed` does not define graph, NPCs, or beats; cannot reproduce “same adventure, different choices” at world level.

### 1.8 What should remain unchanged

- Engine authority over mechanics (D1, D16, D28).
- Commit-before-narrate transaction (D23).
- No-op / denied actions free of narrator billing (D10, D22).
- JSON character snapshot + version fence (D6).
- Provider isolation protocol (D27).
- Separate spell slots, gold, and ⚡ narrator credits (D4, D30).

---

## 2. Target architecture — three responsibilities

### 2.1 A. Rules Engine (existing, refine boundaries)

**Owns:** dice, combat, progression, inventories, travel legality, skill check DCs, reward tables, persistence, idempotency.

**Must not own:** per-encounter story prose, NPC personality generation, campaign graph authoring at runtime (except applying **director-supplied** scene payloads that are still validated).

**Refinement:** Extract “story routers” from `service.py` into named resolvers with explicit **precedence rules** and “return None to defer” contracts (pattern started in `crypt_relic.py` after fix).

### 2.2 B. Adventure Director (new conceptual layer)

**Owns:**

- Active **arcs** and **scenes** (location + situation + pending objectives).
- **Available interactions** for the scene (not every global verb).
- **NPC dramatic state** (goals, knowledge, attitude) derived from blueprint + player deltas.
- **Pacing** (encounter budgets, rest windows, clue gates).
- **Coherence checks** (e.g. cannot offer vault travel before `vault_unlocked`; warn if arc unreachable).

**Must not:** roll dice, grant XP/gold, or mutate HP without calling engine APIs.

**Recommended shape (smallest maintainable):**

| Component | Type | Rationale |
|-----------|------|-----------|
| `CampaignBlueprint` | Immutable JSON (versioned) | Generated once per run/adventure; stored on character or adventure record |
| `DirectorState` | Mutable JSON overlay | Player deltas: flags, spent scenes, relationship scalars |
| `ScenePackage` | Computed view per turn | `{ scene_id, location, interactables[], npcs[], hints[], risk_tags[] }` |
| `director/` Python package | Pure functions | No DB, no LLM; unit-testable like engine |
| Engine hook | Single entry | `director.scene_package(character, blueprint, state)` before intent parse |

Not a microservice in V1 — **structured data + module** inside the monolith keeps transaction boundaries simple.

### 2.3 C. AI Dungeon Master (extend narrator role, not authority)

**Owns:**

- Natural language **understanding** → `StructuredActionProposal` (see §5).
- Clarifying questions when proposal confidence low.
- Scene description and NPC voice **from engine facts + scene package**.
- Optional **suggested phrasing** for chips (UI hints), never exclusive commands.

**Must not:** invent HP changes, loot, quest completion, or routes.

**Boundary object (proposal → engine):**

```text
StructuredActionProposal {
  candidate_intent_kind: string      // maps to engine ActionIntent kinds where possible
  normalized_action: string         // canonical phrase for logging/receipts
  targets: [{ type: npc|object|direction, id: string }]
  requires_roll: { skill, dc_hint } | null
  confidence: float
  needs_clarification: bool
  clarification_question: string | null
  narrative_only: bool               // if true, engine may return no-op flavor ack
}
```

Validation path:

1. Director supplies **allowed** `interactables` for scene.
2. Engine validator checks proposal against scene + character state + intent rules.
3. On success → existing `resolve_action` path with normalized action (or new resolver).
4. On failure → deterministic denial event; DM narrates denial.

Paid tier may use a stronger model for steps 1 and narration; **Lite uses offline templates + regex fallback** so play remains complete.

---

## 3. Target data flows

### 3.1 Current turn flow (as implemented)

```mermaid
sequenceDiagram
  participant UI as Mini App
  participant API as FastAPI
  participant ENG as GameEngine
  participant DB as CharacterRecord
  participant NAR as Narrator_LLM

  UI->>API: POST actions/stream + idempotency key
  API->>DB: load character + version
  API->>ENG: bind_engine_rng
  API->>ENG: resolve_action(text, combatant)
  ENG->>ENG: parse_action_intent (regex)
  ENG->>ENG: handlers (quest, combat, explore, ...)
  API->>DB: commit state + journal event
  API-->>UI: SSE turn payload
  API->>NAR: NarrationContext(facts, dossier)
  NAR-->>UI: SSE prose chunks (or offline)
```

### 3.2 Target turn flow

```mermaid
sequenceDiagram
  participant UI as Mini App
  participant API as FastAPI
  participant DIR as AdventureDirector
  participant INT as IntentInterpreter
  participant ENG as RulesEngine
  participant DB as Persistence
  participant DM as AI_DM_Narrator

  UI->>API: player text (or chip payload id)
  API->>DB: load character + blueprint + director_state
  API->>DIR: build ScenePackage
  alt paid_or_normal_tier NL enabled
    API->>INT: interpret(text, ScenePackage)
    INT-->>API: StructuredActionProposal
  else Lite offline
    API->>INT: regex parse_action_intent
  end
  API->>ENG: validate_and_resolve(proposal|intent)
  ENG-->>API: TurnResult + facts
  API->>DIR: apply_director_deltas(TurnResult)
  API->>DB: atomic commit
  API->>DM: narrate(facts, ScenePackage, tone)
  DM-->>UI: SSE prose
```

### 3.3 Campaign generation & persistence (target)

```mermaid
flowchart TB
  subgraph inputs [Inputs]
    CS[campaign_seed]
    GV[generator_version]
    RS[ruleset_version]
  end
  subgraph gen [One-time generation]
    CG[CampaignGenerator deterministic]
    BP[CampaignBlueprint JSON]
  end
  subgraph runtime [Per character run]
    DS[DirectorState mutations]
    RNG[Engine rng_state stream]
    JN[Journal events]
  end
  CS --> CG
  GV --> CG
  RS --> CG
  CG --> BP
  BP --> DS
  BP --> RNG
  DS --> ENG[Rules Engine]
  RNG --> ENG
  ENG --> JN
```

**Separate streams (do not merge):**

| Stream | Purpose | Persisted where |
|--------|---------|-----------------|
| `campaign_seed` + `generator_version` | Regenerate identical blueprint | Adventure metadata |
| `blueprint_id` / blueprint blob | Authoritative world layout | DB or character field |
| `rng_state` | Combat/explore dice continuity | `CharacterState.rng_state` |
| `variety_seed` inputs | Offline phrasing | Ephemeral per narration request |
| `director_state` | Player-specific world deltas | Character or sidecar JSON |

**Anti-reroll rules:**

- Blueprint generated **once** when player starts generated adventure (or accepts seed).
- Generator uses **deterministic PRNG** keyed by `(campaign_seed, generator_version, stream_id)`.
- Engine never re-rolls blueprint on load — only reads stored blueprint.
- Mutations append to `director_state` / `quest_flags` with **monotonic event ids** (journal already append-only).

**Playability validation (generator output):**

- Reachability: main objective node reachable from start without debug flags.
- Budget checks: XP + gold + required flags along at least one path.
- Encounter budget: not all edges spawn forced combats.
- Fail generator CI on invalid graphs (structural tests, not LLM).

### 3.4 Staged V1 — generated side adventure

Keep **handcrafted Chapter One** (`CHAPTER_ONE_STEPS`) as onboarding.

Add **one** optional procedural module, e.g. “Collapsed annex” 4–6 rooms:

- Separate `blueprint_id` from chapter-one flags.
- Entry from existing location with engine gate.
- Prove: generate → play → save → reload → same geography, different player choices.

Do **not** generate full campaign on every turn; generation is **session start** (or GM “reroll dungeon” menu with new adventure id).

---

## 4. Exploration loop — audit & target

### 4.1 Current loop

| Step | Behavior |
|------|----------|
| UI default | Quick action **Explore** → `search ${location}` |
| Engine | `_explore` → D6 |
| Outcomes | Fight, track, gold (once/loc), clue (once/loc), empty flavor |
| Alternatives | Travel map, quest chips, custom text, focused inspect (sparse), NPC talk regex |

**Problems:** Repetitive D6; success often journal text without new choices; `_explore_skill_for_text` **exists but unused** (per AE audit); skills matter mainly in authored pockets (bandit, crypt).

### 4.2 Context-sensitive interactions (target)

Director exposes **Scene Interactables** — engine-backed, not decorative buttons.

| Interaction | Appears when | Engine resolution | Turn cost | Persistence |
|-------------|--------------|-------------------|-----------|-------------|
| Inspect object | `interactable` in scene + in range | `try_focused_inspect` pattern / skill DC | 1 explore action | once or cooldown flag |
| Listen | scene tag `ambient_threat` | Perception DC or auto clue | 1 action | clue flag |
| Track | prior track discovery | no roll / Survival optional | 1 action | travel hint chip |
| Investigate | clue chain active | Investigation DC → branch | 1 action | quest_flags |
| Manipulate | puzzle object present | skill or item gate | 1 action | state bit |
| Talk NPC | `npc_present` | `resolve_npc_talk` | 1 action | dialogue stage flags |
| Use item | inventory match | `USE_ITEM` / custom handler | 1 action | consume rules |
| Risky approach | director `risk_offered` | contested check + consequence table | 1 action | injury/flag |
| Custom free-form | always | NL proposal → validate | 1 action | as resolved |

**General random D6** may remain as **“Survey the area”** low-priority chip when no scene interactables left — not the primary button.

### 4.3 Director vs random skill checks

Director selects **which** checks exist and **why** (scene stakes). Engine performs rolls. AI describes outcomes from facts — **does not spawn checks** unless engine emitted `save_facts` / `resolution`.

---

## 5. Free-form player intent

### 5.1 Current (`intent.py`)

- Regex classification into fixed kinds; quest patterns **hard-coded to chapter one** (Caldus, Nib, bell).
- `AMBIGUOUS` for attack+talk etc.; `UNKNOWN` → generic denial message.
- No target extraction except combat move feet, class feature keywords.
- **No LLM in loop.**

### 5.2 Target pipeline

```text
player text
  → (optional) NL interpreter with ScenePackage context
  → StructuredActionProposal
  → engine.validate(proposal, scene, character)
  → resolve via existing intent kinds + scene handlers
  → TurnResult + structured resolution beats
  → persist quest_flags / director_state / journal
  → DM narration (facts only)
```

**Incremental migration (no new framework):**

| Phase | Interpreter | Fallback |
|-------|-------------|----------|
| 0 (now) | Regex `parse_action_intent` | — |
| 1 | Regex + scene allowlist (reject proposals outside interactables) | UNKNOWN → clarify chip |
| 2 | Optional LLM proposal on Normal/Pro; schema-validated JSON | Lite regex |
| 3 | Cache normalized mapping per scene id for common phrases | offline |

**Ambiguity:** Engine returns `needs_clarification` TurnResult; UI shows DM question (from proposal or template); player answers in next turn — **no state commit** on clarification-only turns (billing: no-op).

**Unsupported / impossible:** Deterministic messages; never silent success.

**Combat:** Proposals must respect `in_combat`, action economy, range — reuse `combat_action_denied`.

### 5.3 Anti-abuse

- Validator rejects proposals granting rewards not in `TurnResult` schema paths.
- Narration post-check already guards prose; add **fact cross-check** optional later (out of V1 scope).

---

## 6. Combat UX audit

### 6.1 Implemented strengths (`CombatUI.tsx`, `combatActions.ts`)

- Action / Bonus / Reaction economy visible.
- Battlefield distance, movement remaining, weapon/spell range denial messages.
- Reaction window deck; Shield and decline reaction flows.
- Tactical hint strip (distance, sprint math) — engine-backed.
- Bell Warden phase label (AE-3) in UI types.

### 6.2 Mobile player issues (evidence-based)

| Issue | Severity | Source |
|-------|----------|--------|
| Action deck below fold on short viewports | High | `COMBAT_FEEL_P0_REPORT.md` |
| Duplicate range denial copy (tactics + deck + title) | Medium | same |
| Dense 4-column grid &lt;430px | Medium | `play.css` / report |
| Enemy turn clarity vs player turn | Medium | economy strip hides on enemy turn unless reaction |
| Journal + narration volume in combat | Medium | scrolling cognitive load |
| Redundant AC/HP in multiple strips | Low | vitals + arena + tactics |

### 6.3 Recommendations (design only — no rewrite here)

**Mobile-first hierarchy:**

1. **Sticky combat bar:** enemy name, HP bar, distance — always visible.
2. **Primary actions** (2×2 max): Attack, Defend, Move/Sprint, Spells — above fold.
3. **Economy row:** compact icons (A/B/R spent).
4. **Secondary:** items, class features, flee — sheet or expander.
5. **Narration:** collapsible “Last beat” default collapsed in combat.

Preserve engine contracts: all actions still POST verbatim strings the engine parses.

---

## 7. Paid narration & providers

### 7.1 Current implementation

| Tier | Behavior (code paths) |
|------|------------------------|
| Lite | Offline builtin; `billing_tier=lite`; no external debit |
| Normal | External chain if configured; `narration_charge_applies` on state-changing narrated turns |
| Pro | Rejected in API per D33 |

Providers in `registry.py`: **Ollama** (local), **NVIDIA NIM**, **Groq**, **Cerebras**, **OpenRouter** — via shared `OpenAIChatProvider`. Availability = env keys present; no pricing claims in this doc.

Refund / fallback: D32 policy; `StreamReplaceFrame` discards partial LLM on abort (D29).

### 7.2 Four separated concerns

| Concern | Module area | Must stay independent |
|---------|-------------|------------------------|
| Provider I/O | `app/ai/*` | Swappable hosts |
| Narrator billing | `api.py`, `billing_policy` | Tied to delivery, not rolls |
| Real-money gateway | Not enabled (D9) | Future Stripe/etc. |
| Campaign generation | Future `director/generator` | Deterministic Python; optional LLM **enrichment pass** offline |

### 7.3 Future boundaries

- **Lite:** full rules + offline DM phrasing templates; regex intent; no API cost.
- **Normal/Pro:** better interpretation + prose; **same** `TurnResult` for identical proposals.
- Provider outage → offline narration; **no charge** when paid delivery fails (D32).
- Generation job may call LLM once per blueprint **enrichment**; stored text in blueprint, not per-turn.

---

## 8. Product experience example (target)

**Seed `482901`** → Generator v1 produces side annex “Sunken Reliquary” (4 rooms) attached to Corridor.

1. **Enter:** Player starts at Cellar; Director offers scene “cold draft, scratched panel” + interactables: *inspect panel*, *listen*, *travel south*.
2. **NPC:** Mara in Corridor; talk reveals annex rumor (flag `heard_annex_rumor` — engine text).
3. **Problem:** Annex door needs **Investigation DC 12** or **bell shard** alternative (inventory gate).
4. **Investigate:** Player writes “I wedge the panel with my sword” → proposal → Athletics DC → success sets `panel_wedged`, not generic explore D6.
5. **Danger:** Director spawns budgeted encounter (ghoul) via engine explore trigger **only because** scene beat `annex_entry_risk` active.
6. **Fight or negotiate:** Combat UI; or player proposes “I offer food to ghoul” → engine checks if scene allows (likely deny without prepared flag).
7. **Consequence:** Loot 8 gp + `annex_reliquary_map` clue persisted; Mara attitude +1 in `director_state`.
8. **New lead:** Quest chip points to Crypt connection — handcrafted chapter can consume flag for bonus dialog.

**Same seed, different choices:** Same map and NPC placements; skipping annex leaves flag unset; bell quest unchanged; journal diverges.

**Feel:** DM describes scenes; player speaks naturally; numbers come from journal facts, not chat hallucination.

---

## 9. Implementation roadmap

Prioritized **small phases** — each shippable alone.

### Phase 0 — Hygiene & router safety *(prerequisite)*

| | |
|-|-|
| **Player-visible** | Fewer “stuck” actions (travel blocked by wrong handler) |
| **Files** | `service.py` resolve order; module `engine/resolvers/__init__.py` registry pattern |
| **Risks** | Regression in chapter-one E2E |
| **Acceptance** | Existing chapter E2E green; contract tests for handler `return None` |
| **Tests** | Targeted pytest per resolver; no full matrix requirement |

### Phase 1 — Scene package & contextual chips *(recommended first)*

| | |
|-|-|
| **Player-visible** | Location shows 2–5 **meaningful** actions instead of generic Explore first |
| **Files** | New `app/director/scene_package.py`, `frontend/src/game/sceneChips.ts`, `gameActions.ts` |
| **Data** | `ChapterOneSceneTable` static JSON/Python — handcrafted director for ch.1 |
| **Deps** | Phase 0 |
| **Risks** | Chip drift vs engine denial |
| **Acceptance** | Each chip maps to engine event with `state_changed` or clear denial |
| **Tests** | Vitest chip coverage; pytest scene availability per flag set |

### Phase 2 — Director state & blueprint schema

| | |
|-|-|
| **Player-visible** | Persistent NPC attitude / arc notes in UI quest panel |
| **Files** | `models.py` optional `director_state`, migration; `schemas.py` |
| **Deps** | Phase 1 |
| **Risks** | JSON blob growth (D6 constraint) |
| **Acceptance** | Reload preserves director fields; defaults for old saves |

### Phase 3 — NL intent (Normal tier only)

| | |
|-|-|
| **Player-visible** | Custom action understood more often; clarifying questions |
| **Files** | `app/intent_interpreter.py`, prompt templates, validator |
| **Deps** | Phase 1 scene allowlists |
| **Risks** | Latency, cost, malformed JSON |
| **Acceptance** | Lite identical to regex path; golden tests with mocked proposals |

### Phase 4 — Mobile combat UX P0 ship

| | |
|-|-|
| **Player-visible** | Controls above fold; shorter denials |
| **Files** | `CombatScreen.tsx`, `CombatUI.tsx`, `play.css` |
| **Deps** | None (parallel) |
| **Risks** | Layout regressions |
| **Acceptance** | Playwright screenshot harness; device QA checklist |

### Phase 5 — Generated side dungeon v1

| | |
|-|-|
| **Player-visible** | Optional seed-based annex |
| **Files** | `app/director/generator_v1.py`, blueprint storage, entry hook |
| **Deps** | Phase 2 |
| **Risks** | Unwinnable graphs |
| **Acceptance** | Same seed → same graph; simulation completes main objective |

### Phase 6 — Expanded campaign generation + commercial readiness

| | |
|-|-|
| **Player-visible** | New adventures from seed menu |
| **Files** | Generator v2+, content pipelines, Pro tier re-enable |
| **Deps** | Phases 2–5 proven |
| **Risks** | Content QA explosion |

---

## 10. Explicit decisions (proposed for D38+)

| ID | Proposal | Rationale |
|----|----------|-----------|
| D38 | Adventure Director is a **pure Python module** with versioned blueprint JSON, not an LLM agent | Testability + transaction safety |
| D39 | LLM may propose actions; **engine validates** every proposal | Preserves D1 |
| D40 | `campaign_seed` ≠ `CharacterState.run_seed` ≠ `variety_seed()` | Avoid conflating prose variety with world gen |
| D41 | Chapter One remains **hand-authored** until Phase 5 proves generator | Player onboarding stability |
| D42 | Contextual scene chips **replace** default Explore prominence, not remove D6 survey | Backward compatibility |
| D43 | Campaign generation runs **O(1) per adventure start**, not per turn | Cost + determinism |

---

## 11. Unresolved questions

1. **Storage:** Blueprint on `CharacterRecord` vs separate `Adventure` table for multi-character shared worlds?
2. **Interpreter hosting:** Same gateway as narration or isolated small model / local grammar?
3. **Czech NL:** Regex has CZ tokens; LLM intent must respect `narration_language` — separate prompt?
4. **Multiplayer / shared campaign:** Deferred — does Director state need player-scoped vs party-scoped split?
5. **Tooling:** Authoring UI for handcrafted scenes vs Python-only tables for years?
6. **AE design backlog:** Merge into Director scene tables or continue one-off modules (`crypt_relic.py` style)?
7. **Combat + exploration:** Should Director suppress D6 fights when scene budget exhausted?

---

## 12. Inspected files (primary)

**Backend:** `app/engine/service.py`, `intent.py`, `locations.py`, `encounters.py`, `models.py`, `quests.py`, `discoveries.py`, `crypt_relic.py`, `npc_interactions.py`, `rng_state.py`, `skill_challenges.py`, `bell_warden_boss.py`
**API / narration:** `app/api.py`, `app/narrator.py`, `app/narration_dossier.py`, `app/memory_summarizer.py`, `app/campaign_memory.py`
**AI:** `app/ai/registry.py`, `gateway.py`, `offline_variety.py`, `offline.py`
**Frontend:** `frontend/src/game/gameActions.ts`, `frontend/src/combat/CombatUI.tsx`, `frontend/src/combat/combatActions.ts`
**Docs:** `DECISIONS.md`, `PROJECT_BRAIN.md`, `docs/ARCHITECTURE.md`, `docs/ADVENTURE_EXPERIENCE_V1_AUDIT.md`, `docs/ADVENTURE_EXPERIENCE_V1_DESIGN.md`, `docs/COMBAT_FEEL_P0_REPORT.md`

---

## 13. Recommended first implementation phase

**Phase 1 — Scene package & contextual chips** on top of **Phase 0 router hygiene**.

> **Status (see REPO_STATUS_CURRENT):** Phase 1 **shipped** (DM-1…DM-2B + catalog chips). Explore/D6 remains available after focused content — not fully displaced. Next proposed slice: **DM-4.2 Waterway Arc Completion** (Roadmap / AE design). **GEN-1** remains out of scope until authorized.

**Why first (historical rationale):** Delivers visible “AI DM direction” (situational choices) without waiting for LLM intent, without campaign generator risk, and without combat UI rewrite. It creates the **`ScenePackage` contract** that later phases (NL intent, procedural blueprints) plug into.

**Success metric (historical):** In chapter one, a playtester at Shrine/Crypt/Vault sees different primary actions driven by flags — and **Explore** is no longer the default dominant loop.
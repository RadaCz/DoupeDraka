# Nightly development backlog — Doupě Draka

**Purpose:** Long-lived, player-value backlog for autonomous nightly agents.  
**Authority:** Verified against code + docs on 2026-12-06. Stale sprint docs are historical only — see [`DOC_TRUTH_MAP.md`](DOC_TRUTH_MAP.md).  
**Do not** re-list shipped systems as work. Update this file when reality changes.  
**UI gate:** every UI change must **open** images in `docs/product-reality-check-screenshots/` + relevant `docs/pr-screenshots/**`.

**Baseline tip (main):** `3f02acc` (Aid fast-forward). No further automatic merge.  
**Nightly verified green:** `9756f7a` CI [#47766588064](https://github.com/RadaCz/DoupeDraka/actions/runs/47766588064) run 533. The pack-enchant commit awaits its own CI.  
**Nightly branch:** `agent/nightly-development`  
**Orchestration:** Continuous CI-wait loop on `agent/nightly-development`. FAILURE → fix only (≤2 repairs).  
**Visual target (P4):** `design/visual-reference/play-screen-fantasy-target.jpg`  
**Canonical agent prompt:** `docs/NIGHTLY_AGENT_PROMPT.md` + `.cursor/agents/nightly-game-dev.md`

### Active product order (nightly) — canonical

**Coding agents — sole lead:** the six-item order in [`design/chapter-1-requirements.md`](../design/chapter-1-requirements.md) and [`NIGHTLY_DEVELOPMENT_STATE.md`](NIGHTLY_DEVELOPMENT_STATE.md). The complete first chapter is the MVP.

1. Finish inventory crafting interactions.
2. Integrate crafting into the complete Chapter One journey.
3. Prove genuinely different class and play styles.
4. Deepen consequences and Open Intent on the existing chapter.
5. Finish the combat experience.
6. Finish visual identity.

The older Bandit-echo / four-class / spell-catalog / Nib / inventory-verb queue is not the active order. Shipped pieces of it stay shipped.

**Humans — invite gate (does not block dev):** WebView Android+iOS + Railway SHA before closed invites (Stages A–C Mini App slices **DONE** on `main`).

**Then:** feel blockers → merge discipline → closed alpha invites → Normal DM monetization (Lite free unchanged) → fantasy visual polish as Alpha-path blockers only.

**Freeze (rooms/non-goals only):** STOP new locations, further Open Intent room modules, GEN-1, parallel engines — **not** class/spell/economy/inventory MVP playability.

~~Prior continuity / Open Intent room work~~ **DONE** (Combat↔exploration; Bandit/altar aftermaths; Mara→River; Corridor…River Open Intent — **STOP** expanding rooms)

**DONE (do not reopen without proven regression):** Cellar M1.3; Bandit Camp Phase 2; Mara Phase 3 (#326); Mara → River continuity (#327); Combat ↔ exploration continuity (#329); Bandit mercy→Nib/Caldus dialogue echo (`239ea4d`); Bandit help/refuse playable aftermath (`39500c1` / CI #333); altar Market aftermath; Fantasy Play first visual slice (`91c2440` / green `e3366c0`); Corridor Open Intent (`6ba5615`); Fantasy Combat/Character visual (`7bc413b`); Market Open Intent (`58e5815`); Crypt Open Intent (`c1b9c67`); Vault Open Intent (`cc28baa`); River Open Intent (`9bcb0f6` — do not expand further rooms).

Ops honesty (green tip CI, Railway `main`-only) remains a **gate**, not a substitute for product work.  
Quality gates: tests ≠ game quality; green CI ≠ acceptance; API ≠ Mini App; Playwright ≠ Telegram WebView; docs ≠ product.

---

## Already shipped (do not reopen)

| Area | Evidence |
|------|----------|
| Engine-owned combat, conditions, saves, action economy | `app/engine/*`, combat E2E suites |
| Character create → Chapter One path | wizard + first-session / chapter-one E2E |
| Action Outcome + rejected/clarification visibility | `action_outcome.py`, client feedback |
| ScenePackage + persistent Scene Context UI | `39bde6b`+ |
| Mid-adventure reload → continue via UI | `6b33230`+ |
| Open Intent Cellar vertical slice through M1.3 | `cellar_open_intent.py`, CS listen/force, Lite prose, Mini App playpass |
| Open Intent Phase 2 — Bandit Camp skill free-text | `bandit_open_intent.py`, `test_open_intent_bandit.py`, Czech sneak E2E; CI #322 @ `8db9373` |
| Open Intent Phase 3 — Mara NPC talk (composer UI) | `npc_open_intent.py`, `open-intent-npc-mara-ui-playpass.spec.ts`; CI #326 @ `677a644` |
| Mara → River world continuity | `test_world_continuity_mara_river.py` + Mara EN E2E; CI #327 @ `0e54461` |
| combat_tactics enrichment on settings/list | `d660330` (#318 green) |
| Lite offline + Normal billing contract | `economy.py`, narrator billing tests |
| Uncanny Dodge reaction path | engine `_resolve_uncanny_dodge_reaction` + combat chips (REPO_STATUS gap claim is stale) |

Deferred by policy (not nightly scope): GEN-1 seed campaigns, Sprint 37.4 `billing_settlement`, Pro narrator tier.

---

## P0 — Integrita celé hry

### P0-1 — Green tip CI as the honesty bar

| Field | Value |
|-------|--------|
| **Current state** | **Met for merge:** `main` @ `48bfe37` CI [#47641720403](https://github.com/RadaCz/DoupeDraka/actions/runs/47641720403) green. Nightly tip last verified green: `091afaa` ([#47645493147](https://github.com/RadaCz/DoupeDraka/actions/runs/47645493147)) — always re-check STATE. |
| **Missing player experience** | Ongoing confidence that tip/`main` stay playable without silent E2E breakage. |
| **Dependencies** | None |
| **Size** | S (ops / wait / fix only if red) |
| **Acceptance** | GitHub Actions conclusion `success` for tip SHA; all matrix jobs (`backend`, `backend-slow`, `backend-postgres`, `frontend`, `docker-alembic`, `e2e` × critical/regression/responsive/visual/extended) success or expected skip only. |
| **Test layer** | Remote CI on exact SHA |

### P0-2 — Rejected / clarification never mutates world

| Field | Value |
|-------|--------|
| **Current state** | Contract exists (`Action Outcome`, rejected feedback). Legacy EventRecords may still lack `resolution` beats. |
| **Missing player experience** | Absolute trust that a clarifying question or rejection does not spend items, advance RNG, or flip quest flags. |
| **Dependencies** | P0-1 |
| **Size** | M |
| **Acceptance** | Targeted pytest: clarification / narrative_only / rejected paths show zero HP/inventory/quest/flag/RNG advance; Mini App shows durable rejection feedback after refresh. |
| **Test layer** | Backend unit/integration + one critical E2E |

### P0-3 — Save / reload / resume integrity on critical path

| Field | Value |
|-------|--------|
| **Current state** | Mid-adventure reload E2E exists; journal + character persist; `pendingTurn` idempotency + Play recovery strip; **new:** `AppErrorBoundary` + Overview unfinished-turn banner + Play error **Reload app** (no second save layer). Physical Telegram resume unverified. |
| **Missing player experience** | Close Mini App mid-scene, reopen, continue same quest/combat/scene without API helpers; global `unhandledrejection` overlay still not wired (render errors covered). |
| **Dependencies** | P0-1 |
| **Size** | M |
| **Acceptance** | Playwright critical path: create → cellar action → reload → continue; character snapshot + ScenePackage + journal beats match. Document Telegram WebView as still manual. |
| **Test layer** | E2E critical (+ note WebView gap) |

### P0-4 — Chip / free-text honesty (no false success)

| Field | Value |
|-------|--------|
| **Current state** | Cellar Open Intent maps real intents to engine. Outside cellar, free text still often ends in `narrative_only` or EN rejection. |
| **Missing player experience** | Never hear that something “worked” when world state did not change. |
| **Dependencies** | Open Intent Phase 2 items |
| **Size** | M (audit + hardening) |
| **Acceptance** | For supported mechanics in scope: zero false `narrative_only` successes; unsupported → clarification or honest reject with CS/EN parity. |
| **Test layer** | Director + engine pytest; spot E2E |

### P0-5 — Idempotent actions / fallen recovery

| Field | Value |
|-------|--------|
| **Current state** | Idempotency keys + revive flows exist; Overview can still show confusing 0 HP + Continue. |
| **Missing player experience** | Clear fallen → revive → continue without double-spend or soft-lock. |
| **Dependencies** | P0-1 |
| **Size** | S–M |
| **Acceptance** | Replay same turn key is safe; fallen UI path reviveable without API bypass; no duplicate gold/XP. |
| **Test layer** | API concurrency + E2E defeat/revive |

---

## P1 — Skutečně živé dobrodružství

### P1-1 — Open Intent Phase 2: legitimate skill intents → existing `skill_check`

| Field | Value |
|-------|--------|
| **Current state** | **DONE** — Bandit Camp open intent (`app/director/bandit_open_intent.py`) → `bandit.sneak_sentries` / `bandit.bluff_captain`. CI **#322** @ `8db9373` green. |
| **Missing player experience** | Further locations can reuse the same pattern when prioritized. |
| **Dependencies** | — |
| **Size** | M (Bandit Camp vertical slice) |
| **Acceptance** | ≥3 CS + ≥3 EN paraphrases → same existing skill path; clarification without mutation; Lite offline; no parallel resolver; E2E Czech sneak persists after reload. **Met.** |
| **Test layer** | `tests/test_open_intent_bandit.py` + `bandit-camp-skill.spec.ts` |

### P1-2 — Open Intent Phase 3 slice: NPC talk / quest step by natural language outside Cellar

| Field | Value |
|-------|--------|
| **Current state** | **DONE** — CI **#326** @ `677a644`. `npc_open_intent.py` + API E2E + Mini App composer playpass (wizard → cellar → corridor → CS/EN talk + clarify + reload). |
| **Missing player experience** | Broader negotiate/lie topics with Nib/Caldus beyond presence + single-thread Mara. |
| **Dependencies** | — |
| **Size** | M |
| **Acceptance** | Natural talk/ask/warn via Mini App composer maps to existing handlers; wrong location / ambiguous → clarification without mutation; engine-only state; journal + reload agree. **Met.** |
| **Test layer** | `tests/test_open_intent_npc.py` + `open-intent-npc-mara.spec.ts` + `open-intent-npc-mara-ui-playpass.spec.ts` (regression) |

### P1-2b — World continuity: Mara warning → later river scene

| Field | Value |
|-------|--------|
| **Current state** | **DONE** — CI **#327** @ `0e54461`. River ScenePackage/UI recalls Mara's warning via existing quest_flags + campaign_facts. |
| **Missing player experience** | Further NPC cross-location callbacks (Caldus/Nib) beyond this Mara→river chain — see P1-2c. |
| **Dependencies** | — |
| **Size** | S |
| **Acceptance** | Talk Mara → travel river → ScenePackage/UI show warning → journal/flags persist after reload; no parallel memory store. **Met.** |
| **Test layer** | `tests/test_world_continuity_mara_river.py` + Mara EN E2E river asserts + Vitest scene context |

### P1-2c — NPC relationships + cross-location continuity (Caldus / Nib / Mara)

| Field | Value |
|-------|--------|
| **Current state** | Mara→river **DONE**. Bandit/altar aftermaths **DONE**. Caldus chapter-end **DONE** @ `7b24bb9`. Mara coda **DONE** @ `99beb52`. Captive pre-Pit engine **DONE** @ `f8d0c3b`. **Captive → Pit Mini App UI playpass** (free vs abandon + reload) shipped this tip — await CI. Nib post-chapter **DONE** @ `ef8fa56`. Bandit Camp post-chapter echo **DONE** @ `2baae73` (CI green). |
| **Missing player experience** | Optional further location/NPC coda only if a proven continuity gap remains (altar post-chapter market condensation is thin but secondary). |
| **Dependencies** | P1-4 **DONE** |
| **Size** | M per NPC chain |
| **Acceptance** | Nib + Bandit Camp chapter echoes: **Met** (`2baae73` green). Captive Pit UI free≠abandon + reload: local E2E green (tip CI pending). |
| **Test layer** | Ending + Nib coda: `tests/test_chapter_one_aftermath.py`. Captive pre-Pit: `tests/test_captive_pre_pit_consequences.py` + `e2e/vault-captive-pit-ui-playpass.spec.ts`. Bandit echo: `tests/test_bandit_moral_aftermath_branches.py`. Mara coda: `tests/test_world_continuity_mara_river.py` |

### P1-3 — Location-scoped Open Intent beyond Whispering Cellar (one room at a time)

| Field | Value |
|-------|--------|
| **Current state** | Cellar + Bandit + Mara + Corridor + Market + Crypt + Vault + River shipped. **Owner stop:** no more location Open Intent modules for coverage. |
| **Missing player experience** | Alpha chapter UI continuity (see P3-1), not more Open Intent rooms. |
| **Dependencies** | P1-1 |
| **Size** | — (frozen) |
| **Acceptance** | Crypt **Met** @ `c1b9c67`; Vault **Met** @ `cc28baa`; River **Met** @ `9bcb0f6` / green tip `0cbdabc`. Further rooms: **out of scope**. |
| **Test layer** | Existing per-location pytest + regression E2E only |

### P1-4 — Combat ↔ exploration continuity

| Field | Value |
|-------|--------|
| **Current state** | **DONE** — CI **#329** @ `f59ff29`. Post-combat ScenePackage facts/risks + flee recovery hint parity. |
| **Missing player experience** | Broader re-engage quest payoffs beyond breath/rest chips; physical Telegram still unverified. |
| **Dependencies** | — |
| **Size** | M |
| **Acceptance** | Documented play path: explore → combat → flee/win → scene context + quest chips still correct after reload. **Met.** |
| **Test layer** | `tests/test_combat_exploration_continuity.py` + `combat-exploration-continuity.spec.ts` (regression) |

### P1-5 — CS/EN interpretation parity for supported intents

| Field | Value |
|-------|--------|
| **Current state** | Cellar M1.3 improved CS; engine events still often EN; UI CS strong. |
| **Missing player experience** | Same intent in CS or EN yields same mechanical outcome; player-facing rejects readable in active locale. |
| **Dependencies** | P1-1 / P1-2 |
| **Size** | S–M ongoing |
| **Acceptance** | Paired CS/EN tests for each new intent map; no EN+CS splice in Lite skill prose. |
| **Test layer** | Pytest localization + Lite narrator tests |

---

## P2 — Vizuální kvalita (after critical continuity — not project-end only)

Reference: `design/visual-reference/play-screen-fantasy-target.jpg`. Ship **plan → vertical slices**; do not park all visual work until Alpha.

### P2-0 — Fantasy design-system plan (explicit)

| Field | Value |
|-------|--------|
| **Current state** | **DONE** on `main` — `design/FANTASY_PLAY_VISUAL_SYSTEM.md` + `--fantasy-*` tokens; Play chrome shipped; screenshots `docs/pr-screenshots/play-fantasy-visual/`. |
| **Missing player experience** | Friends-feel polish only as RC blockers (see P2-1); real location art later (P2-3). |
| **Dependencies** | — |
| **Size** | — |
| **Acceptance** | Plan + first Play slice **Met**. |
| **Concrete next visual slice** | Only Alpha-path feel blockers — open target JPG + pr-screenshots before claiming done. |
| **Test layer** | Doc + `playFantasyChrome.test.tsx` + visual/responsive E2E |

### P2-1 — Play screen hierarchy (320–430 px) vs fantasy target

| Field | Value |
|-------|--------|
| **Current state** | Hierarchy + RC Scene/chip polish CI-green on nightly tip `091afaa`; further friends-feel polish may remain. |
| **Missing player experience** | Instant read under denser ScenePackages; illustration quality beyond CSS seal. |
| **Dependencies** | P2-0 (**DONE**) |
| **Size** | M (blocker-only) |
| **Acceptance** | Responsive E2E + screenshots at 320/375/430; agents **open** PNGs; Telegram WebView still manual. |
| **Test layer** | E2E visual/responsive |

### P2-2 — Combat / Character screen visual slices

| Field | Value |
|-------|--------|
| **Current state** | **First chrome slice DONE** (`fantasy-combat-character/` screenshots). Further feel polish only if it blocks closed alpha. |
| **Missing player experience** | Optional denser parity with fantasy target — not a room-expansion track. |
| **Dependencies** | P2-0 |
| **Size** | M (blocker-only) |
| **Acceptance** | Screenshots opened + no gameplay regression; Playwright ≠ WebView. |
| **Test layer** | Visual E2E + existing combat/character specs |

### P2-3 — Location illustration quality (existing assets first)

| Field | Value |
|-------|--------|
| **Current state** | Some location art; not a full illustrated chapter. |
| **Missing player experience** | Each major Chapter One node feels like a place, not a text wall. |
| **Dependencies** | Art pipeline / assets — agent must not hallucinate binary assets |
| **Size** | L (content) |
| **Acceptance** | Nodes with art show consistently; missing art has intentional fallback; no broken image UI. |
| **Test layer** | Visual smoke + manual review |

### P2-4 — Physical Telegram WebView playtest protocol execution

| Field | Value |
|-------|--------|
| **Current state** | Protocols exist (`TELEGRAM_PHONE_QA.md`, Sprint 38). Android/iOS columns **NOT TESTED**. |
| **Missing player experience** | Proof the Mini App works in real Telegram chrome (safe areas, keyboard, MainButton). |
| **Dependencies** | Human device + bot URL; **not fully automatable** in Cloud Agent |
| **Size** | S for agent prep / checklist update; M for human |
| **Acceptance** | Filled Android + iOS rows with SHA; blockers filed into this backlog. |
| **Test layer** | Manual WebView (agent prepares build notes only) |

---

## P3 — Alpha 1.0

### P3-1 — Facilitator-led Chapter One playthrough without API helpers

| Field | Value |
|-------|--------|
| **Current state** | **DONE on `main` @ `48bfe37`.** Stages A–C + `chapter-one-complete-ui` critical gate green on merge CI. |
| **Missing player experience** | Human Telegram WebView + Railway SHA before closed invites (see P3-2). |
| **Dependencies** | — |
| **Size** | — |
| **Acceptance** | Create → chapter end → consequences via Mini App — **Met** (automated). Playtest notes: `docs/CLOSED_ALPHA_PLAYTEST_NOTES.md`. |
| **Test layer** | `chapter-one-complete-ui.spec.ts` (critical) + alpha Stage A/B/C specs (regression) + human playtest |

### P3-2 — Closed alpha readiness pack

| Field | Value |
|-------|--------|
| **Current state** | **Human ops MAIN (invite gate).** Notes drafted; `main` merge CI green @ `ba247ab`. Railway SHA unverified; Android/iOS WebView **NOT TESTED**. **Coding agents:** playability mandate #1–5 in STATE — not blocked by this pack. |
| **Missing player experience** | Invite 10–15 players on Lite with known-good build after WebView smoke. |
| **Dependencies** | P3-1 (**DONE**), Railway SHA confirm (ops), WebView PASS |
| **Size** | M (ops + human; agents prep honesty only) |
| **Acceptance** | Checklist: green CI SHA = Railway runtime SHA; Lite default; known issues listed; Android + iOS rows filled. |
| **Test layer** | Ops + CI + human |

### P3-3 — Normal DM monetization (after closed alpha)

| Field | Value |
|-------|--------|
| **Current state** | Lite free + Normal paid narration contract exists; production billing smoke **NOT TESTED**. |
| **Missing player experience** | Paying for Normal narration is trustworthy and unchanged for Lite. |
| **Dependencies** | P3-2 closed alpha; **no** Sprint 37.4 settlement without approval |
| **Size** | M |
| **Acceptance** | Documented Normal path on known-good build; Lite remains free; no parallel billing engine. |
| **Test layer** | Billing contract tests + human smoke |

---

## Explicit non-goals for nightly agents

- GEN-1 / `CampaignBlueprint`
- Second action engine or memory store
- Automatic merge to `main` or production deploy
- Billing settlement 37.4
- Further Open Intent **rooms** / new locations / new systems for coverage
- Rewriting dirty `docs/pr-screenshots/**` from local Windows locks
- Busywork doc rewrites that do not remove contradictions or update living truth — **exception:** owner-requested hygiene / truth-map alignment (this backlog + STATE + REPO_STATUS)

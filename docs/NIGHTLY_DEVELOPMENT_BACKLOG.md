# Nightly development backlog — Doupě Draka

**Purpose:** Long-lived, player-value backlog for autonomous nightly agents.  
**Authority:** Verified against code + docs on 2026-12-05. Stale sprint docs are historical only.  
**Do not** re-list shipped systems as work. Update this file when reality changes.

**Baseline tip (main):** `e78e381`  
**Last fully green CI:** run **#326** @ `677a644` (all jobs success; Phase 3 UI complete)  
**Nightly branch:** `agent/nightly-development`  
**Orchestration:** CI-event on `agent/nightly-development` (no daily schedule)  
**Visual target (P4):** `design/visual-reference/play-screen-fantasy-target.jpg`  
**Canonical agent prompt:** `docs/NIGHTLY_AGENT_PROMPT.md` + `.cursor/agents/nightly-game-dev.md`

### Active product order (nightly)

1. ~~Open Intent Phase 3 — NPC / relationships (P1-2)~~ **DONE** (#326 @ `677a644`)  
2. World continuity (Mara → river ScenePackage) — **shipping; await tip CI**  
3. Combat ↔ exploration continuity (P1-4)  
4. Fantasy Mini App visual system (P2 visual + reference art)  
5. Alpha 1.0 (P3)

Ops honesty (green tip CI, Railway `main`-only) remains a **gate**, not a substitute for product work.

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
| combat_tactics enrichment on settings/list | `d660330` (#318 green) |
| Lite offline + Normal billing contract | `economy.py`, narrator billing tests |
| Uncanny Dodge reaction path | engine `_resolve_uncanny_dodge_reaction` + combat chips (REPO_STATUS gap claim is stale) |

Deferred by policy (not nightly scope): GEN-1 seed campaigns, Sprint 37.4 `billing_settlement`, Pro narrator tier.

---

## P0 — Integrita celé hry

### P0-1 — Green tip CI as the honesty bar

| Field | Value |
|-------|--------|
| **Current state** | #318 green @ `d660330`. Tip `e78e381` (playtest-7 screenshot path guard) CI #319 not assumed green at writing. |
| **Missing player experience** | Confidence that what is on `main` is playable without silent E2E breakage. |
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
| **Current state** | Mid-adventure reload E2E exists; journal + character persist. Physical Telegram resume unverified. |
| **Missing player experience** | Close Mini App mid-scene, reopen, continue same quest/combat/scene without API helpers. |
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
| **Current state** | **Shipping** — river `description_facts` + ScenePackage `campaign_recall.summary` + Scene Context merge; tests local PASS; await tip CI. |
| **Missing player experience** | Further NPC cross-location callbacks (Caldus/Nib) beyond this Mara→river chain. |
| **Dependencies** | P1-2 |
| **Size** | S |
| **Acceptance** | Talk Mara → travel river → ScenePackage/UI show warning → journal/flags persist after reload; no parallel memory store. |
| **Test layer** | `tests/test_world_continuity_mara_river.py` + Mara EN E2E river asserts + Vitest scene context |

### P1-3 — Location-scoped Open Intent beyond Whispering Cellar (one room at a time)

| Field | Value |
|-------|--------|
| **Current state** | Roadmap forbids Phase 2 locations until Phase 2 skills land; Cellar is the only vertical free-text slice. |
| **Missing player experience** | Same quality of free-text agency in the next story-critical room (e.g. Sunken Corridor or Market object). |
| **Dependencies** | P1-1 |
| **Size** | M per location |
| **Acceptance** | 4–5 distinct player intents → distinct engine outcomes or concrete clarifications; screenshots under Playwright output (not dirty PR PNGs unless CI). |
| **Test layer** | Unit + Mini App playpass |

### P1-4 — Combat ↔ exploration continuity

| Field | Value |
|-------|--------|
| **Current state** | Combat deck strong; enter/exit combat from exploration works; distance/tactics strip recently hardened. |
| **Missing player experience** | Flee/fail, re-engage, and post-combat scene chips feel like one world, not a mode switch that forgets context. |
| **Dependencies** | P0 ScenePackage persistence |
| **Size** | M |
| **Acceptance** | Documented play path: explore → combat → flee/win → scene context + quest chips still correct after reload. |
| **Test layer** | Combat + chapter E2E |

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

## P2 — Vizuální kvalita

### P2-1 — Scene hierarchy readability (320–430 px)

| Field | Value |
|-------|--------|
| **Current state** | Scene context card, combat V2, character V2 exist; visual E2E suite green on #318. |
| **Missing player experience** | Instant read of place, goal, HP/risk without hunting under More. |
| **Dependencies** | Design reference in `design/direction.md` / fantasy refs — do not invent a second design system |
| **Size** | M |
| **Acceptance** | Responsive E2E + screenshots at 320/375/430; no layout overflow; Playwright only — Telegram WebView still manual. |
| **Test layer** | E2E visual/responsive |

### P2-2 — Location illustration quality (existing assets first)

| Field | Value |
|-------|--------|
| **Current state** | Some location art; not a full illustrated chapter. |
| **Missing player experience** | Each major Chapter One node feels like a place, not a text wall. |
| **Dependencies** | Art pipeline / assets — agent must not hallucinate binary assets |
| **Size** | L (content) |
| **Acceptance** | Nodes with art show consistently; missing art has intentional fallback; no broken image UI. |
| **Test layer** | Visual smoke + manual review |

### P2-3 — Physical Telegram WebView playtest protocol execution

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
| **Current state** | Engine can complete chapter; full UI-only Bell Warden path historically flaky / helper-assisted. |
| **Missing player experience** | Finish the adventure as a player: decisions matter, ending visible, reload mid-run safe. |
| **Dependencies** | P1 Open Intent slices + P0 integrity + green CI |
| **Size** | L |
| **Acceptance** | Logged playtest: create → chapter end → consequences; no `__e2e` / engine teleport; fun/clarity notes. |
| **Test layer** | Extended E2E where honest + human playtest |

### P3-2 — Closed alpha readiness pack

| Field | Value |
|-------|--------|
| **Current state** | Closed beta docs exist; Railway SHA unverified; device QA open. |
| **Missing player experience** | Invite 10–15 players on Lite with known-good build. |
| **Dependencies** | P3-1, Railway SHA confirm (ops), WebView PASS |
| **Size** | M (ops + docs) |
| **Acceptance** | Checklist: green CI SHA = Railway runtime SHA; Lite default; onboarding guide current; known issues listed. |
| **Test layer** | Ops + CI + human |

---

## Explicit non-goals for nightly agents

- GEN-1 / `CampaignBlueprint`
- Second action engine or memory store
- Automatic merge to `main` or production deploy
- Billing settlement 37.4
- Rewriting dirty `docs/pr-screenshots/**` from local Windows locks
- “Documentation-only” nights with no player-facing delta

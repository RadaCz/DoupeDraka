# Nightly development backlog — Doupě Draka

**Purpose:** Long-lived, player-value backlog for autonomous nightly agents.  
**Authority:** Verified against code + docs on 2026-12-05. Stale sprint docs are historical only.  
**Do not** re-list shipped systems as work. Update this file when reality changes.

**Baseline tip (main):** `e78e381`  
**Last fully green CI:** run [#47622956199](https://github.com/RadaCz/DoupeDraka/actions/runs/47622956199) @ `239ea4d` (all jobs success)  
**Nightly branch:** `agent/nightly-development`  
**Orchestration:** CI-event on `agent/nightly-development` (no daily schedule). One active run; SUCCESS tip → one task → push → stop; FAILURE → fix only (≤2 repairs).  
**Visual target (P4):** `design/visual-reference/play-screen-fantasy-target.jpg`  
**Canonical agent prompt:** `docs/NIGHTLY_AGENT_PROMPT.md` + `.cursor/agents/nightly-game-dev.md`

### Active product order (nightly) — canonical

1. ~~Combat ↔ exploration continuity (P1-4)~~ **DONE** — CI **#329** @ `f59ff29`  
2. NPC relationships + cross-location world continuity (Caldus / Nib / Mara) — Bandit help/refuse **playable aftermath shipping** (mark DONE after tip CI green)  
3. Location-scoped Open Intent in remaining important rooms  
4. Fantasy Mini App visual system (plan → vertical UI slices; not project-end only)  
5. Alpha 1.0 — full chapter without API shortcuts  
6. Closed alpha playtest → Normal DM monetization (Lite free unchanged)

**DONE (do not reopen without proven regression):** Cellar M1.3; Bandit Camp Phase 2; Mara Phase 3 (#326); Mara → River continuity (#327); Combat ↔ exploration continuity (#329); Bandit mercy→Nib/Caldus dialogue echo (`239ea4d`).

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
| **Current state** | **DONE** — CI **#327** @ `0e54461`. River ScenePackage/UI recalls Mara's warning via existing quest_flags + campaign_facts. |
| **Missing player experience** | Further NPC cross-location callbacks (Caldus/Nib) beyond this Mara→river chain — see P1-2c. |
| **Dependencies** | — |
| **Size** | S |
| **Acceptance** | Talk Mara → travel river → ScenePackage/UI show warning → journal/flags persist after reload; no parallel memory store. **Met.** |
| **Test layer** | `tests/test_world_continuity_mara_river.py` + Mara EN E2E river asserts + Vitest scene context |

### P1-2c — NPC relationships + cross-location continuity (Caldus / Nib / Mara)

| Field | Value |
|-------|--------|
| **Current state** | Mara→river **DONE**. Dialogue echo @ `239ea4d` **DONE**. **Playable aftermath shipping:** help → Market fence tip → green-hand lore; refuse → camp alert + scrap IOU → Market hush gold. |
| **Missing player experience** | Further Caldus/Nib chains (e.g. altar respect felt at Market; ledger hush echoed at Shrine beyond chips). Mark this slice DONE only after tip CI green. |
| **Dependencies** | P1-4 **DONE** |
| **Size** | M per NPC chain |
| **Acceptance** | Both help and refuse yield usable later interactions (not dialogue-only); Scene Context + journal + reload; Mini App UI playpass both branches; clarification without mutation. **Local met; CI pending.** |
| **Test layer** | `tests/test_bandit_moral_aftermath_branches.py` + `bandit-moral-aftermath-ui-playpass.spec.ts` (regression) + screenshots `docs/pr-screenshots/bandit-moral-aftermath/` |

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
| **Current state** | Target art at `design/visual-reference/play-screen-fantasy-target.jpg` + scattered V2 screens; **no** single token/CSS contract yet. |
| **Missing player experience** | One readable visual language for Play / Combat / Character on mobile widths. |
| **Dependencies** | Prefer after P1-4 (**DONE**) + at least one extra NPC continuity slice (in flight) so art is not painted on a broken loop |
| **Size** | S (plan doc + CSS variable map) then M slices |
| **Acceptance** | Short plan naming: (1) atmosphere wash / parchment panels vs chrome chrome, (2) display + body type pairing, (3) HP/risk hierarchy, (4) first Play-screen slice scope at 375px; no second design system. |
| **Concrete next visual slice (after P1-2c CI green)** | Play Scene Context card: match fantasy reference hierarchy (place → threat → objective) with CSS variables only; screenshots 320/375/430 via existing visual E2E. |
| **Test layer** | Doc + follow-up visual E2E per slice |

### P2-1 — Play screen hierarchy (320–430 px) vs fantasy target

| Field | Value |
|-------|--------|
| **Current state** | Scene context card, combat V2, character V2 exist; visual E2E suite green on #318. |
| **Missing player experience** | Instant read of place, goal, HP/risk matching fantasy reference hierarchy. |
| **Dependencies** | P2-0 plan |
| **Size** | M |
| **Acceptance** | Responsive E2E + screenshots at 320/375/430; no layout overflow; Playwright only — Telegram WebView still manual. |
| **Test layer** | E2E visual/responsive |

### P2-2 — Combat / Character screen visual slices

| Field | Value |
|-------|--------|
| **Current state** | Combat deck and character sheet functional; not yet restyled to fantasy target as one system. |
| **Missing player experience** | Combat and sheet feel like the same fantasy product as Play. |
| **Dependencies** | P2-0 / P2-1 |
| **Size** | M each |
| **Acceptance** | One vertical visual slice per screen with before/after Playwright shots; no gameplay regression. |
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
- Rewriting dirty `docs/pr-screenshots/**` from local Windows locks
- “Documentation-only” nights with no player-facing delta

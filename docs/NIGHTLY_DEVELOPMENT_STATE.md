# Nightly development state

Living handoff. **Update after every completed nightly task** (only when acceptance + matching CI are true).

## Snapshot (owner-readable)

| Field | Value |
|-------|--------|
| **Last verified green commit** | **GREEN** @ `9756f7a` ([#47766588064](https://github.com/RadaCz/DoupeDraka/actions/runs/47766588064), run 533). `main` is `3f02acc` (one authorized fast-forward to the Aid tip). No further merge. No Railway deploy. Hybrid combat stays **evaluate-only; do not implement** |
| **Last green CI run (nightly tip)** | **GREEN** @ `9756f7a` ([#47766588064](https://github.com/RadaCz/DoupeDraka/actions/runs/47766588064)). The pack-enchant commit after it is not green until that commit's own CI finishes |
| **Branch tip (pushed)** | `9756f7a` was the verified tip on `agent/nightly-development`. This commit is the pack enchant and awaits CI. Not a release. Not on `main` |
| **Active development branch** | `agent/nightly-development` |
| **Last completed nightly task** | Runtime spells and conditions load from the pinned 5e-bits 2014 dump (`9d4894f`). One shared spell beat (`41c6f9c`, `9756f7a`). CI green on `9756f7a` |
| **Current in-progress task** | Pack card enchants a worn mundane weapon when the existing imbue resolver would accept it. Sanctuary stays unstaged |
| **Orchestration** | **Sole lead for coding agents = the six-item chapter order** in `design/chapter-1-requirements.md`. **Single-writer:** § Single-writer limit. **Invite ops** = human WebView + Railway SHA (final gate before invites only). |
| **Visual reference** | `design/visual-reference/play-screen-fantasy-target.jpg` |
| **Doc truth map** | `docs/DOC_TRUTH_MAP.md` (+ [`HISTORY_INDEX.md`](HISTORY_INDEX.md) chronology spine) |

## Cycle since `3bf4823` (2026-12-06 night)

- `4c11ecb` — docs only: recorded green `3bf4823` released to `main`. No product change.
- `6686b70` — engine: prone attack rolls depend on distance (advantage within 5 feet, disadvantage beyond; the prone creature still has disadvantage on its own attacks). Frightened attack disadvantage applies only while the fear source is in sight. Sacred Flame no longer doubles against every undead; Shadow carries radiant vulnerability on the monster template. Level-1 rogue Hide stays a bonus action (homebrew; SRD Hide is an action until Cunning Action) — noted in `tests/test_srd_condition_attack_rules.py`. CI [#47712158621](https://github.com/RadaCz/DoupeDraka/actions/runs/47712158621) was in progress at this note.
- Already done — do not reopen: Destroy Undead (`210b731`), cleric level-two spells (`1952d22`), Nib potion and gear sell-back (`8f71ff4`, `79cf84c`).
- Hybrid combat: **evaluate-only**. Owner cancelled implementation. Do not build hybrid UI or a second combat engine.
- Single-writer limit is unchanged (section below).
- UI queue from that night is closed on the branch: corridor crack chips `44b456b`, vault situation overlap `e5d88b7`, enemy plate “final painted art pending” `4c7ee21`. Do not reopen them without a regression. CI on those two tips was still running when this line was written.
- `788af17` failed e2e regression only ([#47752324023](https://github.com/RadaCz/DoupeDraka/actions/runs/47752324023)). Phases 1–31 passed. `rogue-unarmed-strike` then failed on reload: the home screen offered two Continue adventure buttons (the unfinished-turn card and the primary resume), and the strict locator matched both. Light was not reached. `2f45006` is green. The resume click now uses the primary continue button. Sheathe and spell checks are unchanged. `10edce7` is green. The scene prompts for "give potion", "take gold", and "leave the offering" now reach the existing choices. A potion is spent, the altar gold is pocketed or left, and reload keeps the mercy (`c3f37ed`). That run was still in progress when this note was written; no job had failed. Spare the Dying now names its result. At 0 HP the beat says she is stable and gains no hit points. While she is standing, Nia casts it in the cellar and the beat says nothing changes. A normal defeat still wakes her at 1 HP, so the 0 HP cast is the engine path (`d711848`). `c3f37ed` and `d711848` were still running when this note was written; no job had failed. Staying at 0 HP after a defeat is a larger rules change, so it was not started. "Put away the shortsword" and "holster the shortsword" now sheathe. Tess puts the blade away, and reload keeps her hands empty (`320bd25`). That run was still in progress when this note was written; no job had failed. Aid now names its bolster on the turn outcome: +5 max HP. A second cast, while a slot remains, says it is already bolstering her and spends nothing.
- Next coding lead: the craft loop a dedicated rogue can finish is five whites into one green, then that green plus the first shadow's spark residue on a weapon she already wears. Five greens for a catalog weapon stay scarce. No encounter drops a green shard. Later shadows add nothing. Reed's Mini App path gathers the market handaxe and the crypt spear, fails the relic check so the shadow rises at level 1, kills it, dismantles five spares, fuses one green, and imbues the worn shortsword. Reload keeps Magic Weapon. The character sheet shows Attack bonus +1. The combat attack line shows the d20 modifier, and a swing with Magic Weapon adds weapon +1. Reed short-rests, then the crypt skeleton fight shows that weapon +1. She can still lose the fight. Reload keeps the enchantment. Saying "attack the shadow" is still a level-2 gate. The Echo shard stays a different item. Sanctuary stays unmodeled: the conditions extract has no sanctuary id, and the extract gate fails closed. Do not grow the allowlist for it. `5548918` and `4490032` are green, including e2e visual ([#47741207563](https://github.com/RadaCz/DoupeDraka/actions/runs/47741207563), [#47741802581](https://github.com/RadaCz/DoupeDraka/actions/runs/47741802581)). `1caae20` failed e2e visual only; the other jobs on that run passed. The job log is not public, that commit does not change a screenshot, and the next two tips' visual jobs passed, so that failure is an unreproduced flake. A cleric can leave Healing Word off the prepared list and take Inflict Wounds instead. Nessa does that in the creation UI, casts it in the cellar fight, and reload keeps the spell. `4552557` is green ([#47744166648](https://github.com/RadaCz/DoupeDraka/actions/runs/47744166648)). An elf wizard can leave Burning Hands off the spellbook and take Sleep. Maren casts it in the cellar, and the turn outcome names the slumber. Reload keeps Sleep. `8eef8d4` is green. A cleric's Bless now names its attack bonus on the turn outcome. Sera casts it in the cellar and reload keeps the concentration (`468298c`). That run was still in progress when this note was written; no job had failed. A default elf wizard's Mage Armor now names the new AC on the turn outcome. Eland casts it in the cellar and reload keeps the ward (`c153d48`). `468298c` (Bless) is green. `c153d48` and `c11bffa` were still running when this note was written; no job had failed. A rogue can sheathe the worn shortsword. Pell's hands stay empty through reload, and the spare dagger is not drawn until she readies a weapon. Wren does the same from the pack card: Sheathe weapon, and the Equipped tag stays off after reload (`7eaf0c2`). That run was still in progress when this note was written. `c153d48` and `c11bffa` failed e2e regression only. The job log is not public. A local regression suite passed, including those specs, so that failure is unreproduced. A sheathed swing used to read as "your weapon." Kitt sheathes the shortsword, and the cellar attack names the unarmed strike. Reload keeps her hands empty (`84e72c2`). `7eaf0c2` (pack sheathe) is green. `84e72c2` failed e2e regression in about forty seconds, on the opening phase, while critical and extended passed. The job log is not public, and a local regression suite had already passed that phase, so the failure is unreproduced. Cure Wounds and Healing Word now name the healing on the turn outcome. Bryn takes a cellar hit, casts Cure Wounds, and reload keeps the spent slot (`2f45006`). That run was still in progress when this note was written; regression had already outlasted the forty-second opening failure on `84e72c2`, and no job had failed. `84e72c2` remains a failed e2e regression only. Light and Mage Hand now name their advantage on the turn outcome. Wynn casts Light in the cellar, and reload keeps the Perception advantage. `af2f84e`, `eb8fcb5`, `bc4851e`, `446bd52`, `264f4d0`, `64ccee4`, `63e3475`, and `6d6206b` are green. `8ce5663`, `daf4a22`, and `1f57519` are green. `3e4d785` failed e2e critical and extended; `183c59a` passed those jobs and failed e2e regression on the old Second Wind heal.
- Owner integrated pass: [`design/chapter-1-integrated-pass.md`](../design/chapter-1-integrated-pass.md) with [`design/chapter-1-requirements.md`](../design/chapter-1-requirements.md). `main` is the Aid tip `3f02acc`. No further automatic merge. Spell-modeling commits stay stopped. Active order is the six-item chapter list: inventory crafting, the chapter journey, distinct play styles, consequences on the existing chapter, combat, then visual identity.
- Pack enchant: the worn mundane weapon offers Imbue magic weapon only with one green shard and one spark residue, out of combat, and only when that weapon is not green-crafted and not already enchanted. The button sends `imbue the … with magic weapon`. It does not mark the weapon enchanted before the engine answers. Reed's Mini App path uses that card. CI on this commit is not claimed green.
- Fortnight queue: `docs/NIGHTLY_DEVELOPMENT_LOG.md` section “Prioritized product backlog (next fortnight)”. Journey tip when that queue was written: `5532065`. Bell Warden was not committed.

## Single-writer limit (owner 2026-12-06)

Standing rule for every agent on this repo. Owner trigger: “Sasaž limity, jaksi” — set limits on agent behavior.

Only one worker may edit or commit on branch `agent/nightly-development` at a time. Any other agent must stop and report rather than touch the same files. No agent may start a new parallel stream without the owner explicitly asking.

## Chapter One as the chapter template (owner 2026-12-06)

Standing design principle. Chapter One is the template: structure, rhythm, and scene types. Later chapters are generated by filling that same skeleton with different variables — location, motive, antagonist — rather than inventing a new way the chapter works.

Standing design principles beside that template (owner 2026-12-06):

1. **Vertical slice before horizontal layers.** Build one complete path from start to finish before widening the menu of options.
2. **Authoritative engine as the single source of truth.** The UI never decides what happened. It only displays it.
3. **Every commit must be playable.** No broken state on the branch, even for work in progress.
4. **Data first, then functions.** The UI only reads the engine. Runtime spells, conditions, equipment, races, classes, monsters, and magic items come from the pinned 5e-bits 2014 dump at `data/srd/5e-bits-2014/` (upstream `7a36b5c14508eec72b9acfc804a485fed403cff6`, `/api/2014` only, CC-BY-4.0). `data/srd/srd51_*.json` stays reference and CI vocabulary, including the conditions vocabulary lock. It is not the runtime source for those domains. Do not add another extract or use `/api/2024`.

### Owner product decisions (2026-12-06) — active development mandate

Strategic review is now the **ordering** for autonomous nightly work. WebView/Railway SHA remain the **final gate before closed invites** — they must **not** block the next coding tasks.

**Active development priorities (in order):** [`design/chapter-1-requirements.md`](../design/chapter-1-requirements.md). The complete first chapter, start to finish, is the MVP. These six items build that chapter. They replace the older Bandit-echo / four-class / spell-catalog / Nib / inventory-verb queue. Shipped pieces of that older queue stay shipped. Do not reopen them without a regression.

1. **Finish inventory crafting interactions.** Dismantle, fuse five whites, and imbue a worn mundane weapon from the pack when the engine would accept it.
2. **Integrate crafting into the complete Chapter One journey.**
3. **Prove genuinely different class and play styles.**
4. **Deepen consequences and Open Intent on the existing chapter.** No new rooms.
5. **Finish the combat experience.** Not a second combat engine. Hybrid combat stays evaluate-only.
6. **Finish visual identity.** Fantasy play screen, not new locations.

**Then (after the six items, human gate):** owner WebView/Railway confirm → Lite invites → Normal monetization. Visual identity is item 6 of the chapter order, not a reason to open new rooms.

**Freeze clarification:** “Freeze new systems” still applies to **room sprawl**, new locations, further Open Intent modules, GEN-1, parallel engines, and other non-goals below. It **no longer** steers agents away from finishing MVP **class / spell / economy / inventory** playability on the existing Chapter One path.

**Still forbidden (unchanged — do not lift in docs as “now allowed”):**

- New locations / new Open Intent room modules
- GEN-1 / CampaignBlueprint
- Parallel OpenActionEngine / second memory layer
- Heroes3 / hybrid combat as a **second engine or UI implementation** (owner cancelled implementation — **evaluate-only; do not implement**. CANONICAL §6 @ `cf84805`)
- Billing settlement 37.4 without explicit owner approval
- Auto-merge to `main` / production deploy from agent runs
- Weakening Lite free or the Normal billing contract

**RC context (unchanged):** PR #52 merged to **`main` as `ba247ab`** (Play world-stage + E2E migration). Agent work remains on `agent/nightly-development` only (no auto-deploy).

### What a player can do now (Mini App, CI-verified)

1. Create a hero → Whispering Cellar free-text (Stage A) with **painted** scene plate (`whispering-cellar.webp`, ≥140px typical / ≥100px short) — other locations still SVG fallback.
2. Mara → Caldus → altar respect → Market Nib + pilgrim favor → vault unlock (Stage B).
3. Bandit refuse → ledger → vault descent → Bell Warden → chapter complete → reload → tell Caldus (Stage C).
4. On Overview at 0 HP: clear setback banner + Continue to revive (not “chapter over”).
5. Free text CS/EN on supported intents; engine owns outcomes; Lite free.
6. Caldus’s Warden report + Scene Context echo altar / bandit / captive / ledger-hush path (CI green @ `7b24bb9`).
7. Mara corridor coda after chapter complete — Warden/waterway/captive path (CI green @ `99beb52`).
8. Captive fate readable before the Pit (atmosphere + ScenePackage) — CI green @ `f8d0c3b`.
9. Nib post-chapter talk/Scene Context echoes ledger hush/discount + captive/bandit path — stacking (prisoner ≠ bandit axes) CI green @ `d153c94`.
10. Bandit Camp after chapter complete still echoes help/refuse + ledger trail — CI green @ `2baae73` (still in `d153c94`).
11. Vault free vs abandon changes Pit Scene Context in Mini App UI; reload keeps consequence — CI green @ `d153c94`.
12. Level-1 rogue can attack and still Hide before the enemy acts; the combat deck keeps Hide enabled. CI green @ `ed46804`.

**Owner hybrid status (2026-12-06):** Heroes3 / hybrid combat is **evaluate-only** (CANONICAL §6 @ `cf84805`). Owner cancelled implementation. Do not build hybrid UI or a second combat engine.

### Verification honesty

| Layer | Status |
|-------|--------|
| **`origin/main` HEAD** | `3f02acc` — one authorized fast-forward to the Aid tip. No further automatic merge. Older `ba247ab` / `3bf4823` rows are history |
| **Nightly verified green @ `9756f7a`** | **GREEN** — [#47766588064](https://github.com/RadaCz/DoupeDraka/actions/runs/47766588064) run 533. Not a Railway deploy |
| Nightly tip CI @ `ba247ab` | **GREEN** — [#47679758860](https://github.com/RadaCz/DoupeDraka/actions/runs/47679758860) |
| Nightly product tip CI @ `2baae73` | **GREEN** — [#47685282797](https://github.com/RadaCz/DoupeDraka/actions/runs/47685282797) |
| Cellar painted plate screenshots | `docs/pr-screenshots/play-composition/` (refreshed) + provenance `design/location-art/` |
| Physical Telegram WebView | **NOT TESTED** — invite ops gate, not next coding task |
| Railway runtime SHA | **NOT VERIFIED** — this release did not deploy. Before invites, confirm runtime SHA equals `main` `3f02acc` |
| Closed human playtest | Invites **CONDITIONAL** on WebView + Railway SHA (after playability mandate progress) |

## Canonical product order

**Coding agents — sole lead:** the six-item chapter order above (crafting interactions, then the chapter journey, play styles, consequences, combat, visual identity). Reuse engine/director. No room sprawl.  
**Humans — sole lead before invites:** Android + iOS Telegram WebView smoke + Railway runtime SHA confirm (`CLOSED_ALPHA_PLAYTEST_NOTES.md`, `TELEGRAM_PHONE_QA.md`).  
**Then:** closed invites (Lite free) → Normal DM monetization. Open Intent rooms **STOPPED** for new modules. Detail: [`NIGHTLY_DEVELOPMENT_BACKLOG.md`](NIGHTLY_DEVELOPMENT_BACKLOG.md), [`DOC_TRUTH_MAP.md`](DOC_TRUTH_MAP.md).

## Playtest-readiness gate (owner 2026-12-06)

Honest friends-play spine vs invite-only human gates. Detail: [`FRIENDS_PLAYTEST_GUIDE.md`](FRIENDS_PLAYTEST_GUIDE.md), [`CLOSED_ALPHA_PLAYTEST_NOTES.md`](CLOSED_ALPHA_PLAYTEST_NOTES.md), [`CORE_LOOP.md`](CORE_LOOP.md).

| Area | Verdict | Notes |
|------|---------|--------|
| Chapter One spine (create → Cellar → Mara/Market → vault → Bandit → Bell Warden → Caldus / reload) | **SOLID** | Stages A–C shipped; engine-owned outcomes; CI regressions on boss + echoes |
| Core loop (chip/free text → engine → Action Outcome → save) | **SOLID** | `CORE_LOOP.md` REFINE verdict; no parallel action engine |
| MVP four classes @ L1 (human defaults) | **SOLID** | Balance @ owner session: Fighter **AC 18** (was 19), Wizard **10 HP** (was 8), **Fire Bolt** in default cantrips; `tests/test_mvp_chapter_one_class_balance.py` |
| Lite free + narration billing contract | **SOLID** | Unchanged; prod action limit **30/min** (E2E elevated) |
| Privacy + data deletion | **SOLID** | `6df6aae` — Settings + API |
| In-app playtest feedback | **SOLID** | `bf8e8d4` + rate limit **10/min** (`PLAYTEST_FEEDBACK_RATE_LIMIT`) |
| Funnel telemetry / admin funnel | **SOLID** | `4466ea8` — not required for first friends slice |
| Nib sell-back / bows / combat class powers strip | **SOLID** | `79cf84c` + contract tests `6c14ba2` |
| Chapter order item 1 (inventory crafting) | **IN PROGRESS** | Dismantle and five-white fuse are on the pack. This commit adds the worn-weapon enchant button. Five-green catalog craft stays scarce |
| Error boundary / crash recovery UX | **SOLID** | `e8f3b19` — `AppErrorBoundary` + reload; WebView still human-gated |
| First-session onboarding / tutorial | **PARTIAL** | `5c11af2` creation→cellar flow + tests; combat tutorial chips (#6) still thin |
| Location painted plates (beyond cellar) | **NEEDS WORK** | SVG fallback OK; art commission blocked |
| Physical Telegram WebView (Android + iOS) | **NEEDS WORK (human)** | Invite gate — does not block merge |
| Railway runtime SHA = merge tip | **NEEDS WORK (human)** | Invite gate — does not block merge |
| Friends-ready claim | **CONDITIONAL** | Core spine coherent; invites after WebView + Railway SHA + facilitator checklist |

### MVP L1 balance numbers (2026-12-06, engine defaults)

| Class | HP (before → after) | AC (before → after) | Other |
|-------|---------------------|---------------------|--------|
| Fighter | 12 → 12 | 19 → **18** | Default fighting style **Dueling** (not Defense) |
| Rogue | 10 → 10 | 14 → 14 | Scout kit unchanged |
| Cleric | 10 → 10 | 18 → 18 | Sacred Flame defaults preserved |
| Wizard | 8 → **10** | 12 → 12 | `+2` via `MVP_CHAPTER_ONE_L1_HP_BONUS`; cantrips **Fire Bolt**, Mage Hand, Light |

## Known blockers

| Blocker | Impact | Owner |
|---------|--------|-------|
| Physical Telegram WebView **NOT TESTED** | Cannot claim device-ready closed alpha / send invites | Human (invite ops) |
| Railway runtime SHA unverified | Confirm build players receive matches intended deploy SHA | Human (invite ops) |

## Architecture assessment (2026-12-06 call)

Strategic review of **test layers and structural honesty** — conclusions + reasoning (backend strength, frontend/E2E adequacy, contract gates, castable-spell UI split, GEN-1 deferral). Full text: [`ARCHITECTURE_ASSESSMENT.md`](ARCHITECTURE_ASSESSMENT.md).

**Snapshot:** Backend strongest (HTTP + DB reload tests). Frontend/E2E adequate; tip @ `0de9cf7`+ includes market sell API reload + `CombatActionDeck` cast-string tests; residual gap = Tools/Character cast → `onCastAction` integration. Playwright market sell uses API poll + reload. Contract gates useful but duplicate-maintained specs. **GEN-1:** wait for green merge + class balance.

**CI hygiene:** HTTP rate-limit inventory gate — `app/rate_limit_policy.py` + `tests/test_rate_limit_route_gate.py` (blocks incomplete rate-limit slices).

## Friends-play blind spots (tracked — 2026-12-06 hygiene audit)

**Decision log:** [`DECISIONS.md`](../DECISIONS.md) **D43** (playability vs freeze; WebView invite-only). NFT/shard deferred vision below. Run log: append [`NIGHTLY_DEVELOPMENT_LOG.md`](NIGHTLY_DEVELOPMENT_LOG.md).

**Assigned elsewhere (track only in this doc pass — do not re-implement here):** crash handling / `ErrorBoundary` + recovery UX · brand-new onboarding · broken tutorial flows · living-doc contradiction sweep. **Privacy + data deletion** shipped @ `6df6aae` (rows 4–5). That is code on `main`, not a Railway deploy.

### Urgent before friends play (tracked)

| # | Item | Owner / ship surface | Status |
|---|------|----------------------|--------|
| 1 | Crash handling / unhandled Mini App errors + recovery UX | **Code** — global error boundary, user-visible retry, no silent white screen | **Shipped** @ `e8f3b19` |
| 2 | Brand-new player onboarding gaps | **Code** — first-session hints / creation→cellar flow | **Shipped** @ `5c11af2` |
| 3 | Session tracking / mid-session crash-recovery honesty | **Code + docs** — pending turn, reload, journal continuity; align with TELEGRAM N4–N5 | **PARTIAL** @ `e8f3b19` + `baeca9e` E2E mock |
| 4 | Privacy policy (missing) | **Code** — Settings → Privacy & data + `GET /legal/privacy`; **docs** — [`PRIVACY_AND_DATA.md`](PRIVACY_AND_DATA.md) | **Shipped** @ `6df6aae` |
| 5 | Data deletion paths (missing) | **Code** — `DELETE /characters/{id}`, `DELETE /account/game-data`; Settings confirm UI | **Shipped** @ `6df6aae` |
| 6 | Broken tutorial flows | **Code** — combat/first-fight guidance chips per product audit | Open — first-fight guidance still thin |
| 7 | Playtest guide sync (`FRIENDS_PLAYTEST_GUIDE`, `CLOSED_ALPHA_PLAYTEST_NOTES`, `TELEGRAM_PHONE_QA`) with tip + mandate | **Docs** | **Done** @ `62bd2cd` (`ba247ab`, playability order) |
| 8 | Living-doc contradictions (STATE vs REPO_STATUS vs BACKLOG vs AGENTS; freeze vs playability) | **Docs** — D43 + DOC_TRUTH_MAP stale-pointer note | **Done** @ `62bd2cd` |
| 9 | Invite SHA truth vs REPO_STATUS (stale RED `b3ba284` vs green `main`) | **Docs** — friends guide + CLOSED_ALPHA | **Done** @ `62bd2cd` |
| 10 | Telegram kill/reopen + SSE mid-stream recovery | **PARTIAL** — `e2e/telegram-webview-resume.spec.ts` + TELEGRAM N3–N6 phone steps; physical WebView still **NOT TESTED** | Open (human) |
| 11 | Production action rate-limit honesty (**30/min** vs E2E **2000/min**) | **Docs** (+ optional prod tune) — warn facilitators; see `app/settings.py` `action_rate_limit` | Noted in friends guide |
| 12 | CS-first friends: EN journal mechanic-line leak risk | **Docs** — invite blurb honesty; optional **code** localization pass later | Noted in friends guide |
| 13 | First-session length honesty (**45–90 min** slice vs **~2 h** Ch1; **~25 s**/turn Lite) | **Docs** — CLOSED_ALPHA + friends guide | **Done** @ `62bd2cd` |
| 14 | Facilitator screenshots / SHA staleness | **Docs** — trust STATE/REPO_STATUS SHA; `product-reality-check-screenshots/` historical | Noted in friends guide |

**Privacy/deletion:** shipped @ `6df6aae` (Settings → Privacy & data, `GET /legal/privacy`, character and account deletion). Live doc is [`PRIVACY_AND_DATA.md`](PRIVACY_AND_DATA.md). The old “when workers ship” stub is obsolete. Not deployed to Railway by this release.

### Soon-after (queued — not nightly sole lead)

| # | Item |
|---|------|
| 1 | Branch deployment doc sync (Railway/`main`-only vs scattered SHAs in DEPLOYMENT, TELEGRAM, ledger) |
| 2 | Player feedback loops (no structured in-app/report funnel yet) |
| 3 | Playtest telemetry / session funnel (creation → quit) beyond anecdotal notes |
| 4 | Referral attribution (if invite links matter) |

### Later (queued — not nightly sole lead)

| # | Item |
|---|------|
| 1 | Backups / rollback runbook |
| 2 | Server infra gaps |
| 3 | Economy balance / deadlock |
| 4 | Account management (beyond deletion) |
| 5 | Content warnings |
| 6 | Temp-file cleanup (`app/*.pre-ledger*.bak`, `andromity-snapshots`, etc.) |
| 7 | Offline mobile support for playtests |
| 8 | Accessibility (a11y) pass |
| 9 | Darkvision / lighting exploration mechanic |
| 10 | Normal provider / billing smoke on production-like hosting |
| 11 | Hardcore UX edges |
| 12 | `ALPHA_1_DEVELOPMENT_LEDGER.md` SHA refresh |
| 13 | `NIGHTLY_DEVELOPMENT_LOG.md` append discipline |
| 14 | `design/ECONOMY_MODEL_V1.md` pointer sync with STATE NFT/shard deferral |

## Pre-friends wave (owner 2026-12-06) — status

Map assessment @ `7ced714`: **friends-good-enough PARTIAL** — no rebuild; polish `MapScreen` / `chapterOneMap` / `worldMap` only.

| # | Item | Status | SHA / reason |
|---|------|--------|----------------|
| 1 | In-app feedback (Play + Privacy, `POST /playtest/feedback`, GitHub deep-link) | **DONE** @ `bf8e8d4` (CI pending) | — |
| 1b | Map polish (engine `travel_allowed` parity, mobile legibility, current/reachable/visited) | **DONE** @ `0de9cf7` + `1d8fd21` (CI pending) | Verdict: **PARTIAL** friends-good — no rebuild |
| 2 | Location art beyond cellar | **PARTIAL** @ `baeca9e` — audit + Vitest inventory; only cellar WebP; commission [`design/location-art/README.md`](../design/location-art/README.md) + [`LOCATION_ART_BRIEFS.md`](LOCATION_ART_BRIEFS.md); **BLOCKED** on binary art |
| 3 | Telegram WebView session resume | **PARTIAL** @ `baeca9e` — `e2e/telegram-webview-resume.spec.ts` (mock ≠ WebView); [`TELEGRAM_PHONE_QA.md`](TELEGRAM_PHONE_QA.md) N3–N6; devices **BLOCKED** |
| 4 | Railway deploy SHA | **BLOCKED** — no Railway API/credentials in agent shell; operator: compare runtime SHA to green tip per [`REPO_STATUS_CURRENT.md`](REPO_STATUS_CURRENT.md) / CLOSED_ALPHA |
| 5 | High-value tests (market sell API reload, CombatActionDeck cast+busy, market sell E2E+reload) | **DONE** @ `0de9cf7` (local green; CI pending) | `tests/test_market_sell_api_reload.py`, `CombatActionDeck.submit.test.tsx`, `e2e/market-sell-ui.spec.ts` |
| 6 | Quests & Map first-class (`PlayWorldShortcuts` → real `QuestScreen`/`MapScreen`) | **DONE** @ `685fa74`+ (no stub regression; map polish above) | Existing `App.test` / hub E2E |

### Chapter One location art inventory (PlaySceneIllustration)

**Map screen:** `MapScreen` uses emoji nodes from `chapterOneMap.ts` (`mapLocationEmoji`) — not `PlaySceneIllustration` SVG/plates.

| Engine location | `sceneKind` | Painted plate | Fallback UI |
|-----------------|-------------|---------------|-------------|
| The Whispering Cellar | `cellar` | `whispering-cellar.webp` **SHIPPED** | WebP (SVG unused when photo loads) |
| The Sunken Corridor | `river` | — | River SVG silhouette |
| The Underground River | `river` | — | River SVG (shared kind) |
| The Shrine of the Forgotten | `shrine` | — | Shrine SVG |
| The Goblin Market | `market` | — | Market SVG |
| The Bandit Camp | `bandit` | — | Bandit SVG |
| The Vault of Echoes | `crypt` | — | Crypt SVG |
| The Forgotten Crypt | `crypt` | — | Crypt SVG |
| The Bell Warden's Pit | `crypt` | — | Crypt SVG |

**Commission paths (no assets in repo yet):** `sunken-corridor.webp`, `underground-river.webp`, `shrine-forgotten.webp`, `goblin-market.webp`, `bandit-camp.webp`, `vault-of-echoes.webp`, `forgotten-crypt.webp`, `bell-warden-pit.webp` under `frontend/public/locations/`. Style: [`FANTASY_PLAY_VISUAL_SYSTEM.md`](../design/FANTASY_PLAY_VISUAL_SYSTEM.md) + cellar provenance row in `design/location-art/README.md`.

**Vitest contract:** `frontend/src/components/PlaySceneIllustration.test.ts` (`CHAPTER_ONE_PLAY_INVENTORY`).

## Future vision / deferred (not backlog)

**NFT auction items (real-money economy):** A possible later layer where players earn distinctive in-game items (including class-specific drops), list them on an in-game auction, and cash out or spend real money — **explicitly deferred** until engine-owned item value, sinks/sources, and the Chapter One economy (Nib sell-loop, inventory verbs, no pay-to-win) are solid and play-tested. Not a nightly task, not part of the active playability mandate #1–5, and not authorized before owner review of economy integrity and legal/compliance gates.

**Shard ladder / item decomposition & crafting (economy depth):** The reachable Chapter One ladder is spare dismantle, five white shards to one green, and one green plus the first shadow's spark on a weapon the player already wears. The pack offers those three steps when the engine would accept them. The **5 green → 1 mundane catalog item** stays scarce. The blue / NFT rung stays deferred. The equipment record is [`design/equipment-five-layer.md`](../design/equipment-five-layer.md). Echo stays protected. No encounter drops a green shard. Durability, helm/boots/rings, and Nib prices by condition stay design-open. This is not a second inventory.

---

## Playtest-readiness recap (footer — owner 2026-12-06)

Mirror of [Playtest-readiness gate](#playtest-readiness-gate-owner-2026-12-06). **SOLID:** Ch1 spine · core loop · MVP L1 @ `4c4b341` · Lite · privacy `6df6aae` · feedback `bf8e8d4` · crash `e8f3b19` · onboarding `5c11af2` · economy partials · rate limits `8891096`. **NEEDS WORK:** chapter journey after crafting · tutorial chips · art · WebView · Railway SHA. **Friends claim: CONDITIONAL.**
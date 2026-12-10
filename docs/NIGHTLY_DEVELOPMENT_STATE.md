# Nightly development state

Live operational handoff. Vision, scope, and development order: [`design/GDD.md`](../design/GDD.md). This file records the branch tip and what is verified. It does not restate the GDD.

## Snapshot

| Field | Value |
|-------|--------|
| **Mode** | **Complete Player Experience**. Owner binding: begin→end friend journey (not isolated features). Human playtest + WebView parallel. No new rooms. |
| **Branch** | `agent/nightly-development` |
| **Branch tip** | `ae6ca01` — ledger_ref index fix + live HTTP smoke; CI **#735** green all jobs on `ae6ca01f15ef5ff337c6e4e768569de7ce97dff1`. |
| **Design record** | [`design/GDD.md`](../design/GDD.md) — sole product bible; visual Fantasy-vs-direction.md remains owner decision. |
| **`main`** | `7a57620` merge of tip `03c0f93`. Owner merges — agent does not. No Railway deploy. |
| **Last verified green** | `ae6ca01` — CI **#735** success (all jobs including four regression shards, `docker-alembic`, `backend-postgres` + live HTTP). |
| **Local CPE evidence** | `fighter-dueling-finish.spec.ts` green after wounded Second Wind; spine engage settle is in the same tip. Full matrix not re-run. WebView not claimed. |
| **Next product work** | § **Master queue** — item **8** DONE on #735 timing; item **9** DONE on #735 (`backend-postgres` live HTTP). Next: item **10** per queue. |
| **Alembic** | `v007` head (`ix_energy_transactions_ledger_ref` unique index aligned with model) |
| **WebView / Railway** | Physical Telegram WebView **NOT TESTED**. Railway runtime SHA **NOT VERIFIED**. Invite/release checks run in parallel; they do **not** halt product coding. |

## Release-candidate tip handoff

| Build | SHA | Role |
|-------|-----|------|
| Nightly coding tip | this commit | Class-shaped Bandit Camp steel + crypt proficient study; RC docs refreshed |
| Invite / Railway target | `main` @ `7a57620` | Friends play **only** after Railway runtime SHA matches + WebView PASS |
| Prior green nightly (altar chip) | `5c4b0bc` | CI #642 |

**Playtest script + WebView procedure:** [`CLOSED_ALPHA_PLAYTEST_NOTES.md`](CLOSED_ALPHA_PLAYTEST_NOTES.md) (focused questions + W1–W11). Friends blurb: [`FRIENDS_PLAYTEST_GUIDE.md`](FRIENDS_PLAYTEST_GUIDE.md). Device log: [`TELEGRAM_PHONE_QA.md`](TELEGRAM_PHONE_QA.md).

**Exact owner asks before invites:** (1) paste Railway runtime SHA, (2) Android + iOS W1–W11 results, (3) optional art commission for plates 2–9.

## Single-writer limit

Only one worker may edit or commit on `agent/nightly-development` at a time. Any other agent stops and reports. No parallel stream unless the owner asks.

## Operating locks

Standing rules live in [`AGENTS.md`](../AGENTS.md) and in the GDD CPE section: five gates per stage; recurrence check on the second same defect; owner gives ideas, the agent triages; scene → wiring → one test; do not idle for CI between slices; a red CI pauses only that slice (max two repairs).

Do not lower `vault_unlocked` or the Bell Warden level gate (tier 3 / level ≥ 3). Do not stage Sanctuary. Do not merge to `main`. Do not invent a new chapter / consequence / E2E framework — connect what exists.

## Session handoff (agent)

When ending a run, update the snapshot table above and append a dated block per [`docs/agent-skills/context-preservation.md`](agent-skills/context-preservation.md): decisions, open threads, CI runs burned (#721–#724 lineage), next actions. New agents start here + GDD step 0 — not prior chat.

## Master queue (single writer)

**North star (item 30):** Rada can hand the Telegram Mini App to friends and finish Chapter One (primary path minimum) with scene-first Play, visible consequences, and Caldus coda — **release path** = Railway SHA matches tested tip + documented WebView gate (owner merge to `main`, not agent).

**Operating contract:** [`AGENTS.md`](../AGENTS.md) + [`docs/agent-skills/README.md`](agent-skills/README.md) (skills **1–15**, mirrored in [`.cursor/rules/`](../.cursor/rules/)). [`definition-of-done.md`](agent-skills/definition-of-done.md) — every row has **Done when**. [`stability-gate.md`](agent-skills/stability-gate.md) — **items 9+ do not start until item 7 is DONE** (exact-SHA green). While CI is red on tip, only **item 7** repairs (max **two** commits per failure class) plus **item 8** speedup if green.

**Product scope:** [`design/GDD.md`](../design/GDD.md), [`design/chapter-1-requirements.md`](../design/chapter-1-requirements.md). **No new rooms.** Item **27** (human playtest) may run in parallel with **23–26** once item **21** exists; must finish before item **28**. **Prerekvizita před 17:** [`docs/GAME_DESIGN_RECOMMENDATION.md`](GAME_DESIGN_RECOMMENDATION.md) (architektura pro friend slice — bez nové položky ve frontě).

| # | Status | One-line | Done when |
|---|--------|----------|-----------|
| **1** | **DONE** | Agent operating system (skills 1–15) | [`AGENTS.md`](../AGENTS.md) lists 15 contracts; [`docs/agent-skills/README.md`](agent-skills/README.md) index matches; [`.cursor/rules/`](../.cursor/rules/) mirror skills; skills **11–15** on tip (`dfd2e27`). |
| **2** | **DONE** | E2E harness validation + `e2e-dedicated` | `validate-e2e-harness.mjs` + `tests/test_e2e_harness_validation.py` green; dedicated specs run on **`e2e-dedicated`** not ignored smoke (`2803eed`+); `tests/test_e2e_brittle_selector_gate.py` enforces Overview resume helpers. |
| **3** | **DONE** | CI `e2e-deps` warm job | Workflow job **`e2e-deps`** caches npm/Python/Playwright validate step on every push (`7d77eba`). |
| **4** | **DONE** | Scene illustration pointer-events | `.play-scene-illustration` does not intercept clicks; `telegram-webview-resume` / `playtest-4-action-retry` use real retry clicks (`5e70f1f`, `58d1cde`). |
| **5** | **DONE** | Journal log visible on scene-first resume | `resumeAdventureAfterReload` sees `role=log` after reload/pending-turn; local `telegram-webview-resume.spec.ts` **3/3** on tip before push (`92199e4` — `AdventureScreen`, `play.css`, `sharedPlayUI`). |
| **6** | **DONE** | Brittle Overview resume gate | `tests/test_e2e_brittle_selector_gate.py` passes; specs route via `OVERVIEW_RESUME_*` / `resumeAdventureAfterReload` (`149a12f` lineage). |
| **7** | **DONE** | **CI truth — full workflow green on tip** | CI **#730** success on `84a502af5cd32e69d6201f7b0f06828c034e13dd` — all jobs green including `e2e (regression)` phase 50 `telegram-webview-resume`. |
| **8** | **DONE** | CI speedup (wall-clock) | CI **#735** on `ae6ca01`: matrix critical path **~405 s** (bottleneck `e2e (critical journeys)`); vs #730 **1022 s** / #721 **305 s** (§ below). |
| **9** | **DONE** | Structural CI — Mini App API on live server | CI **#735** `backend-postgres` with `DOUPE_LIVE_HTTP=1` + `tests/test_live_http_mini_app.py`. |
| **10** | **IN PROGRESS** | Structural CI — expanded Postgres pytest | `backend-postgres` → **`pytest -q -m "not slow"`** (pushed; CI run # pending on tip). |
| **11** | QUEUED | Structural CI — live HTTP integration | Required job: **uvicorn** + **httpx** critical paths (auth, create, action + SSE until `event: complete`); green run #; SSE only (no WebSocket). |
| **12** | QUEUED | Structural CI — billing on Postgres (37.4) | Owner-approved settlement + `v006` on branch: `test_sprint37_4_billing_settlement` (or successor) in PG job every push; tier/billing contracts green on Postgres. |
| **13** | QUEUED | Structural CI — security & abuse hygiene | Beyond `secret_scan.py`: dependency audit (allowlist) + live-HTTP rate-limit / Telegram init-data abuse tests; green on tip. |
| **14** | QUEUED | E2E infrastructure consolidation | Shared `lib/` layers (`timeouts`, `labels`, `navigation`, `waits`, `pending-turn`, `mobile-layout`); `telegram-webview-resume` + `playtest-4-action-retry` use only shared helpers; README canonical section; brittle gate extended; mega-helpers re-export — no new parallel resume patterns. |
| **15** | QUEUED | Harness / journey closure | Regression + extended green on tip; `telegram-webview-resume` phase within budget; Continue / Map / Quests nav integrity in ≥1 journey spec. |
| **16** | QUEUED | Quality layers gate (docs) | § **Test & quality layers reference** below signed off; **no product coding** on items **17+** until done. |
| **17** | QUEUED | Chapter One — friend player definition | STATE subsection: what a friend must experience (primary + alternate spine, captive/bandit, Bell Warden → Caldus, reload, scene-first, lite) vs E2E — GDD + chapter-one-requirements. |
| **18** | QUEUED | Assertion–intent audit | Critical e2e/pytest mapped to item **17**; ≥1 tightened contract per gap — no weakened gates. |
| **19** | QUEUED | Engine authority (Continue / Map / Quests) | Single engine-backed Continue/Map/Quests/Overview; duplicate frontend quest routing removed; pytest + one UI spec. |
| **20** | QUEUED | Scene-first UX build contract | Written ORIENT→STAKES→chips, quiet nav, Scene Context, resume criteria in STATE — feeds **21–24**. |
| **21** | QUEUED | Reactive defeat + Caldus coda | Journal/report reflects prep choices; pytest + ≥1 UI journal spec — not generic-only defeat. |
| **22** | QUEUED | Boss-as-scene (Pit / Bell Warden) | Engage, phases, victory on Play; ≥1 vertical proof spec per item **20**. |
| **23** | QUEUED | Scene-first Play UI | Illustration + situation + chips + composer; mobile 320–430 browser-verified. |
| **24** | QUEUED | Location plates (minimum) | Plates for item **17** friend path documented; 8/9 gap named if exempt. |
| **25** | QUEUED | English critical paths | EN + CS for Chapter One primary journey + Open Intent corridors; contract or smoke on EN creation. |
| **26** | QUEUED | `service.py` modular split | Engine unchanged; import graph + full backend pytest green on tip (owner-approved scope). |
| **27** | QUEUED | Unguided human playtest | 2–3 WebView sessions; `CLOSED_ALPHA_PLAYTEST_NOTES.md`; W1–W11 Android + iOS. |
| **28** | QUEUED | Playtest → queue triage | Amendments to items **21–23** only in STATE; owner sign-off before reopening item **23**. |
| **29** | QUEUED | Invite gate evidence | Railway runtime SHA = tested tip; WebView PASS; `FRIENDS_PLAYTEST_GUIDE.md` accurate. |
| **30** | QUEUED | **Friends vertical slice accepted** | Rada completes primary Chapter One on production WebView; release checklist complete (owner merges `main`). |

*(Items **27–29** are the former backward-plan tail: playtest → invite → acceptance.)*

**Out of queue (by design):** WebSocket tests (SSE only); Telegram Bot inbound webhooks; load/soak until invite-scale abuse; billing **37.4** code without owner approval (item **12** waits).

Items **11–16** (structural CI / E2E / docs gates) keep queue-table **Done when** text only — no `queue-dod` contract row. **Items 17–30** use the contract below.

## Definition of Done — items 17–30

Canonical machine registry: [`docs/queue-dod-contracts.json`](../queue-dod-contracts.json). Before a **product-path** commit for any of these items, post the contract in chat and run `python tools/agent_gates.py dod-stamp --items <id>…` (`clean-commit` enforces via `queue-dod-require`).

### Contract template

| Field | Required content |
|--------|------------------|
| **Done (one sentence)** | Single testable pass/fail statement |
| **Touch paths** | Globs that may change while doing the item |
| **CI gate** | Job name + pytest marker or Playwright suite that proves it |
| **Out of scope** | Explicit exclusions to prevent scope creep |

### Item contracts (17–30)

| # | Done (one testable sentence) | Touch paths (summary) | CI gate | Out of scope (summary) |
|---|------------------------------|------------------------|---------|-------------------------|
| **17** | Friend journey beats in STATE each map to a named E2E spec or a documented gap. | `docs/NIGHTLY_DEVELOPMENT_STATE.md`, `design/*` | n/a — owner review | New rooms; engine changes |
| **18** | Item-17 beats mapped to tests; ≥1 assertion tightened. | `tests/**`, `frontend/e2e/**`, STATE | `backend` + `e2e (critical journeys)` | Weaker assertions |
| **19** | Continue/Map/Quests/Overview engine-backed; duplicate FE routing gone; pytest + one e2e. | `app/engine/**`, `app/api.py`, `frontend/src/**` | `backend` + `e2e (journey spine)` | Ch2 map; parallel FE quest state |
| **20** | ORIENT→STAKES→chips + quiet nav + resume criteria in STATE for 21–24. | STATE, `design/GDD.md`, screenshots docs | n/a — STATE sign-off | Full UI code (item 23) |
| **21** | Caldus/journal reflects prep flags; pytest + UI spec anti-generic defeat. | `app/engine/**`, `frontend/src/**`, chapter tests | `backend` + journey e2e | Ch2 aftermath |
| **22** | Pit + Bell Warden boss scenes on Play; ≥1 Playwright proof each. | `app/engine/**`, `frontend/src/**`, `frontend/e2e/**` | `e2e (journey *)` | Combat rewrite; lower gates |
| **23** | Scene-first Play UI at 320–430 px with documented screenshot. | `frontend/src/**`, responsive e2e | `frontend` + `e2e (responsive layout)` | WebView in CI |
| **24** | Friend-path location plates inventoried or exempt in STATE. | `frontend/src/**`, `localization/**`, STATE | `frontend` build | Full art pass; new locations |
| **25** | EN critical Chapter One + Open Intent corridors with proof test. | `app/engine/**`, `localization/**`, `frontend/src/**`, tests/e2e | `backend` + `e2e (journey spine)` | Full-game EN |
| **26** | `service.py` split with unchanged behavior; pytest fast layer green. | `app/engine/service.py`, `app/engine/**` | `backend` `-m not slow` | Second engine |
| **27** | `CLOSED_ALPHA_PLAYTEST_NOTES.md` with 2–3 WebView sessions W1–W11. | playtest docs | Human — dated SHA | CI WebView automation |
| **28** | Playtest triage amends only items 21–23 in STATE with owner sign-off. | STATE | n/a | Reopen 23 without sign-off |
| **29** | Invite evidence: Railway SHA = green tip; WebView PASS; guide accurate. | `FRIENDS_PLAYTEST_GUIDE.md`, STATE | n/a | Agent deploy; merge main |
| **30** | Owner finishes Ch1 on prod WebView; checklist complete; owner merges `main`. | STATE | Owner acceptance | Agent merge; Ch2 |

### Test & quality layers reference (item 16 gate)

| Layer | Gap to close |
|--------|----------------|
| Assertion–intent | Tests prove player outcomes, not only flags/DOM |
| Reactive narration | Kill + coda reflect choices; not generic-only defeat |
| Player-feeling playtest | WebView humans → design, not only CI |
| Scene-first UI fidelity | 320–430 hierarchy, chips, quiet nav vs GDD |
| Content vs GDD delivery | Chapter One complete stage vs promised breadth |
| Mechanics↔XP↔narration | One engine truth in journal, facts, chips |
| Playable CI gate | Finishable journey + nav integrity, not typecheck alone |
| Ops (rate limits, billing, migrations) | Parity with `AGENTS.md` / invite gates; structural CI items **9–13** |
| E2E helper coherence | Single navigation/wait/resume model — item **14** |
| A11y / locale parity | EN+CS critical paths |
| Flake / env hygiene | Shared-cause on repeat failure classes |

*Call discussion Dec 2025: Bell Warden verification — in-fight prep branches meaningful; defeat moment generic; Caldus `_caldus_chapter_path_echoes` meaningful but flag-catalog; spine e2e shallow vs `test_chapter_one_aftermath.py`.*

### CI matrix wall-clock (item 8 — measured via `gh run view`)

Metric = **matrix critical path**: wall time from first `e2e (*)` job start to last `e2e (*)` job finish (parallel GHA matrix). Source: GitHub Actions job timestamps, not Playwright phase JSON.

| Run | `head_sha` | Matrix critical path | Bottleneck job | Total workflow |
|-----|------------|----------------------|----------------|--------------|
| **#721** (baseline) | `318cbe86…` | **305 s** (~5 m 05 s) | `e2e (critical)` | **308 s** (failed `frontend` + `regression`) |
| **#730** (pre-shard green) | `84a502af…` | **1022 s** (~17 m 02 s) | `e2e (regression)` | **1061 s** (~17 m 41 s) |
| **#735** (post-shard) | `ae6ca01…` | **405 s** (~6 m 45 s) | `e2e (critical journeys)` | **999 s** workflow (green) |

Harness validation after shard split: `node e2e/validate-e2e-harness.mjs` **0 errors** (local). Regression suite **47** phases (was **57** with journeys inline).

### Session handoff (2025-12-10, evening)

**Decisions:** `EnergyTransaction` uses `Index("ix_energy_transactions_ledger_ref", unique=True)` matching **v007**; items **8–9** closed on CI **#735**.  
**Open threads:** Item **10** expanded Postgres pytest on `backend-postgres`; matrix path still above #721 baseline (critical journeys bottleneck).  
**CI session burn:** #721–#730 lineage.  
**Next actions:** Push item **8**; record post-shard run #; do not start **9** or product **17+** until item **8** Done when verified.

## CI #719 classification (evidence) — brittle gate tip `149a12f`

- **Failing job:** e2e(regression) only — phase 12/57 `chapter-one-spine-ui.spec.ts`.
- **Symptom:** `UI combat: no legal enabled action` round 4 vs Bell Warden; combat deck all `off`, no `end_turn` in snapshot (fighter level 3, Warden 28/38 HP).
- **Cause:** `defeatBellWardenViaUiOnly` engaged via quest chip but **did not** call `settleFreshPlayerTurnAfterEngage` (Sprint 25 engage economy — chip/entry can spend action; UI must **End turn** before attack loop). Same class as `docs/SPRINT_P0_2_BELL_WARDEN_COMPLETE.md` item 2; not a regression from brittle Overview gate.
- **Not:** missing `shouldOfferEndTurn` product bug (extended/critical green on same SHA).
- **Repair:** export + call `settleFreshPlayerTurnAfterEngage` after engage; `endCombatTurnViaUiIfSpent` + resync before `no_btn` throw in `resolveOpenCombatViaUi`. Fighter playthrough also spends Second Wind once wounded in melee (40% gate never opened at the new max HP). Linux runner reads process argv so leftover uvicorn/vite on 8001/5174 are reaped.

## CI #640–642 classification (evidence) — altar/bandit Market-route tips

- **Tips:** `e22bdef` / `e6a528c` / `a6e2d4c` (altar + bandit labeled Market travel).
- **Failing job:** e2e(regression) only — `altar-moral-aftermath-ui-playpass.spec.ts` Respect branch.
- **Symptom:** after `shrine.altar_respect`, `[data-interaction-id="shrine.collect_pilgrim_favor"]` missing; a11y showed generic **Travel to The Goblin Market** while scene facts already recalled pilgrim charity / `mc_respected_altar`.
- **Cause:** `playActionChips` quest-travel promotion rewrote any chip sharing `travel to The Goblin Market` to `quest-travel-…` + generic label — including labeled aftermath routes. Backend scene package was correct (pytest green).
- **Not:** missing catalog chip, remint/token race, or assertion greenwash.
- **Repair:** keep labeled non-generic travel chips’ interaction_id + label; score them like quest-travel (this tip).

## CI #610 classification (evidence)

- **Tip:** `0ecad54` (return-bell aliases only — no combat UI product change).
- **Failing job:** e2e(visual) — `combat-paralyzed-screenshots.spec.ts` (`paralyzed combat UI 360px`).
- **Symptom:** combat deck showed full Attack/Cast actions; paralyzed status missing. Locale was CS (not a locale race).
- **Cause:** GET `page.route` conditions patch overwritten by narration-language settings PATCH → `updateCharacter` from DB without paralyzed. Same race class as #603 distance patch.
- **Not:** return-bell product regression; screenshot pixel drift.
- **Repair:** DB-persist `--condition paralyzed` via `grant-character-spells.py` (this tip).

## CI #603 classification (evidence)

- **Trees:** `03c0f93^{tree}` == `7a57620^{tree}` (`da32e936…`).
- **Failing job:** e2e(extended) only; all other #603 jobs green. Tip #602 extended green on same tree.
- **Failing phase/spec:** phase 2/6 — `combat-tiles-320.spec.ts` — `.combat-tactical-hint-deck` not found (5s).
- **Cause:** GET `page.route` out-of-reach patch overwritten by narration-language `settings` PATCH → `updateCharacter` with in-reach DB state → `buildTacticalCombatHint` returns null. Locale follow-up `addInitScript('cs')` after `mockTelegramWebApp` default EN is the same race class as paralyzed (#602 fix).
- **Not:** product combat regression, environment infrastructure, or assertion greenwash.
- **Repair:** DB-persist distance/movement (`grant-character-spells.py --distance-ft/--movement-ft`); CS via `mockTelegramWebApp(..., { locale: 'cs' })`; stage Playwright diagnostics outside gitignore for uploads (`3f4a09c`).

## Where the chapter stands

**Phase 1 Stages A–C (coded, closed):** one primary path in `frontend/e2e/rogue-spark-imbue.spec.ts` — create Rogue → gameplay craft → combat +1 → spine → free captive → Warden → `chapter_one_complete` → Caldus report → reload. Supporting specs (`chapter-one-complete-ui`, Alpha) stay.

**Phase 2 (shipped):** Fighter (`fighter-dueling-finish.spec.ts`), Cleric (`cleric-channel-finish.spec.ts`), Wizard (`wizard-cantrip-finish.spec.ts`) Vertical Finish on the Chapter One spine.

**Phase 3A (accepted):** Bandit Camp multi-approach free text → authoritative skill check → evidence → visible Caldus reaction → reload.

**Alternate Chapter One playthrough (accepted):** Second finishable spine vs primary refuse/free.

**Optional Echo vault prep (shipped `d934466`):** spend Echo on vault bells → first Warden attack advantage in structured beats/chips (`echo-shard-warden-advantage.spec.ts`). Primary paths leave shard unspent. **Caldus continuity (this tip):** spend writes `prep:vault:echo_shard_bell_weakness`; Caldus mid-chapter and post-report lines + shrine description facts recall it.

World expansion stays gated: no new rooms; no Market/Nib Phase 3B as the lead.

**Playtest (parallel):** 2–3 non-devs, unguided. Notes feed clarity/difficulty/fun fixes. WebView/Railway remain the invite gate.

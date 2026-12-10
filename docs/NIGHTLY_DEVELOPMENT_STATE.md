# Nightly development state

Live operational handoff. Vision, scope, and development order: [`design/GDD.md`](../design/GDD.md). This file records the branch tip and what is verified. It does not restate the GDD.

## Snapshot

| Field | Value |
|-------|--------|
| **Mode** | **Complete Player Experience**. Owner binding: begin→end friend journey (not isolated features). Human playtest + WebView parallel. No new rooms. |
| **Branch** | `agent/nightly-development` |
| **Branch tip** | `2803eed` — `e2e-dedicated` project + harness smoke-ignore collision check + `typecheck:e2e` d.mts. CI **#724** pending on push (after `7d77eba` e2e-deps, `2fc9434` agent skills). Sanctuary unstaged. |
| **Design record** | [`design/GDD.md`](../design/GDD.md) — sole product bible; visual Fantasy-vs-direction.md remains owner decision. |
| **`main`** | `7a57620` merge of tip `03c0f93`. Owner merges — agent does not. No Railway deploy. |
| **Last verified green** | Tip `6721b43` — CI #648 success. Recovery lineage CI pending exact-SHA green on tip with spine engage fix. |
| **Local CPE evidence** | `fighter-dueling-finish.spec.ts` green after wounded Second Wind; spine engage settle is in the same tip. Full matrix not re-run. WebView not claimed. |
| **Next product work** | **Queue locked** until exact-SHA green on tip (**#724** or later). Then item **1** CI rewrite (journeys shards remain). Scene-first UI is item **12**. Recent fixes: dedicated phases → `e2e-dedicated` (not ignored `e2e-smoke`). |
| **Alembic** | `v006` |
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

## Post-green ordered queue (single writer)

**Agent discipline:** Full mandatory skill set — [`docs/agent-skills/README.md`](agent-skills/README.md) (10 skills: pre-action, blast-radius, clean commits, verification-before-claim, post-action verification, autonomous backlog, context preservation, CI-as-truth, auto-diagnose-on-red, cost-awareness). `AGENTS.md` § Operating contract + `.cursor/rules/*.mdc`. When idle, take the **next actionable queue item** without assignment; pause only for product decisions.

**Unlock gate:** exact-SHA **green** CI on `agent/nightly-development` before **any** item starts. Record the accepted **run # + tip SHA** in this section when green (baseline for later items).

**Binding product definition (sources of truth for “done”):** The owner’s **Complete Game / Product / Development Specification (v1.0)** lives inside [`design/GDD.md`](../design/GDD.md) — **do not** recreate `MASTER_PRODUCT_SPEC.md` or a merged mega-doc (prior consolidation attempt rejected). Chapter north star: [`design/chapter-1-requirements.md`](../design/chapter-1-requirements.md). Queue items that judge completion must trace to these scattered sources, not invent parallel criteria. Evidence ladder (CI vs integrated path vs WebView vs human playtest): GDD § Complete Player Experience / evidence levels.

**Queue rules (failure):** A failed item stops the line — add a STATE classification (evidence), max **two** fix commits for that item, then stop and report; do not start the next item. No “known broken” advance; no weakening assertions to go green.

Each item begins only after the previous is done and green (playtest item **10** may run in parallel with **6–8** once item **3** exists, but must finish before item **12** ships).

1. Class-based Chapter One journey e2e matrix shards (`workers: 1` per shard) **and** re-apply solo-dev `ci.yml` rewrite (`e2e-deps`, `journeys` suite, slimmed regression labels) lost during recovery commits — **velocity first** after green tip.
2. **Test & quality layers (mandatory gate)** — Record and accept the one-page “layers we are not covering” assessment in this file (§ below): assertion–intent, narration quality, playtest, scene-first fidelity, content vs GDD, mechanics↔narration bridge, playable CI vs compile, a11y/locale, flake hygiene. **No further product coding below until this gate is checked in** (docs-only slice). Cross-check layers against the binding product definition above, not test inventory alone.
3. **Chapter One definition of done (player terms)** — Short STATE subsection judged in **player-experience terms** from GDD (integrated loop, Ch1 spine/forks/aftermath, evidence limits) and `chapter-one-requirements.md` (one coherent chapter MVP, payoff, four emergent paths, story rhythm) — **not** “green CI” or flag names alone. State what a friend must *experience* (primary + alternate spine, captive/bandit consequences visible, Bell Warden → Caldus coda, reload persistence, scene-first Play minimum, lite path); how that differs from `chapter_one_complete` / E2E proof; what is out (Chapter Two, full art, English until item **15**). WebView W1–W11 + Railway SHA = **invite gate**, named parallel vs required for “chapter handoff done.” Feeds items **4–5**, **9**, **12**, owner invite.
4. **Assertion–intent review** — Audit e2e / backend / frontend assertions: map each to outcomes in item **3** and GDD/CPE gates vs incidental signals (flags, button `enabled`, single regex). Tighten or add one contract per gap; do not weaken existing gates.
5. **Reactive narration bridge** — Bell Warden defeat today: generic kill lines + `chapter_one_complete` flag; Caldus coda is flag-templated but kill moment does not reflect *how* the player won. Extend engine/UI journal so post-boss beat + report visibly reflect prep and chapter choices (captive, bandit, echo, crypt where applicable); prove with pytest + at least one UI journal spec beyond bare flags.
6. Extended + regression harness closure — keep assertions; no weakened gates (includes #717 Overview resume lineage on `ef90998` / `149a12f` / `9b3dd93`; **#720** `telegram-webview-resume` phase timeout); include **playable journey + Continue/Map/Quests nav integrity** acceptance (not typecheck-only).
7. Engine authority unification — one engine response for Continue / Map / Quests / Overview; drop duplicate frontend quest logic; **must complete before item 12** (scene-first UI).
8. **Scene-first UX research → build contract** (unchanged scope) — fold CRPG/mobile research into acceptance criteria before paint: ORIENT→STAKES→~3 chips + composer→visible last beat on Play→persistent hook; quiet Play nav; Map/Quests/Character one tap away; progressive Scene Context; avoid dashboard Play, chip spam, journal-only outcomes, resume label mismatch (reference: chat research slice Dec 2025). Explicit patterns for item **9** (boss/finale on-scene) and item **12** (Play UI). **Must complete before items 9 and 12.**
9. **Boss-as-scene authoring** — Pit / Bell Warden (and reusable pattern for future bosses): scene package + Play presentation for engage, phase shift visibility, victory beat on Play — not only combat deck + offline Caldus talk. **Translate** CRPG research (BG3 **victory on the scene**, DOS2 **post-battle reaction on the same beat**) via item **8** — do not invent from scratch. Pairs with item **5** (narration) and item **12** (UI); one vertical proof spec.
10. **Unguided playtest layer** — **2–3** non-dev sessions on Telegram WebView/Railway (`CLOSED_ALPHA_PLAYTEST_NOTES.md`, W1–W11); capture fun, clarity, trust, scene-first feel. May start in parallel once item **3** exists; **must complete before item 12** ships. Findings feed items **5**, **9**, **12**, plus item **11** triage.
11. **Playtest → queue feedback loop** — Numbered amendments in this file (or linked triage block): owner ideas + playtest notes → agent triages → scoped changes only via amended items **5**, **8**, **9**, **12** (no new parallel stream). Sign-off before item **12** merge.
12. Scene-first UI implementation — illustration + situation + capped chips + composer; Overview Continue = resume; Play chips match engine (`design/GDD.md` mobile presentation); requires items **7** (engine authority), **8** (research contract), **10**, and **11** amendments.
13. Split oversized `app/engine/service.py` into smaller modules (engine / quests / scenes / routes) — behavior unchanged.
14. Paint remaining **8 of 9** locations (1 painted); minimum plates required for item **3** handoff called out here.
15. English language support.

### Test & quality layers reference (item 2 gate)

| Layer | Gap to close |
|--------|----------------|
| Assertion–intent | Tests prove player outcomes, not only flags/DOM |
| Reactive narration | Kill + coda reflect choices; not generic-only defeat |
| Player-feeling playtest | WebView humans → design, not only CI |
| Scene-first UI fidelity | 320–430 hierarchy, chips, quiet nav vs GDD |
| Content vs GDD delivery | Chapter One complete stage vs promised breadth |
| Mechanics↔XP↔narration | One engine truth in journal, facts, chips |
| Playable CI gate | Finishable journey + nav integrity, not typecheck alone |
| Ops (rate limits, billing, migrations) | Parity with `AGENTS.md` / invite gates |
| A11y / locale parity | EN+CS critical paths |
| Flake / env hygiene | Shared-cause on repeat failure classes |

*Call discussion Dec 2025: Bell Warden verification — in-fight prep branches meaningful; defeat moment generic; Caldus `_caldus_chapter_path_echoes` meaningful but flag-catalog; spine e2e shallow vs `test_chapter_one_aftermath.py`.*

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

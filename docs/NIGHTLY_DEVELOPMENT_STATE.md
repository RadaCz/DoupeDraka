# Nightly development state

Live operational handoff. Vision, scope, and development order: [`design/GDD.md`](../design/GDD.md). This file records the branch tip and what is verified. It does not restate the GDD.

## Snapshot

| Field | Value |
|-------|--------|
| **Mode** | **Complete Player Experience**. Phase 1 A–C closed. Phase 2 Class Identity shipped. Phase 3A Open Intent accepted. Alternate Ch1 accepted. Mercy→social + refuse IOU accepted. Save→journal shipped. Scene-first scenic plates. Magic Weapon arithmetic proven. Refuse/IOU → Caldus + Mara. Alternate abandon → Pit chains. All four class finishes report to Caldus. Cleric Bless→Chorus. Wizard Mage Armor live on Warden. **Optional Echo-shard Warden advantage** shipped (`d934466`). Caldus Echo vault prep (`15c7225`). Refuse-scrap (`43cecbb`). Crypt Echo claim (`e1761c9`). River wet-stones (`2740848`). Altar CS (`fe0040a`). Mara Echo prep (`471281e`). Wash umyj (`482d614`). Bandit CS mercy (`0eba358`). Ledger press (`a1b4a80`). Vault Echo weaken (`26febb3`). Vault captive zajatec (`6040148`). Crypt coffin/rakev (`828e15a`). Present-ledger účetní (`de08beb`). Wash scrub (`0b7eb4c`). CS Vezmu favor (`b2eed0e`). Caldus wash-talk (`c91cb3c`). **Favor→Caldus cross-location continuity** (this tip). Owner reset: pause OI synonym churn. Human playtest parallel. No new rooms. |
| **Branch** | `agent/nightly-development` |
| **Branch tip** | Cross-location whole: claim pilgrim favor at Market → Caldus talk + campaign_facts recall at Shrine name Nib charity (`mc_altar_favor_claimed`). Prior tip `c91cb3c` CI #633 was in_progress at start of this cut. Sanctuary unstaged. |
| **Design record** | [`design/GDD.md`](../design/GDD.md) — sole product bible; owner Complete Spec incorporated; visual Fantasy-vs-direction.md remains owner decision. |
| **`main`** | `7a57620` merge of tip `03c0f93` — **CI #603 failed** e2e(extended) (`combat-tiles-320`). Tree identical to green `03c0f93`. Repair landed on nightly (`3f4a09c`); owner merges — agent does not. No Railway deploy. |
| **Last verified green** | Tip `b2eed0e` — [CI #632](https://github.com/RadaCz/DoupeDraka/actions/runs/48470128379) success (CS Vezmu/Beru pilgrim favor). Prior `0b7eb4c` — [CI #631](https://github.com/RadaCz/DoupeDraka/actions/runs/48468379561). Tip `c91cb3c` CI #633 not yet confirmed green in this cut. |
| **Local CPE evidence** | Respect→claim favor→talk Caldus names Nib paid charity; reload shape + Mini App playpass extended. pytest `test_claim_favor_at_market_changes_caldus_talk_after_reload`. No Telegram WebView. Sanctuary unstaged. |
| **Next product gate** | Exact-SHA CI for this tip. Next: remaining cross-location continuity gaps that change later options/behavior (not OI synonym polish). WebView/Railway remain invite/release gates. |
| **Alembic** | `v006` |
| **WebView / Railway** | Physical Telegram WebView **NOT TESTED**. Railway runtime SHA **NOT VERIFIED**. Human invite / release gate — **not** the coding lead. |

## Single-writer limit

Only one worker may edit or commit on `agent/nightly-development` at a time. Any other agent stops and reports. No parallel stream unless the owner asks.

## Operating locks

Standing rules live in [`AGENTS.md`](../AGENTS.md) and in the GDD CPE section: five gates per stage; recurrence check on the second same defect; owner gives ideas, the agent triages; scene → wiring → one test; do not idle for CI between slices; a red CI pauses only that slice (max two repairs).

Do not lower `vault_unlocked` or the Bell Warden level gate (tier 3 / level ≥ 3). Do not stage Sanctuary. Do not merge to `main`. Do not invent a new chapter / consequence / E2E framework — connect what exists.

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

# Nightly development state

Live operational handoff. Vision, scope, and development order: [`design/GDD.md`](../design/GDD.md). This file records the branch tip and what is verified. It does not restate the GDD.

## Snapshot

| Field | Value |
|-------|--------|
| **Mode** | **Complete Player Experience**. Phase 1 A–C closed. Phase 2 Class Identity shipped. Phase 3A Open Intent accepted. Alternate Ch1 accepted. Mercy→social + refuse IOU accepted. **Authoritative saving throws now reach the journal** from the resolver (Bless / advantage / disadvantage / no-Bless; Warden Chorus DC 11 on the primary Rogue Mini App path; reload keeps the same roll). Human playtest parallel. No new rooms. |
| **Branch** | `agent/nightly-development` |
| **Branch tip** | `a014c09754a75f7794315ca55ce9c3b53f98a929` — saving-throw journal + Rogue/Fighter resolution visibility. Sanctuary unstaged. |
| **Design record** | [`design/GDD.md`](../design/GDD.md) — product vision alignment + Chapter One CPE. |
| **`main`** | Believe `git` / `origin/main`. No further agent merge. No Railway deploy from this line. |
| **Last verified green** | Prior tip `6d5cdc0` — [CI #568 / run 47918002713](https://github.com/RadaCz/DoupeDraka/actions/runs/47918002713). New tip awaits exact-SHA CI. |
| **Local CPE evidence** | `rogue-spark-imbue.spec.ts` local Mini App pass: Chorus save beat carries resolver `modifier` + breakdown (no Bless), journal shows the same natural/total/DC/verdict, reload keeps the roll. Bless/adv/disadv/no-Bless covered in unit + chip/journal tests. Screenshots checked (`docs/product-reality-check-screenshots/04-combat.png`, `08-journal.png`, combat fantasy/PR combat panels) — they show combat/journal chrome; they do not yet capture a Chorus save chip. No Telegram WebView. Sanctuary unstaged. |
| **Next product gate** | Exact-SHA CI for this tip; unguided human playtest in parallel; scene-first presentation for remaining Chapter One locations (painted 1/9). |
| **Alembic** | `v006` |
| **WebView / Railway** | Physical Telegram WebView **NOT TESTED**. Railway runtime SHA **NOT VERIFIED**. Human invite gate. |

## Single-writer limit

Only one worker may edit or commit on `agent/nightly-development` at a time. Any other agent stops and reports. No parallel stream unless the owner asks.

## Operating locks

Standing rules live in [`AGENTS.md`](../AGENTS.md) and in the GDD CPE section: five gates per stage; recurrence check on the second same defect; owner gives ideas, the agent triages; scene → wiring → one test; do not idle for CI between slices; a red CI pauses only that slice (max two repairs).

Do not lower `vault_unlocked` or the Bell Warden level gate (tier 3 / level ≥ 3). Do not stage Sanctuary. Do not merge to `main`. Do not invent a new chapter / consequence / E2E framework — connect what exists.

## Where the chapter stands

**Phase 1 Stages A–C (coded, closed):** one primary path in `frontend/e2e/rogue-spark-imbue.spec.ts` — create Rogue → gameplay craft → combat +1 → spine → free captive → Warden → `chapter_one_complete` → Caldus report → reload. Supporting specs (`chapter-one-complete-ui`, Alpha) stay.

**Phase 2 (shipped):** Fighter (`fighter-dueling-finish.spec.ts`), Cleric (`cleric-channel-finish.spec.ts`), Wizard (`wizard-cantrip-finish.spec.ts`) Vertical Finish on the Chapter One spine.

**Phase 3A (accepted on `c18db15`):** Bandit Camp multi-approach free text → authoritative skill check → evidence → visible Caldus reaction → reload. Class features passthrough to GameEngine (Second Wind mid-fight). Critical `chapter-one-complete-ui` green.

**Alternate Chapter One playthrough (accepted on `8154993`):** Second finishable spine vs primary refuse/free.

**Strict mercy→social proof (accepted on `fe53d1c` / [CI #47914063546](https://github.com/RadaCz/DoupeDraka/actions/runs/47914063546)):** help → runner `green_hand_lore` → one Intimidation check → resolution beat `challenge_id=bandit_camp_social`, `success=true`, `dc=12` → evidence. No captain combat. Engine: social success keeps `challenge_id` (no stealth overwrite). Sample roll: Intimidation total=19 vs DC 12.

**Refusal aftermath (accepted on `6d5cdc0` / [CI #568](https://github.com/RadaCz/DoupeDraka/actions/runs/47918002713)):** the primary fresh-UI journey now refuses the wounded moral, finds the bloodstained IOU scrap, presses Nib for hush gold, asserts the resulting quest flag, and verifies it after reload. This proves that branch’s UI and persistence path; it does not prove natural level progression or the crafted weapon’s mechanical effect on a Warden hit.

**Integrated Rogue/Fighter local run (2026-12-08, dirty worktree based on `6d5cdc0`):** the updated primary Rogue run passes through Chapter One completion and reload with natural progression, ledger-caused DC 11 Chorus, +1 Magic Weapon attack and damage on a Warden hit, and engine-recorded Sneak Attack visible in the journal. The Fighter run independently passes with persisted Second Wind roll/healing/resource state and Dueling/Action Surge. Local test reports are not CI artifacts; acceptance remains limited to automated Chromium paths.

**Authoritative saving throw → journal (local Mini App, pending exact-SHA CI):** resolver `modifier` + `modifier_breakdown` flow through `beat_saving_throw` into combat chips and journal (shared `beatToChips`). Warden Chorus on the primary Rogue path asserts DC 11, no Bless source, journal natural/total match, and reload persistence. Unit coverage: Bless+advantage, disadvantage, no-Bless, and single-beat dedupe when `save_facts` repeats a captured save.

World expansion stays gated: no new rooms; no Market/Nib Phase 3B as the lead.

**Playtest (parallel):** 2–3 non-devs, unguided. Notes feed clarity/difficulty/fun fixes. WebView/Railway remain the invite gate.

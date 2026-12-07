# Nightly development state

Live operational handoff. Vision, scope, and development order: [`design/GDD.md`](../design/GDD.md). This file records the branch tip and what is verified. It does not restate the GDD.

## Snapshot

| Field | Value |
|-------|--------|
| **Mode** | **Complete Player Experience**. Phase 1 A–C closed. Phase 2 Class Identity shipped. Phase 3A Open Intent accepted. Alternate Ch1 accepted. **Strict mercy→social proof accepted** (green-hand Intimidation DC 12 → evidence, no captain fight). Next: deepen existing-chapter adventure (not Market/Nib lead, no new rooms). Human playtest parallel. |
| **Branch** | `agent/nightly-development` |
| **Branch tip** | `fe53d1c` — strict mercy→green-hand→social DC12 evidence proof (no captain fight). Sanctuary unstaged. |
| **Design record** | [`design/GDD.md`](../design/GDD.md) — alternate Ch1 + strict social leverage proof. |
| **`main`** | Believe `git` / `origin/main`. No further agent merge. No Railway deploy from this line. |
| **Last verified green** | `fe53d1c` — [CI #47914063546](https://github.com/RadaCz/DoupeDraka/actions/runs/47914063546) (success). |
| **In progress** | Mercy→social causal proof accepted. Next CPE cut on existing chapter (replay/combat feel) — not more checkbox journeys. Sanctuary unstaged. |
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

World expansion stays gated: no new rooms; no Market/Nib Phase 3B as the lead.

**Playtest (parallel):** 2–3 non-devs, unguided. Notes feed clarity/difficulty/fun fixes. WebView/Railway remain the invite gate.

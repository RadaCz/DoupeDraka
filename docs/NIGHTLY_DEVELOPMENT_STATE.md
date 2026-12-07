# Nightly development state

Live operational handoff. Vision, scope, and development order: [`design/GDD.md`](../design/GDD.md). This file records the branch tip and what is verified. It does not restate the GDD.

## Snapshot

| Field | Value |
|-------|--------|
| **Mode** | **Complete Player Experience**. Phase 1 Stages A–C closed at `d7339e7`. **Phase 2 Class Identity** is the coding lead — first stage **Fighter Vertical Finish**. Human playtest (2–3 non-devs) runs **in parallel**; it is a quality gate, not a coding blocker. |
| **Branch** | `agent/nightly-development` |
| **Branch tip** | This commit — Phase 2 Fighter Vertical Finish shipped: Dueling visible in combat (engine journal + combat chip), SRD one-handed melee + shield-ok / dual-wield-deny, full-HP long rest restores spent class features, primary Mini App journey `fighter-dueling-finish.spec.ts` through `chapter_one_complete` with Second Wind + Action Surge + reload. Local Playwright passed. **CI on this new SHA is not claimed green.** Rogue primary remains the Phase 1 reference. |
| **Design record** | [`design/GDD.md`](../design/GDD.md) — CPE mode; Phase 1 A–C closed; Phase 2 authorized in parallel with playtest. |
| **`main`** | Believe `git` / `origin/main`. No further agent merge. No Railway deploy from this line. |
| **Last verified green** | `d7339e7` — CI [#47826723828](https://github.com/RadaCz/DoupeDraka/actions/runs/47826723828) on `agent/nightly-development` (also [#47830132354](https://github.com/RadaCz/DoupeDraka/actions/runs/47830132354) on `main`). Do not copy this green mark onto later SHAs. |
| **In progress** | Phase 2 next class stage: **Cleric Vertical Finish** (undead Channel / Sacred Flame floor). Sanctuary stays unstaged. Playtest notes, when they arrive, repair clarity/fun/difficulty — they do not pause coding. |
| **Alembic** | `v006` |
| **WebView / Railway** | Physical Telegram WebView **NOT TESTED**. Railway runtime SHA **NOT VERIFIED**. Human invite gate. |

## Single-writer limit

Only one worker may edit or commit on `agent/nightly-development` at a time. Any other agent stops and reports. No parallel stream unless the owner asks.

## Operating locks

Standing rules live in [`AGENTS.md`](../AGENTS.md) and in the GDD CPE section: five gates per stage; recurrence check on the second same defect; owner gives ideas, the agent triages; scene → wiring → one test; do not idle for CI between slices; a red CI pauses only that slice (max two repairs).

Do not lower `vault_unlocked` or the Bell Warden level gate (tier 3 / level ≥ 3). Do not stage Sanctuary. Do not merge to `main`. Do not invent a new chapter / consequence / E2E framework — connect what exists.

## Where the chapter stands

**Phase 1 Stages A–C (coded, closed):** one primary path in `frontend/e2e/rogue-spark-imbue.spec.ts` — create Rogue → gameplay craft → combat +1 → spine → free captive → Warden → `chapter_one_complete` → Caldus report → reload. Supporting specs (`chapter-one-complete-ui`, Alpha) stay.

**Phase 2:** Fighter Vertical Finish **shipped** — `frontend/e2e/fighter-dueling-finish.spec.ts`. Next: Cleric, then Wizard.

**Playtest (parallel):** 2–3 non-devs, unguided. Notes feed clarity/difficulty/fun fixes. WebView/Railway remain the invite gate.

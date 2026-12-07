# Nightly development state

Live operational handoff. Vision, scope, and development order: [`design/GDD.md`](../design/GDD.md). This file records the branch tip and what is verified. It does not restate the GDD.

## Snapshot

| Field | Value |
|-------|--------|
| **Mode** | **Complete Player Experience** — see GDD. **Only active stage: Phase 1 Stage A** (unify Rogue craft journey with chapter-complete spine to engine `chapter_one_complete`). Do not lead with NPC sword glances, catalog spells, or isolated pack polish. |
| **Branch** | `agent/nightly-development` |
| **Branch tip** | Pre-encode tip `f51f227` — Reed at the pit rim; sword named; no Warden attack; gates unchanged. This docs commit records the CPE mode pivot. **CI on this SHA is not claimed green.** |
| **Design record** | [`design/GDD.md`](../design/GDD.md) — CPE mode, five stage gates, recurrence at 2nd occurrence, Phase 1 A→B→C + playtest, Phases 2–5 queued. |
| **`main`** | `3f02acc` — one authorized fast-forward to the Aid tip. No further agent merge. No Railway deploy from this line. |
| **Last verified green** | `9756f7a` — CI [#47766588064](https://github.com/RadaCz/DoupeDraka/actions/runs/47766588064) run 533. Tips after that are **not** marked green here. |
| **In progress** | Phase 1 Stage A. Honest gap: wizard `chapter-one-complete-ui` is craft-blind; `rogue-spark-imbue` stops at pit rim. Target: one primary Mini App path (fresh Rogue → gameplay craft → combat +1 → spine → `chapter_one_complete` → matching Caldus report → reload). No API story fixtures on that path. No substitute ending. Sanctuary stays unstaged. |
| **Alembic** | `v006` |
| **WebView / Railway** | Physical Telegram WebView **NOT TESTED**. Railway runtime SHA **NOT VERIFIED**. Human invite gate. Does not block Stage A. |

## Single-writer limit

Only one worker may edit or commit on `agent/nightly-development` at a time. Any other agent stops and reports. No parallel stream unless the owner asks.

## Operating locks

Standing rules live in [`AGENTS.md`](../AGENTS.md) and in the GDD CPE section: five gates per stage; recurrence check on the second same defect; owner gives ideas, the agent triages; scene → wiring → one test; do not idle for CI between slices; a red CI pauses only that slice (max two repairs).

Do not lower `vault_unlocked` or the Bell Warden level gate (tier 3 / level ≥ 3). Do not stage Sanctuary. Do not merge to `main`. Do not invent a new chapter / consequence / E2E framework — connect what exists.

## Where the chapter stands

**Phase 1 Stage A (active):** unify craft + complete spine. Supporting e2e (`rogue-spark-imbue`, `chapter-one-complete-ui`, Alpha specs) stay; they are not the primary journey proof.

**Queued after A:** Stage B (mechanical consequences on that path) → Stage C (reload honesty + tip) → human playtest (2–3 non-devs) → Phases 2–5.

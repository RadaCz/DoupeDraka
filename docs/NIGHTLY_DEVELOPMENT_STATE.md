# Nightly development state

Live operational handoff. Vision, scope, and development order: [`design/GDD.md`](../design/GDD.md). This file records the branch tip and what is verified. It does not restate the GDD.

## Snapshot

| Field | Value |
|-------|--------|
| **Mode** | **Complete Player Experience**. Phase 1 Stages A–C coded on this tip. **Human playtest** (2–3 non-devs, unguided) is the remaining foundation gate before calling the product done. Phases 2–5 queued. |
| **Branch** | `agent/nightly-development` |
| **Branch tip** | This commit — Phase 1 primary Mini App journey: Rogue Reed crafts via gameplay, uses Magic Weapon in combat, frees the captive, defeats the Bell Warden under the existing level gate, engine `chapter_one_complete`, Caldus report matches captive mercy, reload keeps craft + flags. Local Playwright on `frontend/e2e/rogue-spark-imbue.spec.ts` passed. **CI on this SHA is not claimed green.** |
| **Design record** | [`design/GDD.md`](../design/GDD.md) — CPE mode; Phase 1 A–C closed in code; playtest + Phases 2–5 next. |
| **`main`** | `3f02acc` — one authorized fast-forward to the Aid tip. No further agent merge. No Railway deploy from this line. |
| **Last verified green** | `9756f7a` — CI [#47766588064](https://github.com/RadaCz/DoupeDraka/actions/runs/47766588064) run 533. Tips after that are **not** marked green here. |
| **In progress** | Owner human playtest of Chapter One. Coding lead shifts to **Phase 2** (distinct class styles on the same chapter) only after playtest notes, or to CI repair if this tip goes red. Sanctuary stays unstaged. |
| **Alembic** | `v006` |
| **WebView / Railway** | Physical Telegram WebView **NOT TESTED**. Railway runtime SHA **NOT VERIFIED**. Human invite gate. |

## Single-writer limit

Only one worker may edit or commit on `agent/nightly-development` at a time. Any other agent stops and reports. No parallel stream unless the owner asks.

## Operating locks

Standing rules live in [`AGENTS.md`](../AGENTS.md) and in the GDD CPE section: five gates per stage; recurrence check on the second same defect; owner gives ideas, the agent triages; scene → wiring → one test; do not idle for CI between slices; a red CI pauses only that slice (max two repairs).

Do not lower `vault_unlocked` or the Bell Warden level gate (tier 3 / level ≥ 3). Do not stage Sanctuary. Do not merge to `main`. Do not invent a new chapter / consequence / E2E framework — connect what exists.

## Where the chapter stands

**Phase 1 Stages A–C (coded):** one primary path in `frontend/e2e/rogue-spark-imbue.spec.ts` — create Rogue → gameplay craft → combat +1 → spine → free captive → Warden → `chapter_one_complete` → Caldus report → reload. Supporting specs (`chapter-one-complete-ui`, Alpha) stay. Combat UI helper now Hide/Sneak Attack + Uncanny Dodge for Rogue (shared layer, not five local patches).

**Next:** human playtest → Phase 2 class styles → Phase 3 Open Intent depth → Phase 4 combat feel → Phase 5 fantasy presentation.

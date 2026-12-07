# Nightly development state

Live operational handoff. Vision, scope, and development order: [`design/GDD.md`](../design/GDD.md). This file records the branch tip and what is verified. It does not restate the GDD.

## Snapshot

| Field | Value |
|-------|--------|
| **Branch** | `agent/nightly-development` |
| **Branch tip** | This commit — Reed asks Caldus about the vault. He still warns that the Bell Warden guards the pit and that she needs experience first, and that journal entry names the magic weapon on the worn shortsword. The route opens as before (`vault_unlocked`). The level gate does not move. Local Playwright on `frontend/e2e/rogue-spark-imbue.spec.ts` passed. **CI on this SHA is not claimed green.** Parent docs sync: `dbd035a`. Bell return: `c4fbbdb`. |
| **Design record** | `9fc7d38` — [`design/GDD.md`](../design/GDD.md). Docs-only. The GDD’s “current state” table was written at `ea9aa3c`. Believe this snapshot for the tip. |
| **`main`** | `3f02acc` — one authorized fast-forward to the Aid tip. No further agent merge. No Railway deploy from this line. |
| **Last verified green** | `9756f7a` — CI [#47766588064](https://github.com/RadaCz/DoupeDraka/actions/runs/47766588064) run 533. Tips after that, including `532e41e`, `8d2fd8b`, `d89f09d`, `fc0bb5a`, `ea9aa3c`, `9fc7d38`, and `c4fbbdb`, are **not** marked green here. |
| **In progress** | Vault of Echoes descent. The sword is still not part of that scene. She can travel there only after this warning. Do not lower the Warden’s level gate. Sanctuary stays unstaged. |
| **Alembic** | `v006` |
| **WebView / Railway** | Physical Telegram WebView **NOT TESTED**. Railway runtime SHA **NOT VERIFIED**. Human invite gate. Does not block the next slice. |

## Single-writer limit

Only one worker may edit or commit on `agent/nightly-development` at a time. Any other agent stops and reports. No parallel stream unless the owner asks.

## Operating locks

Standing rules live in [`AGENTS.md`](../AGENTS.md) and in the GDD principles: owner gives ideas, the agent triages; scene → wiring → one test; the playable chapter is the only product line; do not idle for CI between slices; a red CI pauses only that slice (max two repairs).

Do not lower `vault_unlocked` or the Bell Warden level gate (tier 3 / level ≥ 3). Do not stage Sanctuary. Do not merge to `main`.

## Where the chapter stands

Item 1 of the GDD order (inventory crafting interactions the player can finish) is on the branch: dismantle, one green, pack imbue of a worn mundane weapon.

Item 2 (that craft still true later) is in progress. The sword is named on the crypt skeleton, the river kobold, Caldus’s errand, Nib’s handoff, the bell’s return (`c4fbbdb`), and the vault warning (this commit). Next is the Vault of Echoes descent. The Warden fight stays a level-3 gate.

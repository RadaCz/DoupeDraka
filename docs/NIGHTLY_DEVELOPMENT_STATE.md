# Nightly development state

Live operational handoff. Vision, scope, and development order: [`design/GDD.md`](../design/GDD.md). This file records the branch tip and what is verified. It does not restate the GDD.

## Snapshot

| Field | Value |
|-------|--------|
| **Mode** | **Complete Player Experience**. Phase 1 A–C closed. Phase 2 Class Identity shipped. Phase 3A Generalized Open Intent accepted. **Active: Alternate Chapter One playthrough** — help wounded bandit + abandon captive (distinct from refuse/free primary) through `chapter_one_complete` + Caldus path echoes + reload. No new rooms. Human playtest runs **in parallel**. |
| **Branch** | `agent/nightly-development` |
| **Branch tip** | `1290f39` — Alternate Ch1 playthrough (help bandit + abandon captive) through chapter end + Caldus echoes + reload. Local e2e green; CI pending. Sanctuary stays unstaged. |
| **Design record** | [`design/GDD.md`](../design/GDD.md) — CPE mode; finish a real alternate Ch1 playthrough before expanding the world. |
| **`main`** | Believe `git` / `origin/main`. No further agent merge. No Railway deploy from this line. |
| **Last verified green** | `c18db15` — [CI #47871887013](https://github.com/RadaCz/DoupeDraka/actions/runs/47871887013) (10/10). Tip `1290f39` local alternate-path e2e PASS; Actions not yet claimed. |
| **In progress** | Alternate Ch1 spine shipped locally (`chapter-one-alternate-path.spec.ts`). Next: deepen that replay feel on existing consequences if CI green, or repair this slice. No Market/Nib Phase 3B lead. No new locations. Sanctuary unstaged. |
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

**Active — Alternate Chapter One playthrough (`1290f39`):** Second finishable spine on existing consequences (help bandit + abandon captive vs primary refuse/free). Proof: `frontend/e2e/chapter-one-alternate-path.spec.ts` (local PASS). Goal: one chapter, different decisions, different Caldus ending — not more test-only paths. Expand the world only after CI accepts this alternate finish.

**Playtest (parallel):** 2–3 non-devs, unguided. Notes feed clarity/difficulty/fun fixes. WebView/Railway remain the invite gate.

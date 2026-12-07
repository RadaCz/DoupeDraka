# Nightly development state

Live operational handoff. Vision, scope, and development order: [`design/GDD.md`](../design/GDD.md). This file records the branch tip and what is verified. It does not restate the GDD.

## Snapshot

| Field | Value |
|-------|--------|
| **Mode** | **Complete Player Experience**. Phase 1 Stages A–C closed at `d7339e7`. Phase 2 Class Identity (Fighter/Cleric/Wizard) shipped. **Phase 3A Generalized Open Intent** — Bandit Camp free-text skill fidelity + capabilities validation + Caldus consequence (local proof). Human playtest (2–3 non-devs) runs **in parallel**; it is a quality gate, not a coding blocker. |
| **Branch** | `agent/nightly-development` |
| **Branch tip** | This commit — Phase 3A: natural Bandit Camp text maps to Persuasion/Stealth/Intimidation via existing `skill_challenges`; ScenePackage `capabilities` used in validation; evidence → `vault_briefed_bandits` survives reload (`phase3a-bandit-open-intent.spec.ts`). Architecture map [`docs/ENGINE_EXTENSION_MAP.md`](ENGINE_EXTENSION_MAP.md). **CI on this new SHA is not claimed green.** Sanctuary stays unstaged. |
| **Design record** | [`design/GDD.md`](../design/GDD.md) — CPE mode; Phase 1 A–C closed; Phase 2 shipped; Phase 3A active. |
| **`main`** | Believe `git` / `origin/main`. No further agent merge. No Railway deploy from this line. |
| **Last verified green** | Tip `4b33087` — verify Actions before copying green onto later SHAs. Do not claim this Phase 3A SHA green until CI finishes. |
| **In progress** | Phase 3A Bandit free-text → consequence shipped locally. Next: deepen Open Intent / living-world consequences on the same chapter (no new rooms). Sanctuary unstaged. |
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

**Phase 3A (this tip):** Bandit Camp multi-approach free text → engine skill challenge → `bandit_shrine_evidence` → Caldus `vault_briefed_bandits` → reload (`phase3a-bandit-open-intent.spec.ts`). Capabilities snapshot consulted in proposal validation.

**Playtest (parallel):** 2–3 non-devs, unguided. Notes feed clarity/difficulty/fun fixes. WebView/Railway remain the invite gate.

# Alpha 1.0 — Development Ledger

Handoff between autonomous development sessions. Keep concise. Update after meaningful batches only.

## Current verified application baseline

| Field | Value |
|-------|--------|
| **Branch** | `main` |
| **Git tip (committed)** | `965a8d6` — Vault-entry hop resolves combat before Adventure Journal asserts |
| **Working tree** | Uncommitted combat-UI automation audit/repair (below) |
| **CI** | #302 on `965a8d6` was **in_progress** at last check (not claimed green here). #301 on `5dc78f7` passed. Regular e2e phase list still **excludes** `chapter-one-complete-ui.spec.ts`. |

## Completed player-visible capabilities (recent)

- Green-hand one-attempt + fact fulfill + Bandit prep (`5dc78f7`)
- Vault-entry `mapHopToNamed` combat-before-journal sync (`965a8d6`)
- **This working tree (uncommitted):**
  1. `resolveOpenCombatViaUi` uses `data-combat-action-id`, handles **Sprint**, 120s combat wall, structured decision logs, stream-failure diagnostics
  2. `syncCombatOrAdventurePlay` prefers already-visible combat/adventure — reload only when neither is present
  3. Runner phase for chapter-one-complete = Playwright 720s + 45s teardown buffer
  4. Focused `combat-ui-resolve.spec.ts` (UI explore → deck fight → terminate; no e2e combat seeds)

## Important incomplete / broken

- **Integrated Mini App UI journey (`chapter-one-complete-ui`) still unverified green** — do not re-run until combat driver focused check is green
- **Action-already-spent leftover across fights** (engine): `_exit_combat` omits `clear_economy_on_combat_end`; scripted starts omit `mark_player_turn_start` — documented, not fixed in this patch
- Physical Telegram WebView: **NOT VERIFIED**

## Highest-priority remaining work

1. Confirm focused `combat-ui-resolve` green, then one honest chapter-one-complete journey
2. Optional engine fix for leftover `action_used`
3. Commit when authorized

## Decisions not to repeat

- Do not assert Adventure Journal while `in_combat`
- Do not reload the Mini App when the combat deck is already visible
- Do not omit Sprint when out of melee with 0 movement remaining
- Do not let outer runner kill Playwright at the same deadline as the test timeout (no dumps)
- Do not burn 12 minutes waiting on a stuck combat click without diagnostics
- No commit/push/deploy without user request

## Last verification (focused)

```text
Committed baseline: 965a8d6
npm run typecheck:e2e → passed
pytest tests/test_e2e_runner_phase_timeouts.py → 2 passed
npm run test:e2e -- e2e/combat-ui-resolve.spec.ts → passed (~32s)
chapter_one_complete → NOT verified (full journey deferred on purpose)
```

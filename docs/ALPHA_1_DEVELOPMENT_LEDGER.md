# Alpha 1.0 — Development Ledger

Handoff between autonomous development sessions. Keep concise. Update after meaningful batches only.

## Current verified application baseline

| Field | Value |
|-------|--------|
| **Branch** | `main` |
| **Git tip (committed)** | `9b4e3c4` — E2E combat driver Sprint + diagnostics |
| **Working tree** | Uncommitted Alpha 1.0 recovery (below) — **local E2E matrix ALL PHASES PASS** |
| **CI** | Run **47532811875** (#303) on `9b4e3c4`: **failure**. Passed: `docker-alembic`, `frontend`, `backend`, `backend-postgres`, `backend-slow`. Failed: **`e2e`** (`bell-warden-ui.spec.ts` — engage chip missing after API fixture). No new CI run (not pushed). |

## Root cause fixed this session (not yet committed)

`syncCombatOrAdventurePlay()` treated a visible Adventure Journal as synchronized. That only proved an old screen was mounted — **not** that React refreshed after out-of-band API fixture mutations.

Also: Czech journal `aria-label` did not match the E2E journal regex (ASCII vs `dobrodružn…`), so sync reloaded off a live Adventure screen and stalled on Overview for `cs` specs.

Correction:

1. **`refreshAdventureUiAfterFixtureMutation`** — after fixture while `in_combat === false`.
2. **`refreshCombatUiAfterFixtureMutation`** — after fixture while `in_combat === true` (keep visible deck; else reload).
3. **`ADVENTURE_JOURNAL` regex** accepts ASCII and diacritic Czech; i18n → `Dobrodružný deník`.
4. **`syncCombatOrAdventurePlay`** — no blind reload when Overview chrome present; Continue + Adventure-tab fallback while polling.

## Completed player-visible capabilities (recent)

- Green-hand / Bandit / vault hop / Sprint driver (`5dc78f7` → `965a8d6` → `9b4e3c4`)
- **This working tree:**
  1. Combat tactical short hints are player-readable EN (+ Czech maps)
  2. Czech combat movement tooltips + Adventure journal diacritics
  3. Bell Warden UI fixture refresh + hardened readiness/chip asserts (victory still UI combat deck)
  4. Sprint path asserted in `combat-ui-resolve` via Step-back → Sprint

## Important incomplete / broken

- **Continuous UI Chapter One journey (`chapter-one-complete-ui`)**: NOT verified; not in regular CI e2e phase list
- **Engine leftover `action_used` across fights**: documented, not fixed
- **Physical Telegram WebView**: NOT VERIFIED
- **Remote CI on this working tree**: NOT run (no push)

## Highest-priority remaining work

1. Commit/push when authorized → confirm GitHub CI green on the recovery patch
2. Honest continuous `chapter-one-complete-ui`
3. Optional engine `action_used` clear on combat end
4. Physical Telegram WebView pass

## Decisions not to repeat

- Do not treat a visible Adventure Journal as proof of post-fixture React sync
- Do not reload when the combat deck is already visible
- Match Czech journal labels with and without diacritics in E2E locators
- Do not weaken Bell Warden chip gates or victory asserts
- No commit/push/deploy without user request

## Last verification (evidence)

```text
Committed baseline: 9b4e3c4
CI #303 / 47532811875: FAILED (e2e / bell-warden-ui); other jobs passed
npm run typecheck:e2e → passed
vitest combatTacticalHint + chips-followup + combatV2.acceptance → 22 passed
npm run test:e2e → ALL PHASES PASS (~17m)
  1–4 chapter-journey PASS (incl. bell-warden-ui ~51s; chapter_one_complete on fixture+UI boss path)
  5–8 combat-saves PASS
  9–10 combat-screenshots PASS
  11 adventure-visuals PASS
  12 e2e-smoke PASS (441s)
chapter_one_complete via continuous UI journey → NOT verified
Physical Telegram WebView → NOT verified
```

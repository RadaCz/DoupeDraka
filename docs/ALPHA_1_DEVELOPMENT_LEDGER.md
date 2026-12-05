# Alpha 1.0 — Development Ledger

Handoff between autonomous development sessions. Keep concise. Update after meaningful batches only.

## Current verified application baseline

| Field | Value |
|-------|--------|
| **Branch** | `main` |
| **Git tip (committed)** | `2b2ac7c` — Czech recovery diacritics, bandit evidence story XP, post-victory Caldus report |
| **Working tree** | Uncommitted exploration-depth + journey unblock batch (below) |
| **CI** | #299 on `2b2ac7c` — **all 6 jobs passed**. Regular e2e phase list still **excludes** `chapter-one-complete-ui.spec.ts`. |

## Completed player-visible capabilities (recent)

- Fair L1 Bandit fail-forward + tier gates (`bed53a9`)
- State-aware location atmosphere (`a9cc7cb`)
- Short vs long rest UX (`403d267`)
- Czech recovery diacritics + evidence +50 XP + Caldus victory report (`2b2ac7c`)
- **This working tree (uncommitted):**
  1. **Green hand map fragment** follow-up after shrine bowl clue (ask Caldus / Investigation study, fail-forward smudge, Nib reaction, −2 Bandit social DC, chips + campaign facts)
  2. **Bandit fail-forward chip primacy** — Attack captain priority 95 over wounded-bandit moral chips
  3. **Combat victory overlay auto-dismiss** (~2.8s + Escape) so victory modal cannot soft-lock adventure chips

## Important incomplete / broken

- **Integrated Mini App UI journey (`chapter-one-complete-ui`) still unverified green**
  - Diagnostic run #1: TIMEOUT 720s — Bandit Camp after dual skill fail; moral chips led the row
  - Retest #2 (after chip primacy): TIMEOUT 720s — screencast end frame was **Victory** modal for Alerted bandit captain still open (Continue adventure). Product auto-dismiss added; **third full journey retest not run** (session budget: one diagnostic + one retest)
- Physical Telegram WebView: **NOT VERIFIED**
- Other post-discovery loops outside shrine/bandit still thin

## Highest-priority remaining work

1. Re-run `chapter-one-complete-ui` after victory auto-dismiss lands (expect past Bandit captain)
2. Commit when authorized
3. Prep payoff visibility in live Bell Warden fight

## Decisions not to repeat

- Do not present explore cooldown as healing language
- Do not hide short rest behind free-text only
- Do not weaken `i18nCsDiacritics` to pass CI
- Do not claim full UI Chapter One completion without a fresh-character UI journey pass
- Do not bury fail-forward combat under moral chips
- Do not leave combat victory modal blocking chips indefinitely
- Do not inflate journey timeouts or replace UI play with API progression shortcuts
- No commit/push/deploy without user request

## Last verification (focused)

```text
GitHub CI #299 on 2b2ac7c → all 6 jobs passed

pytest tests/test_green_hand_map.py → 8 passed
npx vitest run src/i18n/i18nCsDiacritics.test.ts → 3 passed
npm run typecheck → succeeded (after victory auto-dismiss)

chapter-one-complete-ui.spec.ts
  run #1 → TIMEOUT 720s (moral chips led fail-forward)
  run #2 → TIMEOUT 720s (victory modal soft-lock after alerted captain)
  run #3 → not executed this cycle
```

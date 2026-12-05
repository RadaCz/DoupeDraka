# Alpha 1.0 — Development Ledger

Handoff between autonomous development sessions. Keep concise. Update after meaningful batches only.

## Current verified application baseline

| Field | Value |
|-------|--------|
| **Branch** | `main` |
| **Git tip (committed)** | `403d267` — short rest discoverability + recovery choice clarity |
| **Working tree** | Uncommitted batch below (not on remote) |
| **CI** | #298 on `403d267`: **frontend failed** (`i18nCsDiacritics.test.ts` — ASCII Czech recovery strings). Backend / postgres / docker / slow **green**. E2E still **in progress** at last check (cannot claim full CI green). |

## Completed player-visible capabilities (recent)

- Fair L1 Bandit fail-forward + universal tier gates (`bed53a9`)
- State-aware location atmosphere (`a9cc7cb`)
- Short vs long rest UX **committed** in `403d267`
- **This working tree (uncommitted):**
  1. Czech recovery diacritics fixed (`Krátký`/`Dlouhý odpočinek`, `zraněný`, `dopřej`, …) — diacritics test passes locally
  2. One-time **+50 story XP** when shrine ledger is secured (stealth / social / captain) — skill paths reach L3 without vault survey grind
  3. UI journey helpers: travel hop errors no longer swallowed; vault descent avoids survey grind once story award + level ≥ 3
  4. Post-victory **report to Caldus**: boss text points to shrine; chip + dialogue; no more “Warden still waits” after `chapter_one_complete`; deeper-rhythm tease for continuing

## Important incomplete / broken

- **Integrated Mini App UI journey (`chapter-one-complete-ui`) NOT yet verified** this cycle — fresh-character UI path through reload remains the open P0 for claiming Chapter One complete via UI-only play
- CI #298 frontend failure unfixed on remote until diacritics (+ related) commit lands
- `bell-warden-ui.spec.ts` still fixture-prep based
- Map reference `arrival_beat` remains static catalog text
- Physical Telegram WebView: **NOT VERIFIED**
- Exploration after one-time discoveries still thin (not addressed this batch)

## Highest-priority remaining work

1. Commit/push when authorized (unblocks CI frontend)
2. Green `chapter-one-complete-ui` under 720s via product + honest helper efficiency (not timeout inflation / API shortcuts)
3. Connected pain after journey: prep payoff visibility in boss fight, post-discovery exploration depth

## Decisions not to repeat

- Do not present explore cooldown as healing language
- Do not hide short rest behind free-text only
- Do not weaken `i18nCsDiacritics` to pass CI
- Do not claim full UI Chapter One completion without a fresh-character UI journey pass
- Do not leave post-victory Caldus dialogue claiming the Warden still waits
- No commit/push/deploy without user request

## Last verification (focused)

```text
npx vitest run src/i18n/i18nCsDiacritics.test.ts src/quests/questStory.test.ts
→ 6 passed

npm run typecheck && npm run typecheck:e2e
→ succeeded

pytest tests/test_sprint23_skill_challenges.py
→ 14 passed (incl. stealth evidence → L3 without survey)

pytest tests/test_chapter_one_aftermath.py
→ 3 passed

pytest tests/test_sprint38_engine_chapter_integration.py
→ 1 passed
```

Integrated Mini App journey **not** yet run to green this cycle.
GitHub CI #298 **not** green (frontend fail on committed tip; fix local only).

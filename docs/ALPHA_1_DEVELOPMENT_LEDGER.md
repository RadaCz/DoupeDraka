# Alpha 1.0 — Development Ledger

Handoff between autonomous development sessions. Keep concise. Update after meaningful batches only.

## Current verified application baseline

| Field | Value |
|-------|--------|
| **Branch** | `main` |
| **Git tip (committed)** | `7483d27` — green-hand shrine follow-up, Bandit chip priority, victory overlay auto-dismiss |
| **Working tree** | Uncommitted follow-up correctness batch (below) |
| **CI** | #300 on `7483d27` — **all 6 jobs passed**. Regular e2e phase list still **excludes** `chapter-one-complete-ui.spec.ts`. |

## Completed player-visible capabilities (recent)

- Fair L1 Bandit fail-forward + tier gates (`bed53a9`)
- State-aware location atmosphere (`a9cc7cb`)
- Short vs long rest UX (`403d267`)
- Czech recovery diacritics + evidence +50 XP + Caldus victory report (`2b2ac7c`)
- Green-hand shrine follow-up + Bandit fail-forward chip primacy + combat victory overlay auto-dismiss (`7483d27`)
- **This working tree (uncommitted follow-up to `7483d27`):**
  1. **One-attempt Investigation study** — after `green_hand_smudged`, study does not re-roll; Caldus finishes the clue
  2. **Campaign fact lifecycle** — smudged fact marked `fulfilled` when lore is granted; active recall keeps only identified brand
  3. **Fragment fiction** — map fragment stays structured evidence/quest flags (not a pack item); narration no longer claims inventory
  4. **Bandit prep clarity** — green-hand success/Caldus copy says use the brand **before** confronting the captain; −2 social DC unchanged; alert+lore combine to base DC
  5. **Victory overlay verify** — focused vitest confirms 2.8s auto-dismiss + Escape; App clears `combatVictory`

## Important incomplete / broken

- **Integrated Mini App UI journey (`chapter-one-complete-ui`) still unverified green**
  - Prior diagnostics under `7483d27` line: Bandit moral-chip bury (fixed) then Victory modal soft-lock (auto-dismiss shipped)
  - Follow-up honesty run (this batch): **FAIL ~60s** after `vault_briefed_bandits` — reached Vault of Echoes with scripted Kobold fight (`vault_first_descent_spawned`), then helper `mapHopToNamed` → `backToAdventure` required adventure journal while combat screen was up. **Test sync**, not a soft-lock; player can still fight (Advance / End turn visible). Secondary note: arrival showed Action already spent.
- Physical Telegram WebView: **NOT VERIFIED**
- Other post-discovery loops outside shrine/bandit still thin

## Highest-priority remaining work

1. Fix vault-entry combat handoff in `mapHopToNamed` / `backToAdventure` (resolve combat before requiring journal), then re-run the journey once
2. Commit when authorized
3. Prep payoff visibility in live Bell Warden fight

## Decisions not to repeat

- Do not present explore cooldown as healing language
- Do not hide short rest behind free-text only
- Do not weaken `i18nCsDiacritics` to pass CI
- Do not claim full UI Chapter One completion without a fresh-character UI journey pass
- Do not bury fail-forward combat under moral chips
- Do not leave combat victory modal blocking chips indefinitely
- Do not allow free Investigation re-rolls after a smudged fragment (`state_changed=False` billing loophole)
- Do not leave contradictory active campaign facts after fail-forward completion
- Do not invent sellable inventory items just to match flavor text
- Do not inflate journey timeouts or replace UI play with API progression shortcuts
- No commit/push/deploy without user request

## Last verification (focused)

```text
GitHub CI #300 on 7483d27 → all 6 jobs passed (committed baseline)

pytest tests/test_green_hand_map.py → 9 passed
  (one-attempt study, fact fulfill + recall, alert+lore DC, chip gating)
npx vitest run src/components/TurnMoments.combat.test.tsx → 4 passed
  (2.8s auto-dismiss + Escape; rewards still visible before dismiss)

chapter-one-complete-ui.spec.ts
  honesty run after this follow-up → FAIL 60s (NOT GREEN)
  last completed player path: bell → bandit evidence+refuse → Caldus ledger → recover → vault entry combat
  blocker: test sync — journal assert during vault_first_descent combat; do not claim chapter_one_complete
```

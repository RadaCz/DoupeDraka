# Closed alpha playtest notes — Chapter One

Prepared after Alpha Stage A–C Mini App vertical slices. **Physical Telegram WebView is still NOT VERIFIED** (Playwright ≠ WebView).

## What to invite players to do

1. Open the Mini App → create a hero (wizard).
2. Play Chapter One in Lite (free): cellar → shrine/market → decisions → vault → Bell Warden.
3. Use free text in Czech or English when chips feel incomplete; chips should help, not cage.
4. Leave mid-adventure, reopen, continue the same character.
5. After the Warden falls, return to Caldus and tell him — listen for the deeper-rhythm coda.

## What should feel true

| Beat | Expectation |
|------|-------------|
| Cellar panel | Free-text inspect marks a lasting clue |
| Caldus / Nib | Bell quest through Market, return unlocks Vault |
| Altar / bandit morals | Choices echo later (Market favor / refuse aftermath) |
| Mara | Corridor warning can matter at the river |
| Combat | Flee/win returns to exploration with honest Scene Context |
| Finale | Vault descent → Pit → chapter complete → Caldus report persists after reload |

## Known gaps (honest)

- Physical Telegram WebView / device QA — **open**
- Railway runtime SHA vs tip — confirm before invites
- Normal paid narration — contract exists; production smoke **not** playtest-critical for Lite invitees
- Optional Crypt/River paths are playable where shipped; not required to finish Chapter One
- Visual polish continues against `design/visual-reference/play-screen-fantasy-target.jpg`

## Evidence (automated Mini App)

- Stage A: `frontend/e2e/alpha-chapter-ui-stage-cellar.spec.ts`
- Stage B: `frontend/e2e/alpha-chapter-ui-stage-market.spec.ts`
- Stage C: `frontend/e2e/alpha-chapter-ui-stage-finale.spec.ts`
- Full critical gate: `frontend/e2e/chapter-one-complete-ui.spec.ts`
- Screenshots: `docs/pr-screenshots/alpha-chapter-ui/` @ 320/375/430

## Invite checklist

- [ ] Tip CI green SHA matches the build players receive
- [ ] Lite is default / free
- [ ] 10–15 players; collect fun/clarity notes + soft-locks
- [ ] At least one Czech free-text path and one English path tried by humans
- [ ] Manual Telegram WebView pass on one Android + one iOS device

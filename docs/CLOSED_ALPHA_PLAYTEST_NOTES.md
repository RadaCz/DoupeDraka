# Closed alpha playtest notes — Chapter One (RC)

**Living.** This is the owner checklist for friends-ready closed alpha. Doc map: [`DOC_TRUTH_MAP.md`](DOC_TRUTH_MAP.md).

**Phase:** Closed Alpha **1.0 release candidate** after PR #49 → `main` @ `48bfe37`.  
**Physical Telegram WebView is still NOT VERIFIED** (Playwright ≠ WebView).  
**Railway runtime SHA is NOT VERIFIED** — do not claim production matches `main` until checked in Railway.  
**UI agents:** open `docs/product-reality-check-screenshots/` and `docs/pr-screenshots/` images when changing Play chrome — paths alone are not a visual gate.

## Merge / CI honesty

| Fact | Value |
|------|--------|
| `origin/main` | `48bfe37` Merge Alpha 1.0 Chapter One Mini App |
| Merge-commit CI | [#47641720403](https://github.com/RadaCz/DoupeDraka/actions/runs/47641720403) **GREEN** (10/10 jobs) |
| Critical gate | `chapter-one-complete-ui` in **critical** suite — PASS on merge |
| Alpha Stage A/B/C | `alpha-chapter-ui-stage-*.spec.ts` in **regression** suite — PASS on merge |
| Green PR tip ≠ merge CI | Verified on **merge SHA** `48bfe37`, not only the pre-merge PR head |

## What to invite players to do

1. Open the Mini App → create a hero (wizard or fighter).
2. Play Chapter One in **Lite** (free): cellar → shrine/market → decisions → vault → Bell Warden.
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

## Evidence (automated Mini App)

- Stage A: `frontend/e2e/alpha-chapter-ui-stage-cellar.spec.ts`
- Stage B: `frontend/e2e/alpha-chapter-ui-stage-market.spec.ts`
- Stage C: `frontend/e2e/alpha-chapter-ui-stage-finale.spec.ts`
- Full critical gate: `frontend/e2e/chapter-one-complete-ui.spec.ts`
- Responsive RC: `frontend/e2e/play-layout.spec.ts` @ 320/375/430 → `docs/pr-screenshots/rc-responsive/`
- Alpha screenshots: `docs/pr-screenshots/alpha-chapter-ui/`
- Combat / Character chrome: `docs/pr-screenshots/fantasy-combat-character/`

## Manual Telegram WebView smoke — Android + iOS

Record **PASS / FAIL / BLOCKED / NOT TESTED** per platform. One Android PASS ≠ iOS PASS.

### Preflight (facilitator)

- [ ] Railway dashboard: deploy branch is **`main` only** (not `agent/nightly-development`)
- [ ] Railway runtime SHA recorded: `________` (must match invited `main` tip, currently expect `48bfe37` or later intentional main)
- [ ] BotFather Mini App URL points at that Railway host
- [ ] Lite is default; no paid provider required for this invite

### Shared smoke (run on **Android** and **iOS**)

| # | Step | Expect |
|---|------|--------|
| W1 | `/start` → Open Mini App | Loads; theme; no blank WebView |
| W2 | Create hero | Wizard completes; active character saved |
| W3 | Enter Adventure / Play | Scene Context visible; location badge readable at phone width |
| W4 | Composer | Input usable; send works; keyboard does not permanently hide composer |
| W5 | Free-text (CS or EN) | Engine outcome appears; rejected/clarification does not mutate world |
| W6 | Action chips | Chips tappable; swipe if row scrolls; no dead overlap over composer |
| W7 | Mid-session close + reopen | Resume same hero / location |
| W8 | Combat (any Ch1 fight) | Turn banner; HP; return to exploration Scene Context |
| W9 | Save path to vault / Warden if time | Chapter progress persists after kill+reopen |
| W10 | Overview at 0 HP (if reached) | Setback + Continue revive — not “chapter over” |
| W11 | Nav tabs | Overview / Adventure / Character / More usable |

Fill results in [`TELEGRAM_PHONE_QA.md`](TELEGRAM_PHONE_QA.md) platform table.

## Invite checklist

- [ ] Merge/main CI green SHA matches the build players receive (**Railway SHA confirmed**)
- [ ] Lite is default / free
- [ ] 10–15 players; collect fun/clarity notes + soft-locks
- [ ] At least one Czech free-text path and one English path tried by humans
- [ ] Manual Telegram WebView pass on one Android + one iOS device

**Friends-facing short checklist (CS+EN):** [`FRIENDS_PLAYTEST_GUIDE.md`](FRIENDS_PLAYTEST_GUIDE.md) — copy/paste blurb, weak UI honesty, feedback format, `main` vs nightly gap, screenshot map.

## Known gaps (honest)

- Physical Telegram WebView / device QA — **open**
- Railway runtime SHA vs `main` — **unverified**
- Normal paid narration — contract exists; **not** playtest-critical for Lite invitees
- Optional Crypt/River paths playable where shipped; not required to finish Chapter One
- Visual polish continues against `design/visual-reference/play-screen-fantasy-target.jpg` (RC fixed chip fade + Scene Context crush; scenic CSS atmosphere only — no binary art)

## Ready for human playtest?

**CONDITIONAL** — automated merge CI green + Mini App path shipped; **block invites** until Railway SHA + Android/iOS WebView smoke are filled. See [`FRIENDS_PLAYTEST_GUIDE.md`](FRIENDS_PLAYTEST_GUIDE.md) for the friends-ready verdict and build gap (`main` `48bfe37` vs nightly tip).

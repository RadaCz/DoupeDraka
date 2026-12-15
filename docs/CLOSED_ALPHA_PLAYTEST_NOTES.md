# Closed alpha playtest notes — Chapter One (RC)

**Living.** This is the owner checklist for friends-ready closed alpha. Doc map: [`DOC_TRUTH_MAP.md`](DOC_TRUTH_MAP.md).

**Phase:** Closed Alpha **1.0 release candidate** — friends invite target is `main`; coding tip is `agent/nightly-development`.  
**Physical Telegram WebView is still NOT VERIFIED** (Playwright ≠ WebView).  
**Railway runtime SHA is NOT VERIFIED** — do not claim production matches `main` until checked in Railway.  
**UI agents:** open `docs/product-reality-check-screenshots/` and `docs/pr-screenshots/` images when changing Play chrome — paths alone are not a visual gate.

## Merge / CI honesty

| Fact | Value |
|------|--------|
| `origin/main` (invite target) | `7a57620` — Ch1 coding tip merge (tree matches prior green nightly coding tip) |
| Nightly tip (not for friends until merged) | Follow [`NIGHTLY_DEVELOPMENT_STATE.md`](NIGHTLY_DEVELOPMENT_STATE.md) — currently class-shaped camp/crypt slices |
| Critical gate | `chapter-one-complete-ui` + Alpha Stage A–C + four class Vertical Finish specs |
| Railway / WebView | Still **NOT VERIFIED** — invites remain conditional |

## What to invite players to do

1. Open the Mini App → create a hero (**try at least one of fighter / rogue / cleric / wizard** across the group).
2. Play Chapter One in **Lite** (free): cellar → shrine/market → decisions → vault → Bell Warden.
3. Use free text in Czech or English when chips feel incomplete; chips should help, not cage.
4. Leave mid-adventure, reopen, continue the same character.
5. After the Warden falls, return to Caldus and tell him — listen for the deeper-rhythm coda.

## Focused questions (facilitator — after session)

Ask without coaching. One line each is enough:

1. At the **Bandit Camp**, did you feel you could choose steel vs sneak/talk, or did the UI force one path?
2. In the **Forgotten Crypt**, did studying the relic feel like *your* class (History/lore vs search), or a generic button?
3. Did earlier morals (altar / wounded bandit / captive) change **later options**, not only dialogue?
4. Where did you first feel stuck or guess the “correct” verb?
5. After reload, did the world still match what you remembered?
6. Would you open the Mini App again tomorrow for another session? Why / why not?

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
- [ ] Railway runtime SHA recorded: `________` (must match invited `main` tip; current invite target `main` = `7a57620`)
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
| W7 | Mid-session close + reopen | Swipe-close Mini App (keep Telegram running) → reopen bot → **Continue**; same hero + location (detail: [`TELEGRAM_PHONE_QA.md`](TELEGRAM_PHONE_QA.md) N4 short) |
| W8 | Combat (any Ch1 fight) | Turn banner; HP; return to exploration Scene Context |
| W9 | Save path to vault / Warden if time | After vault/Warden progress: **force-stop Telegram** → reopen → progress + `chapter_one_complete` persist ([`TELEGRAM_PHONE_QA.md`](TELEGRAM_PHONE_QA.md) N4 + W9) |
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
- Visual polish continues against `design/visual-reference/play-screen-fantasy-target.jpg` (RC fixed chip fade + Scene Context crush). **Location plates:** all 9 Chapter One WebPs are wired and browser-load checked (`design/location-art/README.md`); physical WebView crop and visual-quality review remain part of device QA.

## Ready for human playtest?

**CONDITIONAL** — invite target `main` @ `7a57620`; **block invites** until Railway runtime SHA is confirmed and Android/iOS WebView smoke (W1–W11, N3–N6) are filled. Exact owner asks below. Friends-play blind spots tracked in [`NIGHTLY_DEVELOPMENT_STATE.md`](NIGHTLY_DEVELOPMENT_STATE.md). See [`FRIENDS_PLAYTEST_GUIDE.md`](FRIENDS_PLAYTEST_GUIDE.md).

### Exact owner asks (access/decision required)

1. **Railway:** open the service → confirm deploy source is `main` only → paste **runtime SHA** here: `________` (must equal invited `main` tip).
2. **WebView:** run W1–W11 on **one Android** and **one iOS** Telegram build; mark PASS/FAIL in [`TELEGRAM_PHONE_QA.md`](TELEGRAM_PHONE_QA.md).
3. **Art direction (optional, not invite-blocking):** Review the 9 shipped painted plates in Telegram WebView at phone widths for crop, contrast, and scene readability. See [`LOCATION_ART_BRIEFS.md`](LOCATION_ART_BRIEFS.md) and [`design/location-art/README.md`](../design/location-art/README.md).

**Session expectations for facilitators:** plan **45–90 minutes** for a focused first-session slice; full Chapter One can approach **~2 hours** with exploration. Lite offline turns are typically **~25 s** per action (narration generation) — set friend expectations accordingly.

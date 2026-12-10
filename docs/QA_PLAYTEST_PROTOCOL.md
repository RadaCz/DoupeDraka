# QA & playtest protocol — Doupě Draka (SSOT)

**Living operational checklist** for **physical Telegram Mini App** QA and friend invites.  
**Playwright ≠ Telegram WebView.** Automated E2E/Vitest/pytest are regression proxies only — they do not replace phone smoke.

**Authority stack:** tip / CI / product queue → [`NIGHTLY_DEVELOPMENT_STATE.md`](NIGHTLY_DEVELOPMENT_STATE.md). Short HEAD mirror → [`REPO_STATUS_CURRENT.md`](REPO_STATUS_CURRENT.md).

**Detail handouts (unchanged — use alongside this file):**

| Doc | Role |
|-----|------|
| [`CLOSED_ALPHA_PLAYTEST_NOTES.md`](CLOSED_ALPHA_PLAYTEST_NOTES.md) | Invite target, W1–W11 smoke, facilitator questions, merge honesty |
| [`TELEGRAM_PHONE_QA.md`](TELEGRAM_PHONE_QA.md) | Per-platform result table, scenarios 1–11 + Lite/Normal N1–N6 |
| [`FRIENDS_PLAYTEST_GUIDE.md`](FRIENDS_PLAYTEST_GUIDE.md) | CS+EN copy for friends, gates, rate limits, session time honesty |

**Superseded (archived — content merged here):** [`archive/qa/PHYSICAL_TELEGRAM_QA_V1.md`](archive/qa/PHYSICAL_TELEGRAM_QA_V1.md), [`archive/qa/PHYSICAL_TELEGRAM_QA_V2.md`](archive/qa/PHYSICAL_TELEGRAM_QA_V2.md), [`archive/qa/TELEGRAM_MOBILE_QA_V1.md`](archive/qa/TELEGRAM_MOBILE_QA_V1.md).

---

## 1. When to use this protocol

| Goal | Minimum bar |
|------|-------------|
| **Closed Alpha / friends invite** | Railway runtime SHA = invited `main` tip + W1–W11 PASS on **one Android** and **one iOS** + facilitator gates in CLOSED_ALPHA |
| **First 20 minutes / RC feel** | §4 fifteen-minute scenario + §5 closing questions; no open P0/P1 on tested platform |
| **Regression after UI/i18n/Telegram chrome** | §3 technical layer + §4 smoke subset + affected screen checklist in §6 |
| **Nightly tip (not on Railway)** | Same checks on staging URL; do **not** invite friends until owner merges to `main` and Railway SHA matches |

---

## 2. Session metadata (fill before start) / Metadata session

| Field | Value |
|-------|--------|
| Date / time | |
| Tester | |
| Device model | |
| OS + version | Android ___ / iOS ___ |
| Telegram app version | |
| TG theme (light / dark / auto) | |
| Viewport (W×H px) | |
| UI language | CS / EN / both (two runs if both) |
| Narrator tier | Lite / Normal |
| Character (name, class, ID if visible) | |
| **Git HEAD** (`git rev-parse --short HEAD`) | |
| Mini App URL (staging / prod) | |
| Railway runtime SHA (facilitator) | |
| Session length (target ≥ 15 min) | |
| WebView console errors | yes/no + note |

**Screenshot on every FAIL** and on steps marked 📸.  
Name: `YYYY-MM-DD_platform_step_description.png`

---

## 3. Facilitator preflight / Před startem

| # | Check | CS | EN |
|---|--------|----|----|
| F1 | Railway deploy source = **`main` only** (not `agent/nightly-development`) | | |
| F2 | Railway **runtime SHA** recorded and equals invite target (`main` tip in STATE / CLOSED_ALPHA) | | |
| F3 | BotFather `MINI_APP_URL` → that host; Web App button works | | |
| F4 | API + valid `BOT_TOKEN` | | |
| F5 | Default **Lite** for playtest; Normal only with provider + facilitator topup if testing billing | | |
| F6 | Isolated test account or new hero | | |
| F7 | Screenshots allowed; status bar time visible | | |

**Invite readiness:** do not claim YES until F2 + at least one Android and one iOS complete W1–W11 (see CLOSED_ALPHA). Record platforms in TELEGRAM_PHONE_QA.

---

## 4. Telegram technical layer (phone-only)

Result codes: **PASS** / **FAIL** / **BLOCKED** / **NOT TESTED**.

| ID | Check | Expectation |
|----|--------|-------------|
| T1 | Open Mini App from bot | No blank WebView; `WebApp.ready`, expand |
| T2 | Bottom safe area | Bottom nav above home indicator / gesture bar |
| T3 | Top safe area | System time and Close not covered by content (📸 home + play) |
| T4 | Keyboard on Play | Composer + Send stay usable; layout recovers after dismiss |
| T5 | Sub-screen back (Map from More) | TG Back or in-app back — no double-stack confusion |
| T6 | Background Telegram → return | Same hero; no duplicate committed turn |
| T7 | (Optional) MainButton | Shows Send when field non-empty; same idempotency as UI Send |
| T8 | Dark lock vs TG light theme | No white cards when Telegram uses light theme (📸 journal, character, map) |

---

## 5. RC smoke — W1–W11 (Android **and** iOS separately)

Canonical table lives in [`CLOSED_ALPHA_PLAYTEST_NOTES.md`](CLOSED_ALPHA_PLAYTEST_NOTES.md). Summary:

| # | Step | Expect |
|---|------|--------|
| W1 | `/start` → Open Mini App | Loads; theme OK |
| W2 | Create hero | Wizard completes; character saved |
| W3 | Enter Play / Adventure | Scene Context; location readable at 320–430 px width |
| W4 | Composer | Send works; keyboard does not permanently hide input |
| W5 | Free text CS or EN | Engine outcome; reject/clarify does **not** mutate world |
| W6 | Action chips | Tappable; no overlap blocking composer |
| W7 | Close Mini App → reopen → Continue | Same hero + location |
| W8 | Any Ch1 combat | Turn banner; HP; return to exploration context |
| W9 | Vault/Warden progress + force-stop TG | Reload preserves progress / chapter flags |
| W10 | Overview at 0 HP (if reached) | Setback + revive — not false chapter over |
| W11 | Nav tabs | Overview / Play / Character / More usable |

**Lite/Normal streaming (phone):** scenarios **N1–N6** in [`TELEGRAM_PHONE_QA.md`](TELEGRAM_PHONE_QA.md) — required before trusting mid-stream kill/recovery.

---

## 6. Fifteen-minute guided scenario (existing mechanics only)

Start timer after W1. Target **≥ 15 min** continuous play without devtools. Note time per row.

| Step | Action (engine / UI) | Verify |
|------|----------------------|--------|
| 1 | `/start` → Open Mini App | T1–T3, W1 |
| 2 | New hero or existing; **Lite** | W2 |
| 3 | Overview → Continue to Play | W3 |
| 4 | `search` / Explore chip | Journal beat; single stream per send |
| 5 | `inspect` door or stonework | No double-send on double-tap |
| 6 | Settings → **CS**; return to Play | Diakritika in UI chrome |
| 7 | Travel (chip or Map → depart) to connected location | Map + Play location agree |
| 8 | `talk to Mara` or Talk chip in corridor | Quest/UI flags honest |
| 9 | Map: graph, sheet, quest marker | Vault locked until engine unlocks |
| 10 | Quests: milestones, “what you know” | No spoiler flags / raw IDs |
| 11 | Character: inventory, equip held weapon rules | Engine-aligned HP/AC/XP |
| 12 | Healing potion if in inventory (else N/A) | Use only when engine allows |
| 13 | Trigger combat → complete encounter | C5: no action spam on enemy turn |
| 14 | Journal: Combat + Story filters; mechanic fold | No raw JSON in prose |
| 15 | Tools / grimoär (class-dependent) | Known vs catalog-only honest |
| 16 | Continue story (Market / Shrine / talk Caldus or Nib if available) | Moral/quest continuity feels earned |
| 17 | **≥ 15:00** — §7 questions; quick TG **light** theme pass on journal cards | T8 |

---

## 7. Closing questions (facilitator) / Závěrečné otázky

After session (also see focused questions in CLOSED_ALPHA):

| Question | Answer |
|----------|--------|
| When did you not know what to do? | |
| When did CS/EN or diacritics hurt readability? | |
| White surfaces under light Telegram theme? | |
| Safe area / keyboard issues? | |
| Would you open the Mini App again tomorrow? Why / why not? | |
| Bandit camp: steel vs sneak/talk felt like a real choice? | |
| Crypt / relic: class-shaped or generic? | |
| Did earlier morals change **later options**, not only dialogue? | |

---

## 8. Screen checklist (condensed — full depth in archived V1/V2)

Use when doing a deep pass beyond W1–W11. Default every cell **NOT TESTED** until filled on device.

**Severity on FAIL:** P0 = blocker · P1 = major · P2 = polish · P3 = minor.

| Area | P0 examples |
|------|-------------|
| Overview (`home`) | Blank load; Continue broken; quest spoiler before time |
| Play (`game`) | Double commit; stream never completes; explore broken |
| Combat | Cannot attack/flee when engine allows; state desync after fight |
| Character | HP/AC/XP wrong vs engine; equip breaks inventory |
| Journal / Quest | Duplicate beats after navigation; flag IDs in player text |
| Map | Travel action missing; vault visible before unlock |
| Settings / i18n | Language switch loses in-flight turn state |

**Navigation map (current build):** `home` · `game` · `character` · `more` → journal, quests, map, tools, settings, campaign; wizard at `create`.

---

## 9. Bug report template / Zápis defektu

```
ID: QA-YYYY-MM-DD-##
Screen:
Repro steps:
Expected:
Actual:
Screenshot / video:
Severity: P0 | P1 | P2 | P3
UI language / TG theme:
Device + Telegram version:
Git HEAD:
Railway SHA:
```

| ID | Screen | Sev | Status |
|----|--------|-----|--------|
| | | | |

---

## 10. Automation reference (not phone acceptance)

Run after code changes; numbers vary by CI — cite run locally.

```powershell
cd DoupeDraka
python -m pytest -q
cd frontend
npm run test -- --run
npm run build
npm run test:e2e
```

**Mobile-related E2E:** `mobile-text-first.spec.ts`, `mobile-viewports.spec.ts` (320–430 widths), `play-layout.spec.ts`, `chapter-one-complete-ui.spec.ts`, Alpha stage specs — see CLOSED_ALPHA evidence table.

**Unit proxies:** `telegramWebApp.test.ts` (safe area, dark lock), locale/journal display tests.

---

## 11. Session verdict / Verdikt

| Verdict | Condition |
|---------|-----------|
| **READY for closed beta (10–15 players)** | W1–W11 PASS on ≥1 Android **and** ≥1 iOS; Railway SHA confirmed; no open P0/P1 on those platforms |
| **READY for First 20 Minutes label** | §5–§7 complete on one physical device; P0/P1 closed |
| **NOT READY** | Any mandatory section FAIL or physical tests not run |

**Current project honesty (check STATE):** physical WebView and Railway SHA are often **NOT VERIFIED** until owner pastes evidence — default **NOT READY** for mass invite.

---

## 12. Czech quick guide for testers / Rychlý návod

1. Vyplň metadata §2 a preflight §3.  
2. Na **Androidu** i **iOS** zvlášť projdi W1–W11 (§5).  
3. Pokud zbývá čas: §6 patnáctiminutový scénář + N1–N6 v TELEGRAM_PHONE_QA.  
4. Každý FAIL: screenshot + §9.  
5. Výsledek zapiš do tabulky v TELEGRAM_PHONE_QA; pozvánky pro kamarády až po gatech ve FRIENDS_PLAYTEST_GUIDE.

*Consolidated 2025-12-10 from PHYSICAL_TELEGRAM_QA V1/V2 and TELEGRAM_MOBILE_QA_V1; living invite detail remains in CLOSED_ALPHA, TELEGRAM_PHONE_QA, FRIENDS.*
# Friends playtest guide / Průvodce pro kamarády

**Status:** **CONDITIONAL** — invite only after facilitator gates below.  
**Lite only.** Free narration. Do **not** ask friends to buy Normal / credits.  
**Playwright ≠ Telegram WebView.** Human phone smoke is still required.

---

## Facilitator gates (owner — before invites)

| Gate | Status |
|------|--------|
| `origin/main` Chapter One merge | `48bfe37` — merge CI green |
| Railway deploy branch = **`main` only** | Confirm in Railway dashboard |
| Railway **runtime SHA** recorded | **NOT VERIFIED** — fill here: `________` |
| BotFather Mini App URL → that Railway host | Confirm |
| Android Telegram WebView smoke (W1–W11) | **NOT TESTED** → [`TELEGRAM_PHONE_QA.md`](TELEGRAM_PHONE_QA.md) |
| iOS Telegram WebView smoke (W1–W11) | **NOT TESTED** → same |

Full facilitator checklist: [`CLOSED_ALPHA_PLAYTEST_NOTES.md`](CLOSED_ALPHA_PLAYTEST_NOTES.md).

**Do not claim YES-ready until Railway SHA + at least one Android and one iOS PASS.**

---

## What friends play (Railway / `main`)

**EN:** Friends on production get **`main` @ `48bfe37`** (Alpha 1.0 Chapter One Mini App).  
**CS:** Kamarádi na Railway hrají **`main` @ `48bfe37`** (Alpha 1.0 kapitola jedna).

| Build | SHA | What it is |
|-------|-----|------------|
| **Friends / Railway** | `48bfe37` | Merged Alpha 1.0 path — create → Cellar → decisions → combat → vault → Bell Warden → Caldus ending |
| **Nightly tip** (not deployed) | `0f0f005` | Same chapter + **RC Play UX** (chip fade / Scene Context crush fixes) + docs honesty — **not** on Railway until owner merges |
| Local dirty feel-overhaul | uncommitted | Sibling UI work — **not** what friends see |

Owner must merge feel / RC polish later if players should see nightly visuals. **No auto-merge / no agent deploy.**

---

## Invite blurb (copy/paste)

### EN (short)

> Closed alpha of **Doupě Draka** — solo RPG in Telegram Mini App.  
> **Lite only** (free). Create a hero, play Chapter One (cellar → choices → combat → vault → Bell Warden).  
> Czech or English free text is OK when chips feel incomplete.  
> Close mid-game, reopen, continue the same character.  
> Rough edges expected. Send: what was fun, what confused you, soft-locks (where you got stuck), Android/iOS + approx time.

### CS (krátce)

> Uzavřená alpha **Doupěte Draka** — sólo RPG v Telegram Mini App.  
> Jen **Lite** (zdarma). Vytvoř hrdinu, hraj Kapitolu 1 (sklep → volby → boj → trezor → Bell Warden).  
> Volný text CS/EN je v pohodě, když čipy nestačí.  
> Klidně zavři uprostřed a znovu otevři — máš pokračovat stejnou postavou.  
> Očekávej nedodělky. Pošli: co bavilo, co mátlo, soft-lock (kde jsi uvízl), Android/iOS + přibližný čas.

---

## What works on the Mini App path (CI-verified)

**EN / CS:** Automated Chromium Mini App path is green on merge `48bfe37`.

| Beat | Works? | Proof |
|------|--------|-------|
| Create hero → Whispering Cellar | Yes | `chapter-one-complete-ui` (critical) + Stage A |
| Free-text + chips → engine outcomes | Yes (supported intents) | Stage A–C / Open Intent specs |
| Lasting decisions (altar / bandit / Mara) | Yes where shipped | aftermath + Stage B |
| Combat → back to exploration | Yes | continuity E2E |
| Mid-adventure reload | Yes (Chromium) | Stage A/C + complete-ui |
| Vault → Bell Warden → chapter complete → tell Caldus | Yes | Stage C + `chapter-one-complete-ui` |
| Defeat setback + Continue revive | Yes (Overview path) | fallen / complete-ui helpers |
| Physical Telegram WebView | **Unknown** | human only |

Critical E2E gate: `frontend/e2e/chapter-one-complete-ui.spec.ts` (suite `critical` via `frontend/e2e/run-tests.mjs`).  
Alpha slices: `alpha-chapter-ui-stage-{cellar,market,finale}.spec.ts` (regression).

---

## Known weak UI areas (honest)

Tell friends these are **expected**, not their fault:

1. **CS/EN mix** — UI often Czech; location names, item names, some engine lines stay English.  
2. **Scene / journal density** — parchment Scene card can feel cramped; objective labels may clip on narrow phones (RC fixes exist on nightly, not yet on `main`).  
3. **Action chips** — horizontal chip row may need swipe; chips help but do not cover every intent.  
4. **Placeholder scene art** — atmospheric CSS / icons, not finished illustration.  
5. **Composer + keyboard** — on real phones, keyboard may cover input until smoke-tested.  
6. **Map travel** — routes unlock by story; “go straight to Market” from Cellar can correctly refuse.  
7. **Stale audit shots** — Nov-era `docs/product-reality-check-screenshots/` look older than current fantasy chrome; prefer `docs/pr-screenshots/` for “what agents mean by current UI”.

---

## How to report feedback

**EN:** One message per issue preferred. Include:

- Fun / confusion / soft-lock (where + last action typed or chip tapped)  
- Platform: Android or iOS (+ Telegram version if known)  
- Approximate time into session  
- Screenshot if UI looks broken (optional)  
- Language used: CS / EN / mix  

**CS:** Ideálně jedna zpráva = jeden problém. Uveď:

- zábava / zmatek / soft-lock (kde + poslední akce / čip)  
- platforma: Android nebo iOS  
- přibližný čas ve hře  
- screenshot při rozbitém UI (volitelně)  
- jazyk: CS / EN / mix  

Facilitator logs device results in [`TELEGRAM_PHONE_QA.md`](TELEGRAM_PHONE_QA.md).

---

## Screenshot artifact map (for agents + owner)

| Location | Who writes it | Freshness |
|----------|---------------|-----------|
| `docs/pr-screenshots/alpha-chapter-ui/` | Alpha Stage A/B/C E2E when `CI=true` or `E2E_WRITE_PR_SCREENSHOTS=1` | Current chapter UI evidence |
| `docs/pr-screenshots/rc-responsive/` | `play-layout.spec.ts` @ 320/375/430 | RC Play layout |
| `docs/pr-screenshots/fantasy-combat-character/` | fantasy combat/character visual slice | Combat / Character chrome |
| `docs/pr-screenshots/feel-overhaul/` | local/uncommitted sibling work | **Not** friends build |
| `docs/product-reality-check-screenshots/` | **Manual** historical product audit (not E2E runner) | **Stale** — do not treat as tip UI |

E2E does **not** regenerate `product-reality-check-screenshots/`. Agents looking for current play evidence should open **`docs/pr-screenshots/`** first.

---

## Ready to invite friends?

**CONDITIONAL**

| Verdict | Meaning |
|---------|---------|
| **YES** | Railway SHA matches invited `main` tip **and** Android + iOS WebView smoke PASS |
| **CONDITIONAL** ← **now** | Chapter One Mini App path CI-green on `main`; human device + Railway SHA still open |
| **NO** | Soft-lock / blank WebView / wrong deploy branch discovered |

Exact open blockers:

1. Railway runtime SHA unverified vs `48bfe37`  
2. Android Telegram WebView smoke not filled  
3. iOS Telegram WebView smoke not filled  
4. Friends will **not** see nightly RC Play UX (`091afaa`+) until owner merges to `main`

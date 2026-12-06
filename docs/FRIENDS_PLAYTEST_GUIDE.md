# Friends playtest guide / Průvodce pro kamarády

**Status:** **BLOCKED** — `main` @ `b3ba284` merge CI RED (Stage C); invite only after green `main` + facilitator gates below.  
**Lite only.** Free narration. Do **not** ask friends to buy Normal / credits.  
**Playwright ≠ Telegram WebView.** Human phone smoke is still required.

---

## Facilitator gates (owner — before invites)

| Gate | Status |
|------|--------|
| `origin/main` Chapter One / RC merge | `b3ba284` — merge CI **RED** (9/10; Stage C regression) |
| Railway deploy branch = **`main` only** | Confirm in Railway dashboard |
| Railway **runtime SHA** recorded | **NOT VERIFIED** — fill here: `________` |
| BotFather Mini App URL → that Railway host | Confirm |
| Android Telegram WebView smoke (W1–W11) | **NOT TESTED** → [`TELEGRAM_PHONE_QA.md`](TELEGRAM_PHONE_QA.md) |
| iOS Telegram WebView smoke (W1–W11) | **NOT TESTED** → same |

Full facilitator checklist: [`CLOSED_ALPHA_PLAYTEST_NOTES.md`](CLOSED_ALPHA_PLAYTEST_NOTES.md).

**Do not claim YES-ready until Railway SHA + at least one Android and one iOS PASS.**

---

## What friends play (Railway / `main`)

**EN:** Friends on production would get **`main` @ `b3ba284`** — **do not invite** while merge CI is RED.  
**CS:** Kamarádi na Railway by hráli **`main` @ `b3ba284`** — **nezvi** dokud není merge CI zelené.

| Build | SHA | What it is |
|-------|-----|------------|
| **Friends / Railway** | `b3ba284` | PR #50 merge — Alpha 1.0 + RC polish; **merge CI RED** (Stage C rest stream) |
| **Nightly tip** (not deployed) | Follow `NIGHTLY_DEVELOPMENT_STATE.md` | Rest-chip CI repair + prior RC UX — **not** on Railway until owner merges |
| Prior Alpha merge | `48bfe37` | PR #49 Alpha 1.0 Chapter One Mini App (superseded as `main` HEAD) |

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

**EN / CS:** Pre-merge tip `5be9a50` was green 10/10; merge `b3ba284` regression Stage C **failed** — treat Mini App path as **not invite-ready** until repair is on green `main`.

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

**NO / BLOCKED** (until merge CI green + device gates)

| Verdict | Meaning |
|---------|---------|
| **YES** | Railway SHA matches invited **green** `main` tip **and** Android + iOS WebView smoke PASS |
| **CONDITIONAL** | CI-green `main` path; human device + Railway SHA still open |
| **NO** ← **now** | Soft-lock / blank WebView / wrong deploy / **`main` merge CI RED** |

Exact open blockers:

1. `main` merge CI RED @ `b3ba284`; Railway runtime SHA unverified vs green `main` tip  
2. Android Telegram WebView smoke not filled  
3. iOS Telegram WebView smoke not filled  
4. Friends will **not** see nightly rest-chip repair / RC UX until owner merges to `main`

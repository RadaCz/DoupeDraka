# Friends playtest guide / Průvodce pro kamarády

**Status:** **CONDITIONAL** — invite target `main` @ `7a57620`; invites only after facilitator gates below (Railway SHA + Android/iOS WebView).  
**Lite only.** Free narration. Do **not** ask friends to buy Normal / credits.  
**Playwright ≠ Telegram WebView.** Human phone smoke is still required.  
**Canonical SHA/CI:** [`REPO_STATUS_CURRENT.md`](REPO_STATUS_CURRENT.md) + [`NIGHTLY_DEVELOPMENT_STATE.md`](NIGHTLY_DEVELOPMENT_STATE.md) — not stale sprint docs.

---

## Facilitator gates (owner — before invites)

| Gate | Status |
|------|--------|
| `origin/main` Chapter One / RC merge | `7a57620` — Ch1 coding tip merge |
| Railway deploy branch = **`main` only** | Confirm in Railway dashboard |
| Railway **runtime SHA** recorded | **NOT VERIFIED** — fill here: `________` |
| Railway SHA vs invite tip (machine check) | Owner: `python tools/verify_railway_invite_sha.py --base-url https://<host> --expected <green main tip>` — see [`tools/verify_railway_invite_sha.py`](../tools/verify_railway_invite_sha.py); `GET /health` → `git_sha` when deploy env is set |
| BotFather Mini App URL → that Railway host | Confirm |
| Android Telegram WebView smoke (W1–W11) | **NOT TESTED** → [`TELEGRAM_PHONE_QA.md`](TELEGRAM_PHONE_QA.md) |
| iOS Telegram WebView smoke (W1–W11) | **NOT TESTED** → same |

Full facilitator checklist + focused questions: [`CLOSED_ALPHA_PLAYTEST_NOTES.md`](CLOSED_ALPHA_PLAYTEST_NOTES.md).

**Do not claim YES-ready until Railway SHA + at least one Android and one iOS PASS.**

---

## What friends play (Railway / `main`)

**EN:** Friends on production should get **`main` @ `7a57620`** once Railway runtime SHA matches — **do not invite** until SHA + device smoke pass.  
**CS:** Kamarádi na Railway by měli hrát **`main` @ `7a57620`** — **nezvi**, dokud Railway SHA nesedí a telefony neprojdou smoke.

| Build | SHA | What it is |
|-------|-----|------------|
| **Friends / Railway** | `7a57620` | Invite target on `main` — confirm Railway runtime SHA matches |
| **Nightly tip** (not deployed) | Follow `NIGHTLY_DEVELOPMENT_STATE.md` | Class-shaped camp/crypt slices — **not** on Railway until owner merges |
| Prior RC merge | `ba247ab` | Historical PR #52 tip — superseded |

**Time honesty:** first focused session **45–90 min**; full Chapter One can be **~2 h** with exploration. Lite turns often **~25 s** each (offline narration) — warn friends upfront.

**CS-first invite:** UI can be Czech, but **journal mechanic lines may still appear in English** — note when recruiting Czech-speaking testers.

**Rate limits:** per Bearer session (`app/rate_limit_client.py`) — `/actions` + `/actions/stream` **30/minute**; bootstrap reads (`/characters`, `/economy`) **120/minute**; playtest feedback **10/minute**; auth **10/minute** per IP. E2E elevates all via env (`2000/minute`). Combat chip-spam can hit **429** — pace friends or expect retries.

**Privacy / data deletion:** policy page and in-app deletion path **not shipped yet** — tracked in STATE; link here once stubs exist.

**SSE / kill app:** fill Telegram scenarios **N3–N6** in [`TELEGRAM_PHONE_QA.md`](TELEGRAM_PHONE_QA.md) on Android + iOS before trusting mid-stream recovery.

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

## Privacy & deleting your save

**EN:** More → **Settings** → **Privacy & data**. Open the draft privacy policy; delete your active hero or type `DELETE` to remove every hero on your account. For Telegram linkage / full account wipe, use the contact link in the policy ([`docs/PRIVACY_AND_DATA.md`](PRIVACY_AND_DATA.md)).

**CS:** Více → **Nastavení** → **Soukromí a data**. Otevři návrh zásad; smaž aktivního hrdinu nebo napiš `DELETE` pro smazání všech hrdinů na účtu. Na úplné smazání účtu použij kontakt v zásadách ([`docs/PRIVACY_AND_DATA.md`](PRIVACY_AND_DATA.md)).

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
| `docs/pr-screenshots/alpha-chapter-ui/` | Alpha Stage A/B/C E2E when `E2E_WRITE_PR_SCREENSHOTS=1` | Current chapter UI evidence |
| `docs/pr-screenshots/rc-responsive/` | `play-layout.spec.ts` @ 320/375/430 | RC Play layout |
| `docs/pr-screenshots/fantasy-combat-character/` | fantasy combat/character visual slice | Combat / Character chrome |
| `docs/pr-screenshots/feel-overhaul/` | local/uncommitted sibling work | **Not** friends build |
| `docs/product-reality-check-screenshots/` | **Manual** historical product audit (not E2E runner) | **Stale** — do not treat as tip UI |

E2E does **not** regenerate `product-reality-check-screenshots/`. Agents looking for current play evidence should open **`docs/pr-screenshots/`** first.

---

## Ready to invite friends?

**CONDITIONAL** (merge CI green; device + ops gates open)

| Verdict | Meaning |
|---------|---------|
| **YES** | Railway SHA matches invited **green** `main` tip **and** Android + iOS WebView smoke PASS (W1–W11, N3–N6) |
| **CONDITIONAL** ← **now** | Invite target `main` @ `7a57620`; Railway SHA + human device rows still open |
| **NO** | Soft-lock / blank WebView / wrong deploy / merge CI red on invited SHA |

Exact open blockers:

1. Railway runtime SHA unverified vs `main` @ `7a57620`  
2. Android Telegram WebView smoke not filled  
3. iOS Telegram WebView smoke not filled (incl. N3–N6 SSE/kill recovery)  
4. Art direction Fantasy-vs-scenic remains owner decision (not invite-blocking)  
5. Screenshot evidence in `docs/pr-screenshots/` may lag nightly tip — trust CI SHA, not stale PNG captions alone

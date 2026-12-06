# Nightly development state

Living handoff. **Update after every completed nightly task** (only when acceptance + matching CI are true).

## Snapshot (owner-readable)

| Field | Value |
|-------|--------|
| **Last verified green commit** | `f76bd42` — Alpha 1.0 Stage A (cellar Mini App UI) |
| **Last green CI run** | [#47635683611](https://github.com/RadaCz/DoupeDraka/actions/runs/47635683611) — `success` (all 10 jobs) @ `f76bd42` |
| **Active development branch** | `agent/nightly-development` |
| **Last completed nightly task** | **Alpha Stage A DONE** @ `f76bd42`; Crypt @ `c1b9c67`; Vault @ `cc28baa`; River @ `9bcb0f6` (no further Open Intent rooms) |
| **Current in-progress task** | **Alpha 1.0** — next UI stage toward chapter complete (Market / decisions / Vault / Bell Warden) |
| **Orchestration** | Owner pivot active: **MAIN = Alpha chapter UI**. Stop Open Intent room expansion. |
| **Visual reference** | `design/visual-reference/play-screen-fantasy-target.jpg` |

### Owner product decisions (2026-12-06)

1. **Achieved (do not reopen):** Bandit help/refuse; Shrine respect/take → market; Mara→River; Combat→exploration; Fantasy Play/Combat/Character; Corridor + Market Open Intent; Crypt Open Intent.
2. **Stop** more location Open Intent modules for coverage (Vault/River already shipped).
3. **Main task:** Alpha 1.0 continuous Mini App path to chapter complete.

### What a player can do now

1. Create a character and play the Whispering Cellar in the real Mini App.
2. Free-text inspect the stone panel; clue persists after reload.
3. See Scene Context + composer + location badge on phone widths 320–430.
4. Continue prior shipped content (Mara, Bandit morals, Market, Crypt, Vault, River free text where already built).

### Verification honesty

| Layer | Status |
|-------|--------|
| GitHub Actions tip | `f76bd42` **GREEN** [#47635683611](https://github.com/RadaCz/DoupeDraka/actions/runs/47635683611) |
| Alpha Stage A Mini App playpass | **PASS** (local + CI regression) |
| Full chapter UI end-to-end | Critical gate exists; not yet claimed as finished adventure |
| Physical Telegram WebView | **NOT TESTED** |

## Canonical product order

1–2 DONE · 3 Open Intent **STOP expanding** · 4 Fantasy chrome + Stage A polish · **5 Alpha 1.0 MAIN (Stage A done)** · 6 Closed alpha

## Known blockers

| Blocker | Impact | Owner |
|---------|--------|-------|
| Later Alpha stages (Market→Vault→Warden) not yet staged as Mini App playpasses | Adventure not yet “finishable” as a guided Alpha product | Next agent run |
| Railway runtime SHA unverified | Confirm `main`-only deploy | Human |
| Physical Telegram WebView **NOT TESTED** | Playwright ≠ ship gate | Human |

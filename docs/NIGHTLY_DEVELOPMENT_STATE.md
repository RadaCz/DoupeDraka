# Nightly development state

Living handoff. **Update after every completed nightly task** (only when acceptance + matching CI are true).

## Snapshot (owner-readable)

| Field | Value |
|-------|--------|
| **Last verified green commit** | `64a5341` — docs mark Stage A green (product tip `f76bd42`) |
| **Last green CI run** | [#47636233942](https://github.com/RadaCz/DoupeDraka/actions/runs/47636233942) — `success` @ `64a5341` (owner-authorized gate) |
| **Active development branch** | `agent/nightly-development` |
| **Last completed nightly task** | **Alpha Stage A DONE** @ `f76bd42` / docs `64a5341`. Open Intent rooms stopped. |
| **Current in-progress task** | **Alpha Stage B shipping** — Market NPCs + altar moral → vault unlock (CI pending on tip after push) |
| **Orchestration** | Owner pivot active: **MAIN = Alpha chapter UI**. Stop Open Intent room expansion. |
| **Visual reference** | `design/visual-reference/play-screen-fantasy-target.jpg` |

### Owner product decisions (2026-12-06)

1. **Achieved (do not reopen):** Bandit help/refuse; Shrine respect/take → market; Mara→River; Combat→exploration; Fantasy Play/Combat/Character; Corridor + Market Open Intent; Crypt Open Intent.
2. **Stop** more location Open Intent modules for coverage (Vault/River already shipped).
3. **Main task:** Alpha 1.0 continuous Mini App path to chapter complete.

### What a player can do now

1. Create a character and play the Whispering Cellar in the real Mini App (Stage A).
2. Free-text inspect the stone panel; clue persists after reload.
3. **Stage B (local PASS, CI pending):** wizard → Mara warning → Caldus bell quest → altar respect → Market ask Nib (CS) + pilgrim favor gold → return bell → vault unlock → reload keeps decisions.
4. Scene Context at Market now guides the Nib bell ask; shrine after unlock points toward Vault / Bell Warden prep.
5. Continue prior shipped content (Bandit morals, Crypt/Vault/River free text where already built).

### Verification honesty

| Layer | Status |
|-------|--------|
| GitHub Actions tip | `64a5341` **GREEN** (gate); Stage B tip **CI PENDING** after push |
| Alpha Stage A Mini App playpass | **PASS** (local + CI regression) |
| Alpha Stage B Mini App playpass | **PASS locally** (~30s); screenshots 320/375/430 written |
| Full chapter UI end-to-end | Critical gate exists; Stage C (Vault → Warden → complete) not yet staged as Alpha UI |
| Physical Telegram WebView | **NOT TESTED** |

## Canonical product order

1–2 DONE · 3 Open Intent **STOP expanding** · 4 Fantasy chrome + Stage A polish · **5 Alpha 1.0 MAIN (Stage B shipping)** · 6 Closed alpha

## Known blockers

| Blocker | Impact | Owner |
|---------|--------|-------|
| Stage C (Vault descent → Bell Warden → chapter complete + reload) not yet Alpha Mini App staged | Adventure not yet “finishable” as guided Alpha product | Next agent run after Stage B CI green |
| Railway runtime SHA unverified | Confirm `main`-only deploy | Human |
| Physical Telegram WebView **NOT TESTED** | Playwright ≠ ship gate | Human |

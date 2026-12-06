# Nightly development state

Living handoff. **Update after every completed nightly task** (only when acceptance + matching CI are true).

## Snapshot (owner-readable)

| Field | Value |
|-------|--------|
| **Last verified green commit** | `0cbdabc` — Play chrome polish (after Vault `cc28baa` + River `9bcb0f6`) |
| **Last green CI run** | [#47634990540](https://github.com/RadaCz/DoupeDraka/actions/runs/47634990540) — `success` (all 10 jobs) @ `0cbdabc` |
| **Active development branch** | `agent/nightly-development` |
| **Tip (CI pending)** | Alpha 1.0 Stage A — cellar Mini App UI + Play chrome readability |
| **Last completed nightly task** | Crypt Open Intent **DONE** @ `c1b9c67`; Vault **DONE** @ `cc28baa`; River shipped @ `9bcb0f6` (no further Open Intent expansion) |
| **Current in-progress task** | **Alpha 1.0** — complete Chapter One through Mini App UI (Stage A shipping) |
| **Orchestration** | Owner pivot: stop auto-expanding location Open Intent; main task = Alpha chapter UI. See `docs/NIGHTLY_AGENT_PROMPT.md` |
| **Visual reference** | `design/visual-reference/play-screen-fantasy-target.jpg` |

### Owner product decisions (2026-12-06)

1. **Achieved (do not reopen):** Bandit help/refuse aftermath; Shrine respect/take → market; Mara→River; Combat→exploration; Fantasy Play/Combat/Character; Corridor + Market Open Intent; Crypt Open Intent.
2. **Stop** shipping more location Open Intent regex modules for coverage (Vault/River already on tip; no further rooms).
3. **Main task:** Alpha 1.0 — continuous Mini App path new character → chapter complete (real UI, not API shortcuts).

### What a player can do now

1. Cellar → Bandit / Mara / Corridor / Market / Crypt / Vault / River free text where already shipped.
2. Moral branches (Bandit, altar) with Market/Shrine consequences.
3. Fantasy Play + Combat + Character chrome.
4. **Alpha Stage A (this tip):** create character → Whispering Cellar → free-text panel inspect → Scene Context + composer + reload keep clue (screenshots `docs/pr-screenshots/alpha-chapter-ui/`).

### Verification honesty

| Layer | Status |
|-------|--------|
| GitHub Actions last green | `0cbdabc` **GREEN** |
| Alpha Stage A tip | **CI pending** after push |
| Full chapter UI journey (`chapter-one-complete-ui`) | Exists as critical gate; CI green on `0cbdabc`; local Windows can still flake under timeout |
| Physical Telegram WebView | **NOT TESTED** |

## Canonical product order

1–2 DONE · 3 Location Open Intent **STOP expanding** (Crypt+) · 4 Fantasy chrome + polish in flight · **5 Alpha 1.0 MAIN** · 6 Closed alpha

## Known blockers

| Blocker | Impact | Owner |
|---------|--------|-------|
| Full UI chapter path still long / can flake locally | Alpha not “player-finished” until continuous UI journey is reliable end-to-end | Agent (next stages) |
| Railway runtime SHA unverified | Confirm `main`-only deploy | Human |
| Physical Telegram WebView **NOT TESTED** | Playwright ≠ ship gate | Human |

# Nightly development state

Living handoff. **Update after every completed nightly task** (only when acceptance + matching CI are true).

## Snapshot (owner-readable)

| Field | Value |
|-------|--------|
| **Last verified green commit** | `e048319` — Alpha Stage B (Market/NPC/moral → vault) |
| **Last green CI run** | [#47637680244](https://github.com/RadaCz/DoupeDraka/actions/runs/47637680244) — `success` all 10 jobs @ `e048319` |
| **Active development branch** | `agent/nightly-development` |
| **Last completed nightly task** | **Alpha Stage B DONE** @ `e048319` |
| **Current in-progress task** | **Alpha Stage C shipping** — Vault → Bell Warden → chapter complete + Caldus ending (local PASS; tip CI pending) |
| **Orchestration** | Owner mandate: finish Alpha 1.0 continuous Mini App chapter. Stop Open Intent room expansion. |
| **Visual reference** | `design/visual-reference/play-screen-fantasy-target.jpg` |

### Owner product decisions (2026-12-06)

1. **Achieved (do not reopen):** Bandit help/refuse; Shrine respect/take → market; Mara→River; Combat→exploration; Fantasy Play/Combat/Character; Corridor + Market Open Intent; Crypt Open Intent; Alpha Stage A–B.
2. **Stop** more location Open Intent modules for coverage.
3. **Main task:** Alpha 1.0 continuous Mini App path to chapter complete + closed playtest readiness.

### What a player can do now

1. **Stage A:** Wizard → cellar free-text inspect → reload keeps clue.
2. **Stage B:** Mara warning → Caldus → altar respect → Market Nib + pilgrim favor → vault unlock → reload.
3. **Stage C (local PASS):** Full UI path through bandit refuse, vault descent, Bell Warden victory, reload, Caldus victory report (ending no longer buried under altar chips).
4. Closed playtest notes drafted: `docs/CLOSED_ALPHA_PLAYTEST_NOTES.md`.

### Verification honesty

| Layer | Status |
|-------|--------|
| GitHub Actions tip | `e048319` **GREEN**; Stage C tip **CI PENDING** after push |
| Alpha Stage A Mini App | **PASS** |
| Alpha Stage B Mini App | **PASS** + CI green |
| Alpha Stage C Mini App | **PASS locally** (~80s); screenshots 320/375/430 |
| Critical `chapter-one-complete-ui` | Exists as release gate |
| Physical Telegram WebView | **NOT TESTED** |
| Closed human playtest | Notes ready; invites blocked on WebView + Railway SHA |

## Canonical product order

1–4 DONE · **5 Alpha 1.0 (Stage C shipping → closed playtest)** · 6 Normal monetization later

## Known blockers

| Blocker | Impact | Owner |
|---------|--------|-------|
| Physical Telegram WebView **NOT TESTED** | Cannot claim device-ready Alpha | Human |
| Railway runtime SHA unverified | Confirm build players receive | Human |
| Stage C tip CI pending | Do not mark Stage C verified until green | Next CI event |

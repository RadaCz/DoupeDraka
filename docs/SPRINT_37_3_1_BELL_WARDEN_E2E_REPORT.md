> **HISTORICAL** — prefer `docs/NIGHTLY_DEVELOPMENT_STATE.md`, `docs/REPO_STATUS_CURRENT.md`, `docs/DOC_TRUTH_MAP.md`, `docs/HISTORY_INDEX.md`. Do not drive nightly priority from this file.

# Sprint 37.3.1 — Bell Warden E2E Recovery Report

**Date:** 2026-11-12  
**Baseline:** `clean-main` @ `8dc78d1`  
**Commit/push:** **none** (per sprint rules)

---

## Verdict

| Label | Status |
|-------|--------|
| **SPRINT 37.3.1** | **PARTIAL** |
| Bell Warden chapter journey E2E | **PASS** (local) |
| Full 7-phase `npm run test:e2e` | **PARTIAL** — phase 3 `combat-reactions` fails (unrelated Disengage UI) |

---

## Root cause (CI run `43280564667`)

**Symptom:** `completeBossViaEngine()` exhausted 200 turns with `level 3`, `hp 1`, `in_combat false`, no `chapter_one_complete`.

**Engine:** Bell Warden defeat and `chapter_one_complete` logic are **correct** (see `tests/test_chapter_one_boss.py`, `tests/test_sprint37_3_1_bell_warden_e2e.py`).

**E2E helper bug:** After vault grind the hero often arrived at the pit at **1 HP** with `short_rest_since_shelter` set (no further short rests). The loop then:

1. Outside combat at **low HP**, only attempted `drink potion` / invalid `rest` — **never** `attack the Bell Warden`.
2. In combat at **low HP**, after a failed potion it **only Defended** — boss stayed **38/38** for dozens of rounds.
3. Repeated defeat → respawn in **Whispering Cellar** at 1 HP → travel back → heal stall.

**Stop point:** Rounds ~185–199 chipping boss 38→19 HP at 1 HP, then cellar respawn; no progress toward kill within budget.

---

## Fix (helper — `frontend/e2e/chapter-one-e2e-helpers.ts`)

| Change | Purpose |
|--------|---------|
| `bossLoopSnapshot()` + failure tail | Round-by-round HP, boss HP, combat, flags, last action |
| `stabilizeForBellWardenFight()` | Legal **`long rest`** at safe hubs when short rest gated; second wind / potion fallback |
| Combat loop | **Always attack** (no defend-only stall); optional potion, **action surge** |
| Pit engagement | Stabilize below 50% max HP before boss pull; `long rest` after cellar wipe |
| No limit increase | Still 200 turns; no flag cheating |

**CI artifact upload:** `.github/workflows/ci.yml` → `frontend/.playwright-results/` (matches `playwright.config.ts` `outputDir`).

---

## New / updated tests

| File | Coverage |
|------|----------|
| `tests/test_sprint37_3_1_bell_warden_e2e.py` | Defeat, rewards, persistence, low-HP engage |
| `tests/test_chapter_one_boss.py` | `test_bell_warden_attackable_at_1_hp_after_respawn` |

---

## Gate results (this machine)

| Gate | Result |
|------|--------|
| E2E phase 1 `chapter-one-quest` | **PASS** (~3.3m) |
| E2E phase 2 `bell-warden-ui` | **PASS** (~3.1m) |
| E2E phase 3 `combat-reactions` | **FAIL** — Disengage button not visible |
| E2E phase 4 `ghoul-paralysis-combat` | **FAIL** |
| E2E phase 5 `saving-throw-combat` | **PASS** |
| E2E phase 6 `spell-save-combat` | **FAIL** |
| E2E phase 7 `e2e-smoke` (46 specs) | **44 passed, 2 failed** (`cleric-channel-divinity`, `combat-action-economy`) |
| Full `npm run test:e2e` fail-fast | **STOP @ phase 3** (stops on first failure) |
| Vitest | **171/171** |
| `typecheck` + `typecheck:e2e` | **PASS** |
| `npm run build` | **PASS** |
| `secret_scan.py` | **OK** |
| pytest fast | **781 passed**, 3 skipped |
| pytest regress (+ new boss tests) | **312+ passed** |

**Commands used:**
- `cd frontend && npm run test:e2e -- --project=chapter-journey e2e/chapter-one-quest.spec.ts`
- `cd frontend && npm run test:e2e`
- `cd frontend && npm run test:run && npm run typecheck && npm run typecheck:e2e && npm run build`
- `.\scripts\run_tests.ps1 fast` / `regress`
- `py -m pytest tests/test_sprint37_3_1_bell_warden_e2e.py tests/test_chapter_one_boss.py`

---

## Files changed

- `frontend/e2e/chapter-one-e2e-helpers.ts` — boss loop + stabilization  
- `tests/test_sprint37_3_1_bell_warden_e2e.py` — new  
- `tests/test_chapter_one_boss.py` — low-HP engage regression  
- `.github/workflows/ci.yml` — Playwright artifact path  

---

## Risks / follow-up

| Item | Notes |
|------|-------|
| `combat-reactions.spec.ts` | Disengage chip missing — blocks **full** 7-phase green CI |
| Boss RNG | `E2E_RNG_SEED=27`; long rest adds time but is rules-legal |
| Chapter journey runtime | ~3m; within CI 15m e2e job if combat-saves fixed |

**SPRINT 37.4:** not started.

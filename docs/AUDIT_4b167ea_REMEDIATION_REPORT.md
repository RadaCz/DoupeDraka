# Audit `4b167ea` remediation report

**Source audit:** `DoupeDraka_Audit_4b167ea.md` (commit `4b167eac0f69131715636f35f4dbb4004d1bd198`)  
**Git HEAD:** `8dc78d15cef1c01566fb82cfdcd500db8cd13a6a` on `clean-main`  
**Working tree:** dirty (Sprint 37.2–37.4 + E2E harness recovery — **uncommitted**)  
**Date:** 2026-11-13  
**Commit / push / deploy:** **not performed**

Status taxonomy: FIXED_VERIFIED | IMPLEMENTED_UNVERIFIED | OPEN | DEFERRED | REGRESSION

**COMPLETE ≠ CLOSED BETA READY.**

---

## Executive result

| Gate | Result |
|------|--------|
| P1 / selected P2 product code | **Mostly FIXED_VERIFIED** (pytest / Vitest) |
| E2E harness (Python pin, process ownership, smoke dedupe, timeouts, `--continue-on-error`) | **IMPLEMENTED** — see § Harness |
| E2E 7-phase matrix in one continuous run | **NOT RUN** (blocked on Bell Warden UI TIMEOUT) |
| Bell Warden UI combat deck | **OPEN** — engages fight, does not finish within 300s |
| spell-save UI journal assert | **OPEN** (isolated FAIL after harness) |
| combat-reactions isolated | **PASS** |
| Product closed beta | **NOT READY** |

**Verdict: PARTIAL**

---

## Harness recovery (this pass)

### Root causes fixed

1. **Duplicate dedicated specs in smoke (B)**  
   Local `playwright.config.ts` `e2e-smoke.testIgnore` already excluded all seven dedicated scenarios (chapter-one, bell-warden, combat-reactions, ghoul, saving-throw, spell-save, visual). Runner now also asserts smoke file list has **zero overlap** with dedicated specs and prints the spec list per phase.

2. **Windows orphan Uvicorn / wrong interpreter (C/D)**  
   - Project `.venv` `base_prefix` = **voice-pro** CPython → hung/poisoned streams between phases.  
   - Created ignored **`.venv-e2e`** from Astral CPython **3.11.15** (`sys.base_prefix` clean).  
   - Playwright **launches Uvicorn directly** (no nested `node start-api.mjs` ownership split).  
   - Runner kills **only the owned Playwright PID tree**; does **not** kill foreign PIDs on 8001/5174.  
   - Ports must be free before/after each phase or the suite **stops** with PID diagnostics.

3. **Runner control (E)**  
   - `--continue-on-error` is consumed by `run-tests.mjs` (not forwarded to Playwright).  
   - Per-phase hard timeouts + suite 25m ceiling.  
   - TIMEOUT vs FAIL vs NOT RUN distinguished.  
   - Machine-readable JSON under `reports/e2e-matrix-*.json` (no secrets).

### Phase budgets (runner)

| Phase | Max |
|-------|-----|
| chapter-one-quest | 300 s |
| bell-warden-ui | 300 s (raised from 180 after measured UI combat stall) |
| each combat-saves spec | 120 s |
| e2e-smoke | 480 s |

### Python logged for E2E

- path: `D:\DoupeDraka\.venv-e2e\Scripts\python.exe`  
- version: Python 3.11.15  
- base_prefix: `...\uv\python\cpython-3.11.15-windows-x86_64-none` (not voice-pro)

---

## P0 / P1 / P2 (product) — unchanged classification

| ID | Status |
|----|--------|
| S-01 tooling | FIXED_VERIFIED (ops key rotation still OPEN) |
| B-01, B-02 | FIXED_VERIFIED |
| B-03…B-08 | FIXED_VERIFIED (no re-implement) |
| B-09 | DEFERRED (Telegram Mini App only) — same class as G-17 browser linking |
| G-01, G-05, G-08, G-09, G-10, G-15, G-18 | FIXED_VERIFIED |
| G-19 Bell Warden UI honesty | **OPEN** / IMPLEMENTED_UNVERIFIED — helper improved; matrix evidence missing |
| Other G-* | DEFERRED |

**B-09 / G-17:** both **DEFERRED** — closed beta remains Telegram Mini App; no browser-link expansion this pass.

---

## E2E matrix (required continuous proof)

**Command:** `node frontend/e2e/run-tests.mjs --continue-on-error`  
**Status: NOT RUN** as a full 7-phase proof after harness fixes (stopped per “no marathon without a fix”).

### Targeted evidence after harness

| # | Phase | Status | Notes |
|---|-------|--------|-------|
| 1 | chapter-one-quest | NOT RUN (this pass) | Previously PASS ~3.0m on earlier harness |
| 2 | bell-warden-ui | **TIMEOUT** | Engine quest+vault OK (~seconds); `completeBellWardenBossViaUI` combat-loop does not reach `chapter_one_complete` in 300s. Screenshots show live combat and/or defeat modal; soft-lock / too-slow UI loop. |
| 3 | combat-reactions | **PASS** (isolated) | |
| 4 | ghoul-paralysis | NOT RUN | |
| 5 | saving-throw | NOT RUN | |
| 6 | spell-save | **FAIL** (isolated) | Journal `getByRole('log', …)` not visible after `syncCombatOrAdventurePlay` (~45s) — UI sync still wrong for combat journal |
| 7 | e2e-smoke | NOT RUN | Dedupe configured; not proven in continuous run |

### Bell Warden UI — precise failure

- Pre-boss engine path: **works** (quest → unlock → vault → L3).  
- Boss UI: Face chip works, combat starts.  
- Loop fails to finish: defeat modal / non-player turn / slow deck clicks previously burned budget; after harden still **TIMEOUT at 300s** inside combat-loop.  
- **Not** claimed as product chapter-break (engine boss in chapter-one-quest still valid).  
- **G-19 remains unverified.**

---

## Regression gates (this machine, harness pass)

| Gate | Result |
|------|--------|
| Vitest | **PASS** 171/171 (earlier same day) |
| typecheck / typecheck:e2e / build | **PASS** (earlier same day) |
| spell-save isolated (post-harness) | **FAIL** |
| combat-reactions isolated | **PASS** |
| bell-warden-ui isolated | **TIMEOUT** |
| Full 7-phase `--continue-on-error` | **NOT RUN** |
| Commit / push / deploy | **Not done** |

---

## Changed files (harness-focused)

- `frontend/e2e/run-tests.mjs` — ownership, timeouts, smoke assert, JSON report  
- `frontend/e2e/playwright.config.ts` — direct Uvicorn, smoke ignore ×7, project timeouts  
- `frontend/e2e/resolve-python.mjs` — prefer `.venv-e2e`, reject voice-pro base  
- `frontend/e2e/start-api.mjs` — legacy manual boot + tree kill  
- `frontend/e2e/bell-warden-ui.spec.ts` — engine quest + UI boss, 300s  
- `frontend/e2e/chapter-one-quest.spec.ts` — 300s (was 900s)  
- `frontend/e2e/chapter-one-e2e-helpers.ts` — boss UI recovery / click waits  
- `.gitignore` — `.venv-e2e/`  
- `.venv-e2e/` — local only (ignored)

---

## OPEN items (exact)

1. **Bell Warden UI combat loop** does not complete within phase budget (TIMEOUT).  
2. **spell-save** journal visibility after combat sync.  
3. **Full 7-phase continuous matrix** not green (not run to completion post-fix).  
4. **Ops:** key rotation, Telegram playtest, staging.  
5. **G-19** not FIXED_VERIFIED.

---

## Verdikty

| Label | Value |
|-------|--------|
| Technical remediation (P1/P2 code + harness) | **PARTIAL** |
| E2E recovery goal (7/7 one run) | **PARTIAL / NOT GREEN** |
| **CLOSED BETA READY** | **NOT READY** |

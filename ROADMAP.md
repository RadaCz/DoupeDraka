# Roadmap

> **Owner shortcut:** live truth is [`docs/REPO_STATUS_CURRENT.md`](docs/REPO_STATUS_CURRENT.md) + [`docs/NIGHTLY_DEVELOPMENT_STATE.md`](docs/NIGHTLY_DEVELOPMENT_STATE.md). This file only summarizes the product arc — do not treat older sprint tables below as current HEAD/CI.

## Current product arc (2026-12-06)

**Stable branch:** `main` (human merge only).  
**Nightly work branch:** `agent/nightly-development` — last green tip `58e5815` (Market Open Intent).  
**Visual target:** `design/visual-reference/play-screen-fantasy-target.jpg`.

| Priority | Milestone | Status |
|----------|-----------|--------|
| 1 | Combat ↔ exploration continuity | **DONE** (CI #329 @ `f59ff29`) |
| 2 | NPC / cross-location continuity (Caldus, Nib, Mara) | Mara→river + Bandit/altar Market aftermath **DONE** |
| 3 | Location-scoped Open Intent (more rooms) | Cellar + Bandit + Mara + Corridor + Market **DONE**; Crypt shipping |
| 4 | Fantasy Mini App visual system | Play + Combat/Character **DONE** @ `7bc413b`; polish remain |
| 5 | Alpha 1.0 chapter without API shortcuts | Not started as acceptance gate |
| 6 | Closed alpha → Normal DM monetization | Later; Lite free contract unchanged |

**Shipped Open Intent / continuity (do not reopen without regression):** Cellar M1.3; Bandit Camp Phase 2; Mara Phase 3; Mara→River; Combat↔exploration.

**Never claim:** Playwright = Telegram WebView; green CI alone = fun; docs alone = product.

Detail + evidence tables: [`docs/NIGHTLY_DEVELOPMENT_BACKLOG.md`](docs/NIGHTLY_DEVELOPMENT_BACKLOG.md), [`docs/OPEN_INTENT_GAMEPLAY_ROADMAP.md`](docs/OPEN_INTENT_GAMEPLAY_ROADMAP.md).

---

## Historical snapshots (do not use for HEAD/CI)

Sections below are **historical** (Sprint 38/39, early Combat Feel, Priority 0k, etc.). Prefer `docs/REPO_STATUS_CURRENT.md`.

## Combat Feel P0 @ `1401898` (HISTORICAL snapshot 2026-12-03)

Merged on `main` as `9fa1001` before the DM arc; rows below are not current WIP.

| Item | Status |
|------|--------|
| Engine: Sprint, range, kobold 60 ft pacing | **DONE** (tests) |
| UX: deck above story, tactical hints, short denial | Landed in later combat V2 work — see REPO_STATUS |
| Device screenshots 320–430 px | Partial via visual E2E; Telegram WebView **NOT TESTED** |

## Sprint 39 — status (HISTORICAL snapshot 2026-11-13)

Superseded. Deploy from current green `main` / verified nightly tip (see [`docs/REPO_STATUS_CURRENT.md`](docs/REPO_STATUS_CURRENT.md)).

## Priority 0k / closed beta readiness (HISTORICAL)

Billing Sprint **37.4 settlement remains DEFERRED**. Alembic **`v006`** is on `main`. Physical Telegram WebView and Railway runtime SHA remain **NOT VERIFIED**.

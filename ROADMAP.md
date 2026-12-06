# Roadmap

> **Owner shortcut:** live truth is [`docs/REPO_STATUS_CURRENT.md`](docs/REPO_STATUS_CURRENT.md) + [`docs/NIGHTLY_DEVELOPMENT_STATE.md`](docs/NIGHTLY_DEVELOPMENT_STATE.md). This file only summarizes the product arc — do not treat older sprint tables below as current HEAD/CI.

## Current product arc (2026-12-06)

**Stable branch:** `main` (human merge only).  
**Nightly work branch:** `agent/nightly-development` — tip truth in [`docs/NIGHTLY_DEVELOPMENT_STATE.md`](docs/NIGHTLY_DEVELOPMENT_STATE.md).  
**Visual target:** `design/visual-reference/play-screen-fantasy-target.jpg`.  
**Coding sole lead:** playability mandate #1–5 in [`docs/NIGHTLY_DEVELOPMENT_STATE.md`](docs/NIGHTLY_DEVELOPMENT_STATE.md). **Human sole lead before invites:** WebView + Railway SHA. **Freeze:** rooms/OI/GEN-1/parallel engines only. Living map: [`docs/DOC_TRUTH_MAP.md`](docs/DOC_TRUTH_MAP.md).

| Priority | Milestone | Status |
|----------|-----------|--------|
| **Coding** | Playability #1–5 (class/spell/economy/inventory on Ch1) | Active nightly lead — see STATE owner mandate |
| **Human MAIN** | Closed alpha invite gates | Notes ready; **WebView + Railway SHA open** (does not block coding) |
| 2 | Fantasy visual polish (friends-feel blockers only) | Play/Combat/Character chrome **DONE**; polish as blockers only |
| — | Alpha 1.0 continuous Mini App Chapter One | Stages A–C **DONE** on `main` @ `ba247ab` (PR #52) |
| — | Combat ↔ exploration / NPC continuity / Open Intent rooms | **DONE** — do not expand rooms |
| Later | Normal DM monetization | After closed alpha; Lite free unchanged |

**Shipped (do not reopen without regression):** Cellar M1.3; Bandit Camp Phase 2; Mara Phase 3; Mara→River; Combat↔exploration; Corridor/Market/Crypt/Vault/River Open Intent (**STOP**); Alpha Stage A–C Mini App.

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

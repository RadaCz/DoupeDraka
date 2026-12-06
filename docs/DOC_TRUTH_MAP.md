# Documentation truth map — Doupě Draka

**Living.** Owner-readable index so agents and humans know which markdown is current vs archival.  
**Code + GitHub Actions beat every doc.** If this map disagrees with `NIGHTLY_DEVELOPMENT_STATE.md` tip facts, believe STATE + CI, then fix this file.

**Last aligned:** 2026-12-06 — Closed Alpha RC sole lead (friends-ready gates), Open Intent room expansion **STOPPED**.

---

## Sole product lead (do not invent a parallel track)

**Friends-ready Closed Alpha 1.0 RC** — get the **existing** Chapter One Mini App safely in front of first real players.

1. **MAIN** — Human gates: Android + iOS Telegram WebView smoke + Railway runtime SHA confirm (`CLOSED_ALPHA_PLAYTEST_NOTES.md`, `TELEGRAM_PHONE_QA.md`)
2. Closed invites (Lite free) → then Normal DM monetization
3. Fantasy UI feel polish — only as Alpha-path blockers vs `design/visual-reference/play-screen-fantasy-target.jpg`

**STOP:** new game systems, new locations, further Open Intent room modules, GEN-1, parallel action engines.

Alpha Stage A–C Mini App slices are **DONE** on `main` @ `48bfe37` (merge CI green). They are not the next coding lead.

---

## Living control docs (read / update these)

| Doc | Role |
|-----|------|
| [`../AGENTS.md`](../AGENTS.md) | Immutable architecture + agent hard rules |
| [`NIGHTLY_DEVELOPMENT_STATE.md`](NIGHTLY_DEVELOPMENT_STATE.md) | Tip SHA, green CI, in-progress, blockers |
| [`NIGHTLY_DEVELOPMENT_BACKLOG.md`](NIGHTLY_DEVELOPMENT_BACKLOG.md) | Prioritized player-value backlog |
| [`NIGHTLY_AGENT_PROMPT.md`](NIGHTLY_AGENT_PROMPT.md) | Full nightly operating prompt |
| [`NIGHTLY_CLOUD_AGENT_SETUP.md`](NIGHTLY_CLOUD_AGENT_SETUP.md) | Cloud/CI/Railway safety |
| [`REPO_STATUS_CURRENT.md`](REPO_STATUS_CURRENT.md) | Canonical HEAD / CI / milestone snapshot |
| [`CLOSED_ALPHA_PLAYTEST_NOTES.md`](CLOSED_ALPHA_PLAYTEST_NOTES.md) | Invite + WebView checklist |
| [`PRODUCT_FUN_THESIS.md`](PRODUCT_FUN_THESIS.md) | Fun/retention thesis + RC feel checklist (not a room backlog) |
| [`FRIENDS_PLAYTEST_GUIDE.md`](FRIENDS_PLAYTEST_GUIDE.md) | CS+EN friends invite handout (post-WebView/Railway) |
| [`TELEGRAM_PHONE_QA.md`](TELEGRAM_PHONE_QA.md) | Device QA table |
| [`ALPHA_1_DEVELOPMENT_LEDGER.md`](ALPHA_1_DEVELOPMENT_LEDGER.md) | Concise Alpha/RC handoff ledger |
| [`../ROADMAP.md`](../ROADMAP.md) | Thin current arc + historical snapshots |
| [`../PROJECT_BRAIN.md`](../PROJECT_BRAIN.md) | Owner summary of invariants (points here) |
| [`../README.md`](../README.md) | Player/quickstart entry |
| [`../DECISIONS.md`](../DECISIONS.md) | Decision log |
| [`../CHANGELOG.md`](../CHANGELOG.md) | Session history |
| [`NIGHTLY_DEVELOPMENT_LOG.md`](NIGHTLY_DEVELOPMENT_LOG.md) | Append-only nightly run log |
| This file | Living vs historical map + visual gates |

---

## MANDATORY visual gates (every UI change)

Agents **must open and look at** the image files — not only paths in markdown — before claiming a UI change is done or “matches fantasy target.”

| Gate | Path | When |
|------|------|------|
| **Product reality baseline** | `docs/product-reality-check-screenshots/` | Before/after UI work that changes Overview / Play / Character / More chrome; compare feel vs known mobile shell |
| **PR / slice screenshots** | `docs/pr-screenshots/` | Every UI vertical slice: open the relevant subfolder (e.g. `rc-responsive/`, `alpha-chapter-ui/`, `fantasy-combat-character/`, `play-fantasy-visual/`) at **320 / 375 / 430** when present |
| **Fantasy target** | `design/visual-reference/play-screen-fantasy-target.jpg` | Fantasy Play / Combat / Character / hub feel work |

**Rules**

- Playwright Chromium screenshots **≠** Telegram WebView acceptance.
- Do **not** overwrite dirty user `docs/pr-screenshots/**` unless `CI=true` or `E2E_WRITE_PR_SCREENSHOTS=1`.
- Listing a path without opening the PNG/JPG does **not** satisfy this gate.

---

## Historical / frozen (banner required; do not drive nightly priority)

| Doc / glob | Status |
|------------|--------|
| [`OPEN_INTENT_GAMEPLAY_ROADMAP.md`](OPEN_INTENT_GAMEPLAY_ROADMAP.md) | **Architecture contract still valid**; room-expansion phases **FROZEN** (coverage STOP). Not the sole lead. |
| [`MASTER_PLAN_STATUS.md`](MASTER_PLAN_STATUS.md) | Historical master-plan etapy + thin pointer — SHAs inside are often stale |
| [`PRODUCT_REALITY_CHECK.md`](PRODUCT_REALITY_CHECK.md) | Nov 2025 audit — historical; screenshots folder still a **living visual gate** |
| `docs/SPRINT_*` | Sprint acceptance / RC archives — historical |
| `docs/*_ACCEPTANCE*.md`, old combat audits, AE audits | Historical unless linked from REPO_STATUS as still open |
| `docs/CLOSED_BETA_*`, Sprint 37/38 release packs | Historical closed-beta wording; prefer `CLOSED_ALPHA_PLAYTEST_NOTES.md` for current RC |
| `design/miniapp-*.md`, older design briefs | Design archive unless REPO_STATUS says otherwise |

When editing a historical file, add or keep a one-line banner: **HISTORICAL — prefer STATE / REPO_STATUS / this truth map.**

---

## Remaining doc debt (honest, non-blocking)

- Many `SPRINT_*` reports still claim old HEAD/CI inside the body (banner redirect is enough for agents).
- `CHANGELOG.md` “Unreleased” can lag tip; STATE is authoritative for nightly tip.
- Deep README spell-effect prose may drift from `SPELLCASTING_CONTRACT_V1.md` — fix when touching casting UX, not as a docs-only rewrite of the whole README.
- Czech diacritics policy: `DECISIONS.md` D19 vs `PROJECT_BRAIN` / README (diacritics **on** in current UI) — reconcile when next editing locale docs.

# Repository status — current truth

**Canonical snapshot:** read this file first for HEAD, CI, and milestone status. Other docs should link here instead of competing. Older sprint acceptance docs are **historical** unless they link here.

| Field | Value |
|-------|--------|
| **Primary branch** | **`main`** |
| **Git `main` HEAD** | `fac5a1c0572e4c004285045e717ae6840e71d36c` — `fix: align Overview E2E with campaign home and tighten Czech combat copy` |
| **Working tree** | Uncommitted **Integrated Gameplay Contract** batch (action outcome, rejected feedback, quest chip priority, complete-ui CI) — **not pushed** |
| **Last remote CI on HEAD** | [#307](https://github.com/RadaCz/DoupeDraka/actions) @ `fac5a1c` — backend/frontend/DB green; **E2E failed** (Goblin Market quest chip buried by ScenePackage cap). Fixed locally; awaiting authorized push. |
| **Prior CI** | #306 @ `abe050e` — E2E Overview assertion stale (fixed in `fac5a1c`) |
| **Alembic head (ship)** | **`v006`** — `events.resolution_json`; CI runs `alembic upgrade head` |
| **Billing Sprint 37.4** | **`billing_settlement`** flow **DEFERRED** (not in app tree) |
| **Railway deployment** | **EXISTS** (GitHub-connected). **Runtime commit SHA was not independently verified**. |
| **Android / iOS Telegram WebView QA** | **NOT TESTED** (physical devices) |
| **Player playtest** | **NOT TESTED** |
| **Normal provider / billing smoke** | **NOT TESTED** on production-like hosting |

## Branch policy

- **`main` is the only active development branch.**
- Do not use `clean-main` (remote removed).

## Integrated gameplay contract (working tree)

| Concern | Status |
|---------|--------|
| Action Outcome envelope (`resolution.schema_version/status/reason_code`) | **IMPLEMENTED** locally — extends Combat V2 beats; no parallel system |
| Rejected / clarification player visibility | **IMPLEMENTED** locally — `action_rejected` + `ActionOutcomePanel` (survives journal refresh) |
| Quest chip priority (score-then-cap; quest-travel promotion) | **IMPLEMENTED** locally — Vitest + `chapter-one-quest` E2E **VERIFIED** |
| Free-text Lite/Normal interpret + reason codes | **IMPLEMENTED** — Lite offline; Normal LLM propose-only; EN/CS unknown parity |
| World consistency across reload | **PARTIAL / VERIFIED** for bell chain, Mara warning, bandit refusal tests |
| Journal typed blocks from resolution | **PARTIAL** — prefers beats when present; legacy events still regex-split |
| Natural Chapter One UI journey | **VERIFIED** locally ×2 (~47–49s); enabled in `run-tests.mjs` with `--retries=0` |
| Product READY for closed beta | **NOT READY** — full CI on this tree not green yet; physical WebView untested |

## Adventure Director (product truth)

| Milestone | Status |
|-----------|--------|
| **DM-1 → DM-2B** | **IMPLEMENTED** on `main` |
| **DM-3 — Structured Campaign Memory** | **IMPLEMENTED** |
| **DM-4.1 / DM-4.2** | **IMPLEMENTED** |
| **DM-4.3 — Exhausted-location continuity** | **IMPLEMENTED** |
| **Action Outcome + rejected visibility + chip priority** | **IMPLEMENTED** in working tree (pending commit) |
| **GEN-1 — Seed-based generation** | **NOT IMPLEMENTED** |

**Boundaries (unchanged):** engine owns mechanics and persisted state; ScenePackage is read-only context; Lite interpreter stays offline; Normal uses configured provider + existing billing contract. This is **not** a fully autonomous AI Dungeon Master.

## Verification layers (do not conflate)

| Layer | Status |
|-------|--------|
| **GitHub Actions on `fac5a1c`** | E2E **FAILED** (#307 quest chip) — not green |
| **Local scoped E2E (working tree)** | first-session, chapter-one-quest, chapter-one-complete-ui ×2 — **PASS** |
| **Playwright ≠ physical Telegram WebView** | Chromium Mini App only |
| **Physical Telegram WebView** | **NOT VERIFIED** |
| **Real player pilot** | **NOT VERIFIED** |
| **Normal provider / billing smoke** | **NOT VERIFIED** |
| **Railway runtime SHA** | **NOT VERIFIED** from CI |

## Confirmed code-level gaps (still open)

1. **Uncanny Dodge:** frontend reaction chip without matching engine resolver — **UI/engine mismatch**.
2. **Darkvision:** data contract exists; no complete lighting exploration mechanic.
3. **GEN-1:** no `CampaignBlueprint` in `app/`.

## Beta defaults

- **Lite-first:** `LLM_PROVIDER=fallback` — no paid provider required for closed beta.
- Playwright / Vitest **≠** physical Telegram QA.

## Release gates (closed beta)

Closed beta still needs: green CI on the Integrated Gameplay Contract commit, confirmed production/Railway deploy health, physical Telegram WebView QA, facilitator-led player playtest.

## Deferred (do not ship mixed)

- Sprint **37.4 billing settlement** (`billing_settlement`, `test_sprint37_4_*`) — not in app tree

## Historical docs

Sprint acceptance reports under `docs/SPRINT_*`, older AE audits, and stale HEAD claims in other markdown files are **historical**. Prefer this file + [`ALPHA_1_DEVELOPMENT_LEDGER.md`](ALPHA_1_DEVELOPMENT_LEDGER.md).

## Next operator actions

1. Authorize commit/push of Integrated Gameplay Contract; confirm CI includes complete-ui phase green.
2. Confirm Railway deploy SHA matches intended `main` commit.
3. Physical WebView QA ([`SPRINT_38_TELEGRAM_QA_PROTOCOL.md`](SPRINT_38_TELEGRAM_QA_PROTOCOL.md)).
4. Do **not** start GEN-1 until authorized.

# Repository status

**Pointer:** Operational truth (tip, CI run #, product queue, blockers) lives in [`NIGHTLY_DEVELOPMENT_STATE.md`](NIGHTLY_DEVELOPMENT_STATE.md) § Snapshot and § **Produktová fronta (SRD-first)**. This file is a **short mirror** — when values diverge, **STATE wins**.

| Field | Value |
|-------|--------|
| **Agent branch** | `agent/nightly-development` |
| **Coding tip (branch)** | `453f776` — P0 SRD data catalog + bandit DC wiring (see STATE § Snapshot). |
| **Last verified green (STATE)** | `e110951` — CI **#750** (owner-verified; see STATE § Snapshot). Tip **`453f776`** CI not re-checked this AUTONOMIE session. Prior: `f55ab09` / **#748**. |
| **Chapter One acceptance** | Dvě vrstvy **(A) strojová** / **(B) lidský release** + poznámka validace bez přátel — detail v [`NIGHTLY_DEVELOPMENT_STATE.md`](NIGHTLY_DEVELOPMENT_STATE.md) § **Acceptance vrstvy (Chapter One)**. |
| **Product queue headline** | **#1 SRD krok 1** **ACTIVE** — P0 **data** catalog landed; next: class-power + spell-slot P0 keys / map authority. **#3** bandit **PAUSED** until **#1** DONE. Structural **11**, **13–15** **DONE**; **12** **PARTIAL** (Postgres → **#4**). |
| **Design record** | [`design/GDD.md`](../design/GDD.md) — sole product bible |
| **`main` (invite target)** | `7a57620` — Ch1 coding tip merge. Owner merges; agent does not. |
| **Alembic** | `v007` head (`ix_energy_transactions_ledger_ref` unique index) |
| **Billing 37.4** | Deferred. Lite free. Normal paid narration unchanged. |
| **Railway SHA** | **Not verified.** Owner ask in [`CLOSED_ALPHA_PLAYTEST_NOTES.md`](CLOSED_ALPHA_PLAYTEST_NOTES.md). |
| **Telegram WebView** | **Not tested.** Playwright ≠ phone. Unified protocol: [`QA_PLAYTEST_PROTOCOL.md`](QA_PLAYTEST_PROTOCOL.md). |
| **Invites** | Conditional on WebView + Railway SHA + W1–W11 (see CLOSED_ALPHA, TELEGRAM_PHONE_QA, FRIENDS_PLAYTEST_GUIDE). |

Chapter One Stages A–C are on `main`. Open Intent rooms on the existing map are shipped and **frozen**. GEN-1 is not implemented. Highest remaining first-release barriers are external (Railway SHA, physical WebView, human playtest) plus optional painted location plates.

Sprint acceptance archives: `docs/archive/sprints/`. Chronology: [`HISTORY_INDEX.md`](HISTORY_INDEX.md).
# Repository status

**Pointer:** Operational truth (tip, CI run #, product queue, blockers) lives in [`NIGHTLY_DEVELOPMENT_STATE.md`](NIGHTLY_DEVELOPMENT_STATE.md) § Snapshot and § **Produktová fronta (SRD-first)**. This file is a **short mirror** — when values diverge, **STATE wins**.

**AUTONOMIE:** Every worker reads [`.cursor/rules/autonomy.mdc`](../.cursor/rules/autonomy.mdc) + [`.cursor/rules/subagent-model.mdc`](../.cursor/rules/subagent-model.mdc) at startup (`AGENTS.md` § Startup). Do not stop for owner when CI is pending/red; continue STATE after push; fix CI (≤2 fix-forward) without asking — mirror in `AGENTS.md` § Startup **AUTONOMIE**.

| Field | Value |
|-------|--------|
| **Agent branch** | `agent/nightly-development` |
| **Coding tip (branch)** | `3ae99d0` — docs-rules ekonomika krok 1 paper catalog; full queue/CI in STATE § Snapshot. |
| **Working tree** | **Clean** expected at tip; verify with `git status`. |
| **Last verified green (STATE)** | See STATE § Snapshot for run # + `head_sha`; this mirror updates only on material tip changes. |
| **Chapter One acceptance** | Dvě vrstvy **(A) strojová** / **(B) lidský release** + poznámka validace bez přátel — detail v [`NIGHTLY_DEVELOPMENT_STATE.md`](NIGHTLY_DEVELOPMENT_STATE.md) § **Acceptance vrstvy (Chapter One)**. |
| **Product queue headline** | **#1 SRD krok 1** **ACTIVE**; bandit slice **#3** **DONE** (local pytest + e2e). Structural **11**, **13–15** **DONE**; **12** **PARTIAL** (Postgres → **#4**). |
| **Design record** | [`design/GDD.md`](../design/GDD.md) — sole product bible |
| **`main` (invite target)** | `7a57620` — Ch1 coding tip merge. Owner merges; agent does not. |
| **Alembic** | `v007` head (`ix_energy_transactions_ledger_ref` unique index) |
| **Billing 37.4** | Deferred. Lite free. Normal paid narration unchanged. |
| **Railway SHA** | **Not verified.** Owner ask in [`CLOSED_ALPHA_PLAYTEST_NOTES.md`](CLOSED_ALPHA_PLAYTEST_NOTES.md). |
| **Telegram WebView** | **Not tested.** Playwright ≠ phone. Unified protocol: [`QA_PLAYTEST_PROTOCOL.md`](QA_PLAYTEST_PROTOCOL.md). |
| **Invites** | Conditional on WebView + Railway SHA + W1–W11 (see CLOSED_ALPHA, TELEGRAM_PHONE_QA, FRIENDS_PLAYTEST_GUIDE). |

Chapter One Stages A–C are on `main`. Open Intent rooms on the existing map are shipped and **frozen**. GEN-1 is not implemented. Highest remaining first-release barriers are external (Railway SHA, physical WebView, human playtest) plus optional painted location plates.

Sprint acceptance archives: `docs/archive/sprints/`. Chronology: [`HISTORY_INDEX.md`](HISTORY_INDEX.md).
# Docs buffer (agents)

Operational doc edits for `agent/nightly-development` **must not** be pushed as standalone docs-only commits. Deposit them here; the scheduled flush lands one `docs-rules: daily docs flush` commit per calendar day.

## Mirror scheme

Preserve **repo-relative paths** under this directory:

| Working tree (read + edit for humans) | Buffer deposit (push-safe staging) |
|---------------------------------------|------------------------------------|
| `docs/NIGHTLY_DEVELOPMENT_STATE.md` | `.agent/docs-buffer/docs/NIGHTLY_DEVELOPMENT_STATE.md` |
| `.cursor/rules/autonomy.mdc` | `.agent/docs-buffer/.cursor/rules/autonomy.mdc` |
| `AGENTS.md` | `.agent/docs-buffer/AGENTS.md` |

Copy or sync into the buffer (do not rename). Reading either location is valid; **truth for flush** is the buffer copy until flush runs.

## Bufferable paths

Same classifier as CI `docs_only` (see `tools/docs_buffer_policy.py`):

- `docs/**`
- `.cursor/**`
- Root `AGENT_CONTRACT.md`, `AGENTS.md`

## Tooling

```text
python tools/docs_flush.py deposit docs/NIGHTLY_DEVELOPMENT_STATE.md
python tools/docs_flush.py status
```

Flush (CI or maintainers only — sets commit subject and clears buffer):

```text
python tools/docs_flush.py flush
```

## Schedule

**Calendar boundary:** `00:00 Europe/Prague` (CET/CEST). GitHub cron runs at **`23:00 UTC`** daily (`docs-daily-flush.yml`), which is midnight Prague in standard winter time (UTC+1). Summer (CEST) runs one hour early local — documented in `docs/CI_AND_QUEUE_FOUNDATION.md` §11.

## Direct push gate

Off-window docs-only pushes are rejected with **`wait for daily flush`** (local `cost-push` and CI `docs-buffer-gate`).

**Exceptions (unchanged):**

- **Code + docs** pushes (not docs-only).
- **Sanctioned two-commit tranche pair** (product slice + `docs-rules:` closure) — not docs-only as a push.
- **Daily flush** commit subject prefix: `docs-rules: daily docs flush`.
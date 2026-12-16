# Docs buffer (optional drafts)

**Authoritative docs live at repo root** (`docs/`, `AGENT_CONTRACT.md`, `.cursor/rules/`). This tree is for **in-progress drafts** only — not a second instruction source.

Do **not** deposit exact copies of living docs “for convenience.” Stale mirrors caused duplicate authority (removed 2025-12-16 per `AGENT_CONTRACT.md` §19).

## When to use

- Depositing substantive **draft** edits before a sanctioned landing ([`docs/CI_AND_QUEUE_FOUNDATION.md`](../../docs/CI_AND_QUEUE_FOUNDATION.md) §11).
- Session handoff fragments when tip/CI lines must not be tip-chased on branch.

## Mirror scheme

Preserve repo-relative paths under this directory, e.g. `docs/NIGHTLY_DEVELOPMENT_STATE.md` → `.agent/docs-buffer/docs/NIGHTLY_DEVELOPMENT_STATE.md`.

Before apply/flush: diff against root; **never** overwrite newer authoritative files from an old buffer snapshot.

## Tooling

```text
python tools/docs_flush.py deposit docs/NIGHTLY_DEVELOPMENT_STATE.md
python tools/docs_flush.py status
python tools/docs_flush.py apply
```

Direct `docs-rules:` commits are allowed; the only push guard blocks **docs-only** pushes that change solely the volatile STATE branch-tip row (`tools/docs_buffer_policy.py`).
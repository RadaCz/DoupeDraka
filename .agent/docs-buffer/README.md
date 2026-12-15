# Docs buffer (optional)

This mirror is an optional local convenience for preserving draft documentation. The repository's root docs are authoritative; buffer copies may be stale and are not an instruction source.

Documentation may be committed directly, by itself or with related work. There is no daily landing window or commit-count policy. The only docs-specific push guard rejects a docs-only change that solely rewrites the volatile STATE branch-tip row.

## Mirror scheme

Preserve repo-relative paths under this directory:

| Working tree | Buffer mirror |
|---|---|
| `docs/NIGHTLY_DEVELOPMENT_STATE.md` | `.agent/docs-buffer/docs/NIGHTLY_DEVELOPMENT_STATE.md` |
| `.cursor/rules/autonomy.mdc` | `.agent/docs-buffer/.cursor/rules/autonomy.mdc` |
| `AGENTS.md` | `.agent/docs-buffer/AGENTS.md` |

Before applying or flushing, inspect every candidate file and confirm the draft is still intended. Do not use old buffer snapshots to overwrite newer root docs.

## Tooling

```text
python tools/docs_flush.py deposit docs/NIGHTLY_DEVELOPMENT_STATE.md
python tools/docs_flush.py status
python tools/docs_flush.py apply
```

`flush` is an optional local convenience that applies the buffered files, creates one ordinary `docs-rules` commit, and clears the local buffer. The GitHub workflow is manual only and pushes that commit. There is no scheduled workflow.

Direct docs-only pushes are allowed, subject only to the STATE branch-tip-only guard. See [`docs/CI_AND_QUEUE_FOUNDATION.md`](../../docs/CI_AND_QUEUE_FOUNDATION.md) §11 for the current behavior.

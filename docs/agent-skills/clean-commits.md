# Skill: Clean commits

**Mandatory.** One commit = one logical change. Reviewers and CI bisect must not untangle mixed intent.

## Before every commit

1. Run `git status` and `git diff --cached --name-only`.
2. Classify **every staged path** into exactly one **commit class** (below).
3. If more than one class is staged, **stop** — unstage (`git restore --staged`) and commit in separate passes.
4. Reuse the pre-action reflection for the integrated change set. Refresh it only if the scope or risk materially expands; an atomic commit boundary does not require the same reflection again.

**Refuse to commit** (do not use `--no-verify`, do not amend around hooks) if unrelated files are staged.

## Commit classes (never mix in one commit)

| Class | Typical paths | Notes |
|-------|---------------|--------|
| `harness-ci` | `frontend/e2e/**`, `frontend/e2e/playwright.config.ts`, `.github/workflows/ci.yml`, `tests/test_e2e_harness*.py`, `tests/test_e2e_runner*.py`, e2e-related `frontend/package.json` scripts | No `frontend/src/**` |
| `product-ui` | `frontend/src/**`, UI-only assets, Play selector helpers in `frontend/e2e/` that exist only for a UI slice | Ship with the UI slice tests |
| `engine-backend` | `app/**`, most `tests/test_*.py`, `alembic/**` | Rate-limit trio in same commit if routes change |
| `docs-rules` | `AGENTS.md`, `AGENT_CONTRACT.md`, `docs/**`, `design/**`, `.cursor/rules/**`, `.cursor/agents/**` | Only docs tied to the same slice |
| `ci-fix-only` | Minimal diff to green an exact failing job | Still single-class; no drive-by UI |

### Hard rule (example from practice)

**Never** put `frontend/src/screens/sharedPlayUI.tsx` (or any `frontend/src/**` product UI) in the same commit as `harness-ci` files such as `e2e-harness-config.mjs` or `run-tests.mjs`.

## Unrelated working tree

Untracked `tmp_*`, local investigation JSON, or billing experiments must **not** be staged unless that slice explicitly ships them. Owner approval gates (e.g. billing 37.4) still apply.

## Push

Use the same scoped reflection and independent integration gate for the batch. Verify the complete related range once before pushing; do not repeat the same text before each commit or push.

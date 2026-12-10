# Skill: Verification before claim

**Mandatory.** No result statements without running the proof that backs them.

## Before claiming…

| Claim | Required proof (run it) |
|-------|-------------------------|
| “Harness validator clean” | `node e2e/validate-e2e-harness.mjs` exit 0 + counts in output |
| “typecheck:e2e OK” | `cd frontend && npm run typecheck:e2e` exit 0 |
| “Test X passes” | Exact pytest / Playwright command for X, exit 0 — cite command |
| “Mara / phase schedules correctly” | `playwright test --list` with `--project=e2e-dedicated` + spec |
| “CI green” | [`ci-as-truth.md`](ci-as-truth.md) — run # + SHA + success |
| “UI files removed from tree” | `git diff --name-only -- path` empty vs `HEAD` |
| “Only these files staged” | `git diff --cached --name-only` matches intent |

## Wording

- Lead with **evidence**, then conclusion.
- If proof was not run, say **“not verified yet”** and run it — do not infer from code review alone for runtime/config bugs.

## Relation to silent failures

Config derivation bugs (validator green, Playwright “No tests found”) mean **add a gate** ([`validate-e2e-harness.mjs`](../frontend/e2e/validate-e2e-harness.mjs) + pytest), then verify that gate fails on the old broken layout and passes on the fix — before push.
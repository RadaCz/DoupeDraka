# Skill: Config dual-end validation

**Mandatory** when a runtime artifact is **derived** from a canonical list (same repo, build time or import time).

## Problem this solves

Source list and derived consumer can drift silently (e.g. `DEDICATED_SPECS` → `PLAYWRIGHT_DEDICATED_SMOKE_IGNORE_GLOBS` → `SUITE_PHASES` with wrong `--project=`). Validator green at one end does not prove the other end is consistent.

## Canonical pattern in this repo

| Source | Derived / consumer | Gate |
|--------|-------------------|------|
| `DEDICATED_SPECS` | `PLAYWRIGHT_DEDICATED_SMOKE_IGNORE_GLOBS`, `PLAYWRIGHT_E2E_DEDICATED_TEST_MATCH`, `dedicatedSpecPhase()` | `validate-e2e-harness.mjs` + `tests/test_e2e_harness_validation.py` |
| `SUITE_PHASES` | `run-tests.mjs` phase loop | harness validate + phase/smoke collision errors |
| `playwright.config.ts` projects | Must import globs from `e2e-harness-config.mjs` | harness parse checks |

## Rules

1. **Single source of truth** — one module owns the list (`e2e-harness-config.mjs` for E2E phases). Do not duplicate basenames in playwright config by hand without importing.
2. **Validate both ends** in the same change:
   - **Source end:** list entry exists, file on disk, `PHASE_TIMEOUT_MS` when budgets apply.
   - **Derived end:** Playwright project can run the spec (`--list`), smoke ignore includes basename, no `e2e-smoke` phase for ignored files.
3. **Automated gate required** — extend `validate-e2e-harness.mjs` (error, not warn) when adding a new derivation path; add or extend pytest in `tests/test_e2e_harness_validation.py` for regression cases (e.g. Mara on `e2e-dedicated`).
4. **Changing the source** triggers re-check of every derived consumer in that commit — no “assume derivation still works.”

## Before commit (harness-ci)

```text
node e2e/validate-e2e-harness.mjs   # exit 0, read error count
pytest tests/test_e2e_harness_validation.py -q
npm run typecheck:e2e               # when playwright.config imports .mjs
```

If adding a new derived field, ship the validator rule **in the same commit** as the derivation.
# Skill: Auto-diagnose on red

**Mandatory.** When CI (or a required local gate) fails, **the agent owns diagnosis** — do not ask the owner to paste logs.

## Triggers

- Pushed SHA’s workflow `failure` or `cancelled`
- Owner cites a run # / job name
- Pre-action prediction confirmed red after push

## Steps (in order)

1. **Identify slice:** run #, `head_sha`, failed **job name**, failed **step** (from GitHub API `actions/runs/{id}/jobs` or `gh run view --log-failed`).
2. **Fetch evidence yourself:**
   - `GET /repos/{owner}/{repo}/actions/runs/{run_id}/jobs` — step conclusions and timings
   - Check-run **annotations** (`/check-runs/{id}/annotations`) — often `typecheck:e2e` messages
   - Artifacts (`playwright-e2e-{suite}`, `reports/e2e-matrix-*.json`) when API token allows; if **403**, say so and use annotations + local repro — still do not ask owner to paste
   - **Local repro** of the failing command from `ci.yml` (e.g. `npm run typecheck:e2e`, `node e2e/validate-e2e-harness.mjs`, one Playwright phase)
3. **Classify** (add to STATE § CI classification when on nightly tip): config derivation, flake, product regression, harness gap, env/auth blocked logs.
4. **Report** with: job, phase/spec if E2E, **error line or exit code**, root cause in one paragraph, next fix commit class (`harness-ci` vs `ci-fix-only`).
5. **Repair loop:** continue local diagnosis and repair or revert until the failure cause is resolved and verified. Choose each attempt from current evidence and risk; commit count is not a stopping rule.

## Forbidden

- “Please paste the CI log.”
- “Can you check Actions?” as the first response
- Weakening assertions without classifying as harness gap / product decision

# Skill: Pre-action reflection

**Mandatory.** Turn post-hoc CI surprises into an explicit prediction **before** mutating git or repo structure.

## Triggers

Run this skill immediately before:

- `git add` / `git commit` / `git push`
- Refactors that move modules, rename public entrypoints, or change CI/E2E wiring
- Migrations, new HTTP routes, or harness phase plan changes

## Steps (do not skip)

1. **List every file** that will change (staged + unstaged you intend to include). Use `git status` and `git diff --name-only`.
2. **Predict blast radius** — which systems each path touches (see map below).
3. **Flag predicted breakage** — name the job, suite, or gate that will fail and **why** (e.g. `typecheck:e2e` if `playwright.config.ts` imports `.mjs` without types).
4. **State the prediction in chat** using the template below. Only then execute the commit/push/structural change (or split/repair first).

If prediction is “unknown”, treat as **high risk**: fetch or run the smallest local repro before proceeding.

## Output template (paste in chat)

```markdown
### Pre-action reflection
**Files:** (list)
**CI / systems touched:** (list)
**Predicted breakage:** (none | job X because …)
**Mitigation / split plan:** (one logical commit per clean-commits classes)
**Proceeding:** yes | no — (reason)
```

## CI & system touch map (quick reference)

| Paths (examples) | CI jobs / gates |
|------------------|-----------------|
| `app/**`, `tests/test_*.py` (backend) | `backend`, `backend-postgres`, `backend-slow` |
| `alembic/**` | `docker-alembic`, `backend-postgres` |
| `app/api.py`, `app/rate_limit_policy.py`, new routes | Above + `tests/test_api_rate_limits.py`, `tests/test_rate_limit_route_gate.py` |
| `frontend/src/**` | `frontend` (vitest, typecheck, build); E2E specs that drive UI |
| `frontend/e2e/**`, `frontend/e2e/playwright.config.ts`, `frontend/package.json` (e2e scripts) | All `e2e (critical\|regression\|responsive\|visual\|extended)` + harness validate step; `frontend` if config is `.ts` importing `.mjs` |
| `tests/test_e2e_harness*.py`, `tests/test_e2e_runner*.py` | `backend` + E2E jobs (indirect) |
| `.github/workflows/ci.yml` | Entire workflow matrix |
| `docs/NIGHTLY_DEVELOPMENT_STATE.md`, `docs/agent-skills/**`, `.cursor/rules/**` | None for docs-only commit; full CI if code ships in the same commit |

**E2E suites:** `critical`, `regression`, `responsive`, `visual`, `extended` — phase lists in `frontend/e2e/e2e-harness-config.mjs`.

**Not Playwright:** Telegram WebView / Railway human gates — note separately; do not claim green CI = ship.

## Relation to “Proactive implications”

Proactive implications run **before starting work**. Pre-action reflection runs **before landing work** in git/CI. Both are required.
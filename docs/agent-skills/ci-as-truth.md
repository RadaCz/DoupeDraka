# Skill: CI as truth

**Mandatory.** Local green is **investigation**; shipped truth is **GitHub Actions on the exact commit SHA**.

**Autoadvance / docs-only basis:** claiming tip green for **spawn** also requires matrix rules in [`CI_AND_QUEUE_FOUNDATION.md`](../CI_AND_QUEUE_FOUNDATION.md) §4 (`last_full_matrix_green`) — workflow success alone is not enough when `backend` was skipped.

## Rules

1. **Never claim “green” or “fixed on CI”** without naming **`CI run #` + `head_sha` + workflow conclusion `success`** (or the specific job you are discussing, if the whole workflow is still running).
2. **“Local pass”** must be labeled explicitly: command, scope (single test vs suite), and that **CI is pending or unknown**.
3. After every **push** to `agent/nightly-development`, record the triggered **run #** (GitHub API, `gh run list`, or Actions UI). Poll until the jobs relevant to your slice finish or fail.
4. **Do not re-push** the same logical fix on a new empty commit just to retrigger CI; fix forward on a new SHA only when the tree changed.
5. STATE **Last verified green** and queue **unlock gate** update only from a **completed green run** on that SHA (see [`autonomous-backlog.md`](autonomous-backlog.md)).

## Evidence ladder (short)

| Level | Accept for “CI recovered” |
|-------|---------------------------|
| Local pytest / one Playwright phase | No — pre-push only |
| Full local regression | No — still not CI |
| CI run #N success on pushed SHA | Yes for harness/backend/frontend jobs claimed |
| WebView / Railway | Separate invite gate — see GDD / STATE |

## What to say

- ✅ “CI **#724** on `2803eed`: `frontend` **failure** — `typecheck:e2e`.”
- ❌ “Should be green now” / “Tests pass locally so we’re good.”
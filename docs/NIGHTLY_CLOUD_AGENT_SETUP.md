# Nightly Cloud Agent setup — Doupě Draka

Manual operator guide. Agents cannot configure your Cursor account from the repo alone.

## 1. Required cloud environment

Match CI (`.github/workflows/ci.yml`):

| Component | Version / note |
|-----------|----------------|
| Python | **3.12** |
| Node | **20** (CI); local may differ — prefer 20 in cloud image |
| Backend deps | `pip install -r requirements-dev.txt -c requirements-constraints.txt` |
| Frontend deps | `cd frontend && npm ci` |
| Playwright | `cd frontend && npx playwright install chromium` (+ OS deps on Linux) |
| Database | Isolated SQLite for E2E (`run-tests.mjs`); Postgres only if running postgres job locally |
| Telegram | Test `initData` via `frontend/e2e/telegram.ts` helpers — **never** production `BOT_TOKEN` |
| Narration | Lite/offline: `LLM_PROVIDER=fallback` (default for agents) |
| Secrets | **No** production Railway/DB/Telegram tokens in the cloud agent env |

Suggested bootstrap (Linux cloud VM):

```bash
python -m pip install -U pip
pip install -r requirements-dev.txt -c requirements-constraints.txt
cd frontend && npm ci && npx playwright install --with-deps chromium
```

Scoped verification before push:

```bash
python -m pytest -q -m "not slow"   # or narrower path tests
cd frontend && npm run typecheck && npm run test -- --run
cd frontend && npm run test:e2e:critical   # or the suite that covers the change
```

## 2. GitHub access

Agent needs:

| Capability | Why |
|------------|-----|
| `contents: write` on repo (or fine-grained: push to `agent/nightly-development` only) | Push commits |
| `actions: read` | List/watch workflow runs for exact SHA |
| Optional: `pull_requests: write` | Open/update **draft** PR for morning review |

**Do not** grant permission to merge to `main` or change branch protection to allow agent merges.

CLI (preferred when installed):

```bash
# Bare `gh` fails in agent shells — repo `.env` is not auto-loaded. Use:
python tools/gh_with_env.py auth status
python tools/gh_with_env.py run list --branch agent/nightly-development --limit 5
python tools/gh_with_env.py run list --commit <full-sha> --json databaseId,status,conclusion,url
python tools/gh_with_env.py run watch <run-id> --exit-status
python tools/gh_with_env.py run view <run-id> --json conclusion,jobs
# Windows: tools\gh.cmd or tools\gh.ps1 — see tools/README.md
```

If `gh` is unavailable, use GitHub REST API with a PAT that has the scopes above. Public read of Actions works for public repos without a token; **push always needs credentials**.

## 3. Branch and CI wiring

- Working branch: **`agent/nightly-development`** only.
- `main` is read baseline + human merge target.
- Workflow `.github/workflows/ci.yml` must run on:
  - `push` to `main`
  - `push` to `agent/nightly-development` *(required so nightly commits get CI without merging)*
  - `pull_request` (draft PR morning review)

CI jobs to require green (same as today — do not fork a second pipeline):

`backend`, `backend-slow`, `backend-postgres`, `frontend`, `docker-alembic`, `e2e` matrix `critical|regression|responsive|visual|extended`.

## 4. Cursor Cloud Agents / Automations (manual)

These steps happen in **Cursor Dashboard / Agents Window**, not via git push.

### 4.1 Environment

1. Open Cursor → Cloud Agents / Background Agents settings for this repo.
2. Attach repo `RadaCz/DoupeDraka`.
3. Set default branch checkout to `agent/nightly-development` (create from green `main` if missing).
4. Install toolchain per §1 (snapshot or setup script).
5. Inject **only** non-prod secrets if needed (e.g. `GH_TOKEN` / `GITHUB_TOKEN` for push + Actions). Never paste Railway prod URLs/passwords.

### 4.2 Agent run modes (queue + orchestration)

**Execution order** for all modes: [`EXECUTION_SEQUENCE.md`](EXECUTION_SEQUENCE.md). **Product bible:** `design/GDD.md`. **Tip / CI / handoff:** [`NIGHTLY_DEVELOPMENT_STATE.md`](NIGHTLY_DEVELOPMENT_STATE.md) only.

| Mode | Who runs | Session shape | After `git push` |
|------|-----------|---------------|------------------|
| **A — Local / IDE / parent Task (`nightly-game-dev`)** | Owner machine, Cursor chat, or coordinator `Task` spawn | Continuous session — multiple slices until HALT | **Continue** — begin the **next** EXECUTION_SEQUENCE step **without waiting** for the prior push’s CI to finish or turn green before **starting** the next implementation. Canonical loop: [`.cursor/rules/player-experience-continuous.mdc`](../.cursor/rules/player-experience-continuous.mdc) + [`autonomy.mdc`](../.cursor/rules/autonomy.mdc). |
| **B — Cursor Automation (CI workflow completed)** | Cloud automation on Actions **completed** | One slice per wake | **Stop run** — one coherent slice → commit → push; the **next** slice starts on the **next** SUCCESS event for tip SHA. |

Variant A and B differ only in **whether the same process chains slices after push**; both pick work from EXECUTION_SEQUENCE. Variant A does **not** mean “wait for CI green before coding the next slice.” Variant B does **not** mean “idle in chat until CI” — the automation **ends** and CI completion **re-triggers** it.

There is **no** 02:00 cron and **no** “wait until night” loop.

Cursor Automations (Variant B) start when GitHub Actions reports **workflow completed** on `agent/nightly-development`. That event drives orchestration only; it is not a substitute for green CI conclusions inside each run (see FAILURE / SUCCESS rows below).

#### 4.2.1 Automation trigger table (Variant B only)

| EN | CS (shrnutí) |
|----|----------------|
| CI **completed** = wake cloud agent | Dokončený běh CI = spustit cloud agenta |

| Setting | Value |
|---------|--------|
| Name | DoupeDraka Nightly Game Dev |
| Trigger | **GitHub Actions workflow completed** for `RadaCz/DoupeDraka`, branch **`agent/nightly-development`**, workflow **CI** (`.github/workflows/ci.yml`) |
| On FAILURE / CANCELLED / TIMED_OUT | Fix only — no new feature |
| On SUCCESS | Only if run SHA == tip of `agent/nightly-development` → one player-facing backlog task → commit → push → **stop** |
| Concurrency | **1** (skip if previous run still active) |
| Repository | `RadaCz/DoupeDraka` |
| Checkout branch | `agent/nightly-development` |
| Instructions | Body of `docs/NIGHTLY_AGENT_PROMPT.md` + project subagent `.cursor/agents/nightly-game-dev.md` |
| Memory | On (read/write nightly state/backlog) |
| GitHub | Push to nightly branch, create/update **draft** PR, read Actions |
| Auto-merge | **Off** |
| Production deploy | **Forbidden** |
| Railway / prod `BOT_TOKEN` | **Do not pass** |

Steps:

1. Open **Cursor Automations** (Agents Window).
2. Create automation with the table above (event = Actions completed, not schedule).
3. Tools: cloud agent + repo git + GitHub Actions read/push. No deploy tools.
4. Instructions: `@docs/NIGHTLY_AGENT_PROMPT.md` (canonical). Startup step 0 is `design/GDD.md` in full, then `AGENTS.md`, `EXECUTION_SEQUENCE.md`, and STATE Snapshot. Skipping the GDD is a process failure.
5. Concurrency: **max 1**. Ignore `main` and unrelated workflows.
6. Obtain **human approval** of the draft automation config before enablement. After enablement: each push triggers CI; when that workflow **completes**, the automation runs per the table above.

### 4.5 CI autoadvance hook (script + GHA validate — not Cursor spawn)

GitHub Actions **cannot** invoke Cursor `CallDynamicTool` / `Task` (no platform token in repo). End-to-end spawn stays in **Cursor coordinator** (CI subscription chat or Variant B automation reading the same prompt).

| Step | Where | What |
|------|--------|------|
| 1 | GitHub | CI workflow **completed**, `conclusion: success`, branch `agent/nightly-development`, `head_sha` = tip |
| 2 | Cursor coordinator **or** cloud agent wake | `python tools/ci_autoadvance_execution_sequence.py --head-sha <sha>` |
| 3 | Script | Match origin tip, CI success, stability-gate, pick first SRD import row **5–9** not **HOTOVO**, run `tools/_write_coordinator_payload_srd_*.py` or inline template, `validate_coordinator_task.py` exit **0**, write `.agent/ci_autoadvance_pending.json` |
| 4 | Coordinator only | `CallDynamicTool` → `cursor` / `Task` from `coordinator-task-payload.json` |
| 5 | Worker | `nightly-game-dev` implements one tranche; push; Variant B stops |

Optional workflow [`.github/workflows/ci-autoadvance.yml`](../.github/workflows/ci-autoadvance.yml) runs on `workflow_run` after green **CI**, prepares/validates pending JSON, uploads artifact — **dry-run / validate only**, no subagent spawn.

Rule mirror: [`.cursor/rules/ci-autoadvance-on-green.mdc`](../.cursor/rules/ci-autoadvance-on-green.mdc).

**After tranche 6 (races) lands:** the next autoadvance handoff targets EXECUTION_SEQUENCE table row **6** → SRD tranche **7** skills (`skill` slug, inline prompt until a dedicated `_write_coordinator_payload_srd_skill.py` exists).

### 4.3 Preventing concurrent nightlies

- Automation concurrency = 1.
- Optionally: agent checks `docs/NIGHTLY_DEVELOPMENT_STATE.md` for `Current in-progress task` ≠ idle and exits.
- Optionally: GitHub branch protection / ruleset — only allow the automation identity to push `agent/nightly-development`.

### 4.4 Morning review PR

After the last successful task of a night (or when stopping):

```bash
gh pr list --head agent/nightly-development --base main
# if none:
gh pr create --draft --base main --head agent/nightly-development \
  --title "nightly: <date> — <short summary>" \
  --body "$(cat docs/NIGHTLY_DEVELOPMENT_STATE.md)"
# if exists: update body with latest state / CI links
```

Human reviews and merges. Agent never merges.

## 5. Permissions & secrets checklist

| Item | Required? | Notes |
|------|-----------|-------|
| Git push to `agent/nightly-development` | Yes | |
| GitHub Actions read | Yes | Exact SHA gate |
| Draft PR create/update | Yes (morning) | |
| Merge to `main` | **No** | |
| Railway token | **No** | |
| Production `BOT_TOKEN` / DB URL | **No** | |
| Paid LLM keys | **No** for Lite work | Optional only for Normal smoke under human approval |
| `E2E_WRITE_PR_SCREENSHOTS` | GHA `visual` job (`1`) or local refresh | Avoid implicit doc PNG writes on every E2E run |

## 6. What the agent reads each night

1. `AGENTS.md`
2. `docs/NIGHTLY_DEVELOPMENT_STATE.md`
3. `docs/NIGHTLY_DEVELOPMENT_BACKLOG.md`
4. `docs/NIGHTLY_AGENT_PROMPT.md`
5. `docs/REPO_STATUS_CURRENT.md` (may be stale — prefer nightly state for HEAD/CI)
6. Relevant code for the chosen task

## 7. Out of scope for setup

- Starting the first product nightly (human enablement)
- Changing production Railway variables
- Claiming WebView QA from cloud Chromium
# Nightly development state

Living handoff. **Update after every completed nightly task** (only when acceptance + matching CI are true).

## Snapshot

| Field | Value |
|-------|--------|
| **Last verified green commit** | `d660330` — combat_tactics on settings/list |
| **Last green CI run** | [#318](https://github.com/RadaCz/DoupeDraka/actions/runs/47573471140) — `success` (all jobs) @ `d660330` |
| **main tip at authoring** | `e78e381` — playtest-7 local screenshot path guard |
| **Tip CI** | [#319](https://github.com/RadaCz/DoupeDraka/actions/runs/47573953306) — **`in_progress` at authoring** — do **not** mark tip green until conclusion is `success` |
| **Active development branch** | `agent/nightly-development` |
| **Branch base** | `main` @ `e78e381` (includes green `d660330` + playtest-7 fix) |
| **Last completed nightly task** | _(none yet — infrastructure prep only)_ |
| **Current in-progress task** | _(idle)_ |
| **Next priority tasks** | See below |

## Next priority tasks (ordered)

1. **P0-1** — Confirm tip CI #319 @ `e78e381` (or fix if red). No product work until tip honesty is known.
2. **P1-1** — Open Intent Phase 2 vertical slice: natural CS/EN skill intents → existing `skill_check` at one engine-backed location (recommended first nightly product task once P0-1 is green).
3. **P0-2** — Harden clarification/rejected no-mutation proofs if gaps appear during P1-1.
4. **P1-2** — NPC/quest natural language slice outside Cellar.

## Known blockers

| Blocker | Impact | Owner |
|---------|--------|-------|
| Railway deploy branch / runtime SHA **not verified from repo** | Cannot prove nightly pushes never deploy; ops must confirm Railway tracks **`main` only** before trusting unattended pushes | Human (Railway dashboard) |
| `gh` CLI may be missing in some agent environments | CI wait loop needs `gh` **or** GitHub API token | Cloud env setup |
| Physical Telegram WebView **NOT TESTED** | Playwright green ≠ ship gate for alpha | Human device QA |
| Dirty local `docs/pr-screenshots/**` on operator machines | Local visual runs can lock PNGs; agents must use CI/`outputPath` patterns | Agents |
| Concurrent nightly runs | Risk of colliding commits on `agent/nightly-development` | Automations concurrency = 1 |

## Last verified player paths (automated)

| Path | Evidence |
|------|----------|
| Cellar Open Intent free text (Mini App) | M1.3 playpass + unit/API tests on main |
| Combat units metres + tactics strip survives locale settings PATCH | #318 e2e visual / metres path @ `d660330` |
| Chapter One / first-session / combat suites | Part of CI e2e matrix when green |
| Physical Telegram Android/iOS | **NOT VERIFIED** |

## Telegram WebView limitations (persistent)

- Playwright Chromium mock ≠ Telegram WebView (theme, MainButton, viewport-fit, keyboard).
- Safe-area and font scaling differ by OS.
- Never claim WebView PASS from CI alone.

## Update protocol

After each successful task commit:

1. Record commit SHA + CI run URL + conclusion.
2. Move task from in-progress → completed (only if acceptance met).
3. Refresh “Next priority tasks”.
4. Note new blockers; never clear a blocker without evidence.
5. Leave `main` untouched (no merge).

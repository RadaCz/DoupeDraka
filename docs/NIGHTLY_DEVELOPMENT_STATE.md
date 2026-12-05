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
| **Last completed nightly task** | Infrastructure: nightly docs + CI branch trigger + `nightly-game-dev` subagent (not a gameplay slice) |
| **Current in-progress task** | _(idle — automation not enabled yet)_ |
| **Next priority tasks** | See below |
| **Visual reference** | `design/visual-reference/play-screen-fantasy-target.jpg` |

## Next priority tasks (ordered)

1. **Human gate** — Confirm Railway deploys **`main` only**; enable Cursor Automation only after review (see setup doc).
2. **P0-1** — Confirm tip CI green on current `main` / nightly base before product push nights.
3. **Open Intent Phase 2 (P1-1)** — First autonomous product task: CS/EN skill free-text → existing `skill_check` in one non-Cellar engine-backed location + Mini App playpass + green CI.
4. **Open Intent Phase 3 (P1-2)** — NPC natural language slice.
5. Continuity / combat↔explore / visual system / Alpha per backlog order.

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

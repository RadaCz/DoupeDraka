# Nightly development state

Living handoff. **Update after every completed nightly task** (only when acceptance + matching CI are true).

## Snapshot

| Field | Value |
|-------|--------|
| **Last verified green commit** | `b7248f3` — nightly infra (#321 success); prior product green `e78e381` / `d660330` |
| **Last green CI run** | [#321](https://github.com/RadaCz/DoupeDraka/actions/runs/) — `success` @ `b7248f3` (nightly); [#319](https://github.com/RadaCz/DoupeDraka/actions/runs/47573953306) — `success` @ `e78e381` (main) |
| **Active development branch** | `agent/nightly-development` |
| **Last completed nightly task** | **Open Intent Phase 2 (Bandit Camp)** — natural CS/EN stealth/social → existing `skill_challenges.try_skill_challenge` (pending CI on this commit) |
| **Current in-progress task** | Waiting for CI on Open Intent Phase 2 tip after push |
| **Next priority tasks** | See below |
| **Visual reference** | `design/visual-reference/play-screen-fantasy-target.jpg` |

## Next priority tasks (ordered)

1. Confirm CI green on Open Intent Phase 2 tip SHA (this push).
2. **Open Intent Phase 3** — free NPC talk/negotiate outside Cellar (presence + quest-aware).
3. World continuity / combat↔explore / visual system / Alpha per backlog.

## Known blockers

| Blocker | Impact | Owner |
|---------|--------|-------|
| Railway deploy branch / runtime SHA **not verified from repo** | Confirm Railway tracks **`main` only** before unattended Automations | Human |
| Physical Telegram WebView **NOT TESTED** | Playwright ≠ ship gate | Human |
| Dirty local `docs/pr-screenshots/**` | Agents must use CI/`outputPath` patterns | Agents |

## Last verified player paths (automated)

| Path | Evidence |
|------|----------|
| Cellar Open Intent free text (Mini App) | M1.3 playpass + unit/API |
| Bandit Camp natural Czech sneak → Stealth challenge | `tests/test_open_intent_bandit.py` + `bandit-camp-skill.spec.ts` (CS phrase) |
| Combat tactics strip survives settings PATCH | #318 @ `d660330` |
| Physical Telegram Android/iOS | **NOT VERIFIED** |

## Telegram WebView limitations (persistent)

- Playwright Chromium mock ≠ Telegram WebView.
- Never claim WebView PASS from CI alone.

## Update protocol

After each successful task commit:

1. Record commit SHA + CI run URL + conclusion.
2. Move task from in-progress → completed (only if acceptance met).
3. Refresh “Next priority tasks”.
4. Note new blockers; never clear a blocker without evidence.
5. Leave `main` untouched (no merge).

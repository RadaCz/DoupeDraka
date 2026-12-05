# Nightly development state

Living handoff. **Update after every completed nightly task** (only when acceptance + matching CI are true).

## Snapshot

| Field | Value |
|-------|--------|
| **Last verified green commit** | `8db9373` — Open Intent Phase 2 Bandit Camp free-text |
| **Last green CI run** | [#322](https://github.com/RadaCz/DoupeDraka/actions/runs/47577052149) — `success` (all jobs) @ `8db9373` |
| **Active development branch** | `agent/nightly-development` |
| **Last completed nightly task** | **Open Intent Phase 2 (Bandit Camp)** — CS/EN stealth & social free text → existing skill challenges |
| **Current in-progress task** | _(idle)_ |
| **Next priority tasks** | See below |
| **Visual reference** | `design/visual-reference/play-screen-fantasy-target.jpg` |

## Next priority tasks (ordered)

1. **Open Intent Phase 3** — free NPC talk/negotiate outside Cellar (presence + quest-aware).
2. World continuity (facts/flags → later scenes).
3. Combat ↔ exploration continuity.
4. Fantasy Mini App visual system from reference art.
5. Alpha 1.0 playthrough honesty.

## Known blockers

| Blocker | Impact | Owner |
|---------|--------|-------|
| Railway deploy branch / runtime SHA **not verified from repo** | Confirm Railway tracks **`main` only** before unattended Automations | Human |
| Physical Telegram WebView **NOT TESTED** | Playwright ≠ ship gate | Human |
| Cursor Automations editor not creatable from all agent sessions | Human must enable schedule in Agents Window | Human |

## Last verified player paths (automated)

| Path | Evidence |
|------|----------|
| Cellar Open Intent free text | M1.3 on main |
| Bandit Camp natural Czech sneak → Stealth challenge + reload | `test_open_intent_bandit.py` + `bandit-camp-skill.spec.ts`; CI #322 |
| Combat tactics / metres | #318 @ `d660330` |
| Physical Telegram | **NOT VERIFIED** |

## Telegram WebView limitations (persistent)

- Playwright Chromium mock ≠ Telegram WebView.
- Never claim WebView PASS from CI alone.

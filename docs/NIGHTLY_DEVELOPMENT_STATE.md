# Nightly development state

Living handoff. **Update after every completed nightly task** (only when acceptance + matching CI are true).

## Snapshot

| Field | Value |
|-------|--------|
| **Last verified green commit** | `0e54461` — Mara warning surfaces in later river ScenePackage/UI |
| **Last green CI run** | [#327](https://github.com/RadaCz/DoupeDraka/actions/runs/47616270301) — `success` (all jobs) @ `0e54461` |
| **Active development branch** | `agent/nightly-development` |
| **Last completed nightly task** | **World continuity (Mara → river)** + Phase 3 Mara UI (prior #326) |
| **Current in-progress task** | None — tip green; next pick Combat ↔ exploration continuity |
| **Orchestration** | CI-event only (no 02:00 schedule). See `docs/NIGHTLY_AGENT_PROMPT.md` |
| **Next priority tasks** | See below |
| **Visual reference** | `design/visual-reference/play-screen-fantasy-target.jpg` |

## Next priority tasks (ordered)

1. Combat ↔ exploration continuity (flee/win/injury → next scene + reload).
2. Fantasy Mini App visual system from reference art (P4).
3. Alpha 1.0 playthrough honesty.

## Known blockers

| Blocker | Impact | Owner |
|---------|--------|-------|
| Railway deploy branch / runtime SHA **not verified from repo** | Confirm Railway tracks **`main` only** before unattended Automations | Human |
| Physical Telegram WebView **NOT TESTED** | Playwright ≠ ship gate | Human |
| Cursor Automations must use **Actions completed** trigger (not schedule) | Human enables in Agents Window | Human |

## Last verified player paths (automated)

| Path | Evidence |
|------|----------|
| Cellar Open Intent free text | M1.3 on main |
| Bandit Camp natural Czech sneak → Stealth challenge + reload | `test_open_intent_bandit.py` + `bandit-camp-skill.spec.ts`; CI #322 |
| Mara topical CS/EN talk → `corridor.talk_mara` + absent-NPC clarification (API) | `test_open_intent_npc.py` + `open-intent-npc-mara.spec.ts`; CI #325 / #326 |
| Mara composer UI playpass (wizard → cellar → corridor → CS/EN talk + reload) | `open-intent-npc-mara-ui-playpass.spec.ts`; CI #326 @ `677a644` |
| Mara warning → Underground River ScenePackage/journal continuity | `test_world_continuity_mara_river.py` + Mara EN E2E; CI #327 @ `0e54461` |
| Combat tactics / metres | #318 @ `d660330` |
| Physical Telegram | **NOT VERIFIED** |

## Telegram WebView limitations (persistent)

- Playwright Chromium mock ≠ Telegram WebView.
- Never claim WebView PASS from CI alone.

# Nightly development state

Living handoff. **Update after every completed nightly task** (only when acceptance + matching CI are true).

## Snapshot

| Field | Value |
|-------|--------|
| **Last verified green commit** | `9aa8d6e` — PR screenshot refresh (precedes Phase 3 push) |
| **Last green CI run** | [#324](https://github.com/RadaCz/DoupeDraka/actions/runs/47613062281) — `success` (all jobs) @ `9aa8d6e` |
| **Active development branch** | `agent/nightly-development` |
| **Last completed nightly task** | **Open Intent Phase 2 (Bandit Camp)** — green on #322 @ `8db9373`; tip later refreshed screenshots |
| **Current in-progress task** | **Open Intent Phase 3 (Mara NPC talk)** — shipped on tip; **awaiting CI on new SHA** |
| **Orchestration** | CI-event only (no 02:00 schedule). See `docs/NIGHTLY_AGENT_PROMPT.md` |
| **Next priority tasks** | See below |
| **Visual reference** | `design/visual-reference/play-screen-fantasy-target.jpg` |

## Next priority tasks (ordered)

1. Confirm CI green on Phase 3 tip SHA; then mark P1-2 acceptance complete in backlog.
2. **World continuity** — facts/flags → later scenes (reuse existing memory; no parallel store).
3. Combat ↔ exploration continuity.
4. Fantasy Mini App visual system from reference art.
5. Alpha 1.0 playthrough honesty.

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
| Mara topical CS/EN talk → `corridor.talk_mara` + absent-NPC clarification | `test_open_intent_npc.py` + `open-intent-npc-mara.spec.ts` (local; CI pending on tip) |
| Combat tactics / metres | #318 @ `d660330` |
| Physical Telegram | **NOT VERIFIED** |

## Telegram WebView limitations (persistent)

- Playwright Chromium mock ≠ Telegram WebView.
- Never claim WebView PASS from CI alone.

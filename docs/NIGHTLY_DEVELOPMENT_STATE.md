# Nightly development state

Living handoff. **Update after every completed nightly task** (only when acceptance + matching CI are true).

## Snapshot

| Field | Value |
|-------|--------|
| **Last verified green commit** | `5285207` — fix Mara Open Intent E2E character skill picks |
| **Last green CI run** | [#325](https://github.com/RadaCz/DoupeDraka/actions/runs/47615099315) — `success` (all jobs) @ `5285207` |
| **Active development branch** | `agent/nightly-development` |
| **Last completed nightly task** | CI repair for Phase 3 API E2E (invalid fighter/rogue skill picks on `ddbba48`) |
| **Current in-progress task** | **Open Intent Phase 3 UI playpass** — composer Mini App path shipping; mark P1-2 complete only after green CI on that tip |
| **Orchestration** | CI-event only (no 02:00 schedule). See `docs/NIGHTLY_AGENT_PROMPT.md` |
| **Next priority tasks** | See below |
| **Visual reference** | `design/visual-reference/play-screen-fantasy-target.jpg` |

## Next priority tasks (ordered)

1. Confirm CI green on Phase 3 **UI playpass** tip SHA; then mark P1-2 acceptance complete.
2. **World continuity** — Mara warning → later scene/NPC/ScenePackage/journal (reuse quest_flags / campaign_facts; no parallel store).
3. Combat ↔ exploration continuity.
4. Fantasy Mini App visual system from reference art (P4 — do not start full redesign before continuity slice).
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
| Mara topical CS/EN talk → `corridor.talk_mara` + absent-NPC clarification (API) | `test_open_intent_npc.py` + `open-intent-npc-mara.spec.ts`; CI #325 @ `5285207` |
| Mara composer UI playpass (wizard → cellar → corridor → CS/EN talk + reload) | `open-intent-npc-mara-ui-playpass.spec.ts` — **local PASS**; tip CI pending |
| Combat tactics / metres | #318 @ `d660330` |
| Physical Telegram | **NOT VERIFIED** |

## Telegram WebView limitations (persistent)

- Playwright Chromium mock ≠ Telegram WebView.
- Never claim WebView PASS from CI alone.

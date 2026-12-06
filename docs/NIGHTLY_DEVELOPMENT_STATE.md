# Nightly development state

Living handoff. **Update after every completed nightly task** (only when acceptance + matching CI are true).

## Snapshot

| Field | Value |
|-------|--------|
| **Last verified green commit** | `8db7ebf` — docs record for Mara river continuity |
| **Last green CI run** | [#328](https://github.com/RadaCz/DoupeDraka/actions/runs/47616727853) — `success` (all jobs) @ `8db7ebf` |
| **Active development branch** | `agent/nightly-development` |
| **Last completed nightly task** | Priority-docs unification + P1-4 combat↔exploration continuity slice (CI pending on new tip) |
| **Current in-progress task** | None after push — await CI on tip; if red → repair P1-4 E2E only; if green → next = NPC relationships / cross-location continuity |
| **Orchestration** | CI-event only (no 02:00 schedule). See `docs/NIGHTLY_AGENT_PROMPT.md` |
| **Next priority tasks** | See canonical order below |
| **Visual reference** | `design/visual-reference/play-screen-fantasy-target.jpg` |

## Canonical product order (after green tip)

1. Combat ↔ exploration continuity (P1-4) — **this tip ships the slice; mark DONE only after green CI**.
2. NPC relationships + cross-location world continuity (Caldus / Nib / Mara beyond Mara→river).
3. Location-scoped Open Intent in remaining important rooms.
4. Fantasy Mini App visual system (explicit plan → vertical UI slices).
5. Alpha 1.0 — full chapter without API shortcuts.
6. Closed alpha playtest → Normal DM monetization.

**DONE (do not reopen without regression):** Cellar M1.3; Bandit Camp Phase 2; Mara Phase 3; Mara → River continuity.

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
| Combat ↔ exploration continuity (post-combat ScenePackage) | Local pytest + Mini App E2E in this tip — **CI pending** |
| Physical Telegram | **NOT VERIFIED** |

## Telegram WebView limitations (persistent)

- Playwright Chromium mock ≠ Telegram WebView.
- Never claim WebView PASS from CI alone.

## Quality honesty

- Green CI ≠ feature done without acceptance.
- API/pytest ≠ Mini App playpass.
- Docs ≠ product.

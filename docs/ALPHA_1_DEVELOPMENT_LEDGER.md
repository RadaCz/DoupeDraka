# Alpha 1.0 — Development Ledger

Handoff between autonomous development sessions. Keep concise. Update after meaningful batches only.

## Current verified application baseline

| Field | Value |
|-------|--------|
| **Branch** | `main` |
| **Git tip (committed)** | `fac5a1c` — Overview E2E + Czech combat copy |
| **Working tree** | Uncommitted Integrated Gameplay Contract batch (below) |
| **CI** | #307 on `fac5a1c` failed (Goblin Market chip buried). Local fixes pending push. |

## Completed this session (uncommitted)

1. **Action Outcome contract** — `app/engine/action_outcome.py`; every turn gets `resolution.schema_version/status/reason_code`; combat beats preserved
2. **Rejected / clarification visibility** — `ActionResponse.action_rejected` + client `actionFeedback` panel (not erased by journal refresh)
3. **Quest chip priority** — score-then-cap; quest-travel key promotion over ScenePackage exits; demote generic speak/survey; Caldus accept label fixed
4. **Free-text interpret** — unknown/unresolved use structured `reason_code` (EN/CS parity); Lite/Normal clarification path unchanged
5. **World consistency tests** — bell chain + Mara warning + bandit refusal across serialize/reload
6. **Journal typing** — `JournalResultBody` prefers `resolution.beats` over English regex when present; dialogue kind retained
7. **Chapter One complete UI** — 2× green (~47–49s); enabled in `run-tests.mjs` with `--retries=0` and 240s budget

## Important incomplete / broken

- Full CI matrix not re-run end-to-end on this working tree (local scoped E2E only)
- Physical Telegram WebView — NOT VERIFIED
- Normal provider / billing smoke — NOT VERIFIED
- Some journal paths still fall back to regex when events lack resolution beats (legacy EventRecords)

## Highest-priority remaining work

1. Commit/push when authorized; confirm CI # includes complete-ui phase green
2. Capture fresh PR screenshots if UI chrome changed for reviewers
3. Optional: richer outcome fields (resource spend / next_hint) without parallel systems

## Decisions not to repeat

- Do not raise contextual chip cap to hide priority bugs — score quest steps above ScenePackage travel exits
- Longest-label chip click must not prefer "Speak with Caldus" over quest talk — score `data-action` / interaction id
- Rejected actions stay out of EventRecord but must survive refresh via dedicated feedback state
- Continuous `chapter-one-complete-ui` is the honesty bar; keep it in CI once stable
- No commit/push/deploy without user request

## Last verification (evidence)

```text
Committed tip: fac5a1c
Working tree: Integrated Gameplay Contract (uncommitted)
pytest action_outcome + world_consistency + dm1_interpret + scene_package → green
vitest gameActions.scenePackage (19) + gameDisplay → green
tsc --noEmit → OK
first-session + chapter-one-quest E2E → PASS
chapter-one-complete-ui ×2 → PASS (~47s / ~49s), --retries=0
Physical Telegram WebView → NOT verified
Full CI matrix on this tree → NOT run
```

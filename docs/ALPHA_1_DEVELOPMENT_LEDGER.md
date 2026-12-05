# Alpha 1.0 — Development Ledger

Handoff between autonomous development sessions. Keep concise. Update after meaningful batches only.

## Current verified application baseline

| Field | Value |
|-------|--------|
| **Branch** | `main` |
| **Git tip (committed)** | `5ed48e3` — fixture UI refresh + combat hint clarity |
| **Working tree** | Uncommitted gameplay milestone batch (below) |
| **CI** | Recovery commit `5ed48e3` on `origin/main`. This batch not pushed. |

## Completed this session (uncommitted)

1. **Continuous UI Chapter One journey PASS** — `chapter-one-complete-ui.spec.ts` (53.9s): fresh wizard → vault → bandit → Caldus ledger → vault descent → Bell Warden UI combat → `chapter_one_complete` → reload preserved.
2. **Map recovery fix** — after vault descent, hub recovery uses connected hops (`mapTravelHandlingCombat`), not unreachable Cellar teleports; exact-name map hops with bounded click timeouts.
3. **Combat economy lifecycle fix** — `_exit_combat` clears encounter-scoped economy; scripted/explore encounter starts call `mark_player_turn_start`. Focused pytest regression covered.
4. **Natural intent vertical slice** — Czech clarification/unsupported strings in lite interpreter; expanded Chapter One Czech aliases (panel, Mara, green hand, bandit bluff); focused DM-1 tests.
5. **Czech unresolved-command feedback** — engine unknown/unresolved action messages respect `narration_language`.

## Important incomplete / broken

- **Physical Telegram WebView**: NOT VERIFIED
- **Remote CI on this working tree**: NOT run (no push)
- Broader free-text coverage still limited to known scene interactions (not open-world)

## Highest-priority remaining work

1. Commit/push when authorized → confirm GitHub CI green
2. Expand natural intent to more Chapter One scenes without keyword sprawl (scene-package-driven)
3. Physical Telegram WebView pass
4. Player-facing Czech polish on remaining English engine strings along the critical path

## Decisions not to repeat

- Do not treat a visible Adventure Journal as proof of post-fixture React sync
- Continuous `chapter-one-complete-ui` is the honesty bar for Chapter One — fixture Bell Warden ≠ full journey
- Clear encounter economy on combat end; initialize player turn on encounter start
- Chips stay suggestions; free-text must resolve through interpreter → engine
- No commit/push/deploy without user request
- Do not rerun the full 12-phase E2E matrix for reassurance

## Last verification (evidence)

```text
Committed tip: 5ed48e3
Working tree: uncommitted economy + journey helpers + natural intent
npm run typecheck:e2e → passed (before journey)
npm run test:e2e -- --project=chapter-journey e2e/chapter-one-complete-ui.spec.ts
  → ok 1 (53.9s); Suite result: ALL PHASES PASS; exit 0
  timings: wizard=4.3s vault_unlocked=9.0s bandit_moral=2.2s caldus_ledger=10.9s
           vault_descent=19.8s boss=1.1s reload=0.0s
pytest focused intent + economy + CS unresolved → 24 passed (latest focused subset)
Full 12-phase matrix → not re-run (Rule Zero)
Physical Telegram WebView → NOT verified
```

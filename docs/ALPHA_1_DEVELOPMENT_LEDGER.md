# Alpha 1.0 — Development Ledger

Handoff between autonomous development sessions. Keep concise. Update after meaningful batches only.

## Current verified application baseline

| Field | Value |
|-------|--------|
| **Branch** | `main` |
| **Git tip (committed)** | `a9cc7cb` — state-aware Chapter One location atmosphere continuity |
| **Working tree** | Uncommitted **recovery UX** — short rest discoverability + cooldown/copy clarity |
| **CI** | #297 for `a9cc7cb` was **in progress** at session check; #296 green on `bed53a9` |

## Completed player-visible capabilities (recent)

- Fair L1 Bandit fail-forward + universal tier gates (`bed53a9`)
- State-aware location atmosphere on travel / ScenePackage / DM dossier (`a9cc7cb`)
- **This batch (uncommitted) — recovery as a coherent choice:**
  - Injured heroes get a **Short rest** chip (`take a short rest`) wherever short rest is still available
  - Safe hubs label **Long rest** distinctly (`rest`)
  - ScenePackage surfaces `rest.short` / `rest.long`
  - Post-combat events hint at short vs long rest when hurt
  - Exploration cooldown no longer says “catch your breath” (not healing) — “pause to watch and listen / searching again so soon…”
  - UI journey helper prefers on-site short rest before forcing a hub trek

## Important incomplete / broken

- **Integrated Mini App UI journey (`chapter-one-complete-ui`) NOT re-verified this cycle** — still the open P0 for claiming Chapter One complete through UI-only play
- `bell-warden-ui.spec.ts` still fixture-prep based
- Map reference `arrival_beat` remains static catalog text
- Physical Telegram WebView: **NOT VERIFIED**

## Highest-priority remaining work

1. Commit recovery UX when authorized
2. Stabilize / green `chapter-one-complete-ui` under 720s via product + helper efficiency (not timeout inflation)
3. Optional: vault prisoner chip primacy after hazard

## Decisions not to repeat

- Do not present explore cooldown as healing language
- Do not hide short rest behind free-text only
- Do not claim full UI Chapter One completion without a fresh-character UI journey pass
- No commit/push/deploy without user request

## Last verification (focused)

```text
pytest tests/test_recovery_ux.py tests/test_economy_balance.py \
  tests/test_engine.py::test_exploration_cooldown_prevents_back_to_back_encounter_checks \
  tests/test_location_atmosphere.py -q
→ 27 passed

vitest src/game/pr17ReviewFixes.test.tsx src/game/gameActions.primaryChip.test.ts
→ 7 passed

npm run typecheck && npm run typecheck:e2e && npm run build
→ succeeded
```

Integrated Mini App journey **not** run this cycle.

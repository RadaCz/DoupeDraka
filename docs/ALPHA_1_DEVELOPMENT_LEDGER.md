# Alpha 1.0 — Development Ledger

Handoff between autonomous development sessions. Keep concise. Update after meaningful batches only.

## Current verified application baseline

| Field | Value |
|-------|--------|
| **Branch** | `main` |
| **Git tip (committed)** | `506799b` — Bandit captain fail-forward + Mini App Chapter One UI journey scaffolding |
| **Working tree** | Uncommitted **hotfix**: restore universal tier gates + `bandit_captain_alerted` fail-forward + `mapTravelTo` import |
| **CI** | #295 on `506799b` **failed** (Bell Warden tier gate + e2e TS `mapTravelTo` import) |

## Completed player-visible capabilities (recent)

- Engine Chapter One completable (`0c453b4`)
- Bandit fail-forward scaffolding + UI journey spec (`506799b`) — **committed path started the full tier-3 captain at L1**
- **This hotfix (uncommitted):**
  - Universal tier gate restored in `monster_allowed_for_character` (no early return skips level validation)
  - Bell Warden requires pit + `vault_unlocked` **and** level 3
  - L1 fail-forward remaps to `bandit_captain_alerted` (14 HP, AC 12, +2, 1d6, 80 XP); L3+ keeps full captain (28/15/+5/1d8+3/150)
  - Captain evidence only for captain template keys; no double award
  - `mapTravelTo` imported in `chapter-one-complete-ui-helpers.ts`

## Important incomplete / broken

- Integrated Mini App UI journey still WIP / times out under 720s — separate task
- `bell-warden-ui.spec.ts` still fixture-prep based
- Physical Telegram WebView: **NOT VERIFIED**

## Highest-priority remaining work

1. Commit this hotfix when authorized
2. Stabilize `chapter-one-complete-ui` under budget without raising timeout as the primary fix

## Decisions not to repeat

- Do not claim `bandit_captain_alerted` exists unless committed engine code instantiates it
- Do not early-return past the universal tier gate for Bell Warden or unrelated monsters
- Fail-forward may waive the captain tier gate only; creation must remap underleveled fights to the alerted variant
- No commit/push/deploy without user request

## Last verification (focused + full fast)

```text
pytest tests/test_sprint23_skill_challenges.py \
  tests/test_gameplay_integrity.py \
  tests/test_content_expansion.py -q
→ 48 passed

pytest -q -m "not slow"
→ 1363 passed, 2 skipped, 21 deselected

cd frontend && npm run typecheck && npm run typecheck:e2e && npm run build
→ all succeeded
```

Integrated Mini App journey **not** re-run (separate WIP).

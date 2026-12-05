# Alpha 1.0 — Development Ledger

Handoff between autonomous development sessions. Keep concise. Update after meaningful batches only.

## Current verified application baseline

| Field | Value |
|-------|--------|
| **Branch** | `main` |
| **Git tip (committed)** | `0c453b4` — Chapter One engine playtest + NL friction |
| **Working tree** | Uncommitted **Mini App continuous Chapter One UI journey** (product fixes + WIP Playwright) |
| **CI** | Confirm GitHub for `0c453b4`; this batch focused-verified only |

## Completed player-visible capabilities (recent)

- Engine Chapter One completable (`0c453b4`)
- **This batch (uncommitted) — Bandit fail-forward + Mini App journey scaffolding:**
  - After both Bandit Camp skill paths fail, captain fight is allowed below L2 (story fail-forward) + ScenePackage chip
  - `monster_key_from_phrase` prefers longest match (`bandit captain` ≠ `bandit`)
  - Map travel E2E hops follow location graph; `Set out` accepts CS `Vydat se`
  - New `chapter-one-complete-ui.spec.ts` (UI chips/map/combat deck only; no `__e2e` / flag seeds)

## Important incomplete / broken

- **Integrated Mini App UI journey not yet green end-to-end** — reaches vault unlock + bandit evidence/combat via UI; full run to `chapter_one_complete` still times out under 12m (combat/recovery length). Spec is dedicated/scoped, **not** in full CI matrix yet.
- Existing `bell-warden-ui.spec.ts` still uses engine fixture prep (`prepareBellWardenUiFight`, vault descent via API) — combat deck portion is UI; do not cite as continuous player journey.
- Physical Telegram WebView / device: **NOT VERIFIED**
- Live Uncanny Dodge combat playtest still pending

## Highest-priority remaining work

1. Stabilize `chapter-one-complete-ui` through vault descent + Bell Warden + reload under budget, then enable in CI matrix
2. Root-cause remaining boss UI flakiness without mid-fight API teleport/heal fixtures
3. Commit this batch when authorized

## Decisions not to repeat

- Do not claim full Mini App completion when only vault_unlock or fixture-prep boss passed
- Do not put a timing-out integrated journey into the full CI matrix
- Fail-forward captain fight is intentional story design after spent skill paths — do not re-gate by level without an alternate L1 path
- No commit/push/deploy without user request

## Last verification (focused)

```text
pytest tests/test_sprint23_skill_challenges.py::test_bandit_captain_fail_forward_allows_level_one_attack \
  tests/test_locations.py -q
→ 10 passed

npm run test:e2e -- e2e/chapter-one-complete-ui.spec.ts
→ TIMEOUT at 720s (WIP — not CI-blocking)
```

Full backend suite not re-run this cycle.

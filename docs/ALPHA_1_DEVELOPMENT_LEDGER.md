# Alpha 1.0 — Development Ledger

Handoff between autonomous development sessions. Keep concise. Update after meaningful batches only.

## Current verified application baseline

| Field | Value |
|-------|--------|
| **Branch** | `main` |
| **Git tip (committed)** | `6238e7d` — Vault / Bell Warden prep clarity |
| **Working tree** | Uncommitted **Chapter One full playtest** (engine journey + NL friction fixes) |
| **CI** | Confirm GitHub for `6238e7d` separately; this batch focused-verified only |

## Completed player-visible capabilities (recent)

- Bandit moral, Market→Shrine ledger continuity, Vault prep clarity (committed through `6238e7d`)
- **This batch (uncommitted) — Full Chapter One playtest:**
  - Engine `resolve_action` journey: fresh cellar → chapter_one_complete (help+prep and refuse+skip-prep paths)
  - NL friction fixes: `present … to Caldus` routes as talk; `leave for <place>` is travel (not moral refuse)
  - Fresh cellar ScenePackage already exposes panel + corridor travel (verified, not broken)
  - Playwright Mini App: chapter-one-quest to vault_unlock; bandit ledger chip; Nib gold bargain

## Important incomplete / broken

- No single Playwright spec drives cellar → chapter_one_complete in the Mini App UI (boss is engine/pytest + flaky `bell-warden-ui`)
- Physical Telegram WebView / device: **NOT VERIFIED**
- Live Uncanny Dodge combat playtest still pending
- Bandit refuse still has no economy bite
- Chapter-one Mini App E2E is slow around Caldus journal waits (~2–3 min) — UX/timing smell, not a blocker for completion

## Highest-priority remaining work

1. Commit/push this playtest batch when approved
2. **Mini App UI continuity past vault_unlock** (or a thin Playwright path that finishes chapter_one_complete without claiming Telegram WebView)
3. Live Uncanny Dodge smoke / refuse economy only if playtest shows player pain

## Decisions not to repeat

- Do not reopen Vault prep clarity without a concrete defect
- Do not invent new boss bonuses to “sell” prep that already has mechanics
- Do not force every optional prep step
- Do not claim Telegram WebView playtest when only Playwright ran
- No commit/push/deploy without user request

## Last verification (Chapter One playtest — focused)

```text
pytest tests/test_chapter_one_full_playtest.py \
  tests/test_chapter_one_playtest_friction.py \
  tests/test_vault_warden_prep_clarity.py -q
→ 16 passed

pytest tests/test_locations.py tests/test_market_shrine_ledger_continuity.py \
  tests/test_bandit_moral_main_path.py tests/test_sprint38_engine_chapter_integration.py -q
→ related green

npm run test:e2e -- e2e/chapter-one-quest.spec.ts
→ PASS (vault_unlock only; ~167s)

npm run test:e2e -- e2e/bandit-ledger-payoff.spec.ts e2e/nib-ledger-bargain.spec.ts
→ PASS
```

Full backend suite not re-run this cycle. Bell Warden Mini App UI combat not re-run (known flaky; engine boss covered).

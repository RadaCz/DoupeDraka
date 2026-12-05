# Alpha 1.0 — Development Ledger

Handoff between autonomous development sessions. Keep concise. Update after meaningful batches only.

## Current verified application baseline

| Field | Value |
|-------|--------|
| **Branch** | `main` |
| **Git tip (committed)** | `270d041f175e5b224a076a57b21c1b042e8f7444` — Bandit moral clarity |
| **Shipped app feature commit** | `270d041` — Bandit moral + ledger return |
| **Working tree** | Uncommitted **Market → Shrine ledger continuity** |
| **CI** | Confirm GitHub for `270d041` separately; this batch verified with focused suites only |

## Completed player-visible capabilities (recent)

- DM-4.3.x continuity / negation / Uncanny applied damage
- Bandit Help/Refuse + labeled Market return (`270d041`)
- **This batch (uncommitted) — Market → Shrine ledger continuity:**
  - Nib bargain outcomes keep the ledger and name Caldus/Shrine as next step
  - Post-bargain (and skip-Nib when Caldus-ready) Market chip `market.take_ledger_to_shrine`
  - Exhausted Market guidance + description facts point at Caldus
  - Existing Caldus briefing / Nib invalid paths unchanged (ledger never silently consumed)

## Important incomplete / broken

- Refuse-bandit still has no NPC economy consequence beyond campaign fact
- Live Uncanny Dodge combat playtest still pending
- Darkvision / Destroy Undead deferred
- Physical Telegram WebView / billing smoke: **NOT VERIFIED**

## Highest-priority remaining work

1. Commit/push Market→Shrine continuity when approved
2. **Vault approach / Bell Warden prep clarity** (player understands Echo shard, prisoner, Caldus briefing payoffs before the pit) or live Uncanny smoke
3. End-to-end Chapter One player playtest

## Decisions not to repeat

- Do not consume the Shrine goods ledger on Nib bargain or Caldus briefing
- Do not hide Caldus next-step after Nib settles
- Do not remove travel chips to satisfy stale survey-only tests
- No commit/push/deploy without user request

## Last verification (Market→Shrine batch — focused)

```text
pytest tests/test_market_shrine_ledger_continuity.py \
  tests/test_nib_ledger_bargain.py \
  tests/test_bandit_evidence_payoff.py \
  tests/test_bandit_moral_main_path.py -q
→ 43 passed

git diff --check → clean
```

Full backend suite not re-run this cycle (proportionate verification; CI after push).

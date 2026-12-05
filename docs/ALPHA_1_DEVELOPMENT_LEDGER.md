# Alpha 1.0 — Development Ledger

Handoff between autonomous development sessions. Keep concise. Update after meaningful batches only.

## Current verified application baseline

| Field | Value |
|-------|--------|
| **Branch** | `main` |
| **Git tip (committed)** | `a5dcd0fd5cc9d882a568048803c19e2ab00c489d` — Market→Shrine ledger continuity |
| **Shipped app feature commit** | `a5dcd0f` |
| **Working tree** | Uncommitted **Vault / Bell Warden prep clarity** |
| **CI** | Confirm GitHub for `a5dcd0f` separately; this batch focused-verified only |

## Completed player-visible capabilities (recent)

- Bandit moral + Market→Shrine ledger continuity
- **This batch (uncommitted) — Vault approach / Bell Warden prep clarity:**
  - Existing mechanics unchanged (Caldus DC 11 once; Echo shard first-strike advantage; freed prisoner blocks round-1 reaction; abandon → hazard DC +2)
  - ScenePackage Vault/Pit facts + Pit risk/attack outcomes now name ready vs optional prep
  - Prisoner free/abandon and Caldus briefing prose state consequences; Vault exhausted guidance points at remaining optional prep
  - Prep remains skippable — no forced chips or invented combat bonuses

## Important incomplete / broken

- Live Uncanny Dodge combat playtest still pending
- Bandit refuse still has no economy bite
- Darkvision / Destroy Undead deferred
- Physical Telegram WebView / billing smoke: **NOT VERIFIED**
- Full Chapter One playtest still needed

## Highest-priority remaining work

1. Commit/push Vault prep clarity when approved
2. **End-to-end Chapter One playtest** (Telegram Mini App path) or live Uncanny smoke
3. Polish only where playtest finds real friction

## Decisions not to repeat

- Do not invent new boss bonuses to “sell” prep that already has mechanics
- Do not force every optional prep step
- Communicate consequences in ScenePackage/narrative when mechanics already exist
- No commit/push/deploy without user request

## Last verification (Vault prep clarity — focused)

```text
pytest tests/test_vault_warden_prep_clarity.py \
  tests/test_bandit_evidence_payoff.py \
  tests/test_ae2_relic_prisoner.py \
  tests/test_market_shrine_ledger_continuity.py -q
→ 42 passed

git diff --check → clean
```

Full backend suite not re-run this cycle.

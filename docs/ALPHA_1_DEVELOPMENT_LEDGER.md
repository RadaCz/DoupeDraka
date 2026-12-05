# Alpha 1.0 — Development Ledger

Handoff between autonomous development sessions. Keep concise. Update after meaningful batches only.

## Current verified application baseline

| Field | Value |
|-------|--------|
| **Branch** | `main` |
| **Git tip (committed)** | `8f0c79a092e223e4142456fc31a6413598e6c689` — DM-4.3.1 |
| **Shipped app feature commit** | `8f0c79a` — DM-4.3.1 |
| **Working tree** | Uncommitted **DM-4.3.2** (+ CI stale-test fix for crypt travel chips) |
| **CI** | Run [47495541773](https://github.com/RadaCz/DoupeDraka/actions/runs/47495541773) for `8f0c79a` **failed** — stale `test_crypt_claimed_only_survey` expected survey-only; DM-4.3.1 correctly also offers `travel.to_underground_river`. Fixed in working tree (test renamed/updated). Do not claim CI green until a new push passes. |

## Completed player-visible capabilities (recent)

- DM-4.1 / DM-4.2 / DM-4.3: waterway arc, stalker, exhausted-location continuity
- **DM-4.3.1 (committed `8f0c79a`):** Vault/Crypt/Shrine UI merge; keyword gate; Uncanny Dodge reaction window
- **DM-4.3.2 (this batch, uncommitted):**
  - Clause-aware keyword classification: same-family refuse+request → clarify; refusal-then-alternate → clarify; request-then-constraint → allow positive (handlers still block refused family)
  - Uncanny damage beats keep rolled total and record `damage.applied` (halved, round down); structured `uncanny_dodge` reaction beat; frontend chips show applied damage
  - Shield → Uncanny decline chain still applies damage once
  - Stale ScenePackage crypt assertion updated to expect survey + travel after relic claim

## Important incomplete / broken

- CI green for tip+DM-4.3.2 not yet proven on GitHub (failure on `8f0c79a` is understood and locally addressed)
- Bandit moral choice / main-path clarity still the next player-visible priority (not started)
- Uncanny live-combat playtest still pending
- Darkvision / Destroy Undead: deferred until Bandit path reviewed
- Physical Telegram WebView / billing smoke: **NOT VERIFIED**

## Highest-priority remaining work

1. Commit/push DM-4.3.2 when approved; confirm new CI SUCCESS
2. **Bandit moral choice and main-path clarity** — options, refusal, consequences, next objective
3. Live combat smoke of Shield / Uncanny windows

## Decisions not to repeat

- Do not reimplement DM-4.3 / DM-4.3.1
- Do not remove valid travel chips to satisfy stale survey-only assertions
- Do not “fix” same-family contradiction by expanding a global keyword exception list
- Uncanny remains reaction-on-hit only; structured beats must show applied damage
- No Darkvision / Destroy Undead before Bandit path review
- No commit/push/deploy without user request

## Last verification (DM-4.3.2 CI-fix batch)

```text
Focused ScenePackage + DM-4.3.x / intent / combat:
  113 passed

Full backend: pytest tests -q
  1348 passed, 2 skipped

Vitest combatResolution + chips-followup:
  12 passed

git diff --check → clean
```

GitHub CI for `8f0c79a` failed (stale crypt survey-only test). Local full backend suite is green with the updated assertion; remote CI green only after push of this batch.

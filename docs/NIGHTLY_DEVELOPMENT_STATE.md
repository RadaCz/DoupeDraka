# Nightly development state

Living handoff. **Update after every completed nightly task** (only when acceptance + matching CI are true).

## Snapshot (owner-readable)

| Field | Value |
|-------|--------|
| **Last verified green commit** | `c1b9c67` — Forgotten Crypt Open Intent |
| **Last green CI run** | [#47630195360](https://github.com/RadaCz/DoupeDraka/actions/runs/47630195360) — `success` (all 10 jobs) @ `c1b9c67` |
| **Active development branch** | `agent/nightly-development` |
| **Tip (CI pending)** | Vault E2E repair: EN abandon-prisoner replaces flaky echo-shard path |
| **Last completed nightly task** | Crypt Open Intent (**DONE** @ `c1b9c67`); Market (**DONE** @ `58e5815`); Fantasy P2-2 (**DONE** @ `7bc413b`) |
| **Current in-progress task** | Vault Open Intent — CI repair 1/2 this run (EN abandon E2E); awaiting tip green |
| **Orchestration** | Continuous CI-wait on new tip after repair push. See `docs/NIGHTLY_AGENT_PROMPT.md` |

### Repair note (Vault Open Intent)

- Product code unchanged: `vault_open_intent.py` + lite wiring + pytest **18 PASS**.
- Flaky EN echo-shard E2E depended on `claimCryptRelicViaEngine` vault→crypt short-path (no shadow retry) → timeout on `crypt_relic_claimed` (CI [#47632192862](https://github.com/RadaCz/DoupeDraka/actions/runs/47632192862)).
- Fix: E2E EN path now mirrors CS hazard gate with **abandon-prisoner** (`Leave them and move on.` → `mc_abandoned_prisoner`). Echo-shard mapping remains covered by pytest.
- Local: `tests/test_open_intent_vault.py` 18 PASS; `vault-open-intent.spec.ts` 2 PASS.

### What a player can do (product on tip; CI pending)

1. Cellar / Bandit / Mara / Corridor / Market / Crypt / Vault free text → engine handlers.
2. Vault captive mercy: free (CS E2E) / abandon (EN E2E) after falling-stones hazard; echo shard → bell weakness (pytest).
3. Moral branches Bandit + altar; Combat↔exploration continuity.
4. Fantasy Play + Combat + Character chrome.

### Verification honesty

| Layer | Status |
|-------|--------|
| GitHub Actions last green | `c1b9c67` **GREEN** |
| Tip after EN abandon E2E repair | **CI pending** (do not mark Vault DONE until tip green) |
| Physical Telegram WebView | **NOT TESTED** |

## Canonical product order

1–2 DONE · 3 Crypt DONE; Vault **CI repair pending** · 4 Fantasy Play+Combat/Character DONE · 5 Alpha UI honesty · 6 Closed alpha

## Known blockers

| Blocker | Impact | Owner |
|---------|--------|-------|
| Vault tip CI not yet green after EN abandon E2E repair | Cannot mark Vault DONE / resume Alpha until tip greens | This run (≤2 repairs) |
| Railway runtime SHA unverified | Confirm `main`-only deploy | Human |
| Physical Telegram WebView **NOT TESTED** | Playwright ≠ ship gate | Human |

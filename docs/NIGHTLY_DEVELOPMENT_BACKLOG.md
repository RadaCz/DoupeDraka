# Nightly development backlog

What to build next. The order itself is [`design/GDD.md`](../design/GDD.md). Live tip: [`NIGHTLY_DEVELOPMENT_STATE.md`](NIGHTLY_DEVELOPMENT_STATE.md).

## Now

The worn enchanted shortsword is still invisible when Reed asks Caldus about the vault. He already warns that the thief fled toward the Vault of Echoes, that the Bell Warden guards the pit, and that she needs experience before that fight. The same journal entry should end by naming the magic weapon on the shortsword. The route still opens the way it already does. The level gate does not move.

Proof: extend `frontend/e2e/rogue-spark-imbue.spec.ts`. One path. No new room. No second craft button.

## After that

The next scene she can enter once `vault_unlocked` is set, where the sword is still not part of the chapter. Do not lower the Warden’s tier to reach it. If an existing encounter blocks a level-2 rogue, report that blocker. Do not edit the tier.

## Not this line

- New locations or further Open Intent room modules
- Spell-catalog commits, Sanctuary, another SRD extract
- GEN-1, a second action engine, hybrid combat UI
- Five-green catalog craft, green-shard drops, spending the Echo shard
- Billing settlement 37.4, merge to `main`, production deploy
- Docs that restate the GDD

## Human gate (does not block the slice)

Android and iOS Telegram WebView, plus a Railway SHA that matches the intended `main`. Playwright is not that proof.

## Do not reopen without a regression

Cellar M1.3, Bandit Camp Phase 2, Mara Phase 3, Mara→River, combat↔exploration continuity, Corridor/Market/Crypt/Vault/River Open Intent, fantasy Play/Combat/Character chrome, Chapter One Stages A–C on `main`.

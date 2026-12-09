# Nightly development backlog

What to build next. The order itself is [`design/GDD.md`](../design/GDD.md). Live tip: [`NIGHTLY_DEVELOPMENT_STATE.md`](NIGHTLY_DEVELOPMENT_STATE.md).

## Now

Ch1 Mini App coding DoD largely closed (Echo-shard Warden advantage visible when spent — `echo-shard-warden-advantage.spec.ts`). After CI green on the tip:

1. **Natural L3 pacing** — story/encounter XP so a fresh UI journey reaches the Warden gate without repeating vault search; do **not** lower `vault_unlocked` or level ≥ 3.
2. **Open Intent honesty** — clarification/reject never mutate; valid CS/EN intents that already have resolvers must not fail only because wording differs from a chip.
3. **NPC continuity** — later scenes react to stored facts the player can notice (reuse `campaign_facts` / quest flags; no second memory engine).

Optional when owner commissions art: painted plates 2–9 per `LOCATION_ART_BRIEFS.md`.

## Not this line

- New locations or further Open Intent room modules
- Spell-catalog commits, Sanctuary, another SRD extract
- GEN-1, a second action engine, hybrid combat UI
- Five-green catalog craft, green-shard drops, spending the Echo shard as the only craft story
- Billing settlement 37.4, merge to `main`, production deploy
- Docs that restate the GDD / MASTER_PRODUCT_SPEC
- Re-skinning to `design/direction.md` parchment-light without owner decision

## Human gate (does not block the slice)

Android and iOS Telegram WebView, plus a Railway SHA that matches the intended `main`. Playwright is not that proof. WebView/Railway = invite/release gate, **not** the coding lead.

## Do not reopen without a regression

Cellar M1.3, Bandit Camp Phase 2, Mara Phase 3, Mara→River, combat↔exploration continuity, Corridor/Market/Crypt/Vault/River Open Intent, fantasy Play/Combat/Character chrome, Chapter One Stages A–C on `main`, Echo-shard optional advantage path.

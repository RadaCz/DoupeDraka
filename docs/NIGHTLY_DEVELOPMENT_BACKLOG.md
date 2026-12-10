# Nightly development backlog

What to build next. The order itself is [`design/GDD.md`](../design/GDD.md). Live tip: [`NIGHTLY_DEVELOPMENT_STATE.md`](NIGHTLY_DEVELOPMENT_STATE.md).

## Now

Ch1 Mini App coding DoD largely closed. Natural L3 without vault survey grind asserted. Post-chapter Caldus Warden-report free text (CS/EN) maps to the existing report resolver. Mara corridor echoes bandit mercy/refuse+IOU. Natural return-bell CS/EN binds. Market pilgrim favor / refuse-IOU / wash-coins natural CS/EN bind. CS **střep ozvěny** binds vault/river Echo spends. Natural CS/EN present-ledger (doklad) binds Caldus briefing. Mercy runner fence search + packing-slip press natural CS/EN bind. Natural CS/EN green-hand ask binds Caldus lore. Caldus recalls optional Echo vault-bell prep (`prep:vault:echo_shard_bell_weakness`). Natural CS/EN refuse-scrap pickup binds `bandit.search_refuse_scrap`. Natural take/claim Echo-shard wording binds `crypt.investigate_relic`. Natural wet-stones / kluzké balance wording binds `river.balance_chain`. Natural CS altar take/respect (Nechám obětinu / Vezmu zlato) binds shrine moral chips. Mara recalls optional Echo vault-bell prep (`prep:vault:echo_shard_bell_weakness`). Natural CS umyj/umyju wash-coins binds `market.wash_pilgrim_coins`. Natural CS bandit help/refuse (Pomohu/Dám lektvar/Ignoruji) binds wounded-runner chips. Natural press/donutím ledger wording binds `market.confront_ledger`. Natural weaken/vložit/oslabím Echo wording binds `vault.echo_shard_weakness`. Natural CS zajatec / EN cut-chains & chained-scribe wording binds vault free/abandon. Natural coffin/rakev wording binds `crypt.inspect_sarcophagus`. Natural účetní knihu / Dám doklad / brief-ledger wording binds `shrine.present_bandit_ledger`. Natural scrub/smyju/očistím wash wording binds `market.wash_pilgrim_coins`. Natural CS Vezmu/Beru milodar wording binds `market.claim_pilgrim_favor`. Caldus talk recalls washed pilgrim coins via existing `mc_altar_coins_washed` / campaign_facts. After CI green on the tip:

1. **Open Intent honesty** — remaining rooms/threads where valid CS/EN wording still fails only because it differs from a chip; clarification/reject never mutate.
2. **NPC continuity** — further later-scene reactions to stored facts the player can notice (reuse `campaign_facts` / quest flags; no second memory engine).
3. **Combat/resource clarity** on the existing spine when a player-visible gap appears.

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

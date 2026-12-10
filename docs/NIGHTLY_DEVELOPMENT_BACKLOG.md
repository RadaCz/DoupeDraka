# Nightly development backlog

What to build next. The order itself is [`design/GDD.md`](../design/GDD.md). Live tip: [`NIGHTLY_DEVELOPMENT_STATE.md`](NIGHTLY_DEVELOPMENT_STATE.md).

## Now

Ch1 Mini App coding DoD largely closed. Natural L3 without vault survey grind asserted. Post-chapter Caldus Warden-report free text (CS/EN) maps to the existing report resolver. Mara corridor echoes bandit mercy/refuse+IOU. Natural return-bell CS/EN binds. Market pilgrim favor / refuse-IOU / wash-coins natural CS/EN bind. CS **střep ozvěny** binds vault/river Echo spends. Natural CS/EN present-ledger (doklad) binds Caldus briefing. Mercy runner fence search + packing-slip press natural CS/EN bind. Natural CS/EN green-hand ask binds Caldus lore. Caldus recalls optional Echo vault-bell prep (`prep:vault:echo_shard_bell_weakness`). Natural CS/EN refuse-scrap pickup binds `bandit.search_refuse_scrap`. Natural take/claim Echo-shard wording binds `crypt.investigate_relic`. Natural wet-stones / kluzké balance wording binds `river.balance_chain`. Natural CS altar take/respect (Nechám obětinu / Vezmu zlato) binds shrine moral chips. Mara recalls optional Echo vault-bell prep (`prep:vault:echo_shard_bell_weakness`). Natural CS umyj/umyju wash-coins binds `market.wash_pilgrim_coins`. Natural CS bandit help/refuse (Pomohu/Dám lektvar/Ignoruji) binds wounded-runner chips. Natural press/donutím ledger wording binds `market.confront_ledger`. Natural weaken/vložit/oslabím Echo wording binds `vault.echo_shard_weakness`. Natural CS zajatec / EN cut-chains & chained-scribe wording binds vault free/abandon. Natural coffin/rakev wording binds `crypt.inspect_sarcophagus`. Natural účetní knihu / Dám doklad / brief-ledger wording binds `shrine.present_bandit_ledger`. Natural scrub/smyju/očistím wash wording binds `market.wash_pilgrim_coins`. Natural CS Vezmu/Beru milodar wording binds `market.claim_pilgrim_favor`. Caldus talk recalls washed pilgrim coins via existing `mc_altar_coins_washed` / campaign_facts. Claim pilgrim favor at Market changes Caldus talk + campaign_facts recall at the Shrine (`mc_altar_favor_claimed`). Free/abandon vault captive changes mid-chapter Corridor options + Mara talk (`corridor.follow_scribe_chalk` / `corridor.return_answering_chains`). Unspent altar respect/take changes Shrine/Corridor travel options toward Nib (`shrine.collect_pilgrim_favor` / `shrine.wash_pilgrim_heat` / `corridor.return_for_pilgrim_favor` / `corridor.return_to_wash_coins`). Unspent bandit mercy/refuse aftermath changes Shrine/Corridor travel options toward Nib runner-cache / packing-slip / IOU press (altar errands outrank on the same exit). Frontend keeps labeled aftermath Market chips visible under active bell-quest travel (quest-travel no longer stomps them). Owner reset: PLAYER EXPERIENCE FIRST; pause OI synonym churn; CI repair first when continuity tips are red.

1. **Cross-location continuity** — decisions that already set facts/flags but still lack later NPC/options/UI payoff on the existing map (reuse `campaign_facts` / quest state; no second memory engine). Prefer option changes over canned lines.
2. **Combat/resource clarity** on the existing spine when a player-visible gap appears.
3. **Open Intent honesty** — only when a wording hole blocks a concrete player whole (not synonym polish for its own sake).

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

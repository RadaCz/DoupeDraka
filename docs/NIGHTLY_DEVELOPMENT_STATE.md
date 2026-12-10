# Nightly development state

Live operational handoff. Vision, scope, and development order: [`design/GDD.md`](../design/GDD.md). This file records the branch tip and what is verified. It does not restate the GDD.

## Snapshot

| Field | Value |
|-------|--------|
| **Mode** | **Complete Player Experience**. Owner binding: begin→end friend journey (not isolated features). Human playtest + WebView parallel. No new rooms. |
| **Branch** | `agent/nightly-development` |
| **Branch tip** | `4dc6471` — CI **#745** green all **20** jobs on `4dc6471` ([workflow run](https://github.com/RadaCz/DoupeDraka/actions/runs/48616565954)). Structural **11**, **13–15** **DONE**; **12** **PARTIAL** (PG billing — § Produktová fronta **#4**). |
| **Design record** | [`design/GDD.md`](../design/GDD.md) — sole product bible; visual Fantasy-vs-direction.md remains owner decision. |
| **`main`** | `7a57620` merge of tip `03c0f93`. Owner merges — agent does not. No Railway deploy. |
| **Last verified green** | `4dc6471` — CI **#745** success (all **20** jobs including four regression shards, `docker-alembic`, `backend-postgres` `pytest -m "not slow"` + live HTTP). [Workflow run](https://github.com/RadaCz/DoupeDraka/actions/runs/48616565954). |
| **Local CPE evidence** | `fighter-dueling-finish.spec.ts` green after wounded Second Wind; spine engage settle is in the same tip. Full matrix not re-run. WebView not claimed. |
| **Next product work** | § **Produktová fronta (SRD-first)** — **#1 SRD krok 1** (map pin/katalog → [`ENGINE_EXTENSION_MAP.md`](ENGINE_EXTENSION_MAP.md) + test kotvy) is **ACTIVE lead**. Then **#2** SRD vertikální řezy po kategoriích → **#3** bandit slice (**`PAUSED`** until **#1** DONE; owner unpause) → **#4** Postgres billing **37.4** každý push → **#5** quality gate **16** → **#6** pokračování CPE (**A/B/C**, dříve **17–30**). Structural master **1–15** archiv **DONE** (**#745** / `4dc6471`; **12** **PARTIAL** PG billing — viz fronta **#4**). Docs ordering lineage: `4b54f55` → tato fronta (**2025-12-10** Rada). |
| **Alembic** | `v007` head (`ix_energy_transactions_ledger_ref` unique index aligned with model) |
| **WebView / Railway** | Physical Telegram WebView **NOT TESTED**. Railway runtime SHA **NOT VERIFIED**. Invite/release checks run in parallel; they do **not** halt product coding. |

## Release-candidate tip handoff

| Build | SHA | Role |
|-------|-----|------|
| Nightly coding tip | this commit | Class-shaped Bandit Camp steel + crypt proficient study; RC docs refreshed |
| Invite / Railway target | `main` @ `7a57620` | Friends play **only** after Railway runtime SHA matches + WebView PASS |
| Prior green nightly (altar chip) | `5c4b0bc` | CI #642 |

**Playtest script + WebView procedure:** [`CLOSED_ALPHA_PLAYTEST_NOTES.md`](CLOSED_ALPHA_PLAYTEST_NOTES.md) (focused questions + W1–W11). Friends blurb: [`FRIENDS_PLAYTEST_GUIDE.md`](FRIENDS_PLAYTEST_GUIDE.md). Device log: [`TELEGRAM_PHONE_QA.md`](TELEGRAM_PHONE_QA.md).

**Exact owner asks before invites:** (1) paste Railway runtime SHA, (2) Android + iOS W1–W11 results, (3) optional art commission for plates 2–9.

## Single-writer limit

Only one worker may edit or commit on `agent/nightly-development` at a time. Any other agent stops and reports. No parallel stream unless the owner asks.

## Operating locks

Standing rules live in [`AGENTS.md`](../AGENTS.md) and in the GDD CPE section: five gates per stage; recurrence check on the second same defect; owner gives ideas, the agent triages; scene → wiring → one test; do not idle for CI between slices; a red CI pauses only that slice (max two repairs).

Do not lower `vault_unlocked` or the Bell Warden level gate (tier 3 / level ≥ 3). Do not stage Sanctuary. Do not merge to `main`. Do not invent a new chapter / consequence / E2E framework — connect what exists.

## Session handoff (agent)

When ending a run, update the snapshot table above and append a dated block per [`docs/agent-skills/context-preservation.md`](agent-skills/context-preservation.md): decisions, open threads, CI runs burned (#721–#724 lineage), next actions. New agents start here + GDD step 0 — not prior chat.

## Nápady od uživatele

**Údržba:** Když owner v hovoru nebo relaci řekne nový produktový nápad, přidej ho sem jako novou číslovanou položku s krátkým popisem (datum volitelně). Tato sekce není fronta CI ani náhrada za § **Master queue** níže — ukládá nápady pro budoucí relace a hovory.

Tady jsou Radiny produktové nápady a explicitní pořadí práce, které nejsou jen jednorázová poznámka v chatu. Agent je čte při plánování řezů; priorita může předběhnout strukturální položky master fronty, pokud to owner výslovně řekne.

1. **Bandit — moral hook → NPC důsledky** — **`PAUSED`** until § **Produktová fronta** **#1** DONE (owner Rada **2025-12-10**).  
   **Model:** zraněný bandita = **morální háček** (scéna / koridor), **ne** samostatná NPC entita; důsledky jdou přes **`campaign_facts`** a **pojmenované NPC** (Mara, Caldus, Nib, …) — dialogue, ceny, recall, Scene Context — bez druhé paměťové vrstvy (reuse `app/campaign_facts.py`, chapter-one catalog, stávající resolvery). Evidence z relací: bandit/Mara/Caldus/Nib wiring ([20273d23](20273d23-0745-4725-8984-0ced7bb3e33b), [84074724](84074724-6175-48d5-9753-87ed42a8cf72)).  
   **Pořadí:** po **SRD #1** a před **#5** (quality gate **16**); produktová fronta **#3**. Gate-16 výjimka platí znovu jen když je bandit **aktivní lead** — **ne** označuje **16** DONE. Žádné nové bandit→NPC kódování do **#1** hotovo.

2. **SRD 5.1 jako herní základ (ne jen dokumentace)**  
   Owner mandát 2025-12-10: SRD = **mechanický základ**, ne jen JSON v repu. Inventář: § **SRD 5.1 začlenění** (evidence SRD audit [95f19ad9](95f19ad9-85fe-46a6-8a98-d37fc73c8279)). **Pořadí práce:** § **Produktová fronta (SRD-first)** — ne § Pořadí integrace (zkrácený odkaz). Implementace jen po scéně / existujícím resolveru.

## SRD 5.1 začlenění

**Účel:** SRD 5.1 je **edition label** Ruleset v1 (`RULESET_EDITION` v `app/engine/ruleset_v1.py`) a **datový pin** pro fakta; **herní pravda** zůstává v `app/engine/*`. Cíl integrace: přidávat SRD chování **vertikálně** tam, kde Chapter One (nebo dokázaná kampaňová reuse) potřebuje mechaniku — podle [`design/GDD.md`](../design/GDD.md) § SRD content map a **CONTRADICTIONS** (úmyslné odchylky neměnit bez owner rozhodnutí).

**Autorita (tři vrstvy):** viz [`docs/ENGINE_EXTENSION_MAP.md`](ENGINE_EXTENSION_MAP.md) — pin `data/srd/5e-bits-2014/` + `app/engine/srd_catalog.py` (metadata), `data/srd/srd51_*.json` (CI / slovník), engine moduly (efekty). Runtime **nesmí** načítat celý SRD PDF extract pro spell cast.

### Inventář (katalog vs implementace)

| Doména | Katalog / reference | Implementováno v engine (Chapter One relevantní) | Testovací kotvy |
|--------|---------------------|-----------------------------------------------------|-----------------|
| **Povolání** | Pin: 12 tříd (`5e-SRD-Classes.json`); `reference.py` `CLASS_SPECS` pro všechny třídy | **4/12 MVP hratelné:** Fighter, Rogue, Cleric, Wizard (`MVP_CLASSES`); features: Second Wind, Action Surge, Sneak Attack, Hide/Cunning, Channel, cantrips, … (`class_features.py`, `feature_resources.py`) | `test_srd_class_hit_dice.py`, `test_srd51_chapter_one.py` |
| **Kouzla** | Pin: **319** jmen; `srd51_spells.json` ≥300; tenký `app/engine/srd_spells.json` pro `/reference` | **35** efektů v `MODELED_SPELL_EFFECTS` (`spells.py`); fakta z pinu přes `srd_spell_facts`; **9** částečně modelovaných s `SPELL_UNMAPPED_RIDERS` | `test_srd_spell_consumer.py`, `test_srd_utility_cantrips.py`, `test_srd51_chapter_one.py` |
| **Schopnosti / rasy** | Pin rasy 9; subclass v Ruleset jen flavor | MVP rasy Human/Elf/Dwarf/Halfling — mix modeled + **deferred** traitů (`race_features.py`); ostatní rasy/povolání `mvp_playable: false` | `test_srd51_chapter_one.py` |
| **Monstra / encounter** | Pin: **334**; boss Bell Warden mimo SRD | **17** `MONSTERS` šablon (`encounters.py`); house XP/HP u bandit/shadow/Warden; `SRD_UNMAPPED_MONSTER_TRAITS` dokumentuje mezery | `test_srd_bandit_crossbow.py`, `test_srd_shadow_strength_drain.py`, `test_srd51_chapter_one.py` |
| **Dovednosti / DC** | `srd51_skills.json`; SRD ability scores | Chapter One skill challenges: stealth **DC 13**, social **14** (+alerted), house úpravy (`skill_challenges.py`); Open Intent mapuje na stejné resolvery | bandit / Phase 3A e2e + pytest skill path |
| **Stavy (conditions)** | Pin: **15** + engine riders (`ENGINE_CONDITION_IDS`); `srd51_conditions_damage.json` CI lock | `conditions.py` + `SRD_CONDITION_RULES` — část SRD klauzulí záměrně **unmapped** dokud scéna nepotřebuje | `test_srd_condition_attack_rules.py`, `test_srd_extract_gate.py` |
| **Vybavení** | Pin: **237** gear + **362** magic items | **15** zbraní, **5** armor definic + štít (`equipment.py`); ekonomické shardy oddělené od Echo | `test_srd51_chapter_one.py` (longsword damage), equipment pytest lineage |

**Počty (pin SHA `7a36b5c…`, lokální `python` na tipu):** modeled kouzla **35 / 319**; `Hunger of Hadar` v MODELED bez pin řádku (warlock — reference-only třída). Magic Weapon v kapitole = **craft imbue**, ne spell slot (GDD CONTRADICTIONS).

### Mezery (katalog ano → chování ne)

| Mezera | Typ | Poznámka |
|--------|-----|----------|
| ~284 pin kouzel bez `MODELED_SPELL_EFFECTS` | **Úmyslný subset** | Přidávat jen když scéna/Ch1 journey spell potřebuje — ne hromadný import |
| Detect Magic, Sanctuary, většina 1st-level utility | **GDD gap** | GDD: modelovat skutečný efekt nebo nechat catalog-only; Sanctuary mimo 15 pin conditions — nepřidávat bez kontraktu |
| `SPELL_UNMAPPED_RIDERS` (Acid Splash druhý cíl, Chill Touch heal block, …) | **Částečná mechanika** | Zavřít rider jen pokud bojová scéna rider používá |
| Racial deferred (Trance, Dwarven Combat Training, …) | **Backlog** | Ne blocker pro friend slice |
| 8 nepřít. povolání + subclass mechaniky | **Mimo MVP** | Reference API pouze |
| Pin equipment / magic items vs 15+5 engine defs | **Backlog** | Magic items ~**none** modeled; loot přes engine inventář, ne full SRD browse |
| Ekonomika / ceny questů | **House, ne SRD** | Quest odměny a shardy ≠ SRD equipment price list (`economy_balance.py` house pravidla) |
| 317 pin monsterů bez šablony | **Backlog** | Rozšířit `MONSTERS` až s novou lokací — zakázáno v Ch1 |
| `SRD_CONDITION_RULES` unmapped (exhaustion levels, prone crawl, …) | **Smíšené** | Mapovat při aplikaci stavu v encounter; ne big-bang effect graph |
| Monster resist/immunity/damage type on swings | **Gap u shadow atd.** | V `SRD_UNMAPPED_MONSTER_TRAITS` — vědomě zjednodušeno |

### CONTRADICTIONS (GDD) — neuzavírat jako „SRD gap“

Úmyslné odchylky: Rogue L1 bonus Hide, DC 12 stealth, Magic Weapon imbue, house XP, Echo shard, Lite memory, Warden level gate — plný seznam [`design/GDD.md`](../design/GDD.md) § CONTRADICTIONS. Bandit XP 70 vs SRD 25 je **house** (dokumentováno v `encounters.py`).

### Pořadí integrace (zkráceno — autoritativní fronta: § **Produktová fronta (SRD-first)**)

**Řídicí pořadí** (owner Rada **2025-12-10**, nástupce docs `4b54f55`): produktová fronta **#1–#6** níže. Tato podsekce zůstává jen jako **technické mantinely** při řezu:

- **Pin / slovník (udržba):** `test_srd_5ebits_pin.py`, `test_srd_extract_gate.py`, `test_srd_bible_gate.py` zelené; žádný PDF runtime loader.
- **Modeling pravidla:** spell = `MODELED_SPELL_EFFECTS` + meta + `srd_spell_facts`; condition on demand v `conditions.py`; monstra jen chapter spawn v `encounters.py`.
- **Po Ch1 / po CPE #30:** feats, full magic items, reference-only třídy — owner + nová lokace.

**Vazba na dokumentaci:** [`design/RULESET_v1.md`](../design/RULESET_v1.md) (MVP scope), [`docs/ENGINE_EXTENSION_MAP.md`](ENGINE_EXTENSION_MAP.md) (rozšiřitelnost bez druhého engine).

### Session handoff (2025-12-10, SRD plan — docs only)

**Rozhodnutí:** SRD inventář + mantinely v této sekci; **řazení práce** = § **Produktová fronta (SRD-first)**.  
**Open threads:** **#1** ACTIVE; **#3** bandit **PAUSED**; master **12** **PARTIAL**; **11**, **13–15** **DONE** #745; Detect Magic / Sanctuary per GDD.  
**Next actions:** Viz produktová fronta; při řezu aktualizovat tabulku Mezery.

## Produktová fronta (SRD-first)

**Účel:** Jedna **řazená produktová fronta** po structural archivu **1–15** (CI **#745** / `4dc6471`). Nahrazuje dřívější lead z § Pořadí integrace a přeřazuje **17–30** za gate **#5** (master **16**). SRD inventář (audit [95f19ad9](95f19ad9-85fe-46a6-8a98-d37fc73c8279)): **35/319** kouzel modeled, **17/334** monster šablon, **4/12** MVP povolání, magic items ~none, ekonomika questů ≠ SRD price list.

| # | Status | Proč + co (jedna věta) | Done when |
|---|--------|------------------------|-----------|
| **1** | **ACTIVE** | **SRD krok 1** — skeleton před mechanikou: mapovat pin/katalog → `app/engine/*` modul + [`ENGINE_EXTENSION_MAP.md`](ENGINE_EXTENSION_MAP.md) řádky + **test kotvy** pro Chapter One journey; žádný hromadný import. | Chybějící autorita v ENGINE_EXTENSION_MAP doplněna; každý Ch1-relevantní pin má pojmenovaný engine modul a ≥1 pytest kotvu; inventář tabulka výše aktualizovaná. |
| **2** | QUEUED | **SRD vertikální řezy po kategoriích** — spells / monsters / conditions / equipment, které Ch1 skutečně potřebuje, **vrstveně** (jeden resolver + jeden test na řez), ne bulk import pinu. | Každý řez uzavřený testem; `MODELED_SPELL_EFFECTS` / `MONSTERS` / conditions jen kde scéna vyžaduje; mezery tabulka snížená u dotčených řádků. |
| **3** | **PAUSED** | **Bandit slice** — první **entita s reálnou mechanikou** po SRD vrstvách: moral hook (zraněný bandita ≠ NPC) → **viditelné důsledky** u Mara/Caldus/Nib přes `campaign_facts` ([20273d23](20273d23-0745-4725-8984-0ced7bb3e33b), [84074724](84074724-6175-48d5-9753-87ed42a8cf72)); § **Nápady** item **1**. | Refuse/help/owed mění nabídky a recall u pojmenovaných NPC; playpass + continuity pytest; bez paralelní paměti. **Resume:** owner po **#1** DONE. |
| **4** | QUEUED | **12 billing Postgres** — dokázat settlement **37.4** v jobu `backend-postgres` **na každém push** (dokončit mezeru za master **12 PARTIAL** na #745). | `backend-postgres` workflow trvale obsahuje green billing 37.4 důkaz; owner uzavře **12** z PARTIAL → DONE nebo nechá PARTIAL jen historicky. |
| **5** | QUEUED | **16 quality gate** — podepsat § **Test & quality layers reference**; **blokuje** pokračování **#6** / dříve **17+** dokud není DONE. | Explicitní sign-off v STATE u tabulky quality layers; žádný friend/scene-first product commit mimo výjimku bandit **#3** jako lead. |
| **6** | QUEUED | **Pokračování CPE** — složit dřívější master **17–30** do podfronty **A / B / C** (north star **30** zachován). | Všechny řádky **A–C** DONE dle tabulek níže; item **30** = friends vertical slice accepted. |

### Pokračování po #5 — dříve master queue 17–30 (A / B / C)

**North star (dříve #30):** Rada předá Mini App přátelům a dokončí Chapter One na production WebView — scene-first Play, viditelné důsledky, Caldus coda; **release path** = Railway SHA = tested tip + WebView gate (owner merge `main`).

| Skupina | Dříve # | Témata |
|---------|---------|--------|
| **A — Definition & engine** | **17–22** | Friend player definition; assertion–intent audit; Continue/Map/Quests authority; scene-first build contract; reactive defeat + Caldus coda; boss-as-scene (Pit / Bell Warden). |
| **B — Scene & depth** | **23–26** | Scene-first Play UI (320–430); location plates minimum; EN critical paths; `service.py` modular split (owner scope). |
| **C — Release path** | **27–30** | Unguided human playtest (parallel po **21**); playtest → triage **21–23**; invite gate evidence; **friends vertical slice accepted** (owner). |

`queue-dod-contracts.json` a tabulka **Definition of Done — items 17–30** níže zůstávají **mapováním # → A/B/C**; agent bere pořadí z této fronty (**#1** lead), ne z čísel **17** jako dalšího kroku před **#5**.

## Master queue (single writer) — structural archive **1–15** + numbering pro DoD **16–30**

**North star:** stejný jako § **Produktová fronta** **#6** / dříve item **30** (friends Chapter One na WebView).

**Operating contract:** [`AGENTS.md`](../AGENTS.md) + [`docs/agent-skills/README.md`](agent-skills/README.md) (skills **1–15**, mirrored in [`.cursor/rules/`](../.cursor/rules/)). [`definition-of-done.md`](agent-skills/definition-of-done.md) — every row has **Done when**. [`stability-gate.md`](agent-skills/stability-gate.md) — **items 9+ do not start until item 7 is DONE** (exact-SHA green). While CI is red on tip, only **item 7** repairs (max **two** commits per failure class) plus **item 8** speedup if green.

**Product scope:** [`design/GDD.md`](../design/GDD.md), [`design/chapter-1-requirements.md`](../design/chapter-1-requirements.md). **No new rooms.** Item **27** (human playtest) may run in parallel with **23–26** once item **21** exists; must finish before item **28**. **Prerekvizita před 17:** [`docs/GAME_DESIGN_RECOMMENDATION.md`](GAME_DESIGN_RECOMMENDATION.md) (architektura pro friend slice — bez nové položky ve frontě).

| # | Status | One-line | Done when |
|---|--------|----------|-----------|
| **1** | **DONE** | Agent operating system (skills 1–15) | [`AGENTS.md`](../AGENTS.md) lists 15 contracts; [`docs/agent-skills/README.md`](agent-skills/README.md) index matches; [`.cursor/rules/`](../.cursor/rules/) mirror skills; skills **11–15** on tip (`dfd2e27`). |
| **2** | **DONE** | E2E harness validation + `e2e-dedicated` | `validate-e2e-harness.mjs` + `tests/test_e2e_harness_validation.py` green; dedicated specs run on **`e2e-dedicated`** not ignored smoke (`2803eed`+); `tests/test_e2e_brittle_selector_gate.py` enforces Overview resume helpers. |
| **3** | **DONE** | CI `e2e-deps` warm job | Workflow job **`e2e-deps`** caches npm/Python/Playwright validate step on every push (`7d77eba`). |
| **4** | **DONE** | Scene illustration pointer-events | `.play-scene-illustration` does not intercept clicks; `telegram-webview-resume` / `playtest-4-action-retry` use real retry clicks (`5e70f1f`, `58d1cde`). |
| **5** | **DONE** | Journal log visible on scene-first resume | `resumeAdventureAfterReload` sees `role=log` after reload/pending-turn; local `telegram-webview-resume.spec.ts` **3/3** on tip before push (`92199e4` — `AdventureScreen`, `play.css`, `sharedPlayUI`). |
| **6** | **DONE** | Brittle Overview resume gate | `tests/test_e2e_brittle_selector_gate.py` passes; specs route via `OVERVIEW_RESUME_*` / `resumeAdventureAfterReload` (`149a12f` lineage). |
| **7** | **DONE** | **CI truth — full workflow green on tip** | CI **#730** success on `84a502af5cd32e69d6201f7b0f06828c034e13dd` — all jobs green including `e2e (regression)` phase 50 `telegram-webview-resume`. |
| **8** | **DONE** | CI speedup (wall-clock) | CI **#735** on `ae6ca01`: matrix critical path **~405 s** (bottleneck `e2e (critical journeys)`); vs #730 **1022 s** / #721 **305 s** (§ below). |
| **9** | **DONE** | Structural CI — Mini App API on live server | CI **#735** `backend-postgres` with `DOUPE_LIVE_HTTP=1` + `tests/test_live_http_mini_app.py`. |
| **10** | **DONE** | Structural CI — expanded Postgres pytest | CI **#743** / `e5006ba`: `backend-postgres` → **`pytest -q -m "not slow"`** with `DOUPE_LIVE_HTTP=1`; contract `tests/test_backend_postgres_ci_contract.py`. |
| **11** | **DONE** | Structural CI — live HTTP integration | CI **#745** / `4dc6471`: **uvicorn** + **httpx** critical paths (auth, create, action + SSE until `event: complete`); live HTTP / SSE complete in PG job; SSE only (no WebSocket). |
| **12** | **PARTIAL** | Structural CI — billing on Postgres (37.4) | CI **#745** / `4dc6471`: billing **37.4** evidenced on that run ([workflow run](https://github.com/RadaCz/DoupeDraka/actions/runs/48616565954)); owner **2025-12-10:** považovat za **PARTIAL** dokud není prokázáno **na každém push** — dokončit přes § **Produktová fronta** **#4**. Položky **11**, **13–15** **DONE** na #745. |
| **13** | **DONE** | Structural CI — security & abuse hygiene | CI **#745** / `4dc6471`: dependency audit (allowlist) + live-HTTP rate-limit / Telegram init-data abuse tests green on tip. |
| **14** | **DONE** | E2E infrastructure consolidation | Shared `lib/` layers (`timeouts`, `labels`, `navigation`, `waits`, `pending-turn`, `mobile-layout`); `telegram-webview-resume` + `playtest-4-action-retry` use only shared helpers; README canonical section; brittle gate extended; mega-helpers re-export — no new parallel resume patterns (unchanged criteria — closed on tip lineage before **#745**). |
| **15** | **DONE** | Harness / journey closure | CI **#745** / `4dc6471`: regression + extended green on tip; nav matrix; Continue / Map / Quests nav integrity in ≥1 journey spec (`continue-map-quests` lineage). |
| **16** | QUEUED | Quality layers gate (docs) | = § **Produktová fronta** **#5**; after **#1–#4** a bandit **#3** per owner order; **no** **17+** / **#6 A–C** until **16** DONE. |
| **17** | QUEUED | Chapter One — friend player definition | STATE subsection: what a friend must experience (primary + alternate spine, captive/bandit, Bell Warden → Caldus, reload, scene-first, lite) vs E2E — GDD + chapter-one-requirements. |
| **18** | QUEUED | Assertion–intent audit | Critical e2e/pytest mapped to item **17**; ≥1 tightened contract per gap — no weakened gates. |
| **19** | QUEUED | Engine authority (Continue / Map / Quests) | Single engine-backed Continue/Map/Quests/Overview; duplicate frontend quest routing removed; pytest + one UI spec. |
| **20** | QUEUED | Scene-first UX build contract | Written ORIENT→STAKES→chips, quiet nav, Scene Context, resume criteria in STATE — feeds **21–24**. |
| **21** | QUEUED | Reactive defeat + Caldus coda | Journal/report reflects prep choices; pytest + ≥1 UI journal spec — not generic-only defeat. |
| **22** | QUEUED | Boss-as-scene (Pit / Bell Warden) | Engage, phases, victory on Play; ≥1 vertical proof spec per item **20**. |
| **23** | QUEUED | Scene-first Play UI | Illustration + situation + chips + composer; mobile 320–430 browser-verified. |
| **24** | QUEUED | Location plates (minimum) | Plates for item **17** friend path documented; 8/9 gap named if exempt. |
| **25** | QUEUED | English critical paths | EN + CS for Chapter One primary journey + Open Intent corridors; contract or smoke on EN creation. |
| **26** | QUEUED | `service.py` modular split | Engine unchanged; import graph + full backend pytest green on tip (owner-approved scope). |
| **27** | QUEUED | Unguided human playtest | 2–3 WebView sessions; `CLOSED_ALPHA_PLAYTEST_NOTES.md`; W1–W11 Android + iOS. |
| **28** | QUEUED | Playtest → queue triage | Amendments to items **21–23** only in STATE; owner sign-off before reopening item **23**. |
| **29** | QUEUED | Invite gate evidence | Railway runtime SHA = tested tip; WebView PASS; `FRIENDS_PLAYTEST_GUIDE.md` accurate. |
| **30** | QUEUED | **Friends vertical slice accepted** | Rada completes primary Chapter One on production WebView; release checklist complete (owner merges `main`). |

*(Items **27–29** = § **Produktová fronta** skupina **C**.)*

**Out of queue (by design):** WebSocket tests (SSE only); Telegram Bot inbound webhooks; load/soak until invite-scale abuse; billing **37.4** **code** bez owner schválení (structural důkaz = fronta **#4**).

Items **11–16** (structural CI / E2E / docs gates) keep queue-table **Done when** text only — no `queue-dod` contract row. **Items 17–30** = pokračování **#6 A–C**; use the contract below when **#5** DONE.

## Definition of Done — items 17–30 (mapuje § Produktová fronta **#6 A–C**)

**Gate:** aktivní až po § **Produktová fronta** **#5** (master **16**) DONE. Canonical machine registry: [`docs/queue-dod-contracts.json`](../queue-dod-contracts.json). Before a **product-path** commit for any of these items, post the contract in chat and run `python tools/agent_gates.py dod-stamp --items <id>…` (`clean-commit` enforces via `queue-dod-require`).

### Contract template

| Field | Required content |
|--------|------------------|
| **Done (one sentence)** | Single testable pass/fail statement |
| **Touch paths** | Globs that may change while doing the item |
| **CI gate** | Job name + pytest marker or Playwright suite that proves it |
| **Out of scope** | Explicit exclusions to prevent scope creep |

### Item contracts (17–30)

| # | Done (one testable sentence) | Touch paths (summary) | CI gate | Out of scope (summary) |
|---|------------------------------|------------------------|---------|-------------------------|
| **17** | Friend journey beats in STATE each map to a named E2E spec or a documented gap. | `docs/NIGHTLY_DEVELOPMENT_STATE.md`, `design/*` | n/a — owner review | New rooms; engine changes |
| **18** | Item-17 beats mapped to tests; ≥1 assertion tightened. | `tests/**`, `frontend/e2e/**`, STATE | `backend` + `e2e (critical journeys)` | Weaker assertions |
| **19** | Continue/Map/Quests/Overview engine-backed; duplicate FE routing gone; pytest + one e2e. | `app/engine/**`, `app/api.py`, `frontend/src/**` | `backend` + `e2e (journey spine)` | Ch2 map; parallel FE quest state |
| **20** | ORIENT→STAKES→chips + quiet nav + resume criteria in STATE for 21–24. | STATE, `design/GDD.md`, screenshots docs | n/a — STATE sign-off | Full UI code (item 23) |
| **21** | Caldus/journal reflects prep flags; pytest + UI spec anti-generic defeat. | `app/engine/**`, `frontend/src/**`, chapter tests | `backend` + journey e2e | Ch2 aftermath |
| **22** | Pit + Bell Warden boss scenes on Play; ≥1 Playwright proof each. | `app/engine/**`, `frontend/src/**`, `frontend/e2e/**` | `e2e (journey *)` | Combat rewrite; lower gates |
| **23** | Scene-first Play UI at 320–430 px with documented screenshot. | `frontend/src/**`, responsive e2e | `frontend` + `e2e (responsive layout)` | WebView in CI |
| **24** | Friend-path location plates inventoried or exempt in STATE. | `frontend/src/**`, `localization/**`, STATE | `frontend` build | Full art pass; new locations |
| **25** | EN critical Chapter One + Open Intent corridors with proof test. | `app/engine/**`, `localization/**`, `frontend/src/**`, tests/e2e | `backend` + `e2e (journey spine)` | Full-game EN |
| **26** | `service.py` split with unchanged behavior; pytest fast layer green. | `app/engine/service.py`, `app/engine/**` | `backend` `-m not slow` | Second engine |
| **27** | `CLOSED_ALPHA_PLAYTEST_NOTES.md` with 2–3 WebView sessions W1–W11. | playtest docs | Human — dated SHA | CI WebView automation |
| **28** | Playtest triage amends only items 21–23 in STATE with owner sign-off. | STATE | n/a | Reopen 23 without sign-off |
| **29** | Invite evidence: Railway SHA = green tip; WebView PASS; guide accurate. | `FRIENDS_PLAYTEST_GUIDE.md`, STATE | n/a | Agent deploy; merge main |
| **30** | Owner finishes Ch1 on prod WebView; checklist complete; owner merges `main`. | STATE | Owner acceptance | Agent merge; Ch2 |

### Test & quality layers reference (item 16 gate)

| Layer | Gap to close |
|--------|----------------|
| Assertion–intent | Tests prove player outcomes, not only flags/DOM |
| Reactive narration | Kill + coda reflect choices; not generic-only defeat |
| Player-feeling playtest | WebView humans → design, not only CI |
| Scene-first UI fidelity | 320–430 hierarchy, chips, quiet nav vs GDD |
| Content vs GDD delivery | Chapter One complete stage vs promised breadth |
| Mechanics↔XP↔narration | One engine truth in journal, facts, chips |
| Playable CI gate | Finishable journey + nav integrity, not typecheck alone |
| Ops (rate limits, billing, migrations) | Parity with `AGENTS.md` / invite gates; structural CI items **9–13** |
| E2E helper coherence | Single navigation/wait/resume model — item **14** |
| A11y / locale parity | EN+CS critical paths |
| Flake / env hygiene | Shared-cause on repeat failure classes |

*Call discussion Dec 2025: Bell Warden verification — in-fight prep branches meaningful; defeat moment generic; Caldus `_caldus_chapter_path_echoes` meaningful but flag-catalog; spine e2e shallow vs `test_chapter_one_aftermath.py`.*

### CI matrix wall-clock (item 8 — measured via `gh run view`)

Metric = **matrix critical path**: wall time from first `e2e (*)` job start to last `e2e (*)` job finish (parallel GHA matrix). Source: GitHub Actions job timestamps, not Playwright phase JSON.

| Run | `head_sha` | Matrix critical path | Bottleneck job | Total workflow |
|-----|------------|----------------------|----------------|--------------|
| **#721** (baseline) | `318cbe86…` | **305 s** (~5 m 05 s) | `e2e (critical)` | **308 s** (failed `frontend` + `regression`) |
| **#730** (pre-shard green) | `84a502af…` | **1022 s** (~17 m 02 s) | `e2e (regression)` | **1061 s** (~17 m 41 s) |
| **#735** (post-shard) | `ae6ca01…` | **405 s** (~6 m 45 s) | `e2e (critical journeys)` | **999 s** workflow (green) |

Harness validation after shard split: `node e2e/validate-e2e-harness.mjs` **0 errors** (local). Regression suite **47** phases (was **57** with journeys inline).

### Session handoff (2025-12-10, Priority Directive — bandit facts inventory)

**Gate:** Item **16** NOT DONE — product **17+** still blocked until **16** DONE. **GATE EXCEPTION (owner 2025-12-10, historical):** bandit-facts → NPC slice had waiver while lead; slice **`PAUSED`** until **SRD krok 1** (owner Rada **2025-12-10**, SRD skeleton first); dříve gate structural archiv — nyní **11**, **13–15** **DONE** / **12** **PARTIAL** on **#745**; waiver applies again when bandit resumes after **SRD krok 1**; do **not** mark **16** DONE or claim § Test & quality layers sign-off from bandit alone.  
**CI truth:** **#745** success on `4dc6471` (all **20** jobs). [Workflow run](https://github.com/RadaCz/DoupeDraka/actions/runs/48616565954). Items **11–15** **DONE** on that run.  
**Item 10–16 gaps (headlines):** **11** — **DONE** (#745); **12** — **PARTIAL** (#745 PG billing **37.4** — fronta **#4**); **13–15** — **DONE**; **16** — fronta **#5** after **#1–#4** / bandit **#3**.  
**Bandit slice gap (`PAUSED` — resume after **SRD krok 1**):** UI refuse→IOU→Nib hush largely in `bandit-moral-aftermath-ui-playpass.spec.ts`; missing **mechanical** Caldus/Mara consequence (refuse does not change potion price like help/owed); missing **paired** NPC recall negative among chapter NPCs (`_fact_relevant_to_npc` grants caldus/nib/mara same bandit facts); extend playpass + continuity pytest — **no** parallel memory store. Owner **2025-12-10:** keep **PAUSED** until **SRD krok 1** complete.  
**SRD plan:** § **SRD 5.1 začlenění** inventoried 2025-12-10; **krok 1** (mapování entit v enginu) = **active lead** before bandit and before **16**.  
**Next actions:** **SRD krok 1**; owner unpause bandit; item **16**; **no** bandit product slice until **SRD krok 1** DONE.

### Session handoff (2025-12-10, ci-as-truth #745 — queue 11–15)

**CI truth:** **#745** success on `4dc6471` — all **20** jobs ([run](https://github.com/RadaCz/DoupeDraka/actions/runs/48616565954)).  
**Queue:** **11**, **13–15** **DONE** #745; **12** **PARTIAL**; produktová fronta **#1–#6** (viz nový handoff). **16** = fronta **#5**.  
**Bandit (§ Nápady 1):** **`PAUSED`** until **SRD krok 1** complete (owner **2025-12-10** SRD-first reorder); **11–15** no longer gate bandit.  
**Next actions:** **SRD krok 1** (lead); bandit resume (owner); **16** sign-off; no bandit product coding until **SRD krok 1** DONE.

### Session handoff (2025-12-10, owner Rada — SRD skeleton first)

**Rozhodnutí:** Pořadí produktové práce: **SRD krok 1** → bandit (unpause owner) → item **16** → **17+** (blocked until **16** DONE). Master **11–15** **DONE** on **#745** / `4dc6471`.  
**Next actions:** Dokončit mapování SRD entit v enginu (krok 1); align ENGINE_EXTENSION_MAP + inventář tabulka; pak bandit; pak **16**.

### Session handoff (2025-12-10, owner Rada — Produktová fronta SRD-first)

**Rozhodnutí:** Nová § **Produktová fronta (SRD-first)** **#1–#6** nahrazuje lead z `4b54f55` a přeřazuje bandit za SRD vrstvy **#1–#2**. Master **12** = **PARTIAL** (PG billing 37.4 na #745, dokončit **#4**). **11**, **13–15** **DONE** na #745. Bandit = moral hook + `campaign_facts` + Mara/Caldus/Nib, ne bandit-NPC entita.  
**CI truth:** **#745** / `4dc6471` (local docs-only edit — CI not re-run this handoff).  
**Next actions:** **#1** SRD krok 1 (ACTIVE); **#2** řezy; unpause **#3**; **#4** billing PG; **#5** sign **16**; **#6** A→B→C.

## CI #719 classification (evidence) — brittle gate tip `149a12f`

- **Failing job:** e2e(regression) only — phase 12/57 `chapter-one-spine-ui.spec.ts`.
- **Symptom:** `UI combat: no legal enabled action` round 4 vs Bell Warden; combat deck all `off`, no `end_turn` in snapshot (fighter level 3, Warden 28/38 HP).
- **Cause:** `defeatBellWardenViaUiOnly` engaged via quest chip but **did not** call `settleFreshPlayerTurnAfterEngage` (Sprint 25 engage economy — chip/entry can spend action; UI must **End turn** before attack loop). Same class as `docs/SPRINT_P0_2_BELL_WARDEN_COMPLETE.md` item 2; not a regression from brittle Overview gate.
- **Not:** missing `shouldOfferEndTurn` product bug (extended/critical green on same SHA).
- **Repair:** export + call `settleFreshPlayerTurnAfterEngage` after engage; `endCombatTurnViaUiIfSpent` + resync before `no_btn` throw in `resolveOpenCombatViaUi`. Fighter playthrough also spends Second Wind once wounded in melee (40% gate never opened at the new max HP). Linux runner reads process argv so leftover uvicorn/vite on 8001/5174 are reaped.

## CI #640–642 classification (evidence) — altar/bandit Market-route tips

- **Tips:** `e22bdef` / `e6a528c` / `a6e2d4c` (altar + bandit labeled Market travel).
- **Failing job:** e2e(regression) only — `altar-moral-aftermath-ui-playpass.spec.ts` Respect branch.
- **Symptom:** after `shrine.altar_respect`, `[data-interaction-id="shrine.collect_pilgrim_favor"]` missing; a11y showed generic **Travel to The Goblin Market** while scene facts already recalled pilgrim charity / `mc_respected_altar`.
- **Cause:** `playActionChips` quest-travel promotion rewrote any chip sharing `travel to The Goblin Market` to `quest-travel-…` + generic label — including labeled aftermath routes. Backend scene package was correct (pytest green).
- **Not:** missing catalog chip, remint/token race, or assertion greenwash.
- **Repair:** keep labeled non-generic travel chips’ interaction_id + label; score them like quest-travel (this tip).

## CI #610 classification (evidence)

- **Tip:** `0ecad54` (return-bell aliases only — no combat UI product change).
- **Failing job:** e2e(visual) — `combat-paralyzed-screenshots.spec.ts` (`paralyzed combat UI 360px`).
- **Symptom:** combat deck showed full Attack/Cast actions; paralyzed status missing. Locale was CS (not a locale race).
- **Cause:** GET `page.route` conditions patch overwritten by narration-language settings PATCH → `updateCharacter` from DB without paralyzed. Same race class as #603 distance patch.
- **Not:** return-bell product regression; screenshot pixel drift.
- **Repair:** DB-persist `--condition paralyzed` via `grant-character-spells.py` (this tip).

## CI #603 classification (evidence)

- **Trees:** `03c0f93^{tree}` == `7a57620^{tree}` (`da32e936…`).
- **Failing job:** e2e(extended) only; all other #603 jobs green. Tip #602 extended green on same tree.
- **Failing phase/spec:** phase 2/6 — `combat-tiles-320.spec.ts` — `.combat-tactical-hint-deck` not found (5s).
- **Cause:** GET `page.route` out-of-reach patch overwritten by narration-language `settings` PATCH → `updateCharacter` with in-reach DB state → `buildTacticalCombatHint` returns null. Locale follow-up `addInitScript('cs')` after `mockTelegramWebApp` default EN is the same race class as paralyzed (#602 fix).
- **Not:** product combat regression, environment infrastructure, or assertion greenwash.
- **Repair:** DB-persist distance/movement (`grant-character-spells.py --distance-ft/--movement-ft`); CS via `mockTelegramWebApp(..., { locale: 'cs' })`; stage Playwright diagnostics outside gitignore for uploads (`3f4a09c`).

## Where the chapter stands

**Phase 1 Stages A–C (coded, closed):** one primary path in `frontend/e2e/rogue-spark-imbue.spec.ts` — create Rogue → gameplay craft → combat +1 → spine → free captive → Warden → `chapter_one_complete` → Caldus report → reload. Supporting specs (`chapter-one-complete-ui`, Alpha) stay.

**Phase 2 (shipped):** Fighter (`fighter-dueling-finish.spec.ts`), Cleric (`cleric-channel-finish.spec.ts`), Wizard (`wizard-cantrip-finish.spec.ts`) Vertical Finish on the Chapter One spine.

**Phase 3A (accepted):** Bandit Camp multi-approach free text → authoritative skill check → evidence → visible Caldus reaction → reload.

**Alternate Chapter One playthrough (accepted):** Second finishable spine vs primary refuse/free.

**Optional Echo vault prep (shipped `d934466`):** spend Echo on vault bells → first Warden attack advantage in structured beats/chips (`echo-shard-warden-advantage.spec.ts`). Primary paths leave shard unspent. **Caldus continuity (this tip):** spend writes `prep:vault:echo_shard_bell_weakness`; Caldus mid-chapter and post-report lines + shrine description facts recall it.

World expansion stays gated: no new rooms; no Market/Nib Phase 3B as the lead.

**Playtest (parallel):** 2–3 non-devs, unguided. Notes feed clarity/difficulty/fun fixes. WebView/Railway remain the invite gate.

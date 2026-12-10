# Nightly development state

Live operational handoff. Vision, scope, and development order: [`design/GDD.md`](../design/GDD.md). This file records the branch tip and what is verified. It does not restate the GDD.

## Snapshot

| Field | Value |
|-------|--------|
| **Mode** | **Complete Player Experience**. Owner binding: begin→end friend journey (not isolated features). Human playtest + WebView parallel. No new rooms. |
| **Branch** | `agent/nightly-development` |
| **Branch tip** | `4dc6471` — structural **11–15** **DONE** on CI **#745** green all **20** jobs on `4dc6471` ([workflow run](https://github.com/RadaCz/DoupeDraka/actions/runs/48616565954)). |
| **Design record** | [`design/GDD.md`](../design/GDD.md) — sole product bible; visual Fantasy-vs-direction.md remains owner decision. |
| **`main`** | `7a57620` merge of tip `03c0f93`. Owner merges — agent does not. No Railway deploy. |
| **Last verified green** | `4dc6471` — CI **#745** success (all **20** jobs including four regression shards, `docker-alembic`, `backend-postgres` `pytest -m "not slow"` + live HTTP). [Workflow run](https://github.com/RadaCz/DoupeDraka/actions/runs/48616565954). |
| **Local CPE evidence** | `fighter-dueling-finish.spec.ts` green after wounded Second Wind; spine engage settle is in the same tip. Full matrix not re-run. WebView not claimed. |
| **Next product work** | **Active lead:** § **SRD 5.1 začlenění** — **Pořadí integrace** **krok 1** (mapování SRD entit v enginu) — **NEJBLIŽŠÍ DALŠÍ KROK** before bandit and before item **16**. Master queue **11–15** **DONE** on CI **#745** / `4dc6471`. Then § **Nápady** item **1** (bandit facts → NPC consequences) — **`PAUSED`** until **SRD krok 1** complete (owner Rada **2025-12-10**); owner unpause after krok 1. Then item **16** (quality-layers docs gate), explicitly **after SRD krok 1** (bandit may run between krok 1 and **16** per owner order). Item **10** DONE on **#743** / `e5006ba`. **Historical:** item **16** waived for bandit slice only while it was lead — does **not** mark **16** DONE. No product **17+** until item **16** DONE. |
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

1. **Bandit-facts slice — EXISTING BANDIT FACTS → NPC CONSEQUENCES** — **`PAUSED`** (owner Rada **2025-12-10**)  
   Propojit už existující `campaign_facts` / bandit koridory (mercy, refuse, bounty, ledger, …) na **viditelné důsledky u NPC** — dialogue, nabídky, Scene Context / recall napříč Market, Nib, Caldus atd., bez nové paměťové architektury (reuse `app/campaign_facts.py`, chapter-one catalog, stávající resolvery).  
   **Historie pořadí:** dříve měl tento řez jít **před** master-queue položkami **11–15** (structural CI / E2E konsolidace). **Rozhodnutí z hovoru 2025-12-10 (dříve):** owner výslovně nařadil tuto prioritu; **gate 16** (quality-layers docs gate před produktem **17+**) je pro tento slice **waived** — bez čekání na podpis § Test & quality layers, pokud je slice aktivní lead.  
   **Aktuální stav (Rada 2025-12-10, přeřazení SRD-first):** **`PAUSED`** do dokončení § **SRD 5.1 začlenění** **krok 1** (mapování SRD entit v enginu) — **ne** jen master-queue **11–15** (ty **DONE** na CI **#745** / `4dc6471`). **Historická poznámka:** dříve bandit čekal na **11–15** DONE včetně **12** PG billing — owner **2025-12-10 (ci-as-truth #745)** označil **11–15** **DONE**; aktivní gate pro bandit je nyní **SRD krok 1**. Po **SRD krok 1** DONE obnovit implementaci (owner unpause); gate-16 výjimka platí znovu pro bandit slice jako aktivní lead, dokud owner nezmění pořadí — **ne** označuje **16** DONE. **Žádné** nové bandit→NPC product kódování, dokud **SRD krok 1** není hotový.

2. **SRD 5.1 jako herní základ (ne jen dokumentace)**  
   Owner mandát 2025-12-10: SRD má být **inspirace a mechanický základ**, ne pouze JSON v repu. Inventář a pořadí integrace: § **SRD 5.1 začlenění** níže. Implementace jen po scéně / existujícím resolveru — žádný paralelní action engine.

## SRD 5.1 začlenění

**Účel:** SRD 5.1 je **edition label** Ruleset v1 (`RULESET_EDITION` v `app/engine/ruleset_v1.py`) a **datový pin** pro fakta; **herní pravda** zůstává v `app/engine/*`. Cíl integrace: přidávat SRD chování **vertikálně** tam, kde Chapter One (nebo dokázaná kampaňová reuse) potřebuje mechaniku — podle [`design/GDD.md`](../design/GDD.md) § SRD content map a **CONTRADICTIONS** (úmyslné odchylky neměnit bez owner rozhodnutí).

**Autorita (tři vrstvy):** viz [`docs/ENGINE_EXTENSION_MAP.md`](ENGINE_EXTENSION_MAP.md) — pin `data/srd/5e-bits-2014/` + `app/engine/srd_catalog.py` (metadata), `data/srd/srd51_*.json` (CI / slovník), engine moduly (efekty). Runtime **nesmí** načítat celý SRD PDF extract pro spell cast.

### Inventář (katalog vs implementace)

| Doména | Katalog / reference | Implementováno v engine (Chapter One relevantní) | Testovací kotvy |
|--------|---------------------|-----------------------------------------------------|-----------------|
| **Povolání** | Pin: 12 tříd (`5e-SRD-Classes.json`); `reference.py` `CLASS_SPECS` pro všechny třídy | **MVP hratelné:** Fighter, Rogue, Cleric, Wizard (`MVP_CLASSES`); features: Second Wind, Action Surge, Sneak Attack, Hide/Cunning, Channel, cantrips, … (`class_features.py`, `feature_resources.py`) | `test_srd_class_hit_dice.py`, `test_srd51_chapter_one.py` |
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
| Pin equipment / magic items vs 15+5 engine defs | **Backlog** | Loot v Ch1 jde přes engine inventář, ne full SRD browse |
| 317 pin monsterů bez šablony | **Backlog** | Rozšířit `MONSTERS` až s novou lokací — zakázáno v Ch1 |
| `SRD_CONDITION_RULES` unmapped (exhaustion levels, prone crawl, …) | **Smíšené** | Mapovat při aplikaci stavu v encounter; ne big-bang effect graph |
| Monster resist/immunity/damage type on swings | **Gap u shadow atd.** | V `SRD_UNMAPPED_MONSTER_TRAITS` — vědomě zjednodušeno |

### CONTRADICTIONS (GDD) — neuzavírat jako „SRD gap“

Úmyslné odchylky: Rogue L1 bonus Hide, DC 12 stealth, Magic Weapon imbue, house XP, Echo shard, Lite memory, Warden level gate — plný seznam [`design/GDD.md`](../design/GDD.md) § CONTRADICTIONS. Bandit XP 70 vs SRD 25 je **house** (dokumentováno v `encounters.py`).

### Pořadí integrace (SRD fáze — **nenahrazuje** master frontu **16** / **17–30**; structural **11–15** **DONE** **#745** / `4dc6471`)

1. **Mapování SRD entit v enginu** — **NEJBLIŽŠÍ DALŠÍ KROK** (owner Rada **2025-12-10**, SRD jako skeleton před banditem a před item **16**). Explicitní mapa pin/katalog → `app/engine/*` modul + test kotva (rozšířit [`docs/ENGINE_EXTENSION_MAP.md`](ENGINE_EXTENSION_MAP.md) a řádky v tabulce Inventář výše tam, kde chybí autorita); žádný hromadný import — jen pojmenované entity pro Chapter One journey. Dokončit **před** obnovením banditu a **před** podpisem item **16**.
2. **Bandit slice dokončit** — § **Nápady** item **1** (campaign facts → NPC); **`PAUSED`** do **krok 1** hotový (owner **2025-12-10**); souvisí se sociálními DC a NPC recall, ne s hromadným SRD importem. Necommitovaná bandit práce na disku zůstává; resume až po **krok 1** (owner unpause).
3. **Item 16** — § **Test & quality layers reference** sign-off; **QUEUED** explicitně **po SRD krok 1** (a po banditu dle owner pořadí: krok 1 → bandit → **16**). Žádný produkt **17+** bez **16** DONE.
4. **Pin a slovník (udržba)** — `tests/test_srd_5ebits_pin.py`, `test_srd_extract_gate.py`, `test_srd_bible_gate.py` musí zůstat zelené při každém engine tokenu stavu/damage; žádný návrat k PDF runtime loaderu.
5. **Scene-first spell modeling** — pro každé nové jméno: `MODELED_SPELL_EFFECTS` + `SPELL_CASTING_META` + koncentrace/ekonomie podle pinu; vzor `test_srd_spell_consumer.py`; metadata vždy `srd_spell_facts`.
6. **Condition closure on demand** — když encounter aplikuje stav z pinu 15, doplnit predikát v `conditions.py` a snížit `unmapped` — ne přepis celé `SRD_CONDITION_RULES`.
7. **Chapter-spawned monsters only** — rozšířit šablony jen pro existující spawn (`encounters.py`); aktualizovat `SRD_UNMAPPED_MONSTER_TRAITS` místo skrytého zjednodušení.
8. **Queue 17–25 product slices** — SRD hloubka **uvnitř** friend journey / boss (**22**), scene-first (**23**), EN (**25**): např. Warden fáze, paralyzed/le spread, skill DC prezentace v UI — vždy jeden resolver + jeden test (**blokováno** do item **16** DONE).
9. **Detekce backlogu po Ch1** — feats (`srd51_feats.json`), full magic item katalog, reference-only třídy — až po item **30** / owner schválení nové lokace.

**Vazba na dokumentaci:** [`design/RULESET_v1.md`](../design/RULESET_v1.md) (MVP scope), [`docs/ENGINE_EXTENSION_MAP.md`](ENGINE_EXTENSION_MAP.md) (rozšiřitelnost bez druhého engine).

### Session handoff (2025-12-10, SRD plan — docs only)

**Rozhodnutí:** Owner požaduje SRD jako herní základ; tato sekce je **plán** (inventář + pořadí). Owner **2025-12-10 (SRD skeleton first):** **krok 1** mapování entit je **lead** před banditem a před item **16**.  
**Open threads:** Master **11–15** **DONE** on CI **#745** / `4dc6471`; **SRD krok 1** aktivní; Bandit→NPC **`PAUSED`** until **SRD krok 1** (ne 11–15); item **16** **QUEUED** after **SRD krok 1**; Detect Magic / Sanctuary per GDD Known gaps.  
**Next actions:** Dokončit **SRD krok 1** (entity map); owner unpause bandit; item **16** sign-off; SRD modeling ve vertikálních řezech dle pořadí výše; při každém spell/condition/monster řezu aktualizovat tabulku Mezery.

## Master queue (single writer)

**North star (item 30):** Rada can hand the Telegram Mini App to friends and finish Chapter One (primary path minimum) with scene-first Play, visible consequences, and Caldus coda — **release path** = Railway SHA matches tested tip + documented WebView gate (owner merge to `main`, not agent).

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
| **12** | **DONE** | Structural CI — billing on Postgres (37.4) | CI **#745** / `4dc6471`: billing settlement **37.4** proven in `backend-postgres` job on tip ([workflow run](https://github.com/RadaCz/DoupeDraka/actions/runs/48616565954)). |
| **13** | **DONE** | Structural CI — security & abuse hygiene | CI **#745** / `4dc6471`: dependency audit (allowlist) + live-HTTP rate-limit / Telegram init-data abuse tests green on tip. |
| **14** | **DONE** | E2E infrastructure consolidation | Shared `lib/` layers (`timeouts`, `labels`, `navigation`, `waits`, `pending-turn`, `mobile-layout`); `telegram-webview-resume` + `playtest-4-action-retry` use only shared helpers; README canonical section; brittle gate extended; mega-helpers re-export — no new parallel resume patterns (unchanged criteria — closed on tip lineage before **#745**). |
| **15** | **DONE** | Harness / journey closure | CI **#745** / `4dc6471`: regression + extended green on tip; nav matrix; Continue / Map / Quests nav integrity in ≥1 journey spec (`continue-map-quests` lineage). |
| **16** | QUEUED | Quality layers gate (docs) | § **Test & quality layers reference** below signed off; explicitně **po SRD 5.1 Pořadí integrace krok 1** (mapování entit v enginu); **no product coding** on items **17+** until **16** DONE. |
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

*(Items **27–29** are the former backward-plan tail: playtest → invite → acceptance.)*

**Out of queue (by design):** WebSocket tests (SSE only); Telegram Bot inbound webhooks; load/soak until invite-scale abuse; billing **37.4** code without owner approval (item **12** waits).

Items **11–16** (structural CI / E2E / docs gates) keep queue-table **Done when** text only — no `queue-dod` contract row. **Items 17–30** use the contract below.

## Definition of Done — items 17–30

Canonical machine registry: [`docs/queue-dod-contracts.json`](../queue-dod-contracts.json). Before a **product-path** commit for any of these items, post the contract in chat and run `python tools/agent_gates.py dod-stamp --items <id>…` (`clean-commit` enforces via `queue-dod-require`).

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

**Gate:** Item **16** NOT DONE — product **17+** still blocked until **16** DONE. **GATE EXCEPTION (owner 2025-12-10, historical):** bandit-facts → NPC slice had waiver while lead; slice **`PAUSED`** until **SRD krok 1** (owner Rada **2025-12-10**, SRD skeleton first); dříve gate **11–15** DONE — nyní **11–15** **DONE** on **#745**; waiver applies again when bandit resumes after **SRD krok 1**; do **not** mark **16** DONE or claim § Test & quality layers sign-off from bandit alone.  
**CI truth:** **#745** success on `4dc6471` (all **20** jobs). [Workflow run](https://github.com/RadaCz/DoupeDraka/actions/runs/48616565954). Items **11–15** **DONE** on that run.  
**Item 10–16 gaps (headlines):** **11** — **DONE** (#745 live HTTP / SSE `event: complete`); **12** — **DONE** (#745 Postgres billing **37.4**); **13** — **DONE** (dep audit + abuse); **14** — **DONE** (unchanged); **15** — **DONE** (regression+extended + continue-map-quests); **16** — sign off § Test & quality layers reference (**after SRD krok 1**).  
**Bandit slice gap (`PAUSED` — resume after **SRD krok 1**):** UI refuse→IOU→Nib hush largely in `bandit-moral-aftermath-ui-playpass.spec.ts`; missing **mechanical** Caldus/Mara consequence (refuse does not change potion price like help/owed); missing **paired** NPC recall negative among chapter NPCs (`_fact_relevant_to_npc` grants caldus/nib/mara same bandit facts); extend playpass + continuity pytest — **no** parallel memory store. Owner **2025-12-10:** keep **PAUSED** until **SRD krok 1** complete.  
**SRD plan:** § **SRD 5.1 začlenění** inventoried 2025-12-10; **krok 1** (mapování entit v enginu) = **active lead** before bandit and before **16**.  
**Next actions:** **SRD krok 1**; owner unpause bandit; item **16**; **no** bandit product slice until **SRD krok 1** DONE.

### Session handoff (2025-12-10, ci-as-truth #745 — queue 11–15)

**CI truth:** **#745** success on `4dc6471` — all **20** jobs ([run](https://github.com/RadaCz/DoupeDraka/actions/runs/48616565954)).  
**Queue:** **11–15** **DONE** (včetně **12** billing PG na #745). **16** **QUEUED** after **SRD Pořadí integrace krok 1**.  
**Bandit (§ Nápady 1):** **`PAUSED`** until **SRD krok 1** complete (owner **2025-12-10** SRD-first reorder); **11–15** no longer gate bandit.  
**Next actions:** **SRD krok 1** (lead); bandit resume (owner); **16** sign-off; no bandit product coding until **SRD krok 1** DONE.

### Session handoff (2025-12-10, owner Rada — SRD skeleton first)

**Rozhodnutí:** Pořadí produktové práce: **SRD krok 1** → bandit (unpause owner) → item **16** → **17+** (blocked until **16** DONE). Master **11–15** **DONE** on **#745** / `4dc6471`.  
**Next actions:** Dokončit mapování SRD entit v enginu (krok 1); align ENGINE_EXTENSION_MAP + inventář tabulka; pak bandit; pak **16**.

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

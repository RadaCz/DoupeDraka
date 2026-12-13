# Nightly development state

Live operational handoff. Vision, scope, and development order: [`design/GDD.md`](../design/GDD.md). This file records the branch tip and what is verified. It does not restate the GDD.

## Snapshot

| Field | Value |
|-------|--------|
| **Mode** | **Complete Player Experience**. Owner binding: begin→end friend journey (not isolated features). Human playtest + WebView parallel. No new rooms. |
| **Branch** | `agent/nightly-development` |
| **Branch tip** | `37a74ae` — `ci-fix-only: restore legacy quiet vault free without engine` (Guidance CI fix-forward po `6442b38`). |
| **Design record** | [`design/GDD.md`](../design/GDD.md) — sole product bible; visual Fantasy-vs-direction.md remains owner decision. |
| **`main`** | `7a57620` merge of tip `03c0f93`. Owner merges — agent does not. No Railway deploy. |
| **Last verified green** | `5b04ce5` — CI **#993** / `49072241963` **`success`** (pre-Guidance spine). **Pending:** `37a74ae` — CI **#996** / `49075264425` **`in_progress`** at poll (workflow CI on tip). Prior red: `6442b38` — **#994** / **#995** **`failure`**. |
| **Local CPE evidence** | **Natural L3 / no vault-search grind (2025-12-11):** `test_sprint15_story_progression.py` **30/30** exit **0**; `chapter-one-complete-ui.spec.ts` **1/1** via `run-tests.mjs` (**167s**, exit **0**); `vault_descent` phase **~1.5s** (re-enter travel, no survey loop). WebView not claimed. |
| **Next product work** | [`EXECUTION_SEQUENCE.md`](EXECUTION_SEQUENCE.md) § **4** — **0** Guidance CI green on tip → **1–3** player-first (combat feel → Telegram feed → explore d6); řádek **14** Bell Warden **odloženo**. Spawn: `.agent/coordinator-task-payload.json`. |
| **Alembic** | `v007` head (`ix_energy_transactions_ledger_ref` unique index aligned with model) |
| **WebView / Railway** | Physical Telegram WebView **NOT TESTED**. Railway runtime SHA **NOT VERIFIED**. Invite/release checks run in parallel; they do **not** halt product coding. |

### 2025-12-13 — Player-first queue rebalance (owner voice)

**Rozhodnutí:** Interim exekuce před řádkem **14** — skin/muscle (combat loop, feed pacing, explore d6) po zeleném Guidance CI; **HALT** nových backend/engine feature řezů po P0 zeleném, dokud interim **1–3** nejsou hotové.

**Co:** § **4** player-first binding; `.agent/coordinator-task-payload.json` + `coordinator-task-player-first.json`; buffer mirrors pod `.agent/docs-buffer/docs/`.

**CI (poll):** `37a74ae` — **#996** / `49075264425` **`in_progress`**; `6442b38` — **#994**/**#995** **`failure`**.

**Next:** Po **#996** **`success`** → spawn slice **1** combat loop tightness (`product-ui` only).

### 2025-12-12 — Ch1 monster resist on weapon hits (non-goal, docs only)

**Owner decision:** Chapter One does **not** promise full SRD monster resist/immune/vulnerable on **weapon** hits; typed damage only on **modeled spells** (e.g. Sacred Flame radiant vs shadow); shadow narrowed template + `SRD_UNMAPPED_MONSTER_TRAITS` policy. **No engine edits.**

**Shipped:** [`design/GDD.md`](../design/GDD.md) § Known gaps row; [`RULESET_AUTHORITY.md`](RULESET_AUTHORITY.md) § Ch1 monster resist non-goal.

**Verify (local):** `pytest tests/test_docs_invariants.py -q` exit **0**; `stability-gate` exit **0**.

**CI:** **#917** on `82da267` **cancelled** (superseded by tip fix). **#918** / [48982729283](https://github.com/RadaCz/DoupeDraka/actions/runs/48982729283) on `e3b0686` **`success`** (docs-only; `one-commit-per-push` **skipped**).

**Autoadvance:** expect exit **2** on `e3b0686` (no SRD row 5–9) unless matrix basis applies — not re-run this handoff.

### 2025-12-12 — §11 docs-rules loop standing (owner-approved)

**Shipped:** [`CI_AND_QUEUE_FOUNDATION.md`](CI_AND_QUEUE_FOUNDATION.md) § **11.0–11.1** (buffer-by-day, `docs-rules:` second-only, loop halt); [`AGENT_CONTRACT.md`](../AGENT_CONTRACT.md) §13 mirror; [`.cursor/rules/context-preservation.mdc`](../.cursor/rules/context-preservation.mdc) + [`documentation-coherence.mdc`](../.cursor/rules/documentation-coherence.mdc).

**Mechanism (audit):** spin from agent STATE handoffs + off-window docs pushes — **not** `ci_autoadvance`, **not** GHA bot.

**One-push replay:** **#913** (3 commits) still **fails** under §11; **#914** **passes** only with `harness-ci:` then `docs-rules:` (order fix), not docs-first.

**Verify (local):** `pytest tests/test_docs_invariants.py tests/test_one_push_policy.py tests/test_docs_flush_buffer.py -q`; `python tools/agent_gates.py cost-push`.

### 2025-12-12 — Fix D: one-push audit (#913 / #914) + slice → docs-rules discipline

**Context:** Ruleset Step 1/2 landed with multi-commit pushes — CI **#913** (`8b149eb`, **3** commits in push) and **#914** (`329ae52`, `docs-rules` before `harness-ci` pair). Matrix otherwise green on `329ae52`; failures are **`one-commit-per-push` only**.

**Shipped:** [`CI_AND_QUEUE_FOUNDATION.md`](CI_AND_QUEUE_FOUNDATION.md) § **3.1** — incident table, fix-forward rule, future pairing discipline (≤2 commits; slice then `docs-rules:`).

**Verify (local):** `pytest tests/test_docs_invariants.py tests/test_one_push_policy.py -q` exit **0**; `python tools/agent_gates.py one-push` exit **0** (one commit ahead).

**Next:** EXECUTION_SEQUENCE § **4** — řádek **14** Bell Warden + Second Wind.

### 2025-12-12 — Ruleset Step 2 (docs + CI gate, no engine edits)

**Shipped:** [`RULESET_STEP2_OWNER_DECISIONS.md`](RULESET_STEP2_OWNER_DECISIONS.md), [`RULESET_CONTRACT_MATRIX.md`](RULESET_CONTRACT_MATRIX.md), `tools/validate_ruleset_doc_sync.py`, `tests/test_ruleset_authority_contract.py`; `ci.yml` `contracts` job wire; [`RULESET_AUTHORITY.md`](RULESET_AUTHORITY.md) Step 2 closeout.

**Verify (local):** `python tools/validate_ruleset_doc_sync.py` exit **0**; `pytest tests/test_ruleset_authority_contract.py tests/test_docs_invariants.py -q` exit **0**.

**CI (harness tip):** **#914** / [48977210290](https://github.com/RadaCz/DoupeDraka/actions/runs/48977210290) on `329ae52` — **tip_full_matrix** (`backend` **success**); workflow **`failure`** (`one-commit-per-push`). **Docs tip:** **#915** / `48978062453` on `05ae18f` **`success`**.

**Closed:** Step 2 harness + STATE flush (`05ae18f`); Fix D docs on following commit.

**Next:** řádek **14** per EXECUTION_SEQUENCE.

### 2025-12-12 — EXECUTION_SEQUENCE row **13** backbone slice (`23a0af1`)

**Shipped:** MERGED **2** closeout — remainder `app/engine/service.py` modular split; monolith **559** LOC (budget ≤560 in `test_service_backbone_modules.py`).

**CI:** [48974942701](https://github.com/RadaCz/DoupeDraka/actions/runs/48974942701) **`success`** — workflow **#911**, `head_sha` `23a0af1f8b92765930042642e0e0c2f66f503cfa`, `backend` **success**. **DoD:** master **26** **DONE** (import graph + line budget + CI **#911**).

**CI (docs tip `4b2b277`):** workflow **#912** / [48975856316](https://github.com/RadaCz/DoupeDraka/actions/runs/48975856316) **`success`** — `head_sha` `4b2b277b8324723f3f4db4e039f1e3fb5a083bc0` (`gh_with_env` poll, **13** checks contracts-path); `ci_autoadvance_execution_sequence.py` exit **2** (no SRD row 5–9).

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

### 2025-12-12 — Ch1 scoped SRD closure (EXECUTION_SEQUENCE řádek 10)

**Shipped:** `chapter_one_srd_scoped_closure_ready()` + tranche layer alignment (classes/races/spell layer); hook graph FK extended (`srd51_spell_hooks.json`, P1 spine monsters, spellcasting MVP casters). Pytest `test_chapter_one_srd_scoped_closure_gate`.

**Verify (local):** `python tools/validate_srd_hook_graph.py` exit **0**; `pytest tests/test_chapter_one_srd_data.py tests/test_srd_hook_graph.py -q` exit **0**.

**Next:** § **4** → řádek **13** backbone closeout.

### 2025-12-12 — SRD tranche 10 docs closure (docs-rules)

**Shipped:** EXECUTION_SEQUENCE řádek **9** **HOTOVO** (`c1d9e04`); § **4** → řádek **10** Ch1 scoped closure; propagate NORTH_STAR, MERGED SRD stopa, ENGINE_EXTENSION_MAP, GLOSSARY.

**Verify (local):** `test_docs_invariants` + autoadvance/one-push bundle — see commit message.

**CI (`d11873a`):** Docs contracts **#26** / `48971845887` **`success`**; CI gate **#905** / `48971845811` — `changes` **success**, `contracts` **in_progress** at poll. `ci_autoadvance_execution_sequence.py --head-sha d11873a` → exit **2** (`CI not completed`, `in_progress`). **Autoadvance spawn:** none — řádky **5–9** SRD import **HOTOVO**; next execution head = řádek **10** Ch1 scoped closure (outside autoadvance tranche **5–9** table).

### 2025-12-12 — `10251d4` commit-class hygiene (documented, no rewrite)

**Finding:** `10251d4` message **docs-rules** but staged harness-ci paths (`ci.yml`, game-design contract pytest, `agent_gates`) — split across **`eefa3be`** (tools/data) + **`10251d4`** (tests/CI wire). Violates clean-commit class pairing; **not** reverted (no force-push). If tip CI **success**, treat as harmless lineage; if **failure** on contracts, repair per regression-response (max 2).

### 2025-12-12 — CI & queue rule foundation (docs-rules consolidation)

**Shipped:** [`CI_AND_QUEUE_FOUNDATION.md`](CI_AND_QUEUE_FOUNDATION.md) — single push → gate → verify → autoadvance → EXECUTION_SEQUENCE framework; AGENT_CONTRACT §20 + dedup pointers in cursor rules / agent-skills / NIGHTLY_AGENT_PROMPT.

**Deduplicated:** “docs-only = never autoadvance” mirror text; scattered one-push vs tranche-pair prose; CI chain split across verify workflow docs.

**Next:** SRD tranche **10** spells per EXECUTION_SEQUENCE § **4** (product); CI on consolidation tip pending after push.

### 2025-12-12 — CI verify same-workflow chain (`3b0babc`, ci-fix-only)

**Root cause:** `ci-verify.yml` + `ci-autoadvance.yml` `workflow_run` never fired on `agent/nightly-development` — GitHub requires the listener workflow on **default branch (`main`)**; gate green on `a3fecd8` (**48969309732**) had **no** verify run (404 on `ci-verify.yml` list); `ci_autoadvance` exit **2** / `unknown` conclusion.

**Shipped:** Heavy matrix merged into `.github/workflows/ci.yml` after `contracts` (`cancel-in-progress: false` preserved). `ci-verify.yml` → `workflow_dispatch` stub for future main merge. `agent_gates` + harness dual-end → `ci.yml`. Autoadvance listener → **CI gate** (full matrix).

**Verified locally:** contract pytest bundle **68/68** exit **0**; harness validate exit **0**. **Actions:** run **48969794715** — `backend`, `backend-postgres`, `e2e-deps`, … **in_progress** after `contracts` **success** (same workflow). Autoadvance `--head-sha 3b0babc` exit **2** `in_progress` (not `unknown`).

**Remaining:** `ci-autoadvance.yml` GHA validate still needs merge to `main` for `workflow_run`; coordinator/script path uses `gh run list --workflow=ci.yml` after full matrix **success**. **Do not start SRD tranche 8 combat** until tip CI **success** + autoadvance exit **0**.

### 2025-12-12 — EXECUTION_SEQUENCE §4 docs coherence (`fc7d495`, ci-fix-only)

**Shipped:** `test_docs_invariants` → § **4** *Aktuální krok* + tranche **5** head; MERGED § **Pak** → § **4**; tranche **4** Monsters **HOTOVO** across NORTH_STAR, GLOSSARY, ENGINE_EXTENSION_MAP, DOC_TRUTH_MAP.

**CI:** contracts `test_execution_sequence_head_matches_state_pointer` — local **45/45** exit **0**; tip CI pending after push.

**Next:** SRD tranche **5** classes product work per EXECUTION_SEQUENCE řádek **4** — not in this commit.

### 2025-12-12 — EXECUTION_SEQUENCE reorder (SRD before billing, docs-rules)

**Rozhodnutí:** SRD import tranches **4–10** (monsters → spells po dávkách) **před** **MERGED 6** Billing; tranche **4** Monsters = head; parallel **MERGED 2** po celý SRD blok.

**Shipped:** [`EXECUTION_SEQUENCE.md`](EXECUTION_SEQUENCE.md) § **5** lineární seznam **7–18**; propagate NORTH_STAR, MERGED SRD stopa, GLOSSARY tranche **2–10**, ENGINE_EXTENSION_MAP, DOC_TRUTH_MAP.

**Next:** Implement SRD tranche **4** (zatím docs-only reorder); billing po SRD bloku.

### 2025-12-12 — EXECUTION_SEQUENCE SOT (`2fef90d`, docs-rules; tip sync `52ffe6d`)

**Shipped:** [`EXECUTION_SEQUENCE.md`](EXECUTION_SEQUENCE.md) — lineární teď/pak; MERGED **1–10** index — superseded billing-first head rozhodnutím výše.

**Propagate:** NORTH_STAR, DOC_TRUTH_MAP, MERGED banner, GLOSSARY, AGENTS startup, `queue-auto-advance.mdc`.

### 2025-12-12 — tip CI verified green (`37fd54e`, docs-rules)

**CI:** Tip `37fd54e` — [48955127974](https://github.com/RadaCz/DoupeDraka/actions/runs/48955127974) **`success`** (`head_sha` `37fd54efa68c730fafc385b0a5ef6c1e7cfdaa27`, agent poll 2025-12-12). Superseded by concurrency: `8c4fcad` equipment STATE docs — [48954581983](https://github.com/RadaCz/DoupeDraka/actions/runs/48954581983) **`cancelled`**; interim docs tips `5909b79` — [48955026390](https://github.com/RadaCz/DoupeDraka/actions/runs/48955026390) **`cancelled`**.

**Shipped:** STATE **Last verified green** + snapshot CI row aligned to tip run (merged with concurrent docs-sync handoff).

**Next:** MERGED **6** Billing #4.

### 2025-12-12 — docs rebuild tip sync (`5909b79`, docs-rules)

**Shipped:** STATE snapshot — branch tip `5909b79` (was stale `2e7b7fc`); CI poll via `gh_with_env`.

**CI:** docs tip `5909b79` — [48955026390](https://github.com/RadaCz/DoupeDraka/actions/runs/48955026390) **`cancelled`** (superseded); equipment docs `8c4fcad` — [48954581983](https://github.com/RadaCz/DoupeDraka/actions/runs/48954581983) **`cancelled`** (concurrent docs pushes). Green later on `37fd54e` — see block above.

### 2025-12-12 — Documentation rebuild (`f1bcf16`, docs-rules)

**Shipped:** [`TERMINOLOGY_GLOSSARY.md`](TERMINOLOGY_GLOSSARY.md), [`NORTH_STAR.md`](NORTH_STAR.md); MERGED/STATE cross-refs — superseded billing-first head rozhodnutím 2025-12-12 SRD reorder (viz handoff výše).

**Verify:** docs-only — `clean-commit` exit **0**; push `f1bcf16` exit **0**.

**Next:** MERGED **6** Billing #4; parallel MERGED **2**.

### 2025-12-12 — SRD import tranche — equipment (engine-backend, post-`e1b1bcf` green)

**Shipped:** `extract_srd51_equipment_layer.py` → `data/srd/srd51_equipment_hooks.json` (237 pin rows, 73 PDF merges) + generated `tests/test_srd_equipment_layer.py`; `srd_equipment_facts` reads merged layer (fixes `studded_leather` → `studded-leather-armor` pin index).

**Verify (local exit 0):** `python -m pytest tests/test_srd_equipment_layer.py tests/test_srd_extract_gate.py tests/test_srd_generic_resolvers.py tests/test_srd51_chapter_one.py -q` — **37/37**.

**CI:** await conclusion on new tip after push — do not claim green without run # + `head_sha`.

### 2025-12-12 — P0 ci-fix-only SRD damage test regen (tip `e1b1bcf`, ci-fix-only)

**Shipped:** `e1b1bcf` — regenerate `tests/test_srd_damage_type_layer.py` from extract script; fixes import of nonexistent `chapter_one_player_facing_spell_damage_hooks`.

**CI:** [48953804827](https://github.com/RadaCz/DoupeDraka/actions/runs/48953804827) **`success`** on `e1b1bcf` (agent `gh_with_env` poll 2025-12-12, all jobs green). Prior: [48951202365](https://github.com/RadaCz/DoupeDraka/actions/runs/48951202365) `failure` on `0b76dd9` (SRD layer 2 damage merge).

**Next:** MERGED **6** Billing #4 per queue; tip CI green unblocks product slices on `e1b1bcf`.

### 2025-12-12 — Queue docs cleanup (tip `f6b5b88`, docs-rules)

**Rozhodnutí:** MERGED položka **5** **DONE**, **6** **QUEUED**; CPE skupiny **A/B/C** (master 17–30) oddělené od **machine/human acceptance**; tabulka MERGED **Item / Status / Blocks / Next**; `queue-dod-contracts.json` → `cpe_release_groups`.

**CI:** [48946768479](https://github.com/RadaCz/DoupeDraka/actions/runs/48946768479) `in_progress` on `f6b5b88` — neclaimovat green.

**Next:** MERGED **6** Billing #4; await CI conclusion on `f6b5b88`.

### 2025-12-12 — P0 harness + Vitest combat layout (`71e4e8b`, `5272f5a`)

**Shipped:** `CombatScreen.layout.test.tsx` — story chronicle **before** action deck (fixes CI **#845** frontend Vitest on `bbdc2b0`). `chapter-one-complete-ui-helpers` — `requireCombatClickState` + safe `combatDecisionLog` when snapshot missing.

**Verify (local exit 0):** `npm run test -- --run` — **108/108**; `npm run typecheck:e2e`; `node validate-e2e-harness.mjs` — **0** errors; API `GET /health` on **127.0.0.1:8001** — **200** (`dev-8001.db`).

**CI:** **#846** on `71e4e8b` **cancelled** (concurrent push); **#847** on `28f2c6b` pending e2e matrix.

**Next:** Await **#847** conclusion; then **item 6** Billing #4.

### 2025-12-12 — Assembly item 5 DONE (friend journey maraton, local)

**Verify (local exit 0):** `node e2e/run-tests.mjs --suite=critical` — **330s**, 5/5 phases; `node e2e/run-tests.mjs --suite=journeys` — **884s**, 10/10 shards (spine, cellar, market, finale, rogue/fighter/cleric/wizard, alternate path, echo shard). Tip **`bbdc2b0`** — žádná změna harnessu/assertů; A1.a Bell Chorus, A1.b stream merge, A1.c captive/cellar kryto ve `chapter-one-complete-ui` + spine shardech.

**Next:** MERGED item **6** — Billing #4.

### 2025-12-12 — SRD Ch1 item 4 DONE (closure gate)

**Shipped:** `chapter_one_srd_data` — P1 class feature entity catalog, P2 scene spell keys, `chapter_one_srd_item4_closure_ready()` + `test_chapter_one_srd_item4_closure_gate` (spell_library `effect_modeled` honesty).

**Verify (local exit 0):** `python -m pytest tests/test_chapter_one_srd_data.py tests/test_srd51_chapter_one.py tests/test_srd_ch1_four_holes.py -q` — **30/30**.

**Next:** MERGED item **5** — Assembly / friend journey E2E marathons.

### 2025-12-12 — P2 mobile layout item 3 DONE (`700556a` lineage)

**Shipped:** Scene-first 320–430 Ch1 — hide duplicate market/NPC panels + situation inline actions at ≤430px; combat chronicle above sticky deck; Goblin Market buy/sell chips exempt from composer cap; SOT [`frontend-layout-stacking.md`](frontend-layout-stacking.md).

**Verify (local exit 0):** `play-layout.spec.ts` **7/7** (~52s); `market-sell-ui.spec.ts` **1/1** (~17s); `gameActions.marketShop.test.ts` **7/7**; `sharedPlayUI.composer.test.tsx` **3/3**.

**Next:** MERGED item **4** — SRD Ch1 player-facing scope.

### 2025-12-11 — Owner priority reorder (queue docs)

**Rozhodnutí:** Kanonické pořadí = [`MERGED_WORK_QUEUE.md`](MERGED_WORK_QUEUE.md) **P0 → P1 → P2 → P3 → P4**. Assembly beat-rewrite batches **LANDED** `4cac1e7`…`eb8bcab`; **journey / full Assembly E2E resume BLOCKED** until P0 CI green + P1 backbone + P2 mobile layout + P3 Ch1 SRD scope. P0 themes: **fighter Second Wind** (`23429c1` harness landed — CI **#839** pending on tip; **#838** cancelled), wizard `defeatBellWardenViaUiOnly` loop, `log_offline_builtin` once per billing tier. **Cleric** Bell Warden UI loop — harness landed (`bfb89de`).

### 2025-12-11 — CI verify #838 cancelled; #839 on tip (`24d2886`, docs-rules)

**CI:** **#838** (`23429c1`, run [48884510444](https://github.com/RadaCz/DoupeDraka/actions/runs/48884510444)) — **cancelled** (concurrent push); failed jobs: none (run-wide cancel). `e2e (${{ matrix.label }})` matrix — **cancelled** before fighter journey shard finished; **no** CI pass/fail for `fighter-dueling-finish` on #838. **#839** on `24d2886` — **in_progress** ([48884685228](https://github.com/RadaCz/DoupeDraka/actions/runs/48884685228)); e2e shards pending.

**Next actions:** Await **#839** conclusion; remaining P0 unchanged.

### 2025-12-11 — P0 fighter Second Wind harness (`23429c1`, harness-ci)

**Rozhodnutí:** Bell Warden UI loop orders **Fighter Second Wind** before potion clicks so `friend-player-journey-beats.json` `fighter-dueling-finish` beat sees Second Wind spent in combat journal.

**Verify (local only):** `node e2e/run-tests.mjs --project=e2e-dedicated e2e/fighter-dueling-finish.spec.ts` exit **0** (~59.5s).

**CI:** **#838** on `23429c1` — **cancelled** (see verify block above); fighter shard CI outcome pending **#839**.

**Next actions:** Await **#839**; remaining P0 (wizard cellar Warden loop, narrator `log_offline_builtin` dedupe).

### 2025-12-11 — P0 cleric Bell Warden harness (harness-ci)

**Rozhodnutí:** `completeBellWardenBossViaUI` routes cleric through `data-combat-action-id` spells (Bless, Sacred Flame / Guiding Bolt / Inflict Wounds, heal slots when critical) — no Turn Undead on immune Warden; mirrors wizard pattern from `061eb3d`.

**Verify (local only):** `node e2e/run-tests.mjs --project=e2e-dedicated e2e/cleric-channel-finish.spec.ts` exit **0** (112s).

**Next actions:** Remaining P0 (wizard cellar, narrator dedupe); superseded for fighter loop by `23429c1` block above.

**Supersedes:** owner halt “E2E stopped” — P0 actively permits targeted `ci-fix-only` / harness repair; marathon journey runs remain gated at **P4**.

### 2025-12-11 — P2 mobile layout queue insert (docs)

**Rozhodnutí:** [`MERGED_WORK_QUEUE.md`](MERGED_WORK_QUEUE.md) — nová **P2** (layout 320–430px, evidence `7c47b66`, SOT `frontend-layout-stacking.md`); bývalá **P2** SRD → **P3**; **P4** blocked until P0–P3.

**Next actions:** Uzavřít **P0** CI; pak **P1** plan + **P2** layout řezy na Ch1 shop/shrine/combat.

### 2025-12-11 — Owner halt: E2E stopped; SRD-B closed; push gate *(historical — superseded by priority reorder above)*

**Rozhodnutí:** **STOP** all Playwright (vč. `alpha-chapter-ui-stage-cellar`); **no Assembly 1** until owner approves push of local commit batch. SRD-B docs-only inventář sync **complete** (ENGINE_EXTENSION_MAP + STATE § SRD + fronta **#1** DONE).

**Local tip (unpushed):** `1bcbf74` queue pivot → `46a477b` ARCH-1.2 → `f7b3dce` SRD-B → `a162508` harness (**omit harness from push** unless owner explicitly wants Assembly).

**E2E (local, pre-halt):** `chapter-one-spine-ui.spec.ts` **1/1** exit **0** (~62s); `alpha-chapter-ui-stage-cellar` **interrupted** (wizard/Bell Warden test in progress) — **not claimed pass/fail**.

### 2025-12-11 — SRD-A land + merged queue (`eede4db`)

**Shipped:** `engine-backend(srd)` — authoritative pinned facts for spell effects, monster traits/positioning, class hit die, equipment finesse; `tests/test_srd_*` + chapter-one SRD pytest **44/44** local exit **0**.

**Queue:** [`MERGED_WORK_QUEUE.md`](MERGED_WORK_QUEUE.md) — pivot SRD-first; Assembly 1 re-queued after ARCH-1.1.

**CI:** pending on `eede4db` (not claimed green).

**Next:** ARCH-1.1 journal authority (`journal-authority-contract.md` + client merge).

### 2025-12-11 — natural L3 / no vault-search grind verify (`aad4ce9`, docs only)

**Verdict:** Přírodní cesta **stačí** — žádná úprava `chapter_one_progression.py` ani resolverů. Třída problému: historický **E2E mask** (`ensureLevelAtLeast`) už není v primárním `chapter-one-complete-ui` cold path; `completeVaultDescentViaUi` **zakazuje** survey-grind a failne, pokud descent story XP nedá L3. `search the vault` v helperech = **jednorázový hazard + captive** (ne XP smyčka).

**Story XP budget (idempotentní, `chapter_one_progression.py` + `quests.py`):**

| Událost | XP | Klíč / podmínka |
|---------|-----|----------------|
| Vrácení zvonu (Caldus) | 30 | `return_bell` |
| Odhalení trasy do vaultu | 50 | `story_xp_vault_route_awarded` |
| Důkaz banditů (stealth/talk/fight) | 50 | `bandit_shrine_evidence` + `story_xp_bandit_evidence_awarded` |
| První sestup (kobold kill + story) | ~35 + **85** | combat + `vault_first_descent_story_awarded` |
| Volitelně krypt | +10 | `crypt_relic_claimed` |

Minimální bell → vault cesta bez evidence: **30+50+35+85 ≈ 200** → **L3** (`test_xp_budget_without_bandit_evidence_still_reaches_l3`). `chapter-one-complete-ui` bere i evidence (+50).

**Local gates (exit 0):** `python -m pytest tests/test_sprint15_story_progression.py tests/test_sprint23_skill_challenges.py::test_stealth_evidence_story_path_reaches_level_three_without_survey -q`; `node frontend/e2e/run-tests.mjs e2e/chapter-one-complete-ui.spec.ts`.

**CI:** owner **#796** green on `aad4ce9`; agent `gh` bez auth — neověřeno duplicitně.

**Next:** master **22** až po owner queue — tento řez **ne** měnil produkt.

### 2025-12-11 — complete-ui captive + defeat echo (merged in tip lineage)

**Shipped (prior commits):** `freeVaultCaptiveViaUi`; `BELL_WARDEN_DEFEAT_JOURNAL_ECHO`; journal captive coda. Superseded snapshot: was `62e6e61` pending — tip is **`aad4ce9` / #796**.

## Nápady od uživatele

**Údržba:** Když owner v hovoru nebo relaci řekne nový produktový nápad, přidej ho sem jako novou číslovanou položku s krátkým popisem (datum volitelně). Tato sekce není fronta CI ani náhrada za § **Master queue** níže — ukládá nápady pro budoucí relace a hovory.

Tady jsou Radiny produktové nápady a explicitní pořadí práce, které nejsou jen jednorázová poznámka v chatu. Agent je čte při plánování řezů; priorita může předběhnout strukturální položky master fronty, pokud to owner výslovně řekne.

1. **Bandit — moral hook → NPC důsledky** — **`DONE`** (fronta **#3**, owner unpause **`2025-12-10`**).  
   **Model:** zraněný bandita = **morální háček** (scéna / koridor), **ne** samostatná NPC entita; důsledky jdou přes **`campaign_facts`** a **pojmenované NPC** (Mara, Caldus, Nib, …) — dialogue, ceny, recall, Scene Context — bez druhé paměťové vrstvy (reuse `app/campaign_facts.py`, chapter-one catalog, stávající resolvery). Evidence z relací: bandit/Mara/Caldus/Nib wiring ([20273d23](20273d23-0745-4725-8984-0ced7bb3e33b), [84074724](84074724-6175-48d5-9753-87ed42a8cf72)).  
   **Důkaz:** `a01151f` refuse heat + NPC-scoped recall; pytest **36** (bandit kotvy); e2e-dedicated **3/3** `bandit-moral-aftermath-ui-playpass` (local). CI na tip pending.

2. **SRD 5.1 jako herní základ (ne jen dokumentace)**  
   Owner mandát 2025-12-10: SRD = **mechanický základ**, ne jen JSON v repu. Inventář: § **SRD 5.1 začlenění** (evidence SRD audit [95f19ad9](95f19ad9-85fe-46a6-8a98-d37fc73c8279)). **Pořadí práce:** § **Produktová fronta (SRD-first)** — ne § Pořadí integrace (zkrácený odkaz). Implementace jen po scéně / existujícím resolveru.

## SRD 5.1 začlenění

**Účel:** SRD 5.1 je **edition label** Ruleset v1 (`RULESET_EDITION` v `app/engine/ruleset_v1.py`) a **datový pin** pro fakta; **herní pravda** zůstává v `app/engine/*`. Cíl integrace: přidávat SRD chování **vertikálně** tam, kde Chapter One (nebo dokázaná kampaňová reuse) potřebuje mechaniku — podle [`design/GDD.md`](../design/GDD.md) § SRD content map a **CONTRADICTIONS** (úmyslné odchylky neměnit bez owner rozhodnutí).

**Autorita (tři vrstvy):** viz [`docs/ENGINE_EXTENSION_MAP.md`](ENGINE_EXTENSION_MAP.md) — pin `data/srd/5e-bits-2014/` + `app/engine/srd_catalog.py` (metadata), `data/srd/srd51_*.json` (CI / slovník), engine moduly (efekty). Runtime **nesmí** načítat celý SRD PDF extract pro spell cast.

### Inventář (katalog vs implementace)

| Doména | Katalog / reference | Implementováno v engine (Chapter One relevantní) | Testovací kotvy |
|--------|---------------------|-----------------------------------------------------|-----------------|
| **Povolání** | Pin: 12 tříd (`5e-SRD-Classes.json`); `srd_class_facts.py` save prof + hit die vs pin | **4/12 MVP hratelné:** Fighter, Rogue, Cleric, Wizard (`MVP_CLASSES`); features: Second Wind, Action Surge, Sneak Attack, Hide/Cunning, Channel, cantrips, … (`class_features.py`, `feature_resources.py`) | `test_srd_generic_resolvers.py`, `test_srd_class_hit_dice.py`, `test_srd51_chapter_one.py` |
| **Kouzla** | Pin: **319** jmen; `srd51_spells.json` ≥300; `srd_spell_effects.py` coverage gate (`eede4db`) | **35** efektů v `MODELED_SPELL_EFFECTS` (`spells.py`); meta přes `srd_catalog.srd_spell_facts`; **9** částečně modelovaných s `SPELL_UNMAPPED_RIDERS` | `test_srd_spell_effects.py`, `test_srd_spell_consumer.py`, `test_srd51_chapter_one.py` |
| **Schopnosti / rasy** | Pin rasy 9; `srd_race_facts.py` (speed / pin coverage) | MVP rasy Human/Elf/Dwarf/Halfling — mix modeled + **deferred** traitů (`race_features.py`); ostatní rasy/povolání `mvp_playable: false` | `test_srd_generic_resolvers.py`, `test_srd51_chapter_one.py` |
| **Monstra / encounter** | Pin: **334**; `srd_monster_traits.py` + `srd_bandit_attacks.json`; boss Bell Warden mimo SRD | **17** `MONSTERS` šablon (`encounters.py`); pin ranged/melee supplements; house XP/HP; `SRD_UNMAPPED_MONSTER_TRAITS` | `test_srd_generic_resolvers.py`, `test_srd_bandit_crossbow.py`, `test_srd_shadow_strength_drain.py` |
| **Dovednosti / DC** | `srd51_skills.json`; SRD ability scores | Chapter One skill challenges: stealth **DC 13**, social **14** (+alerted), house úpravy (`skill_challenges.py`); Open Intent mapuje na stejné resolvery | bandit / Phase 3A e2e + pytest skill path |
| **Stavy (conditions)** | Pin: **15** + `srd_condition_facts.py` gate vs `SRD_CONDITION_RULES`; `srd51_conditions_damage.json` CI lock | `conditions.py` + `SRD_CONDITION_RULES` — část SRD klauzulí záměrně **unmapped** dokud scéna nepotřebuje | `test_srd_generic_resolvers.py`, `test_srd_condition_attack_rules.py`, `test_srd_extract_gate.py` |
| **Vybavení** | Pin: **237** gear + **362** magic items; `srd_equipment_facts.py` finesse/damage dice | **15** zbraní, **5** armor definic + štít (`equipment.py`); ekonomické shardy oddělené od Echo | `test_srd_generic_resolvers.py`, `test_srd51_chapter_one.py` (longsword damage) |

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

### Session handoff (2025-12-10, fronta + acceptance sync)

**Rozhodnutí:** § **Acceptance vrstvy (Chapter One)** + poznámka validace bez přátel zůstávají autoritativní (`6207f6c`); produktová fronta **#1–#6** beze změny pořadí; **#3** bandit **PAUSED**. P0 data vrstva: bandit DC/evidence/economy/moral **keys** v `chapter_one_srd_data.py` (`453f776`).  
**Open threads:** **#1** — P0 extension-map entity registry + shop/moral catalog wiring pushed; zbývá uzavření #1 kotvy vs tabulka řádků P1; CI na tip+ pending.  
**Next actions:** SRD P0 class feature + spell cast keys (engine-backend only); ne bandit WIP ani e2e.

### Session handoff (2025-12-10, snapshot — docs only)

**Rozhodnutí:** Owner-approved docs-only push; **žádný** engine/e2e commit v tomto kroku.  
**Open threads:** **#1** ACTIVE; **#3** bandit **PAUSED** (owner resume po **#1**). **Necommitovaný WIP** v working tree (~203 řádků): `campaign_facts.py`, `economy_balance.py`, `npc_interactions.py`, bandit continuity pytest, `bandit-moral-aftermath-ui-playpass.spec.ts`, playtest-4 action-retry screenshots — moral-hook → facts/Nib ekonomika; **nesmí** mixovat do docs commitu.  
**CI:** Last verified green **`e110951`** / **#750**; coding tip **`86cef19`**; docs tip **`a8467a4`**; CI na **`86cef19`**+ not re-checked (owner AUTONOMIE).  
**Next actions:** Uzavřít engine-backend WIP jako samostatný commit po gatech; pak CI na nový tip.

### Session handoff (2025-12-10, bandit fronta #3 — owner FINISH WIP)

**Rozhodnutí:** Owner **AUTONOMIE** — dokončen bandit moral refuse/help mechanical slice mimo blokádu **#1**; tři commity: `a01151f` engine-backend, `03af342` harness-ci e2e kotvy.  
**Důkaz (local):** pytest `test_chapter_one_srd_data` + bandit continuity + ae1 + campaign_facts — **36 passed** exit **0**; `npm run test:e2e -- --project=e2e-dedicated e2e/bandit-moral-aftermath-ui-playpass.spec.ts --retries=0` — **3 passed** exit **0**.  
**Open threads:** **#1** ACTIVE; **#3** **DONE**; CI na tip po push **not verified**; WebView stále NOT TESTED.  
**Next actions:** CI na `03af342`+; pokračovat **#1** SRD krok 1; **#4** billing PG.

## Produktová fronta (thematic index — subordinate to MERGED)

**Pořadí exekuce:** [`EXECUTION_SEQUENCE.md`](EXECUTION_SEQUENCE.md) (teď / pak). Tabulka **#1–#6** níže = **thematic index** → MERGED/master; **never** overrides SEQUENCE. Vocabulary: [`TERMINOLOGY_GLOSSARY.md`](TERMINOLOGY_GLOSSARY.md). **Aktuální krok:** SEQUENCE § **4** player-first interim (**0** Guidance CI → **1–3** UX); řádek **14** deferred.

#### Interim player-first (owner 2025-12-13 — subordinate to SEQUENCE § **4**)

| # | Status | Slice |
|---|--------|--------|
| **0** | **ACTIVE** | Guidance CI green on `37a74ae` (fix `6442b38` red); ci-fix-only max **2** |
| **1** | **QUEUED** | Combat loop tightness (feel, UI↔engine, no new mechanics) |
| **2** | **QUEUED** | Telegram feed pacing (320–430 px narration density) |
| **3** | **QUEUED** | Explore d6 chip polish (`8354cd1` / `8c2d9bf` chain) |

**Účel:** Jedna **řazená produktová fronta** po structural archivu **1–15** (CI **#745** / `4dc6471`). Nahrazuje dřívější lead z § Pořadí integrace a přeřazuje **17–30** za gate **#5** (master **16**). SRD inventář (audit [95f19ad9](95f19ad9-85fe-46a6-8a98-d37fc73c8279)): **35/319** kouzel modeled, **17/334** monster šablon, **4/12** MVP povolání, magic items ~none, ekonomika questů ≠ SRD price list.

| # | Status | Proč + co (jedna věta) | Done when |
|---|--------|------------------------|-----------|
| **1** | **DONE** | **SRD krok 1** — skeleton před mechanikou: pin → `app/engine/srd_*` + mapa + pytest kotvy (`b464827` / `eede4db`); žádný hromadný import. | **Met:** § **SRD 5.1 začlenění** + [`ENGINE_EXTENSION_MAP.md`](ENGINE_EXTENSION_MAP.md) § SRD step-zero; `test_srd_generic_resolvers.py` + lineage `test_srd_*`; **SRD-B** docs sync **2025-12-11**. |
| **2a** | **DONE** (**MERGED 3**) | **Mobile layout 320–430px** — Scene-first Ch1; SOT [`frontend-layout-stacking.md`](frontend-layout-stacking.md). | **Met:** `700556a` lineage; play-layout + market Vitest/Playwright local exit **0** (2025-12-12 handoff). |
| **2b** | **DONE** (**MERGED 4**) | **SRD Chapter One player-facing** — closure gate + scoped MVP integrace. | **Met:** `chapter_one_srd_item4_closure_ready()` + pytest gate; SRD tranches damage+equipment landed (`e1b1bcf`, `6d52158`). |
| **3** | **DONE** | **Bandit slice** — moral hook (zraněný bandita ≠ NPC) → **viditelné důsledky** u Mara/Caldus/Nib přes `campaign_facts` ([20273d23](20273d23-0745-4725-8984-0ced7bb3e33b), [84074724](84074724-6175-48d5-9753-87ed42a8cf72)); § **Nápady** item **1**. | **Met:** refuse/help/owed mění nabídky a recall u pojmenovaných NPC; `test_world_continuity_bandit_mercy_nib` + ae1/campaign_facts; e2e playpass **3/3** local (`03af342`). CI tip pending. |
| **4** | **QUEUED** (**MERGED 6** — po SRD tranches **5–10**) | **Billing #4** — dokázat settlement **37.4** v jobu `backend-postgres` **na každém push** (master **12 PARTIAL**). | `backend-postgres` trvale green billing 37.4 důkaz; Normal/Lite **contract** beze změny — viz [`NORTH_STAR.md`](NORTH_STAR.md); head dnes = SRD tranche **5** (classes). |
| **5** | **DONE** | **16 quality gate** — § **Test & quality layers reference** podepsán; primární strojový spine + registry [`quality-gate-16-spine.json`](quality-gate-16-spine.json); **odblokováno #6** / master **17+** (stále vyžaduje `dod-stamp` per item). | Explicitní sign-off níže; `chapter-one-spine-ui.spec.ts` na CI `e2e (journey spine)`; mechanical `queue-dod-require` aktivní. |
| **6** | **ACTIVE** | **CPE master 17–30** — skupina **A** (**17–22**) **DONE**; **next** master **23** (skupina **B**, blocked behind **MERGED 6** per MERGED). Skupiny **B/C** **QUEUED** v [`queue-dod-contracts.json`](queue-dod-contracts.json). | Skupina **A** met; **B** → **C** dle DoD tabulek níže; **release** north star = master **30** / [`NORTH_STAR.md`](NORTH_STAR.md) (friends vertical slice accepted). |

### Acceptance vrstvy (Chapter One)

Dvě **nezaměnitelné** acceptance vrstvy — **primární validace** = strojová (bez dostupných lidí); lidský release zůstává north star, když je invite možný.

**Pozor na pojmy:** **CPE skupiny A / B / C** = master **17–30** (§ níže + [`queue-dod-contracts.json`](queue-dod-contracts.json) `cpe_release_groups`). **Machine / human acceptance** níže **nejsou** skupiny A ani B.

| Vrstva | Cíl | Done when (stručně) |
|--------|-----|---------------------|
| **Machine acceptance** | Chapter One **primary friend spine** **start → finish bez lidského zásahu** v CI — Playwright od create přes Caldus coda až po **reload persistence**. | Gate **16** + MERGED položka **5** maraton (`critical` + `journeys`) na tipu; spine spec na `journey-spine` job. |
| **Human acceptance** | Finální verifikace v **Telegram WebView** — release path [**NORTH_STAR.md**](NORTH_STAR.md) + master **27–30** (**CPE skupina C**), Railway SHA, **W1–W11**. | Neblokuje machine acceptance; blokuje owner **release** / merge `main`. |

**Vazby:** Machine acceptance je sladěná s master **16** / fronta **#5**, ale **16** ≠ celý friend maraton (ten = MERGED **5**). **Playwright ≠ Telegram WebView**.

#### Poznámka ownera (Rada) — validace bez přátel

- Tým **nemá přátele** na WebView playtest **teď**; Chapter One musí být **navržený a postavený** tak, aby fungoval **bez lidských testerů** jako **primární validační cesta** (vrstva **A**).
- Důvod, proč lidé hrají D&D — **sociální narrace, improvizace, sdílená rozhodnutí** — přenést do **engine designu + chování NPC** (dialogue, nabídky, `campaign_facts`, stávající resolvery; **ne** druhá AI paměťová vrstva — viz [`AGENTS.md`](../AGENTS.md)).
- **Human acceptance** zůstává north star pro invite (Railway SHA + WebView); neblokuje machine acceptance.

### Pokračování po #5 — dříve master queue 17–30 (CPE skupiny A / B / C)

**North star (dříve #30):** Rada předá Mini App přátelům a dokončí Chapter One na production WebView — scene-first Play, viditelné důsledky, Caldus coda; **release path** = Railway SHA = tested tip + WebView gate (owner merge `main`).

| Skupina | Dříve # | Témata |
|---------|---------|--------|
| **A — Definition & engine** | **17–22** | Friend player definition; assertion–intent audit; Continue/Map/Quests authority; scene-first build contract; reactive defeat + Caldus coda; boss-as-scene (Pit / Bell Warden). |
| **B — Scene & depth** | **23–26** | Scene-first Play UI (320–430); location plates minimum; EN critical paths; `service.py` modular split (owner scope). |
| **C — Release path** | **27–30** | Unguided human playtest (parallel po **21**); playtest → triage **21–23**; invite gate evidence; **friends vertical slice accepted** (owner). |

[`queue-dod-contracts.json`](queue-dod-contracts.json) a tabulka **Definition of Done — items 17–30** níže mapují **# → CPE skupina A/B/C** (`cpe_release_groups`). Po master **22** **DONE** je **produktový lead** master **23** (skupina **B**; § fronta **#6**). MERGED exekuce: položka **6** Billing **QUEUED** před paralelním CPE **23** dle pořadí v [`MERGED_WORK_QUEUE.md`](MERGED_WORK_QUEUE.md).

## Kapitola 1 — Ekonomika (vertikální řez)

**Pravidla:** jedna položka = jeden commit; další vrstva až po zelené lokální/CI důkazu předchozí (stejný princip vrstvení jako § **Produktová fronta** **#3** bandit slice — **DONE**).

**Stav:** krok **1** **DONE** (`docs/ECONOMY_CHAPTER_ONE.md`); krok **2** **DONE** (`chapter_one_economy_prices.py`); krok **3** **DONE** (shop pytest + moral purchase facts); krok **4** **SKIP**; krok **5** **DONE** (`6ceb0aa` + `6df0b2b` — `nib_shop_offers` API + Play/Character gp ceny).

**Vazba:** doplňuje SRD inventář (mezera „Ekonomika / ceny questů“ v § **SRD 5.1 začlenění**) a Nib shop; morální nákupní vrstva je v **krok 3** (`campaign_facts` / refuse heat z bandit **#3**) — bez paralelní paměti.

| # | Status | Co | Done when |
|---|--------|-----|-----------|
| **1** | **DONE** | **Ceník Chapter One na papír** — 10× zbroj, 5× lektvar, 3× služba; u každé cena v gp, SRD pin odkaz, poznámka zda engine umí prodat/aplikovat | [`ECONOMY_CHAPTER_ONE.md`](ECONOMY_CHAPTER_ONE.md) — **18** řádků + gap sloupec; oddálený `shortsword +1` poznámka. |
| **2** | **DONE** | **Datový modul cen** — konstanty v `app/engine` (ne hardcoded UI), stejný styl jako bandit slice / `chapter_one_srd_data` + `economy_balance` | `chapter_one_economy_prices.py` — **18** řádků; `shop.py` / `economy_balance` / Nib služby importují list gp; `tests/test_chapter_one_economy_prices.py` exit **0** (`ade43e1`). |
| **3** | **DONE** | **Nib shop + moral link** — catalog ceny; afford/not afford; moral heat na potion i `shortsword +1`; nákup → `campaign_facts` + Nib recall | `tests/test_chapter_one_nib_economy_moral.py` + bandit continuity; flags `nib_shop_healing_potion_bought`, `nib_shop_shortsword_plus_1_bought`; facts `trade:nib:*_purchased` |
| **4** | **SKIP** | *(sloučeno do krok 3)* — morální nákupní residue | viz krok **3** |
| **5** | **DONE** | **Frontend** — obchod zobrazí ceny z engine/API | Play + Character Nib chips zobrazují `price_gp` z `nib_shop_offers` (moral surcharge v ceně); `tests/test_nib_shop_ui_offers.py` + `gameActions.marketShop.test.ts` exit **0** (`6ceb0aa`). |

## Master queue (single writer) — structural archive **1–15** + numbering pro DoD **16–30**

**North star:** [`NORTH_STAR.md`](NORTH_STAR.md) — product (GDD) + release (master **30**).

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
| **16** | **DONE** | Quality layers gate (docs + spine CI) | Registry **DONE** [`quality-gate-16-spine.json`](quality-gate-16-spine.json); primary spine `e2e/chapter-one-spine-ui.spec.ts` on **`e2e (journey spine)`**; § Test & quality layers signed off; **17+** unblocked for execution (DoD stamp still required per item). |
| **17** | **DONE** | Chapter One — friend player definition | [`friend-player-journey-beats.json`](friend-player-journey-beats.json) + § **Friend player definition**; pytest registry `tests/test_friend_player_journey_beats_registry.py`. |
| **18** | **DONE** | Assertion–intent audit | [`friend-player-assertion-intent-audit.json`](friend-player-assertion-intent-audit.json) + § **Assertion–intent audit**; gate `friend-player-assertion-intent-audit`; tightened lite recall pytest + spine reload journal. |
| **19** | **DONE** | Engine authority (Continue / Map / Quests) | `b2b32e5` + `81482e8`: `main_quest_step_id` / `completed_step_ids` in quest_context; FE steps from engine catalog JSON; `continue-map-quests-nav` + `tests/test_chapter_one_quest_routing_authority.py` (local exit **0**). |
| **20** | **DONE** | Scene-first UX build contract | § **Scene-first UX build contract** + [`friend-player-scene-first-ux-contract.json`](friend-player-scene-first-ux-contract.json); gate `friend-player-scene-first-ux-contract`. |
| **21** | **DONE** | Reactive defeat + Caldus coda | `586eb71` engine + `07f34c6`/`e78bbc9` spine: `bell_warden_defeat_echo_lines` in `_chapter_one_boss_rewards`; pytest `test_chapter_one_reactive_defeat.py`; spine post-Warden + Caldus + reload on **`e2e (journey spine)`** — CI **#790** / `e89ec8e` success. |
| **22** | **DONE** | Boss-as-scene (Pit / Bell Warden) | `CombatScreen` Pit band + read-only Scene Context; `vault-captive-pit-ui-playpass` 3/3 local (exit **0** incl. engine Phase II path); flex fix on `.play-world-stage-combat`; CI pending on final tip. |
| **23** | QUEUED | Scene-first Play UI | Illustration + situation + chips + composer; mobile 320–430 browser-verified. |
| **24** | QUEUED | Location plates (minimum) | Plates for item **17** friend path documented; 8/9 gap named if exempt. |
| **25** | QUEUED | English critical paths | EN + CS for Chapter One primary journey + Open Intent corridors; contract or smoke on EN creation. |
| **26** | **DONE** | `service.py` modular split | CI **#911** on `23a0af1`; `service.py` **559** LOC; `test_service_backbone_modules` + full `backend` matrix green. |
| **27** | QUEUED | Unguided human playtest | 2–3 WebView sessions; `CLOSED_ALPHA_PLAYTEST_NOTES.md`; W1–W11 Android + iOS. |
| **28** | QUEUED | Playtest → queue triage | Amendments to items **21–23** only in STATE; owner sign-off before reopening item **23**. |
| **29** | QUEUED | Invite gate evidence | Railway runtime SHA = tested tip; WebView PASS; `FRIENDS_PLAYTEST_GUIDE.md` accurate. |
| **30** | QUEUED | **Friends vertical slice accepted** | Rada completes primary Chapter One on production WebView; release checklist complete (owner merges `main`). |

*(Master **27–30** = CPE skupina **C**; human acceptance = MERGED položka **9**, ne skupina B.)*

**Out of queue (by design):** WebSocket tests (SSE only); Telegram Bot inbound webhooks; load/soak until invite-scale abuse; billing **37.4** **code** bez owner schválení (structural důkaz = fronta **#4**).

Items **11–16** (structural CI / E2E / docs gates) keep queue-table **Done when** text only — no `queue-dod` contract row. **Items 17–30** = pokračování **#6 A–C**; use the contract below when **#5** DONE.

## Definition of Done — items 17–30 (mapuje § Produktová fronta **#6 A–C**)

**Gate:** aktivní od § **Produktová fronta** **#5** / master **16** **DONE** (2025-12-10). Spine prerequisite: [`docs/quality-gate-16-spine.json`](quality-gate-16-spine.json). Canonical DoD registry: [`queue-dod-contracts.json`](queue-dod-contracts.json). Before a **product-path** commit for any of these items, post the contract in chat and run `python tools/agent_gates.py dod-stamp --items <id>…` (`clean-commit` enforces `quality-gate-16` + `queue-dod-require`).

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
| **17** | **DONE** — Friend journey beats in STATE/registry each map to a named E2E spec or a documented gap. | `docs/NIGHTLY_DEVELOPMENT_STATE.md`, `design/*`, `docs/friend-player-journey-beats.json` | `pytest tests/test_friend_player_journey_beats_registry.py` exit **0** | New rooms; engine changes |
| **18** | Item-17 beats mapped to tests; ≥1 assertion tightened. | `tests/**`, `frontend/e2e/**`, STATE | `backend` + `e2e (critical journeys)` | Weaker assertions |
| **19** | Continue/Map/Quests/Overview engine-backed; duplicate FE routing gone; pytest + one e2e. | `app/engine/**`, `app/api.py`, `frontend/src/**` | `backend` + `e2e (journey spine)` | Ch2 map; parallel FE quest state |
| **20** | **DONE** — ORIENT→STAKES→chips + quiet nav + resume criteria in STATE for 21–24. | STATE, `design/GDD.md`, screenshots docs | `friend-player-scene-first-ux-contract` + pytest registry | Full UI code (item 23) |
| **21** | Caldus/journal reflects prep flags; pytest + UI spec anti-generic defeat. | `app/engine/**`, `frontend/src/**`, chapter tests | `backend` + journey e2e | Ch2 aftermath |
| **22** | Pit + Bell Warden boss scenes on Play; ≥1 Playwright proof each. | `app/engine/**`, `frontend/src/**`, `frontend/e2e/**` | `e2e (journey *)` | Combat rewrite; lower gates |
| **23** | Scene-first Play UI at 320–430 px with documented screenshot. | `frontend/src/**`, responsive e2e | `frontend` + `e2e (responsive layout)` | WebView in CI |
| **24** | Friend-path location plates inventoried or exempt in STATE. | `frontend/src/**`, `localization/**`, STATE | `frontend` build | Full art pass; new locations |
| **25** | EN critical Chapter One + Open Intent corridors with proof test. | `app/engine/**`, `localization/**`, `frontend/src/**`, tests/e2e | `backend` + `e2e (journey spine)` | Full-game EN |
| **26** | **DONE** — split unchanged behavior; pytest fast layer green on CI **#911**. | `app/engine/service.py`, `app/engine/**` | `backend` `-m not slow` | Second engine |
| **27** | `CLOSED_ALPHA_PLAYTEST_NOTES.md` with 2–3 WebView sessions W1–W11. | playtest docs | Human — dated SHA | CI WebView automation |
| **28** | Playtest triage amends only items 21–23 in STATE with owner sign-off. | STATE | n/a | Reopen 23 without sign-off |
| **29** | Invite evidence: Railway SHA = green tip; WebView PASS; guide accurate. | `FRIENDS_PLAYTEST_GUIDE.md`, STATE | n/a | Agent deploy; merge main |
| **30** | Owner finishes Ch1 on prod WebView; checklist complete; owner merges `main`. | STATE | Owner acceptance | Agent merge; Ch2 |

### Test & quality layers reference (item 16 gate) — **SIGNED OFF (DONE 2025-12-10)**

**Owner sign-off:** Master **16** / fronta **#5** uzavřeno. **Co blokuje 17–30:** dokud registry `quality-gate-16-spine.json` neměla `status: DONE`, `queue-dod-require` odmítal product-path commity pro items **17–30**. Po **16 DONE** pokračuje **#6** / **17+** podle fronty; každý item **17–30** stále vyžaduje `dod-stamp` + vlastní DoD.

**Primary machine spine (layer A — blocks 17–30 mechanically):**

| Field | Value |
|--------|--------|
| Spec | `frontend/e2e/chapter-one-spine-ui.spec.ts` |
| Test | `Chapter One spine: crypt, captive, Bell Warden, Caldus echo` |
| CI job | `e2e (journey spine)` (matrix `journey-spine`) |
| Harness | `DEDICATED_SPECS.chapterOneSpine` — first phase in `JOURNEY_SPINE_PHASES` |
| Proves | Mini App create → crypt discovery → captive clarify/free → Bell Warden UI → Caldus journal echo → **reload persistence** (`chapter_one_complete`, captive, crypt flags) |
| API setup | Fixture-only (bell quest, vault, descent, heal, hazard) — **not** primary player proof per GDD evidence table |
| Playwright | **≠** Telegram WebView (layer B remains human) |

| Quality layer | Gap / intent | **Machine** proof | **Human** proof | Sign-off |
|---------------|--------------|-------------------|-----------------|----------|
| Playable CI gate (spine) | Finishable Ch1 friend path unattended | **`chapter-one-spine-ui.spec.ts`** on every push (`journey-spine` job) | WebView full journey (#27–#30) | **DONE** — spine is the registered gate |
| Assertion–intent | Outcomes not only flags/DOM | Spine reload journal + tightened lite recall pytest; full beat map in item **18** audit | Playtest triage **28** | **PARTIAL** — deferred gaps **21** / **24** / lite e2e |
| Reactive narration | Coda reflects choices | Spine Caldus captive echo; class finish specs | Unguided read of defeat/coda | **DONE** on **#790** — defeat echo + Caldus coda on spine (**21**) |
| Scene-first UI fidelity | 320–430 vs GDD | `responsive` job + alpha stage specs | Screenshot + WebView (#23) | **PARTIAL** — item **23** |
| Content vs GDD delivery | Ch1 complete stage breadth | Critical + journey shards (not one spec for all 9 locations) | Owner **30** | **PARTIAL** — by design; spine ≠ full breadth |
| Mechanics↔XP↔narration | One engine truth | Journal/log assertions in spine + engine pytest | — | **PARTIAL** — ongoing CPE slices |
| Ops (rate limits, billing, migrations) | AGENTS parity | Structural **9–13** DONE; **12** PARTIAL → fronta **#4** | Railway invite **29** | **DONE** (structural); billing cadence **PARTIAL** |
| E2E helper coherence | Single resume/nav model | Item **14** DONE; spine uses shared helpers | — | **DONE** |
| Player-feeling playtest | Fun / friction | Playwright proxy only | **Required** for release (#27) | **Human NOT DONE** — does not block **17** start |
| A11y / locale parity | EN+CS critical paths | Partial e2e/pytest | Item **25** | **QUEUED** (**25**) |
| Flake / env hygiene | Shared-cause on repeats | Harness timeouts + `local-repro-mark` contract | — | **DONE** (process) |

*Historical note (Dec 2025): Bell Warden in-fight prep vs generic defeat — tracked under items **21–22**, not reopened for gate **16**.*

**Companion specs (not the item-16 primary gate):** `chapter-one-complete-ui.spec.ts` (critical journeys), `chapter-one-alternate-path.spec.ts`, class finish specs, alpha stage UI — still run in CI; item **17** maps beats below; item **18** audit + tightened assertions (**DONE**).

### Assertion–intent audit (master **18** / CPE **A** / fronta **#6**) — **DONE 2025-12-10**

**Registry:** [`friend-player-assertion-intent-audit.json`](friend-player-assertion-intent-audit.json) (one row per item-**17** beat id → `machine_proofs`). **Machine check:** `tests/test_friend_player_assertion_intent_audit.py` + `python tools/agent_gates.py friend-player-assertion-intent-audit`.

| Beat id (item 17) | ≥1 machine proof | Tightened this slice |
|-------------------|------------------|----------------------|
| `create_and_onboard` | `chapter-one-complete-ui`, `chapter-one-spine-ui` | — |
| `primary_friend_spine` | spine + complete-ui | complete-ui cold path: captive clarify/free + defeat echo + Caldus captive coda (UI-only) |
| `alternate_friend_spine` | alternate-path + phase3a-bandit-open-intent | — |
| `bandit_moral_fork` | bandit-moral playpass + world continuity + nib economy moral pytest | — |
| `captive_mercy_abandon` | vault-captive playpass + spine + complete-ui free path + open-intent vault pytest | complete-ui `freeVaultCaptiveViaUi` |
| `bell_warden_to_caldus` | spine + three class `*-finish` specs | reactive defeat copy → **21** |
| `reload_persistence` | spine + webview-resume + bandit playpass | spine reload journal assertion |
| `scene_first_play` | webview-resume, fantasy-hub-feel, play-fantasy, play-layout + brittle gate | plates → **24** |
| `lite_free_tier` | lite offline pytest + **tightened** structured recall + open-intent vault | `bargain:nib:ledger_potion_discount` must appear at Nib |
| `four_class_finishes` | three `*-finish` + rogue via complete/alternate/spine | rogue `*-finish` gap documented |

### Friend player definition (master **17** / CPE **A** / fronta **#6**) — **DONE 2025-12-10**

**Registry:** [`friend-player-journey-beats.json`](friend-player-journey-beats.json). **Machine check:** `tests/test_friend_player_journey_beats_registry.py`. **Design mirrors:** [`design/chapter-1-requirements.md`](../design/chapter-1-requirements.md) § Friend player beats; [`design/GDD.md`](../design/GDD.md) Chapter One friend beat pointer.

| Beat | Friend must feel | E2E proof (spec path) | Pytest / gap |
|------|----------------|------------------------|--------------|
| Primary spine | Finish Ch1 unattended: crypt → captive → Warden → Caldus echo + reload | `chapter-one-spine-ui.spec.ts` (**gate 16**), `chapter-one-complete-ui.spec.ts` | — |
| Alternate spine | Second credible game (mercy / social proof) | `chapter-one-alternate-path.spec.ts`, `phase3a-bandit-open-intent.spec.ts` | — |
| Bandit moral | Help/refuse wounded bandit changes later state + reload | `bandit-moral-aftermath-ui-playpass.spec.ts` | `test_world_continuity_bandit_mercy_nib.py`, `test_chapter_one_nib_economy_moral.py` |
| Captive fork | Free/abandon changes Pit + reload | `vault-captive-pit-ui-playpass.spec.ts`, spine captive steps | `test_open_intent_vault.py` |
| Bell Warden → Caldus | Boss on Play; report + class finishes | spine + `fighter-dueling-finish`, `cleric-channel-finish`, `wizard-cantrip-finish` | **Gap:** reactive defeat copy (**21**) |
| Reload persistence | Resume keeps journal/flags; scene-first resume | spine, `telegram-webview-resume.spec.ts`, bandit playpass | — |
| Scene-first Play | ORIENT/situation/chips at 320–430; layers close on transition | `telegram-webview-resume`, `fantasy-hub-feel`, `play-fantasy-visual-slice`, `play-layout` | **Gap:** full location plates (**24**) |
| Lite tier | Free/offline lite; same structured resolver where wired | *(no friend-journey lite e2e yet)* | `test_lite_narration_stays_offline`, **tightened** `test_lite_and_normal_same_structured_recall`, open-intent vault — optional lite e2e later |
| Four classes | Each MVP class can finish spine | class `*-finish.spec.ts` (+ rogue via primary/alternate) | Rogue: no dedicated `*-finish` spec (documented in registry) |

Playwright **≠** Telegram WebView (layer **B** items **27–30**).

### Scene-first UX build contract (master **20** / CPE **A** / fronta **#6**) — **DONE 2025-12-10**

**Registry:** [`friend-player-scene-first-ux-contract.json`](friend-player-scene-first-ux-contract.json). **Machine check:** `python tools/agent_gates.py friend-player-scene-first-ux-contract` + `pytest tests/test_friend_player_scene_first_ux_contract.py`. **Design mirrors:** [`design/FANTASY_PLAY_VISUAL_SYSTEM.md`](../design/FANTASY_PLAY_VISUAL_SYSTEM.md), [`design/GDD.md`](../design/GDD.md) § Mobile presentation, [`docs/CORE_LOOP.md`](CORE_LOOP.md). **Screenshot gate (reviewed):** `docs/product-reality-check-screenshots/02-adventure-explore.png`, `08-journal.png`; hub chrome `docs/pr-screenshots/feel-overhaul/`.

| Region | Player job | Build rule (items **21–24** inherit) |
|--------|------------|--------------------------------------|
| **ORIENT** | Where am I? | Location title + scenic plate + optional atmosphere from **ScenePackage** only — not parallel React map state. |
| **STAKES** | What matters? | Objective (`main_quest_step_id`), risks, focal NPCs/objects, **echoLine** from `buildSceneContextView` — answers “what next?” without opening Overview. |
| **Affordance** | What can I do? | Engine `ui_suggestions` chips + CS/EN composer; chips are shortcuts into the intent pipeline, not alternate rules. |
| **DM peek** | What just happened? | Real journal beats only; no coaching placeholder on first visit. |
| **Quiet nav** | Hub without stealing the scene | Four-tab bottom nav subordinate to composer; Continue/Map/Quests engine-backed (item **19**). |

**Scene Context field map:** `locationId`, `atmosphere` / `extraFacts`, `objective`, `risks`, `npcs` / `objects`, `echoLine` — all from ScenePackage + `visibleQuestTimelineForCharacter` (see registry `scene_context_fields`).

**Resume criteria (machine-backed):**

| Criterion | Pass when | Proof |
|-----------|-----------|-------|
| Play reload | Same location + Scene Context + log visibility after reload | `telegram-webview-resume.spec.ts`, `chapter-one-spine-ui.spec.ts` |
| Journal interrupt | Resume card: place, Still open, echo, last beat, Continue / Return to fight | `JournalScreen.test.tsx`, `telegram-webview-resume.spec.ts` |
| Scene transition | Prior layer (journal, combat card, intro) closed before next scene active | GDD/AGENTS transition rule, `play-layout.spec.ts` |

**Downstream acceptance checkboxes (reference only — proof lands in items 21–24):**

- [ ] **21** — Defeat / Caldus coda uses persisted flags in echo + journal; not generic-only when prep flags exist.
- [x] **22** — Pit / Bell Warden = phased **scene mode** on Play (orient + stakes preserved), not a separate app shell.
- [ ] **23** — 320–430 px screenshot matches region order vs fantasy target + FANTASY_PLAY_VISUAL_SYSTEM.
- [ ] **24** — Friend-path plates inventory: WebP vs SVG per `location_id`; 8/9 gap named.

**Out of scope here:** full Play reskin code (**23**), new locations, combat rewrite.

### CI matrix wall-clock (item 8 — measured via `gh run view`)

Metric = **matrix critical path**: wall time from first `e2e (*)` job start to last `e2e (*)` job finish (parallel GHA matrix). Source: GitHub Actions job timestamps, not Playwright phase JSON.

| Run | `head_sha` | Matrix critical path | Bottleneck job | Total workflow |
|-----|------------|----------------------|----------------|--------------|
| **#721** (baseline) | `318cbe86…` | **305 s** (~5 m 05 s) | `e2e (critical)` | **308 s** (failed `frontend` + `regression`) |
| **#730** (pre-shard green) | `84a502af…` | **1022 s** (~17 m 02 s) | `e2e (regression)` | **1061 s** (~17 m 41 s) |
| **#735** (post-shard) | `ae6ca01…` | **405 s** (~6 m 45 s) | `e2e (critical journeys)` | **999 s** workflow (green) |

Harness validation after shard split: `node e2e/validate-e2e-harness.mjs` **0 errors** (local). Regression suite **47** phases (was **57** with journeys inline).

### Session handoff (2025-12-10, master **17** DONE)

**CI (`b5368e4`, gate 16 land):** run **#771** / `b5368e4` — `status=completed`, `conclusion=cancelled` ([48646816013](https://github.com/RadaCz/DoupeDraka/actions/runs/48646816013)) — superseded before matrix finished; **not ci-as-truth green on that SHA**. Follow-on docs `fa260bd` → **#772** success ([48646940289](https://github.com/RadaCz/DoupeDraka/actions/runs/48646940289)).  
**Item 17:** registry + STATE table + design cross-refs; `pytest tests/test_friend_player_journey_beats_registry.py` — **4 passed** exit **0**.  
**Next:** CPE **A** item **19** (engine authority Continue/Map/Quests); parallel § **#1** SRD krok 1 when scheduled.

### Session handoff (2025-12-10, master **18** DONE)

**CI (`1373e21`):** run **#777** / `1373e216d5b817cc306e4bcb67c116ada6b88bac` — `status=completed`, `conclusion=success` ([48649490272](https://github.com/RadaCz/DoupeDraka/actions/runs/48649490272)).  
**Item 18:** `friend-player-assertion-intent-audit.json` + gate; tightened `test_lite_and_normal_same_structured_recall` + spine reload journal assertion.  
**Harness (`d4e9465`):** run **#778** — `conclusion=cancelled` ([48653022396](https://github.com/RadaCz/DoupeDraka/actions/runs/48653022396)) — **not** ci-as-truth green on that SHA.  
**Docs tip (`a9085f5`):** CI **#779** in progress ([48653123627](https://github.com/RadaCz/DoupeDraka/actions/runs/48653123627)).  
**Next (queued):** item **19** only — not started in this slice.

### Session handoff (2025-12-10, AGENTS competitive principles + STATE queue sync)

**Rozhodnutí:** [`AGENTS.md`](../AGENTS.md) § **Competitive research principles** — engine/content separation + Chapter One player-feel test; data/UI commit split cross-ref **clean-commits**. STATE snapshot: ekonomika **1–5**, gate **16**, CPE **17–18** **DONE**; **lead** master **19**; ci-as-truth **#777** on `1373e21`; `d4e9465` **#778 cancelled** (no green claim).  
**Open threads:** CI na nový docs tip po push; **#4** billing PG; § **#1** SRD parallel.

### Session handoff (2025-12-10, CPE master **19** DONE)

**Rozhodnutí:** Engine owns chapter-one quest open/complete routing (`app.engine.quests`); `quest_context` carries `main_quest_step_id` + `completed_step_ids`; UI reads `/reference` + scene package (removed parallel `CHAPTER_ONE_STEPS` array). Continue → Play unified via `navigation/adventureResume.ts`.  
**Důkaz (local):** `python -m pytest tests/test_chapter_one_quest_routing_authority.py tests/test_chapter_coda_objective.py -q` exit **0**; `vitest` `questProgress.test.ts` + `crossScreenConsistency.test.ts` + `sceneContextModel.test.ts` exit **0**. E2E anchor: `continue-map-quests-nav.spec.ts` (CI **not verified** on `81482e8`).  
**Safety metric SHA:** `8bf28d7` / `144a81e` on branch; coding tip **`81482e8`**.  
**Next actions:** master **20** scene-first UX contract; await CI **#784** on `afc2009`.

### Session handoff (2025-12-11, CPE master **21** ACCEPTED)

**Rozhodnutí:** Master **21** closed — Bell Warden defeat journal echoes `bell_warden_defeat_echo_lines` (spent prep only); spine asserts defeat-specific copy (not prep hints), Caldus captive coda, reload persistence.  
**CI truth:** **#790** / run `48674246369` / `head_sha=e89ec8e` / `conclusion=success`; job **`e2e (journey spine)`** success.  
**Local:** `pytest tests/test_chapter_one_reactive_defeat.py -q` **6 passed** exit **0**; `chapter-one-spine-ui.spec.ts` (`e2e-dedicated`) **1 passed** exit **0** (defeat + reload).  
**Commits:** `586eb71` engine; `07f34c6` spine assert; `e89ec8e` STATE; `e78bbc9` narrowed `BELL_WARDEN_DEFEAT_JOURNAL_ECHO`.  
**Next actions:** CI on `e78bbc9`; lead master **22** boss-as-scene.

### Session handoff (2025-12-10, CPE master **20** DONE)

**Rozhodnutí:** Scene-first build contract locked in [`friend-player-scene-first-ux-contract.json`](friend-player-scene-first-ux-contract.json) + § **Scene-first UX build contract** — ORIENT→STAKES→affordance shell, Scene Context field map, resume criteria, downstream checkboxes for **21–24**. GDD § Mobile presentation cross-ref.  
**Důkaz (local):** `python tools/agent_gates.py friend-player-scene-first-ux-contract` exit **0**; `pytest tests/test_friend_player_scene_first_ux_contract.py -q` — **2 passed**, exit **0**.  
**CI:** **#786** on `683e334` **cancelled** (superseded); **frontend** passed. **#787** on `bc10325` — in_progress (ci-as-truth pending).  
**Next actions:** await **#787** green, then master **21** (`dod-stamp --items 21`).

### Session handoff (2025-12-10, AGENTS safety metric)

**Rozhodnutí:** [`AGENTS.md`](../AGENTS.md) § **Safety metric (pause vs proceed)** first section; **HALT gates** vs owner pause reconciled. Authoritative docs tip: **`d4b6c6e`** (supersedes `144a81e`).  
**Next actions:** (historical — **19** landed on `81482e8`.)

### Session handoff (2025-12-10, fronta **#1** SRD P1 kotvy)

**Rozhodnutí:** Produktová fronta **#1** — P1 spine monstra + modeled kouzla jako deklarativní registry v `chapter_one_srd_data.py` + pytest kotva (`test_p1_spine_monsters_and_spells_extension_map_anchors`); `ENGINE_EXTENSION_MAP` řádky shadow/Fire Bolt aktualizovány.  
**Důkaz (local):** `python -m pytest tests/test_chapter_one_srd_data.py -q` — **7 passed**, exit **0**.  
**CI:** owner session override na green; CI na nový tip **not verified** (ci-as-truth).  
**Open threads:** **#1** ACTIVE — zbývá zbytek P1/P2 tabulky + inventář § SRD; **#6** item **17** čeká na uzavření **#1** nebo owner lead.  
**Next actions:** Pokračovat **#1** (conditions/equipment P1 řádky) nebo **#6** **17** s `dod-stamp`.

### Session handoff (2025-12-10, Priority Directive — bandit facts inventory) — *historical*

**Gate (historical):** Item **16** was NOT DONE at time of writing. **GATE EXCEPTION (owner 2025-12-10, historical):** bandit-facts → NPC slice had waiver while lead; slice **`PAUSED`** until **SRD krok 1** (owner Rada **2025-12-10**, SRD skeleton first); dříve gate structural archiv — nyní **11**, **13–15** **DONE** / **12** **PARTIAL** on **#745**; waiver applies again when bandit resumes after **SRD krok 1**; do **not** mark **16** DONE or claim § Test & quality layers sign-off from bandit alone.  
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

## Dokumentace — konsolidace

**Datum inventury:** 2025-12-10  
**Rozsah:** `docs/**/*.md` (**130** souborů) + `docs/queue-dod-contracts.json` (mimo tabulku — živý DoD registr). Metoda: [`DOC_TRUTH_MAP.md`](DOC_TRUTH_MAP.md), [`HISTORY_INDEX.md`](HISTORY_INDEX.md), grep `MASTER_PRODUCT_SPEC` / `clean-main` / zastaralé tipy, vzorkování ENGINE/DEPLOYMENT/CONTENT/Narrator/Telegram/Combat rodin; **kód + tento STATE** > ostatní status MD. CI stav inventury **not verified** v této relaci. Lokální / `origin` tip při zápisu sekce: **`f55ab09`** (SRD krok 1 mapa + harness dedupe); CI **#748** na tom SHA — **pending** (`gh run view 48622970942`, 2025-12-10). [`ENGINE_EXTENSION_MAP.md`](ENGINE_EXTENSION_MAP.md): obsah SRD krok 1 odpovídá modulům; box „Exact tip“ uvnitř souboru (**`ebc1d5b`**) je **zastaralý** vs tip **`f55ab09`** — **sync** při uzavření fronty **#1**.

**Souhrn:** **~40 živá** · **~78 mrtvá** (vč. **51×** `SPRINT_*` muzeum) · **~12 smíšená**

| Cesta / rodina | Stav | Jedinečný obsah (1 řádek) | Překryv | Akce |
|----------------|------|---------------------------|---------|------|
| [`DOC_TRUTH_MAP.md`](DOC_TRUTH_MAP.md) | živá | Hierarchie living vs historical + visual gates | STATE, GDD, AGENTS | **nechat (SSOT index)** |
| [`HISTORY_INDEX.md`](HISTORY_INDEX.md) | živá | Chronologie bez čtení 51 sprintů | NIGHTLY_LOG, CHANGELOG | **nechat (SSOT čas)** |
| [`NIGHTLY_DEVELOPMENT_STATE.md`](NIGHTLY_DEVELOPMENT_STATE.md) | živá | Tip, CI#, fronta SRD-first, handoff | GDD nekopírovat | **nechat (SSOT operace)** |
| [`CORE_LOOP.md`](CORE_LOOP.md) | živá | Hráčský beat + Mini App feel kontrakt | GDD CPE, PRODUCT_FUN_THESIS | **nechat** |
| [`REPO_STATUS_CURRENT.md`](REPO_STATUS_CURRENT.md) | živá (pointer) | Krátký mirror § Snapshot + fronta headline | STATE SSOT | **synced 2025-12-10** — pointer-only na STATE |
| [`NIGHTLY_DEVELOPMENT_BACKLOG.md`](NIGHTLY_DEVELOPMENT_BACKLOG.md) | živá | Prioritní backlog hráčské hodnoty | § Produktová fronta, `queue-dod-contracts.json` | **nechat**; dedup s frontou při editaci |
| [`NIGHTLY_DEVELOPMENT_LOG.md`](NIGHTLY_DEVELOPMENT_LOG.md) | živá | Append-only nightly narativ | HISTORY_INDEX | **nechat** |
| [`NIGHTLY_AGENT_PROMPT.md`](NIGHTLY_AGENT_PROMPT.md) | živá | Cloud agent trigger + CI orchestrace | AGENTS, `.cursor/agents/*` | **nechat**; staré „wait for CI“ v těle sprintů, ne zde |
| [`NIGHTLY_CLOUD_AGENT_SETUP.md`](NIGHTLY_CLOUD_AGENT_SETUP.md) | živá | Railway/CI safety pro cloud agent | DEPLOYMENT | **nechat** |
| [`GAME_DESIGN_RECOMMENDATION.md`](GAME_DESIGN_RECOMMENDATION.md) | živá | Architektura položek 17–30 (DTO, intent) | GDD, ENGINE_EXTENSION_MAP | **nechat**; queue gating text starší než SRD-first |
| [`ARCHITECTURE_ASSESSMENT.md`](ARCHITECTURE_ASSESSMENT.md) | živá | 2026-12-06 strukturální honesty test vrstev | ARCHITECTURE.md | **nechat** (dokud není nový audit) |
| [`ALPHA_1_DEVELOPMENT_LEDGER.md`](ALPHA_1_DEVELOPMENT_LEDGER.md) | živá | Stručný Alpha/RC handoff | HISTORY_INDEX | **nechat (pointer)** |
| [`OPEN_INTENT_GAMEPLAY_ROADMAP.md`](OPEN_INTENT_GAMEPLAY_ROADMAP.md) | smíšená | Open Intent pipeline kontrakt; room fáze **FROZEN** | AGENTS, `scene_package.py`, GDD | **nechat**; banner jen |
| [`ENGINE.md`](ENGINE.md) | živá | Intent routing, quest/travel/talk pravidla | `app/engine/service.py`, CONTENT | **nechat (SSOT engine chování)** |
| [`ENGINE_EXTENSION_MAP.md`](ENGINE_EXTENSION_MAP.md) | smíšená | SRD krok 1 mapa modulů + extensibility sondy | STATE § SRD, `srd_catalog.py` | **nechat**; **sync tip box** při #1 |
| [`ENGINE_DEPENDENCY_MAP_V1.md`](ENGINE_DEPENDENCY_MAP_V1.md) | smíšená | Regrese matice po shared module (Sprint 28) | `agent-skills/blast-radius-map.md` | **sloučit** do blast-radius / ENGINE.md appendix |
| [`CONTENT.md`](CONTENT.md) | živá | Kapitola 1 lokace/questy (odkaz na `locations.py`) | design content, ENGINE | **nechat** |
| [`DEPLOYMENT.md`](DEPLOYMENT.md) | živá | Local + Telegram tunnel + PG/Alembic | README, NIGHTLY_CLOUD | **nechat** |
| [`ARCHITECTURE.md`](ARCHITECTURE.md) | živá | Runtime vrstvy + ScenePackage autorita | GDD, ENGINE | **nechat** |
| [`docs/RULESET_v1.md`](RULESET_v1.md) | smíšená | Stub → [`design/RULESET_v1.md`](../design/RULESET_v1.md) | design RULESET | **nechat stub** nebo redirect-only |
| [`CLOSED_ALPHA_PLAYTEST_NOTES.md`](CLOSED_ALPHA_PLAYTEST_NOTES.md) | živá | W1–W11 + invite checklist | TELEGRAM_PHONE_QA | **nechat (SSOT invite)** |
| [`TELEGRAM_PHONE_QA.md`](TELEGRAM_PHONE_QA.md) | živá | Device log tabulka | CLOSED_ALPHA | **nechat** |
| [`FRIENDS_PLAYTEST_GUIDE.md`](FRIENDS_PLAYTEST_GUIDE.md) | živá | CS+EN handout pro přátele | CLOSED_ALPHA | **nechat** |
| [`PRODUCT_FUN_THESIS.md`](PRODUCT_FUN_THESIS.md) | živá | Fun/retention + RC feel checklist | CORE_LOOP | **nechat** |
| [`LOCATION_ART_BRIEFS.md`](LOCATION_ART_BRIEFS.md) | živá | Commission pack destiček 2–9 | visual-reference | **nechat** |
| [`PRIVACY_AND_DATA.md`](PRIVACY_AND_DATA.md) | živá | Draft privacy + DELETE API map | `app/api.py` legal routes | **nechat** |
| [`docs/agent-skills/**`](agent-skills/README.md) (**18×** MD) | živá | 15 operating skills + README | AGENTS, `.cursor/rules/` | **nechat (SSOT agent proces)** |
| [`docs/queue-dod-contracts.json`](queue-dod-contracts.json) | živá | DoD 17–30 machine registry | STATE § DoD | **nechat** |
| [`docs/archive/sprints/SPRINT_*.md`](archive/sprints/SPRINT_12_INTERNAL_PLAYTEST_ACCEPTANCE.md) (**51×**) | mrtvá (archiv) | Sprint acceptance/report archiv | HISTORY_INDEX, pytest názvy | **moved 2025-12-10** → `docs/archive/sprints/` |
| [`MASTER_PLAN_STATUS.md`](MASTER_PLAN_STATUS.md) | mrtvá | Starý master-plan status + SHAs | DOC_TRUTH_MAP, STATE | **smazat-kandidát**; odkaz v HISTORY |
| [`PRODUCT_REALITY_CHECK.md`](PRODUCT_REALITY_CHECK.md) | mrtvá | Listopad 2025 audit | `product-reality-check-screenshots/` (živé PNG) | **archiv**; složka screenshotů **nechat** |
| [`CLOSED_BETA_*`](CLOSED_BETA_PLAYTEST_GUIDE.md) (**2×**) | mrtvá | Closed Beta onboarding | CLOSED_ALPHA | **smazat-kandidát** nebo sloučit do ALPHA |
| [`NARRATOR_V1.md`](NARRATOR_V1.md) / [`NARRATOR_V2.md`](NARRATOR_V2.md) | mrtvá / smíšená | Narrator P1/P2 historie (`clean-main`, starý `main` SHA) | `app/narrator.py`, SPRINT_13 | **sloučit** do jednoho „Narrator contracts“ nebo archiv |
| [`QA_PLAYTEST_PROTOCOL.md`](QA_PLAYTEST_PROTOCOL.md) | živá | Jednotný fyzický Telegram / invite QA SSOT | CLOSED_ALPHA, TELEGRAM_PHONE_QA, FRIENDS | **new 2025-12-10**; nahrazuje archiv `archive/qa/PHYSICAL_*`, `TELEGRAM_MOBILE_QA_V1` |
| [`docs/archive/qa/`](archive/qa/PHYSICAL_TELEGRAM_QA_V1.md) PHYSICAL V1/V2 + MOBILE V1 | mrtvá (archiv) | Starší QA protokoly (obsah sloučen) | QA_PLAYTEST_PROTOCOL | **moved 2025-12-10** |
| [`ADVENTURE_EXPERIENCE_V1_*`](ADVENTURE_EXPERIENCE_V1_AUDIT.md) (**2×**) + [`AI_DUNGEON_MASTER_ARCHITECTURE_V1.md`](AI_DUNGEON_MASTER_ARCHITECTURE_V1.md) | mrtvá | AE-1/2/3 audit a DM vize pre-ship | SCENE_PACKAGE spec, shipped director | **archiv**; pravda v kódu + SCENE_PACKAGE §1 |
| [`SCENE_PACKAGE_V1_SPEC.md`](SCENE_PACKAGE_V1_SPEC.md) | smíšená | Detailní ScenePackage V1 spec @ starý SHA | `scene_package.py`, OPEN_INTENT | **nechat** dokud není přepsáno; sync reconciliation § |
| [`SPELLCASTING_CONTRACT_V1.md`](SPELLCASTING_CONTRACT_V1.md) | smíšená | Casting kontrakty V1 | `spells.py`, sprint 31–33 | **sloučit** do ENGINE.md nebo design SPELL |
| [`COMBAT_*`](COMBAT_COMPLETE_AUDIT.md) (**6×**) + [`COMBAT_FEEL_P0_REPORT.md`](COMBAT_FEEL_P0_REPORT.md) | mrtvá | Combat audity/specs pre-Alpha | ENGINE, sprint 25–34 | **archiv rodina** |
| [`PRODUCT_UX_*`](PRODUCT_UX_AUDIT_V1.md) + [`PRODUCT_GAP_REGISTER_V1.md`](PRODUCT_GAP_REGISTER_V1.md) + [`PRODUCT_EXPERIENCE_REVAMP_1_AUDIT.md`](PRODUCT_EXPERIENCE_REVAMP_1_AUDIT.md) (**4×**) | mrtvá | UX redesign audity V1 | CORE_LOOP, FANTASY_PLAY (design/) | **archiv** |
| [`GAMEPLAY_*`](GAMEPLAY_CONTRACTS_V1.md) (**2×**) | mrtvá | Gameplay completeness V1 | GDD | **archiv** |
| [`STAGING_*`](STAGING_RUNBOOK_V1.md) (**2×**) + [`DEVELOPMENT_WORKFLOW_V1.md`](DEVELOPMENT_WORKFLOW_V1.md) | smíšená | Staging/runbook + workflow V1 | DEPLOYMENT, CLOSED_ALPHA | **sloučit** do DEPLOYMENT appendix |
| [`E2E_HARNESS_CHECKPOINT_37_4.md`](E2E_HARNESS_CHECKPOINT_37_4.md) | smíšená | Harness snapshot sprint 37.4 | `frontend/e2e/run-tests.mjs`, item 16 | **nechat** do gate 16 DONE |
| [`CHAPTER_ONE_*SPRINT_11*`](CHAPTER_ONE_ACCEPTANCE_QA_SPRINT_11_3.md) (**2×**) | mrtvá | Chapter One progression sprint 11 | SPRINT_22, e2e spine | **archiv** |
| [`TEST_STRATEGY_AND_GAMEPLAY_DIAGNOSIS.md`](TEST_STRATEGY_AND_GAMEPLAY_DIAGNOSIS.md) | mrtvá | Starší test/gameplay diagnostika | ARCHITECTURE_ASSESSMENT | **archiv** |
| [`AUDIT_4b167ea_*`](AUDIT_4b167ea_REMEDIATION_REPORT.md) + [`FINAL_CHANGE_AUDIT.md`](FINAL_CHANGE_AUDIT.md) | mrtvá | Point-in-time remediations | git log | **archiv** |
| [`DESIGN_RESEARCH.md`](DESIGN_RESEARCH.md) | smíšená | Design research poznámky | GDD | **nechat** nebo přesun do `design/` |

### Priorita konsolidace (plán — bez mazání v této relaci)

1. **Sync status vrstvy:** sjednotit `REPO_STATUS_CURRENT.md` s § Snapshot (nebo ztenčit na pointer-only na STATE) — odstranit dvojí HEAD/CI/Alembic pravdu.
2. **ENGINE trojice:** aktualizovat tip v `ENGINE_EXTENSION_MAP.md` při SRD #1; `ENGINE_DEPENDENCY_MAP_V1` sloučit do `agent-skills/blast-radius-map.md` + krátký appendix v `ENGINE.md`.
3. **QA/Telegram:** jeden živý protokol (`CLOSED_ALPHA` + `TELEGRAM_PHONE_QA`); `PHYSICAL_*` / `TELEGRAM_MOBILE_QA_V1` označit archiv nebo smazat-kandidát.
4. **Muzeum sprintů:** ponechat `HISTORY_INDEX` + DOC_TRUTH banner; volitelně `docs/archive/SPRINT_*` move (51 souborů) — **ne** hromadné mazání těla.
5. **Narrator + ScenePackage:** jeden living „Director/Narrator contracts“ z `SCENE_PACKAGE_V1_SPEC` reconciliation + aktuální `narrator.py` billing; V1/V2 narrator archiv.

### Výsledek provedení (2025-12-10)

Owner-approved consolidation (**no commit** in agent pass). Local working tree tip při provedení: **`f55ab09`** (§ Snapshot výše může vést novější ověřeně zelený SHA).

| Akce | Počet / cesta |
|------|----------------|
| Sprint soubory přesunuty | **51×** `docs/SPRINT_*.md` → [`docs/archive/sprints/`](archive/sprints/) (`git mv`) |
| QA mrtvé přesunuty | **3×** → [`docs/archive/qa/`](archive/qa/) (`PHYSICAL_TELEGRAM_QA_V1.md`, `PHYSICAL_TELEGRAM_QA_V2.md`, `TELEGRAM_MOBILE_QA_V1.md`) |
| Nový QA SSOT | [`docs/QA_PLAYTEST_PROTOCOL.md`](QA_PLAYTEST_PROTOCOL.md) — sloučení archivovaných QA + odkazy na živé CLOSED_ALPHA / TELEGRAM_PHONE_QA / FRIENDS (**tyto 3 beze změny**) |
| REPO_STATUS sync | [`REPO_STATUS_CURRENT.md`](REPO_STATUS_CURRENT.md) — mirror `f55ab09` / CI **#748**, Alembic **v007**, fronta **#1 ACTIVE**; STATE jako SSOT |
| Cross-links | [`HISTORY_INDEX.md`](HISTORY_INDEX.md), [`DOC_TRUTH_MAP.md`](DOC_TRUTH_MAP.md) — pointer na `archive/sprints/` + QA_PLAYTEST_PROTOCOL |
| **~40 živých** | Beze změny obsahu (kromě REPO_STATUS reclass → pointer mirror; nový QA_PLAYTEST_PROTOCOL) |

**Zbývá smíšená (~11):** `OPEN_INTENT_GAMEPLAY_ROADMAP`, `ENGINE_EXTENSION_MAP`, `ENGINE_DEPENDENCY_MAP_V1`, `RULESET_v1` stub, `SCENE_PACKAGE_V1_SPEC`, `SPELLCASTING_CONTRACT_V1`, `STAGING_*` + `DEVELOPMENT_WORKFLOW_V1`, `E2E_HARNESS_CHECKPOINT_37_4`, `DESIGN_RESEARCH` — plán sloučení beze změny v této relaci.

### Repohygiena (2025-12-10)

Owner **repohygiena** pass (**no commit**). Cíl: root / `reports/` scratch vs [`docs/archive/temp/`](archive/temp/). **Konsolidace konflikt:** § výše (`### Výsledek provedení`) z paralelní docs relace beze změny; tento blok jen doplňuje inventuru odpadu.

| Kategorie | Akce |
|-----------|------|
| **Přesunuto (git)** | **21** položek root `tmp-*` / `tmp_*` → `docs/archive/temp/` (14× CI/diagnostic JSON+TXT, 4× agent one-off `.py`, `tmp-729-responsive/` vč. e2e-matrix + Playwright PNG) |
| **Přesunuto (untracked)** | `reports/srd_inventory_scratch.py` → `docs/archive/temp/srd_inventory_scratch.py`; odkaz v [`ENGINE_EXTENSION_MAP.md`](ENGINE_EXTENSION_MAP.md) aktualizován |
| **Smazáno (untracked, generovaný odpad)** | 53× root `tmp-*.log` / `tmp-*.zip`; 3× extrahované artifact dirs (`tmp-e2e-603-artifact/`, `tmp-visual-artifact/`, `tmp_ci_art_altar/`); `.tmp_patch.py`, `.tmp_patch2.py`, `.api_full_working_backup.py`; 8× `*.bak*` pod `app/`, `tests/`, `data/` |
| **Přeskočeno** | `docs/pr-screenshots/**`; pit/vault pytest+e2e (produkt, ne leftover); `test_flask*` (nenalezeno); tracked `*.scratch` (0); `reports/agent-local-repro.json` (**neexistuje**); bulk `reports/**` zbytek (**gitignore** — viz níže) |

**`reports/` (gitignored, neměněno hromadně):** ~800+ lokálních CI/log/matrix artefaktů ponecháno na disku; jen `srd_inventory_scratch.py` přesunuto. Doporučení owner: občasné `Remove-Item reports/*` lokálně nebo přidat `tmp-*.log` / root `tmp-*` do `.gitignore` (root `tmp-*` už nejsou tracked po tomto přesunu).

#### Druhý průchod (owner, **no commit**)

Glob/root inventura: žádné `*pomoc*`, `*pomo*`, `*pomočka*`, root `*.py`, `docs/` scratch mimo [`archive/temp/`](archive/temp/) (5× helper `.py` + CI JSON/TXT z prvního průchodu). `*pit*` / `*spell*` zásahy jen produkt (`tests/`, `frontend/e2e/*.spec.ts`, `docs/pr-screenshots/**`) — **přeskočeno**.

| Kategorie | Akce |
|-----------|------|
| **Smazáno (generovaný odpad, gitignored)** | **35×** root dot-artifacts: 2× `.aider*`; 14× `.e2e-*` (vč. spell-save sprint log); 8× `.pytest-flake*`; 8× `.pytest-sprint*` + `.pytest-out.txt` + `.pytest-run.log`; `.pytest-strict-once.txt`; `.pytest-verify-full.txt`; `.vitest-gate.txt` |
| **Přesunuto** | — (nic nového; `tmp-*` / `tmp_*` / `srd_inventory_scratch.py` už v `docs/archive/temp/` z prvního průchodu, část staged `git mv`) |
| **Přeskočeno** | `frontend/e2e/**` (vč. `support/grant-character-spells.py`, `chapter-one-e2e-helpers.ts`); `reports/**` bulk; bandit WIP / `app/` |

**Smazané cesty (relativně k root):** `.aider.chat.history.md`, `.aider.input.history`, `.e2e-api-probe-err.txt`, `.e2e-api-probe-out.txt`, `.e2e-audit-chapter.txt`, `.e2e-bw-isolated.txt`, `.e2e-full-7phase.txt`, `.e2e-full-run-sprint192.txt`, `.e2e-full-run-sprint201.txt`, `.e2e-run1-log.txt`, `.e2e-run2-log.txt`, `.e2e-spell-save.txt`, `.e2e-sprint211-run.txt`, `.e2e-sprint211-run2.txt`, `.e2e-sprint3731-full.txt`, `.e2e-sprint3731-full2.txt`, `.pytest-flake-log-run1.txt`, `.pytest-flake-run-1.txt`, `.pytest-flake-run-2.txt`, `.pytest-flake-run-4.txt`, `.pytest-flake-run-6.txt`, `.pytest-flake-run-9.txt`, `.pytest-flake-run-10.txt`, `.pytest-flake-run-11.txt`, `.pytest-out.txt`, `.pytest-run.log`, `.pytest-sprint252-full.txt`, `.pytest-sprint27-diagnosis-2026-11-11.txt`, `.pytest-sprint27-diagnosis-full.txt`, `.pytest-sprint27-diagnosis-v2.txt`, `.pytest-sprint27-diagnosis-v3.txt`, `.pytest-sprint373-fast.txt`, `.pytest-strict-once.txt`, `.pytest-verify-full.txt`, `.vitest-gate.txt`.

# Terminology glossary (living)

**Purpose:** One vocabulary for queues, layers, and SRD work so agents do not mix numbering systems or overload *layer*.  
**Authority:** On conflicts about **tip / CI**, [`NIGHTLY_DEVELOPMENT_STATE.md`](NIGHTLY_DEVELOPMENT_STATE.md) + CI beat this file. On **execution order (teď / pak)**, [`EXECUTION_SEQUENCE.md`](EXECUTION_SEQUENCE.md) beats MERGED/STATE prose; MERGED **1–10** is the **index** for row detail. Pro paralelní číslování fronty (P0–P4, „další MERGED“) používej výhradně **EXECUTION_SEQUENCE** + tabulku mapping níže — ne nové pořadí v GDD/STATE.  
**North star (condensed):** [`NORTH_STAR.md`](NORTH_STAR.md).

---

## Execution queues (use explicit labels)

| Term | Meaning | Never say without label |
|------|---------|-------------------------|
| **MERGED item** | Row **1–10** in [`MERGED_WORK_QUEUE.md`](MERGED_WORK_QUEUE.md) — **index**; lineární pořadí v [`EXECUTION_SEQUENCE.md`](EXECUTION_SEQUENCE.md). | “item 6” in chat → **MERGED 6** or **Produktová #4** with mapping below. |
| **Legacy P0–P4** | Deprecated aliases for MERGED **1–5** only. | Unqualified **P0**, **P1**, … in new docs (historical STATE logs may keep them). |
| **Master #** | Rows **1–30** in STATE § Master queue — **11–16** = structural CI; **17–30** = CPE Definition of Done. | “#16” without “master”. |
| **Produktová #** | Thematic index **#1–#6** in STATE § Produktová fronta — **subordinate to MERGED** for order. | Treating Produktová # as execution order ahead of MERGED. |
| **Queue item** | Any numbered row in an **named** queue (MERGED item, master #, Produktová #, Kapitola 1 Ekonomika #). | “task” / “ticket” for the same thing. |

### Mapping table (mandatory when citing numbers)

| Legacy | MERGED item | One-line topic |
|--------|-------------|----------------|
| P0 | **1** | CI green on tip |
| P1 | **2** | `service.py` backbone split |
| P2 | **3** | Mobile layout 320–430 px (Ch1) |
| P3 | **4** | SRD Chapter One scoped closure |
| P4 | **5** | Assembly / friend journey E2E marathons |
| — | **6** | Billing #4 (Normal narration contract) |
| — | **7** | CPE skupina **B** (master **23–26**) |
| — | **8** | CPE skupina **C** (master **27–30**) |
| — | **9** | Human acceptance (WebView) |
| — | **10** | Architecture phases 2–5 |

| Produktová # | Maps to | Notes |
|--------------|---------|--------|
| **1** | SRD step-zero landed (not a MERGED row) | **DONE** — pin → `srd_*` skeleton |
| **2a** | MERGED **3** | Mobile layout — **DONE** |
| **2b** | MERGED **4** | Ch1 SRD closure — **DONE** |
| **3** | Bandit moral slice (not MERGED) | **DONE** |
| **4** | MERGED **6** | Postgres billing **37.4** per push |
| **5** | Master **16** | Quality gate spine — **DONE** |
| **6** | Master **17–30** / CPE groups **A/B/C** | **ACTIVE** — group **A** **DONE**; **B/C** **QUEUED** |

| Master range | Role |
|--------------|------|
| **1–10** | Early structural / harness (archive in STATE table) |
| **11–16** | Structural CI / quality gate (**16** = spine registry) |
| **17–30** | CPE DoD — [`queue-dod-contracts.json`](queue-dod-contracts.json) |

---

## Delivery and evidence

| Term | Meaning |
|------|---------|
| **Atomic commit** | One logical change and one commit class; may be one of several commits that together deliver a player stage. |
| **Integrated player stage** | A coherent player experience spanning related engine, content, UI, persistence, and proof changes; verify together and batch-push its atomic commits. |
| **Vertical implementation step** | A small implementation change through the needed layers; it is not automatically a completed product stage or push boundary. |
| **Tip** / **branch tip** | Short SHA of `agent/nightly-development` HEAD; cite in STATE. |
| **Exact-SHA green** | GitHub Actions **success** on that **exact** `head_sha` (run # required for claims). |
| **CI run #** + **`head_sha`** | Mandatory evidence tuple; see [`agent-skills/ci-as-truth.md`](agent-skills/ci-as-truth.md). |
| **Invite gate** | Human WebView W1–W11 + Railway runtime SHA — **not** CI green. |
| **Built / shipped / accepted** | Implementation honesty words; avoid “done” alone. |

---

## Product line

| Term | Meaning |
|------|---------|
| **Complete Player Experience (CPE)** | Product line: Chapter One playable start→finish with world consequences on the **existing** path (no new rooms). |
| **CPE five gates** | Per-stage bar before coding: player value; integration; mechanical consequences; Mini App + engine + persistence proof; quality vs checkbox — [`AGENTS.md`](../AGENTS.md) CPE section. |
| **CPE skupina A / B / C** | **Only** master **17–30** groupings in [`queue-dod-contracts.json`](queue-dod-contracts.json) `cpe_release_groups`. **Not** machine/human acceptance. |
| **Machine acceptance** | Primary friend spine in CI (Playwright) — MERGED **5** + master **16**; **≠** WebView. |
| **Human acceptance** | Telegram WebView + Railway — MERGED **9** + skupina **C**; blocks owner release / `main` merge. |
| **Friend journey** | Primary Chapter One path in [`friend-player-journey-beats.json`](friend-player-journey-beats.json) — no API story seeds. |
| **Assembly 1** | Long E2E suite (`critical` + `journeys`); MERGED **5** **DONE** on lineage `bbdc2b0` / tip per STATE. |

---

## “Layer” — disambiguation (do not overload)

| Canonical term | Use when | Source of truth |
|----------------|----------|-----------------|
| **SOT layer** | UI vs engine vs E2E journey validation | [`agent-skills/layer-source-of-truth.md`](agent-skills/layer-source-of-truth.md); UI = `frontend-layout-stacking.md`; engine = `GAMEPLAY_CONTRACTS_V1.md` + GDD; E2E = journey beats + harness config |
| **UI layout stratum** | MERGED **3** “book page” metaphor (scene / hero bar / illustration+text / center flow / action row) | [`MERGED_WORK_QUEUE.md`](MERGED_WORK_QUEUE.md) položka 3 |
| **Acceptance axis** | Machine vs human (orthogonal to CPE A/B/C) | STATE § Acceptance vrstvy |
| **SRD import tranche** | Numbered data pipeline slice: pin/manifest → generated parity pytest → engine wiring; **2–4 landed**, **5–10 queued** before billing | `data/srd/srd51_*`, `test_srd_*_layer.py`, `app/engine/srd_*` |
| **SRD tranche 2** | **Damage types** — **LANDED** (`e1b1bcf`) | `srd_damage_facts`, `srd51_damage_type_hooks.json` |
| **SRD tranche 3** | **Equipment** — **LANDED** (`6d52158`) | `srd_equipment_facts`, `srd51_equipment_hooks.json` — **not** monsters |
| **SRD tranche 4** | **Monsters** — **HOTOVO** (`61ce4fd`) | Po equipment; nevolat „tranche 3“ pro monstra |
| **SRD tranche 5** | **Classes** — execution **head** (TEĎ) | MVP 4/12 + pin hooks |
| **SRD tranche 6** | **Races** | MVP rasy + traits |
| **SRD tranche 7** | **Skills** | `srd51_skills` parity |
| **SRD tranche 8** | **Combat / boj** | attacks, saves, action economy pin |
| **SRD tranche 9** | **Spellcasting** | slots, prep, concentration metadata |
| **SRD tranche 10** | **Spells** — **HOTOVO** (`c1d9e04`) | Ch1 vertical batch — ne bulk 319 |
| **Extension priority P0/P1/P2** | **Only** inside [`ENGINE_EXTENSION_MAP.md`](ENGINE_EXTENSION_MAP.md) entity table (Ch1 spine priority) | **Not** MERGED legacy P0–P4 |

**Avoid:** unqualified *layer*, *vrstva*, or *L2* unless the column above is named in the same sentence.

---

## SRD data vocabulary

| Term | Meaning |
|------|---------|
| **Pin** | Frozen `data/srd/5e-bits-2014/` JSON facts (edition metadata). |
| **Manifest / srd51_*** | Repo manifests (`data/srd/srd51_*.json`) + CI gates — dictionary and hooks, not bulk runtime PDF load. |
| **MODELED** | Spell/effect implemented in `app/engine` resolvers (`MODELED_SPELL_EFFECTS`), not catalog-only. |
| **SRD-A / SRD-B / SRD-C** | Historical labels: A = engine skeleton landed; B = extension map inventář; C = MERGED **4** closure gate — **DONE**. |

---

## Billing and release

| Term | Meaning |
|------|---------|
| **Billing #4** | MERGED **6** / Produktová **#4** — prove Normal narration billing on Postgres **per push** without changing the Lite/Normal **contract**. |
| **Billing contract** | Lite free; Normal paid narration boundaries in GDD + engine — queue work **preserves** it; GDD vision line does not cancel MERGED **6**. |
| **Release north star** | Master **30** — friends vertical slice accepted on production WebView; condensed in [`NORTH_STAR.md`](NORTH_STAR.md). |
| **Product north star** | GDD § Product vision — adventure in Telegram, not an AI feature demo. |

---

## Commits and docs

| Term | Meaning |
|------|---------|
| **Commit class** | `harness-ci`, `product-ui`, `engine-backend`, `docs-rules`, `ci-fix-only` — one per commit. |
| **STATE** | [`NIGHTLY_DEVELOPMENT_STATE.md`](NIGHTLY_DEVELOPMENT_STATE.md) — operational handoff. |
| **DOC_TRUTH_MAP** | Living vs historical doc index. |

---

## Changelog

| Date | Change |
|------|--------|
| 2025-12-12 | SRD tranche **2–10** definitions; 4=monsters head; billing after block. |
| 2025-12-12 | EXECUTION_SEQUENCE supersedes parallel queue numbering for order. |
| 2025-12-12 | Initial glossary — queue consolidation, layer disambiguation, SRD tranche naming (owner docs rebuild). |

# Merged work queue (owner + gap check)

**Living queue** for `agent/nightly-development`. Canonical operational snapshot still [`NIGHTLY_DEVELOPMENT_STATE.md`](NIGHTLY_DEVELOPMENT_STATE.md); this doc is the **ordered execution list** after the **2025-12-11 owner priority reorder** (CI green → server backbone → mobile layout 320–430px → Chapter One SRD scope → Assembly / journey E2E).

**Worker halt:** No parallel CI-fix streams and no second agent on this branch ([`STATE` § Single-writer](NIGHTLY_DEVELOPMENT_STATE.md)). **P0** `ci-fix-only` / harness repair is **ACTIVE** until tip CI is green; do not start **P1** product splits, **P2** layout slices, or bulk SRD import while **P0** failure classes remain open.

**Architecture assessment:** SRD/module placement and spine gaps — [`ENGINE_EXTENSION_MAP.md`](ENGINE_EXTENSION_MAP.md), [`AI_DUNGEON_MASTER_ARCHITECTURE_V1.md`](AI_DUNGEON_MASTER_ARCHITECTURE_V1.md) (DM layers vs engine authority).

### Worker auto-advance (owner standing)

After **any** task lands — commit pushed, **CI finished** (green or red on tip), or worker session ends — take the **next actionable row** in the dependency table below **without** an owner ping. Do not idle waiting for prior-sha CI success; stability gate and P0 local-full-timeout before harness **push** still apply ([`.cursor/rules/queue-auto-advance.mdc`](../.cursor/rules/queue-auto-advance.mdc), [`autonomous-backlog.md`](agent-skills/autonomous-backlog.md)).

## Dependency order (execute top → bottom)

| Order | ID | Status | Blocks |
|------:|-----|--------|--------|
| — | **SRD-A** step-zero skeleton | **LANDED** `@ b464827` (`eede4db` lineage) | — |
| — | **ARCH-1.1–1.3** journal SSOT | **LANDED** (`0495041`, `2258e84`, `46a477b`) | — |
| — | **SRD-B** ENGINE_EXTENSION_MAP + STATE inventář | **LANDED** (doc-only) | — |
| — | **Assembly 1 beat-rewrite batches** (A1 spine/API/combat journal asserts) | **LANDED** `@ eb8bcab` (`4cac1e7`…`eb8bcab` harness-ci batches 1–6) | — |
| **1** | **P0 — In-flight CI fixes** | **ACTIVE** | P1, P2, P3, Assembly journey runs |
| **2** | **P1 — Server backbone** | **QUEUED** (after P0 green) | P2 layout, P3 breadth, Assembly resume |
| **3** | **P2 — Mobile layout (320–430px)** | **QUEUED** (after P0 green; **vrstveně** with P1 plan/slices) | P3 breadth; Assembly journey |
| **4** | **P3 — SRD 5.1 Chapter One player-facing** | **QUEUED** (after P1 plan + first slice; after P2 layout slices) | full-catalog SRD; Assembly journey |
| **5** | **P4 — Assembly 1 / journey E2E** | **BLOCKED** until **P0 green + P1 + P2 + P3** gates | release C, acceptance B |
| 6 | **Billing #4** | QUEUED | release C |
| 7 | **CPE 23–26** | QUEUED | release C |
| 8 | **Release C 27–30** | QUEUED | acceptance B |
| 9 | **Acceptance B** | QUEUED | human invite gate |
| 10 | **Architecture phases 2–5** (umbrella) | QUEUED | see § Architecture phases |

### Pivot notes (2025-12-11 owner reorder)

- **Canonical sequence:** **(1) tip CI green** on in-flight defects → **(2) split ~3500-line server monolith** (`app/engine/service.py` and/or `app/api.py` — identify in split **plan** first; **Continue** / navigation stays under engine authority) → **(3) fix broken UI layout on 320–430px** (Chapter One shop/market, shrine, combat — not full redesign; SOT [`frontend-layout-stacking.md`](frontend-layout-stacking.md)) → **(4) SRD 5.1 integration scoped to Chapter One player-facing classes and spells only** (full pin catalog deferred) → **(5) resume Assembly / full journey E2E** only after gates **1–4**.
- **P0 failure classes (in flight, working tree):** fighter **Second Wind** journal assert (`fighter-dueling-finish.spec.ts`); wizard/cellar **`defeatBellWardenViaUiOnly`** combat loop / engage economy (`alpha-chapter-ui-stage-cellar`, helpers); narrator **billing-tier log dedupe** — `log_offline_builtin` **once per tier** (`app/ai/fallback_logging.py` + `tests/test_narration_fallback_logging.py`). **Cleric** `cleric-channel-finish` Bell Warden loop — harness landed (local dedicated spec exit 0); CI on tip pending.
- **Assembly beat rewrites:** journal beat-first asserts on spine, vault/pit, API combat, market, aftermath specs — **DONE** on tip lineage through **`eb8bcab`**. **Journey runs / dedicated E2E resume** remain **BLOCKED** until P0 CI green + P1 backbone + P2 mobile layout + P3 Ch1 SRD scope — not because beat batches are missing, but because owner gates full Assembly behind backbone + layout + scoped SRD.
- **P2 layout evidence:** alpha chapter + spine PR screenshot visual inspection on tip lineage **`7c47b66`** — composer/action deck vs narrative overlap, Scene cards, quest pills, horizontal action overflow; immersive + journal modes (320/375/430px captures under `docs/pr-screenshots/`).
- **Rejected:** assert weakening; bulk SRD import before Ch1 scope; journey marathon while tip CI is red on P0 classes.

---

## P0 — In-flight CI fixes (**ACTIVE**)

**Goal:** CI green on `agent/nightly-development` tip (`eb8bcab` + P0 commits).

**Process (owner standing — journey / harness CI):** Before **any** `harness-ci` or `ci-fix-only` **push** that touches journey specs (`chapter-one-complete-ui`, `cleric-channel-finish`, `wizard-cantrip-finish` / cellar stage, `fighter-dueling-finish`, critical-journey suite phases), run **every affected spec locally at full Playwright timeout** (no shortened agent wait) and record **command + exit 0 + duration**. Do not push partial or unverified harness work. `docs-rules` updates for this queue may land **after** local green **or** in a **separate commit** after the harness-ci commit (never docs-only claims of “fixed” before the green local run).

| Theme | Typical paths | Notes |
|-------|---------------|--------|
| ~~Cleric channel Bell Warden UI loop~~ | `cleric-channel-finish.spec.ts`, `chapter-one-e2e-helpers.ts` | **LANDED** (harness-ci): `completeBellWardenBossViaUI` cleric deck — Bless / Sacred Flame / Inflict / heal slots; **not** Turn Undead on Warden; local `cleric-channel-finish` exit 0 |
| Fighter complete-ui Bell Warden + hub rest | `chapter-one-complete-ui.spec.ts`, `chapter-one-complete-ui-helpers.ts`, `chapter-one-e2e-helpers.ts` | Fighter via `completeBellWardenBossViaUI` action-id deck (not pre-loop `resolveOpenCombatViaUi`); `recoverAtSafeHubViaUi` must not spin duplicate composer rests |
| Fighter Second Wind journal | `fighter-dueling-finish.spec.ts`, journal helpers | Assert against authoritative beats / reload, not helper timing alone |
| Wizard cellar Bell Warden UI loop | `alpha-chapter-ui-stage-cellar.spec.ts`, `chapter-one-complete-ui-helpers.ts` | `defeatBellWardenViaUiOnly` — engage economy / **End turn** before attack loop ([`SPRINT_P0_2_BELL_WARDEN_COMPLETE.md`](SPRINT_P0_2_BELL_WARDEN_COMPLETE.md)) |
| Critical journey `chapter-one-complete-ui` | `chapter-one-complete-ui.spec.ts` | Primary fighter path post-`captive_free`: heal-at-hub + Warden defeat within journey budget |
| Narrator billing-tier log dedupe | `app/ai/fallback_logging.py`, `tests/test_narration_fallback_logging.py` | `log_offline_builtin` once per tier |

**Commit class:** `ci-fix-only` / `harness-ci` vs `engine-backend` per clean-commits; max two fix-forward per failure class.

---

## P1 — Server backbone (**QUEUED**)

**Goal:** Reduce ~3500-line monolith risk; **plan first**, then vertical slices.

1. **Identify** primary monolith file (`service.py` vs `api.py`) with line-count evidence and import graph.
2. **Split plan** doc (module boundaries, no second action engine).
3. **Continue / Map / Quests navigation** — engine authority only; UI consumes contract payloads.

**Commit class:** `engine-backend` or `docs-rules` for plan; no mixed UI+harness in same commit as split.

---

## P2 — Mobile layout 320–430px (**QUEUED**)

**Title:** Fix broken UI layout on smaller displays (320–430px).

**Evidence:** Alpha chapter + spine PR screenshots — visual inspection on lineage **`7c47b66`** — overlap **composer / action deck** vs narrative, **Scene** cards, **quest pills**, **horizontal action overflow**; **immersive** + **journal** modes. Reference screenshots: `docs/pr-screenshots/alpha-chapter-ui/`, `docs/pr-screenshots/chapter-one-spine/` at 320/375/430px where captured.

**Source of truth:** [`frontend-layout-stacking.md`](frontend-layout-stacking.md) (z-index, stacking, hit-testing, **scroll ownership** for the middle layer, **fixed bottom action chrome**) — defects fixed at SOT in the same pass, not one-off E2E patches.

### Ideal layout vision (owner target state)

**Metaphor:** a **book with controls** at the edges — not a **dashboard** of competing panels. The scene is the page; chrome stays thin and predictable.

| Layer | Target | Anti-pattern (current defects) |
|-------|--------|--------------------------------|
| **Scene shell** | Play surface fills **almost the entire** viewport (320–430px); minimal dead margin; one primary scroll owner for story content | Fat framed “card” that shrinks the scene; multiple nested scroll regions fighting for height |
| **Hero stats** | **Thin strip** along the top (HP, key combat/exploration readouts) — readable, not interactive bulk | Fat hero **panel** that steals vertical space from illustration + text |
| **Illustration + narrative** | **Side by side** on wider narrow widths (e.g. upper 375–430px band when art + copy both fit); **stack** (art then text, or text-first per SOT) when width demands — **illustration and body text both visible without hiding each other** in the same viewport beat | Illustration buried under stats; narrative pushed below fold; composer/action deck overlapping the plate |
| **Middle layer** | Single **scrollable** story column (journal beats, scene copy, cards) between top strip and bottom actions; Scene cards / quest pills **inside** that flow without horizontal overflow | Quest pills / Scene cards breaking layout; horizontal action overflow eating narrative width |
| **Actions** | **Small fixed row** at the **bottom** — primary choices, composer send, combat action deck entry — **fixed height budget**; never grows to consume middle scroll space | Expanding action area, composer deck, or pill rows that **eat** the middle layer or cover narrative |

**Acceptance feel (per screen family):** at 320, 375, and 430px widths, player can read the current beat and see available actions **without** overlapping hit targets; reload does not change stacking order (SOT).

**Scope (Chapter One, not full redesign):**

| Screen family | Layout fix focus (vision → concrete) |
|---------------|--------------------------------------|
| Shop / market | Bottom **fixed** action/pill row; narrative + vendor plate in **middle scroll**; no dashboard-style stat blocks |
| Shrine | Scene cards + choices in middle layer; top **strip** only for hero readouts; bottom row for commits |
| Combat main | Thin top strip; log/resolution in scroll middle; **action deck** fixed bottom — deck/composer must not overlap narrative ([`frontend-layout-stacking.md`](frontend-layout-stacking.md)) |

**Out of scope:** full fantasy P4 chrome rewrite, new locations, z-index hacks without SOT update, assert weakening to hide overlap.

**Commit class:** `product-ui` per screen family; no mixed `frontend/e2e/**` harness repair in same commit; mobile widths validated in browser (Playwright ≠ WebView).

**Gate:** After **P0** green; may **interleave** with **P1** plan/doc slices; complete P2 before declaring **P3** SRD closure or unblocking **P4** journey marathon.

---

## P3 — SRD 5.1 Chapter One player-facing (**QUEUED**)

**Scope:** Complete integration for **MVP Chapter One classes/spells** (Fighter, Rogue, Cleric, Wizard + modeled spells scenes need) — not full **319** spell / **334** monster catalog.

- Builds on **SRD-A** landed skeleton (`b464827`, `eede4db`) and **SRD-B** inventář.
- **SRD-C** vertical slices remain scene-driven; **P3** = closure of Ch1-facing gaps in [`ENGINE_EXTENSION_MAP.md`](ENGINE_EXTENSION_MAP.md) / § SRD v STATE.

**Deferred:** bulk pin import, non–Chapter One classes, magic item catalog.

---

## SRD track (landed + P3)

### SRD-A — Step-zero skeleton (engine-backend)

- **Status:** **LANDED** — tip `b464827` `engine-backend(srd): pin authority for class saves, race speed, monster mods, weapon dice` (builds on `eede4db` spell effects, monster traits/positioning, class hit die, equipment finesse).
- **Scope landed:** monsters, class, equipment, **conditions**, **saves**, **race speed**, **weapon damage / finesse**, spells/combat SRD indexes (`app/engine/srd_*`, pinned `data/srd/srd51_*`, extract scripts, `tests/test_srd_*`).
- **CI:** verify Actions on landed SHAs per [`STATE`](NIGHTLY_DEVELOPMENT_STATE.md) / ci-as-truth; this doc does not claim green without run # + SHA.

### SRD-B — ENGINE_EXTENSION_MAP + STATE inventář

- **Status:** **LANDED** (doc-only; sync with `b464827` / `eede4db` `srd_*` modules).
- **Scope:** Align [`ENGINE_EXTENSION_MAP.md`](ENGINE_EXTENSION_MAP.md) rows with landed `srd_*` modules; refresh STATE § SRD inventář counts; **no** hromadný spell/monster import.
- **Commit class:** `docs-rules` only.

### SRD-C — Vertical spell/monster slices (scene-driven)

- **Status:** **Absorbed into P3** for Chapter One player-facing closure; additional scenes queue after P3 gate.
- **Scope:** Add mechanics only when Chapter One journey needs them (GDD CONTRADICTIONS respected).

---

## Architecture — journal SSOT (phases 1.x)

Backend **persisted journal rows** and **resolution_json** are authoritative; client merge/dedupe must not drop structured beats on SSE refresh.

| Step | Title | Status | Deliverable |
|------|--------|--------|-------------|
| **1.1** | Journal authority contract | **LANDED** `0495041` | [`journal-authority-contract.md`](journal-authority-contract.md) + client `chronicle` / `journalFormat` merge rules + Vitest **10/10** |
| **1.2** | Engine → API journal parity | **LANDED** `46a477b` | `events.resolution_json` + GET `/events` reload (`bell_warden_bell_chorus`); API skips re-finalize after `resolve_action`; idempotent finalize |
| **1.3** | Play UI consumer audit | **LANDED** `2258e84` | `chronicle` story/mechanical helpers, `patchPendingJournalEvent`, combat moment authority; Vitest **29** journal suite |

### Architecture phases 0–5 (umbrella backlog)

| Phase | Focus | Status |
|-------|--------|--------|
| 0 | Engine vs content separation (standing) | ONGOING |
| 1 | Journal / event SSOT (1.1–1.3) | **LANDED** (`46a477b` closes 1.2) |
| 2 | ScenePackage + Open Intent wiring audit | QUEUED (after P1 plan) |
| 3 | Persistence reload contracts | QUEUED |
| 4 | Narrator/billing boundaries | QUEUED (P0 touches log dedupe only) |
| 5 | Campaign memory facts (no second store) | QUEUED |

---

## Assembly 1 — journey CI (harness-ci) **BLOCKED** (P4)

**Prerequisites (owner gates):** **P0** tip CI green → **P1** backbone split underway → **P2** mobile layout (320–430px) on Ch1 shop/shrine/combat → **P3** Chapter One SRD player-facing scope met.

**Beat-rewrite batches:** **LANDED** on tip through **`eb8bcab`**:

| Batch | SHA (lineage) | Theme |
|-------|----------------|--------|
| 1 | `4cac1e7` | spine and vault pit beat-first journal asserts |
| 2–6 | `4b036b6`…`eb8bcab` | API combat, market, aftermath, Appendix B journal authority |

**When unblocked:** run residual journey shards (Bell Chorus reload, cellar spine budget, `captive_free`) in order **A1.a → A1.b → A1.c** — fix **data path** first per [`journal-authority-contract.md`](journal-authority-contract.md); no assert weakening.

| Sub-step | Failure class | Typical paths | Notes |
|----------|---------------|---------------|-------|
| **A1.a** | Bell Chorus / hybrid Warden journal read | `chapter-one-complete-ui-helpers.ts`, journal assertions | Engine beats before helper tweaks |
| **A1.b** | Stream refresh / pending journal merge | `chapter-one-e2e-helpers.ts`, harness timing | Pair with ARCH-1.2 |
| **A1.c** | Residual dedicated shard / flex (`captive_free`, cellar spine) | `chapter-one-complete-ui.spec.ts`, `run-tests.mjs` | After A1.a–b |

---

## Billing #4

- **Status:** QUEUED (after P0–P3 gates for product focus; structural **12 PARTIAL** in STATE).
- **Scope:** Normal narration billing contract intact; no GEN-1 settlement without owner approval.

---

## CPE master queue 23–26

| Item | Theme | Status |
|------|--------|--------|
| 23 | Skill challenges / evidence persistence | per STATE master queue |
| 24 | Background features | per STATE |
| 25 | Action economy | per STATE |
| 26 | Racial traits | per STATE |

(Detail rows remain in STATE § **Master queue** / `queue-dod-contracts.json` — this doc fixes **order**, not duplicate DoD tables.)

---

## Release candidate C — items 27–30

Structural / quality gates **27–30** per [`queue-dod-contracts.json`](queue-dod-contracts.json) and STATE § Definition of Done. **QUEUED** after Assembly 1 stabilizes tip CI.

---

## Acceptance layer B

Human WebView + Railway SHA invite gate; Playwright ≠ Telegram WebView. **QUEUED**; does not block **P0–P3** coding.

---

## Changelog

| Date | Change |
|------|--------|
| 2025-12-11 | Created merged queue; SRD-A **LANDED** `eede4db`; ARCH-1.1 **LANDED** `0495041`; Assembly 1 re-queued next. |
| 2025-12-11 | ARCH-1.3 **LANDED** `2258e84`; Assembly blocked on **ARCH-1.2**. |
| 2025-12-11 | **Call pivot:** SRD-A `b464827`; ARCH-1.2; Assembly **LAST** until journal + SRD skeleton. |
| 2025-12-11 | **ARCH-1.2 LANDED** `46a477b`; Assembly harness-ci unblocked for beat batches. |
| 2025-12-11 | Owner halt (superseded): Playwright stopped pending push batch. |
| 2025-12-11 | **Owner priority reorder:** **P0** CI fixes **ACTIVE**; **P1** backbone; **P2** Ch1 SRD; **P4** Assembly/journey **BLOCKED** until 1–3; beat batches **LANDED** `eb8bcab`. |
| 2025-12-11 | **P2 mobile layout** inserted (320–430px, evidence `7c47b66`, `frontend-layout-stacking.md` SOT); former **P2** SRD → **P3**; **P4** blocked until P0–P3. |
| 2025-12-11 | **P2 ideal layout vision** — book-with-controls target (thin top strip, scroll middle, fixed bottom actions; Ch1 market/shrine/combat) — expanded in § P2 (`ea6eb95` lineage). |
| 2025-12-11 | **Worker auto-advance** — persistent MERGED_WORK_QUEUE progression without owner ping; `queue-auto-advance.mdc` + skill mirror. |
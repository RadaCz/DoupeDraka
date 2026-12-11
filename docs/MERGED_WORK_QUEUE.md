# Merged work queue (owner + gap check)

**Living queue** for `agent/nightly-development`. Canonical operational snapshot still [`NIGHTLY_DEVELOPMENT_STATE.md`](NIGHTLY_DEVELOPMENT_STATE.md); this doc is the **ordered execution list** after the 2025-12-11 pivot (SRD step-zero land, journal SSOT, **Assembly 1 journey CI last**).

**Worker halt:** No parallel CI-fix streams and no second agent on this branch ([`STATE` § Single-writer](NIGHTLY_DEVELOPMENT_STATE.md)). Harness/CI repair commits only when **Assembly 1** is **unblocked** and explicitly the active row (or an explicit `ci-fix-only` sub-step under A1.a–A1.c).

**Architecture assessment:** SRD/module placement and spine gaps — [`ENGINE_EXTENSION_MAP.md`](ENGINE_EXTENSION_MAP.md), [`AI_DUNGEON_MASTER_ARCHITECTURE_V1.md`](AI_DUNGEON_MASTER_ARCHITECTURE_V1.md) (DM layers vs engine authority).

## Dependency order (execute top → bottom)

| Order | ID | Status | Blocks |
|------:|-----|--------|--------|
| 1 | **SRD-A** step-zero skeleton (full pin) | **LANDED** `@ b464827` (spells lineage `eede4db`) | Assembly 1 prerequisites met |
| 2 | **ARCH-1.1** journal authority contract + client rehydrate | **LANDED** `@ 0495041` | Assembly 1 (contract doc only until 1.2) |
| 3 | **ARCH-1.3** Play UI read path uses contract only | **LANDED** `@ 2258e84` | — |
| 4 | **ARCH-1.2** engine → API journal payload parity | **LANDED** `@ 46a477b` | Assembly 1 unblocked |
| 5 | **SRD-B** ENGINE_EXTENSION_MAP + STATE inventář | **LANDED** (doc-only; owner halt closed remaining sync) | SRD-C |
| 6 | **Assembly 1** journey CI (harness-ci) | **BLOCKED** — owner halt; **no E2E** until push approved | release C, acceptance B |
| 7 | **Billing #4** | QUEUED | release C |
| 8 | **CPE 23–26** | QUEUED | release C |
| 9 | **Release C 27–30** | QUEUED | acceptance B |
| 10 | **Acceptance B** | QUEUED | human invite gate |
| 11 | **Architecture phases 2–5** (umbrella) | QUEUED | see § Architecture phases |

**Pivot notes (2025-12-11 call)**

- **Assembly 1 is last** among the current spine/journal unblockers. Run it only after **(a)** full SRD step-zero skeleton is **LANDED** (`b464827` tip of the `eede4db` spell/combat lineage) **and** **(b)** the **journal authority contract is complete end-to-end** — contract doc (**ARCH-1.1**), client read path (**ARCH-1.3**), and **engine → API resolution beats in persisted events** (**ARCH-1.2**).
- **Rejected:** early harness/helper patching on Bell Chorus, cellar spine timeouts, or `captive_free` while events still lack authoritative structured truth. CI failures there are treated as **symptoms of missing `resolution.beats` (or equivalent schema fields) on server rows**, not as flaky Playwright helpers — fix the data path per [`journal-authority-contract.md`](journal-authority-contract.md), then sequence **A1.a → A1.b → A1.c**.
- **SRD-B** is **documentation-only** and may proceed **in parallel** with **ARCH-1.2** (no engine import marathon).
- **CI fix halted flag:** harness/CI repair **remains paused** until Assembly 1 unblocks; no assert weakening.
- **Owner halt (2025-12-11):** Playwright **stopped** (do not run `alpha-chapter-ui-stage-cellar` or other E2E). Push spine commits only on **owner approval**; local harness commit `a162508` is **not** part of default push batch.

---

## SRD track

### SRD-A — Step-zero skeleton (engine-backend)

- **Status:** **LANDED** — tip `b464827` `engine-backend(srd): pin authority for class saves, race speed, monster mods, weapon dice` (builds on `eede4db` spell effects, monster traits/positioning, class hit die, equipment finesse).
- **Scope landed:** monsters, class, equipment, **conditions**, **saves**, **race speed**, **weapon damage / finesse**, spells/combat SRD indexes (`app/engine/srd_*`, pinned `data/srd/srd51_*`, extract scripts, `tests/test_srd_*`).
- **CI:** verify Actions on `b464827` per [`STATE`](NIGHTLY_DEVELOPMENT_STATE.md) / ci-as-truth; this doc does not claim green without run # + SHA.

### SRD-B — ENGINE_EXTENSION_MAP + STATE inventář

- **Status:** **LANDED** (doc-only; sync with `b464827` / `eede4db` `srd_*` modules).
- **Scope:** Align [`ENGINE_EXTENSION_MAP.md`](ENGINE_EXTENSION_MAP.md) rows with landed `srd_*` modules; refresh STATE § SRD inventář counts; **no** hromadný spell/monster import.
- **Commit class:** `docs-rules` only.

### SRD-C — Vertical spell/monster slices (scene-driven)

- **Status:** QUEUED (after SRD-B).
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
| 2 | ScenePackage + Open Intent wiring audit | QUEUED |
| 3 | Persistence reload contracts | QUEUED |
| 4 | Narrator/billing boundaries | QUEUED |
| 5 | Campaign memory facts (no second store) | QUEUED |

---

## Assembly 1 — journey CI (harness-ci) **ACTIVE** (A1.a first)

**Unblock when:** **SRD-A** **LANDED** + **ARCH-1.1** contract + **ARCH-1.3** client + **ARCH-1.2** engine/API parity. **Do not** weaken E2E asserts. Split commits: `harness-ci` vs `product-ui`.

**Failure interpretation (owner call):** Red dedicated journey shards (wizard **Bell Chorus** / Warden Wisdom save beats, **chapter-one spine cellar** ~**720s** budget, **`captive_free`** critical phase) indicate **missing or incomplete authoritative event payload** (`resolution.beats`, saves, phase markers) on reload/stream — **not** primary harness timing bugs. **Early harness-only patches are rejected**; land ARCH-1.2 first, then fix journeys in order below.

Three **separate sub-steps** (one repair theme per commit, max two fix-forward per failure class):

| Sub-step | Failure class | Typical paths | Notes |
|----------|---------------|---------------|-------|
| **A1.a** | Bell Chorus / hybrid Warden journal read | `chapter-one-complete-ui-helpers.ts`, journal assertions | Engine must emit `bell_warden_bell_chorus` beats before assert tweaks |
| **A1.b** | Stream refresh / pending journal merge | `chapter-one-e2e-helpers.ts`, harness timing | Pair with landed ARCH-1.2 parity |
| **A1.c** | Residual dedicated shard / flex (`captive_free`, cellar spine) | `chapter-one-complete-ui.spec.ts`, `run-tests.mjs`, project config | Only after A1.a–b |

---

## Billing #4

- **Status:** QUEUED.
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

Human WebView + Railway SHA invite gate; Playwright ≠ Telegram WebView. **QUEUED**; does not block coding on prior rows.

---

## Changelog

| Date | Change |
|------|--------|
| 2025-12-11 | Created merged queue; SRD-A **LANDED** `eede4db`; ARCH-1.1 **LANDED** `0495041`; Assembly 1 re-queued next. |
| 2025-12-11 | ARCH-1.3 **LANDED** `2258e84` — Play UI journal authority read path; Assembly 1 blocked on **ARCH-1.2**. |
| 2025-12-11 | **Call pivot:** SRD-A tip **LANDED** `b464827`; **ARCH-1.2 ACTIVE**; **SRD-B** doc-only **parallel**; **Assembly 1 LAST/BLOCKED** until full SRD skeleton + journal authority complete; explicit event-truth vs helper-flake stance; A1.a→A1.b→A1.c after ARCH-1.2. |
| 2025-12-11 | **ARCH-1.2 LANDED** (local) — engine/API journal parity: skip API re-finalize after `resolve_action`, idempotent `finalize_turn_resolution`, GET `/events` Bell Chorus beat proof in `test_journal_resolution_parity.py`; Vitest journal **19/19**; Assembly 1 unblocked on harness-ci slice (no E2E in this commit). |
| 2025-12-11 | **ARCH-1.2** local: API `engine_resolved_turn` skip + idempotent finalize; pytest journal parity **2/2**; Vitest journal **13/13**. |
| 2025-12-11 | **Owner halt:** SRD-B inventář sync closed; Playwright stopped; Assembly **BLOCKED** pending owner-approved push (exclude `a162508` harness by default). |
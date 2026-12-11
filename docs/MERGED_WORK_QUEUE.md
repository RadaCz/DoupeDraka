# Merged work queue (owner + gap check)

**Living queue** for `agent/nightly-development`. Canonical operational snapshot still [`NIGHTLY_DEVELOPMENT_STATE.md`](NIGHTLY_DEVELOPMENT_STATE.md); this doc is the **ordered execution list** after the 2025-12-11 pivot (SRD step-zero lead, SSOT before full E2E marathon).

**Worker halt:** No parallel CI-fix streams and no second agent on this branch ([`STATE` § Single-writer](NIGHTLY_DEVELOPMENT_STATE.md)). CI repair commits only when the active row is **Assembly 1** (or an explicit `ci-fix-only` sub-step).

**Architecture assessment:** SRD/module placement and spine gaps — [`ENGINE_EXTENSION_MAP.md`](ENGINE_EXTENSION_MAP.md), [`AI_DUNGEON_MASTER_ARCHITECTURE_V1.md`](AI_DUNGEON_MASTER_ARCHITECTURE_V1.md) (DM layers vs engine authority).

## Dependency order (execute top → bottom)

| Order | ID | Status | Blocks |
|------:|-----|--------|--------|
| 1 | **SRD-A** step-zero land | **LANDED** `@ eede4db` | journal SSOT, SRD-B, Assembly 1 |
| 2 | **ARCH-1.1** journal authority contract + client rehydrate | **LANDED** `@ 0495041` | Assembly 1 (Bell/journal E2E), ARCH-1.2–1.3 |
| 3 | **ARCH-1.2** engine event → journal payload parity | QUEUED | ARCH-1.3 |
| 4 | **ARCH-1.3** Play UI read path uses contract only | **LANDED** `@ 2258e84` | CPE depth |
| 5 | **SRD-B** ENGINE_EXTENSION_MAP sync + inventář | QUEUED | SRD-C |
| 6 | **Assembly 1** (harness-ci) | **RE-QUEUED** (was DEPRIORITIZED during SRD) | release C, acceptance B |
| 7 | **Billing #4** | QUEUED | release C |
| 8 | **CPE 23–26** | QUEUED | release C |
| 9 | **Release C 27–30** | QUEUED | acceptance B |
| 10 | **Acceptance B** | QUEUED | human invite gate |
| 11 | **Architecture phases 0–5** (umbrella) | QUEUED | see § Architecture phases |

**Pivot notes**

- **SRD step-zero** leads over restarting the full chapter-one E2E marathon unless **Assembly 1** is explicitly next (after ARCH-1.1).
- **CI fix halted flag:** harness/CI repair **paused** while SRD-A + ARCH journal SSOT ran; resume only via **Assembly 1** sub-steps below.
- **Assembly 1** was **DEPRIORITIZED** during SRD land; **re-listed** here after `eede4db`.

---

## SRD track

### SRD-A — Step-zero skeleton (engine-backend)

- **Status:** **LANDED** — `eede4db` `engine-backend(srd): authoritative SRD data for spell effects, monster traits/positioning, class hit die, equipment finesse`
- **Scope:** `app/engine/srd_*`, spells/combat/equipment/class domains, pinned `data/srd/srd51_*` indexes, extract scripts, `tests/test_srd_*`.
- **CI:** pending on push (not claimed green until Actions success on `eede4db`).

### SRD-B — ENGINE_EXTENSION_MAP + STATE inventář

- **Status:** QUEUED (after ARCH-1.1).
- **Scope:** Align [`ENGINE_EXTENSION_MAP.md`](ENGINE_EXTENSION_MAP.md) rows with landed modules; refresh STATE § SRD inventář counts; no hromadný spell/monster import.

### SRD-C — Vertical spell/monster slices (scene-driven)

- **Status:** QUEUED.
- **Scope:** Add mechanics only when Chapter One journey needs them (GDD CONTRADICTIONS respected).

---

## Architecture — journal SSOT (phases 1.x)

Backend **persisted journal rows** and **resolution_json** are authoritative; client merge/dedupe must not drop structured beats on SSE refresh.

| Step | Title | Status | Deliverable |
|------|--------|--------|-------------|
| **1.1** | Journal authority contract | **LANDED** `0495041` | [`journal-authority-contract.md`](journal-authority-contract.md) + client `chronicle` / `journalFormat` merge rules + Vitest **10/10** |
| **1.2** | Engine → API journal parity | QUEUED | Ensure resolution beats persist with same schema the contract documents |
| **1.3** | Play UI consumer audit | **LANDED** `2258e84` | `chronicle` story/mechanical helpers, `patchPendingJournalEvent`, combat moment authority; Vitest **29** journal suite |

### Architecture phases 0–5 (umbrella backlog)

| Phase | Focus | Status |
|-------|--------|--------|
| 0 | Engine vs content separation (standing) | ONGOING |
| 1 | Journal / event SSOT (1.1–1.3) | **ACTIVE** |
| 2 | ScenePackage + Open Intent wiring audit | QUEUED |
| 3 | Persistence reload contracts | QUEUED |
| 4 | Narrator/billing boundaries | QUEUED |
| 5 | Campaign memory facts (no second store) | QUEUED |

---

## Assembly 1 — harness-ci (DEPRIORITIZED → RE-QUEUED)

**After ARCH-1.2** engine journal parity (ARCH-1.1 + **1.3** client landed). Do **not** weaken E2E asserts. Split commits: `harness-ci` vs `product-ui`.

Three **separate sub-steps** (one repair theme per commit, max two fix-forward per failure class):

| Sub-step | Failure class | Typical paths | Notes |
|----------|---------------|---------------|-------|
| **A1.a** | Bell Chorus / hybrid Warden journal read | `chapter-one-complete-ui-helpers.ts`, journal assertions | SSOT first reduces flake |
| **A1.b** | Stream refresh / pending journal merge | `chapter-one-e2e-helpers.ts`, harness timing | Pair with ARCH-1.1 client fix |
| **A1.c** | Residual dedicated shard / flex | `run-tests.mjs`, project config | Only after A1.a–b |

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
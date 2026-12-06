# Architecture assessment — test layers & structural honesty

**Date:** 2026-12-06 (strategic review call)  
**Branch reviewed:** `agent/nightly-development` @ tip through `01abd75` (includes pre-friends test slice `0de9cf7`).  
**Authority:** Code + CI beat this note; update when layers materially change.

---

## Executive conclusions

| Layer / topic | Verdict |
|---------------|---------|
| **Backend** | **Strongest layer** — HTTP + real DB exercises persistence and engine authority. |
| **Frontend unit tests** | **Adequate** — wiring and contracts covered; some cast paths still thin vs combat deck. |
| **Playwright E2E** | **Adequate** — market sell loop covered; mixed API/DOM assertion style. |
| **Contract gates in CI** | **Worth keeping** — catches fixture drift and dead catalog items; not a substitute for a single source of truth. |
| **Castable vs unprepared spells (UI)** | **Clean step** — reduces UI offering actions the engine would reject. |
| **GEN-1 / optional LLM chain** | **Open — defer** — wait for green merge discipline and four-class balance before approving. |

Detail and reasoning below.

---

## Backend — strongest layer

The engine + FastAPI surface is where architectural invariants are most faithfully enforced.

**Why this judgment holds**

- Integration-style tests hit **real HTTP routes** with a **real database**, not only in-memory mocks. Example: `tests/test_market_sell_api_reload.py` registers a user, seeds market state via `Session` + encoded character payload, posts `sell healing potion` to `/characters/{id}/actions`, asserts gold/inventory on the response, then **reloads** via `GET /characters/{id}` and asserts the same persisted state.
- That pattern validates the full chain: auth → idempotency → `GameEngine.resolve_action` → encode/decode → commit → read-back. Failures here are product failures, not test harness artifacts.
- Broad `tests/test_engine.py`, combat spell suites, shop/intent tests, and director-adjacent API tests reinforce that **mechanics live in one place** (`app/engine/*`, `app/engine/service.py`) and the API is a thin authoritative boundary — aligned with `AGENTS.md`.

**Residual risk (not a weak-layer verdict):** class-balance and spell-coverage gaps are **content/rules** gaps, not missing architectural seams; they are tracked under the playability mandate in [`NIGHTLY_DEVELOPMENT_STATE.md`](NIGHTLY_DEVELOPMENT_STATE.md).

---

## Frontend unit tests — adequate (with named gaps)

Vitest coverage is sufficient for regressions on chips, combat UI, spellbook helpers, and inventory panels. It is weaker than the backend on **end-to-end client payload fidelity** for every cast entry point.

**What is in good shape (tip @ `0de9cf7`+)**

- **Combat cast string:** `frontend/src/combat/CombatActionDeck.submit.test.tsx` asserts `onAction('cast Fire Bolt at Goblin scout')` and busy/disable behavior — the real combat payload, not a stub callback.
- **Spellbook (Tools tab):** `SpellbookPanel.test.tsx` asserts exploration cast `cast Fire Bolt` via the detail sheet.
- **Cast action builder:** `spellNamesCs.test.tsx` / `spellbook.test.ts` exercise `buildCastAction` and `castBlockReasonKey`.

**Remaining gap (spell hub → engine string)**

- **ToolsScreen** wires `SpellbookPanel` → `handleCast` → `onCastAction` (`frontend/src/screens/ToolsScreen.tsx`). Panel tests cover `onCast` in isolation; there is **no Vitest** that mounts ToolsScreen and asserts the **`onCastAction` string** matches `buildCastAction` for combat vs exploration (same gap class as “wiring without integration payload”).
- **CharacterScreen** splits `castableSpellRows` vs `modeledNotReadyRows` (`castBlockReasonKey`); sheet tests focus on layout/races, not cast button → action string.

**Honest tip check (2026-12-06):** the **backend** healing-potion sell + DB reload test **is on the branch** (`tests/test_market_sell_api_reload.py`, shipped `0de9cf7`). The **combat deck cast string** test **is on the branch** as above. The assessment’s “missing” wording applies to **residual** Tools/Character cast integration, not those two shipped tests.

---

## Playwright E2E — adequate

Browser tests cover Chapter One flows, combat mandate, and market trade at a player-visible level.

**Market sell — what the spec actually does**

`frontend/e2e/market-sell-ui.spec.ts` (`Market: sell healing potion chip survives page reload`):

1. API setup: travel, buy potion, read gold/inventory.
2. UI: Adventure → market trade panel → click sell chip.
3. **Post-click state:** `expect.poll` on **`fetchCharacterState` (API)**, not DOM gold/inventory labels.
4. **`page.reload()`**, then again **`fetchCharacterState`** to assert gold up and potion gone.

So reload persistence is **well covered**; the sell confirmation path leans on **API polling** rather than asserting Play UI vitals immediately after the chip click. That is adequate for engine authority, slightly thinner on **pure UI contract** (what the player sees without opening devtools/network).

---

## Contract gates in CI — useful discipline, not structural SSOT

**Files:** `tests/test_inventory_combat_contract_gates.py`, `frontend/src/character/inventoryCombatContract.gates.test.tsx` (introduced `6c14ba2`).

**Why they help**

- They assert inventory verbs, equip parity, and sell policy against **explicit allowlists** (Ch1 quest labels, shop verbs, class weapon proficiency). When a fixture item is removed from the engine but left in UI chips, or vice versa, CI fails — this has already surfaced **drift between maintained spec lists and product code**.

**Why architecture still depends on discipline**

- The gate lists are a **second maintained spec**. They are not generated from `INVENTORY_GEAR`, `SHOP_LISTINGS`, or ScenePackage at build time. Useful safety net; if neglected, they become stale like any other doc.
- Overall cohesion: **engine is authoritative**, director/API must not invent mechanics, frontend must mirror engine capabilities — but **enforcement is review + tests + gates**, not a formal bounded context or codegen layer.

**Recommendation:** Keep gates; when changing shop/inventory/combat verbs, update gate fixtures in the **same commit** as engine/UI changes.

---

## Castable vs unprepared separation — clean direction

**Implementation locus:** `castBlockReasonKey`, `heroModeledSpellRows`, `castableSpellRows` / `modeledNotReadyRows` on Character sheet; SpellbookPanel uses the same block reasons for cast buttons.

**Why this is architecturally sound**

- Previously, UI could surface “cast” on spells that fail engine checks (unprepared, unmodeled, no slots, wrong turn). Centralizing **block reasons** in `spellbook.ts` and filtering **castable** rows removes a class of false affordances without a second casting engine.
- Backend rejection rules remain authoritative; UI becomes explanatory (`CAST_BLOCK_MESSAGES`) rather than inventing outcomes.

---

## Open question: GEN-1 / optional LLM chain

**Status:** Frozen per `AGENTS.md` and STATE — no `CampaignBlueprint` in `app/`.

**Recommendation: wait**

1. **Merge / CI discipline:** Tip carries funnel telemetry and playability WIP; merging a large optional GEN-1 branch while nightly CI is not consistently green on the **exact** product SHA compounds blockage (conflicts + failing gates + ambiguous ownership of narrative vs engine).
2. **Playability first:** Owner mandate #2–3 (four-class gaps, combat spell coverage) must land on the **existing** Open Intent → engine resolver pipeline before adding a parallel generation layer.
3. **After:** Revisit GEN-1 only with explicit owner approval, green tip CI, and a vertical slice that **does not** bypass `StructuredActionProposal` → existing resolvers.

---

## How to use this doc

- **Agents:** Read conclusions before widening test scope or approving new subsystems; prefer backend-style persistence tests for economy/inventory/combat.
- **Humans:** Pair with [`NIGHTLY_DEVELOPMENT_STATE.md`](NIGHTLY_DEVELOPMENT_STATE.md) playability order and [`DOC_TRUTH_MAP.md`](DOC_TRUTH_MAP.md) for living vs historical docs.

*No new doc system — single assessment file + STATE pointer.*
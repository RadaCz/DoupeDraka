# DESIGN_RESEARCH — Chapter One borrowables + rate-limit gate probe

**Date:** 2026-12-06  
**Scope:** Design research only. Experiments listed here are **not implemented** by the commit that lands this file.  
**Authority:** code + CI + `docs/NIGHTLY_DEVELOPMENT_STATE.md` beat this doc. Reuse engine/director; no parallel action engine.

---

## 1) Bounded accuracy + class fantasy floors (Ch1 L1)

**Goal:** Four classes feel distinct and viable on the existing Chapter One path — not clones with different art.

| Class | Fantasy floor (borrow / keep) | Mechanical signal @ L1 | Ch1 proof beat |
|-------|-------------------------------|------------------------|----------------|
| **Fighter** | **Dueling** style (not Defense default) | Reliable melee accuracy + damage floor; AC ~18 post-balance | Bandit / cellar — win without spell crutches |
| **Rogue** | **Expertise** on signature skills | Exploration / skill-check edge; sneak when combat allows | One exploration beat where expertise clearly matters |
| **Cleric** | **Channel** / Destroy Undead signature | Turn/destroy undead + Sacred Flame cantrip floor | Crypt / undead encounter — channel is the memorable verb |
| **Wizard** | **Cantrips** as always-on combat floor | Fire Bolt (or peer) every turn; slots for spikes only | Combat where cantrip damage is the baseline, slots are choices |

**Bounded accuracy (borrowable principle):** keep Ch1 DCs / AC / enemy to-hit in a narrow band so L1 kits stay readable. Prefer tuning floors (HP, default style, cantrip list) over stacking new systems.

**Viability bar:** each class can finish the Ch1 golden path without feeling soft-locked; fantasy verb must show up at least once before River close.

**Do not:** invent a fifth class resource, parallel “power points,” or room-specific class modules outside existing resolvers.

---

## 2) Spell slots for casting — mana is billing only

| Resource | Role | Source of truth |
|----------|------|-----------------|
| **`spell_slots`** | Game casting fuel — consume on cast, recover on rest per class rules | Engine / character rules |
| **Adventure Mana / `users.energy_tenths`** | Billing credits for **LLM narrator** on paid Normal/Pro turns | README player contract + economy ledger |
| **`CharacterState.mana` (legacy)** | Not spell fuel; coexistence flagged for owner review — do not revive as combat mana | CANONICAL contested terms |

**Hard rule for design + implementation:**

- Casting consumes **spell slots**, never billing mana.
- Narration billing consumes **Adventure Mana**, never spell slots.
- Lite stays free; Normal paid narration contract unchanged.
- UI copy must not call Adventure Mana “spell mana” or imply spells drain ⚡.

---

## 3) Free text as parser — clarify / reject, never invent success

Open Intent pipeline (reuse only):

```text
player text → StructuredActionProposal → ScenePackage validation
 → existing engine resolver → Action Outcome + persisted state
 → narrator describes only
```

| Outcome | When | State mutation |
|---------|------|----------------|
| **Resolve** | Intent maps to existing resolver + valid ScenePackage | Engine owns HP/XP/inventory/quests/dice |
| **Clarify** | Ambiguous but supported shape | None — ask concrete choice |
| **Reject** | Unsupported / illegal / out of reach | None |
| **Forbidden** | Soft `narrative_only` that *pretends* the world moved | — |

**Borrowable UX:** treat free text as a **parser into engine verbs**, not as a second DM. AI may phrase questions; AI must not invent success, loot, damage, or travel. Map Ch1 supported intents through Open Intent → existing handlers (`cellar_passage`, `npc_interactions`, quests, skill challenges, combat). Stop new Open Intent **rooms**; deepen verb honesty on the current path.

---

## 4) Top Chapter One experiments (research backlog — not shipped here)

Prioritize vertical slices with player-visible proof and a few strong tests each.

| # | Experiment | Player benefit | Success signal | Reuse |
|---|------------|----------------|----------------|-------|
| 1 | **Verb golden path** | Supported Czech/EN free text on Ch1 spine resolves or clarifies honestly | No false success; chips ↔ free text parity on key verbs | Open Intent + ScenePackage |
| 2 | **Cantrip combat floor** | Wizard/Cleric always have a legal turn action | Default cantrips combat-legal; quick-generate seeds legal kit | Engine spells + combat |
| 3 | **Rogue exploration beat** | Expertise visibly changes an inspect/scout/disarm outcome | One Ch1 beat where rogue kit >> generic d6 explore | Skill challenges / inspect |
| 4 | **Cleric undead signature** | Channel / Destroy Undead feels like *the* cleric moment | Undead encounter outcome differs meaningfully from Fighter smash | Existing undead / channel resolvers |
| 5 | **Rest → slot telemetry** | Rest restores slots predictably; billing mana untouched | Telemetry/events show slot regain only; energy_tenths unchanged by rest | Rest handler + event ledger |

**Out of scope for these experiments:** new locations, GEN-1, parallel engines, billing settlement 37.4, room-module sprawl.

---

## 5) Rate-limit gate probe (throwaway — never merged)

**Probe intent:** verify CI/product gate that new HTTP routes ship SlowAPI + policy inventory + contract test in the same change.

### Results — gate works

| Case | Result |
|------|--------|
| Route **without** SlowAPI registration / policy inventory / contract | Gate **fails** (incomplete vertical slice blocked) |
| Route **with** SlowAPI + `app/rate_limit_policy.py` entry + named contract in `tests/test_api_rate_limits.py` | Gate **passes** |

Canonical gate: `tests/test_rate_limit_route_gate.py` (+ inventory in `app/rate_limit_policy.py`). Same-change rule remains in `AGENTS.md`.

### Gaps observed (do not “fix” casually)

1. **Static mounts not scanned** — StaticFile / mounted assets outside the FastAPI route table are invisible to the gate; abuse surface must be reasoned about separately.
2. **Contracts are name-only** — Gate checks that a named contract test exists; it does not prove the test asserts the real limit value or key function.
3. **Intentional allowlist** — Several endpoints live in `RATE_LIMIT_ALLOWLIST` (health/ready/OpenAPI/docs, public reference/legal, some character bootstrap/sheet routes, economy read + admin-gated topup, admin stats/funnel, privacy wipe, E2E seed hooks). Prefer wiring a real limit over growing the allowlist; orphans belong only in the narrow orphan-settings allowlist.

**Status:** Probe was **throwaway research**, **never merged**. Future route work must still complete the full SlowAPI + policy + contract slice; do not weaken assertions for green CI.

---

## Agent takeaway

- Borrow **floors** (cantrip, expertise, channel, dueling) and **honesty** (parser → engine), not new parallel systems.
- Keep **spell slots ≠ Adventure Mana** forever in design language and code paths.
- Ship Ch1 experiments as small vertical cuts with proof beats; this file alone ships none of them.
- Treat rate-limit gate as a **required CI peer** for HTTP changes; remember static/allowlist/name-only blind spots.

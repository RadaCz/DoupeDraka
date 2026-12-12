# Ruleset Step 2 — owner decisions (reasoning defaults)

**Status:** closed **2025-12-12** (docs + CI gate only; **no engine behavior changes** this pass).  
**Prior:** [Step 1](RULESET_AUTHORITY.md) doc sync @ `3f335a2` / buffer `8b149eb`.  
**Authority index:** [`RULESET_AUTHORITY.md`](RULESET_AUTHORITY.md). **Cross-walk:** [`RULESET_CONTRACT_MATRIX.md`](RULESET_CONTRACT_MATRIX.md).

Owner delegated **best judgment** for all open items from the Single Rule Set audit. Decisions below are **binding** for product, docs, and regression contracts until explicitly reopened.

## Approved — engine truth + house rules (keep)

| ID | Topic | Decision |
|----|--------|----------|
| **A1** | MVP level cap | **5** (`ruleset_v1.MAX_MVP_LEVEL`). **Bell Warden** access remains **level ≥ 3** (`BELL_WARDEN_MIN_LEVEL`) — separate gate, not the global cap. |
| **A2** | Working spells | **35** entries in `MODELED_SPELL_EFFECTS` (`srd_spell_effects.py` → `spells.py`). |
| **A3** | Rogue Hide | **Bonus action from L1** + **Stealth total ≥ DC 12** (not opposed Perception). House rules — [`design/GDD.md`](../design/GDD.md) § **CONTRADICTIONS**. |
| **A4** | Cleric L2 | **Aid** + **Prayer of Healing** in the modeled / progression slice (keep). |
| **A5** | Combat profile | **Solo simplified combat** (MVP): shortened initiative, primarily one active enemy — intentional; not “full SRD multi-combat” yet. |
| **A6** | Movement | **Dash** + rogue **Cunning Action Dash** at L2+ (keep). |
| **A7** | Conflicts | **`design/GDD.md` § CONTRADICTIONS** is binding for documented house rules; engine wins for undocumented drift until CONTRADICTIONS is updated. |
| **C1** | Craft | **Imbue** on carried mundane weapon (not browsing/spending as SRD *Magic Weapon* shop item). |
| **C2** | Subclass MVP | **Life domain** only is mechanically active for Cleric; other subclass picks remain **flavor-only** at creation. |

## Approved — documentation / policy (no mechanics change)

| # | Topic | Decision |
|---|--------|----------|
| **1** | Subclasses / lineages | **Flavor-only** except **Life domain** mechanical grants — clarify in `design/RULESET_v1.md` + matrix; no Champion/Evocation engine work without a new owner fork. |
| **2** | Racial traits | **Deferred** racial features stay deferred (`race_features.py` thin slice); Lucky/darkvision MVP unchanged. |
| **3** | Spell catalog UX | **Show catalog**, **block** cast when `effect_modeled` is false (keep current API/UI policy). |
| **4** | Pin spell bulk import | **No** bulk pin spell resolver expansion without per-scene vertical slices. |
| **6** | L5 Rogue/Cleric peaks | **Uncanny Dodge** / **Destroy Undead** grants stay; optional playtest visibility notes in docs only — no engine/UI fork this pass. |
| **7** | Wizard tradition | **Arcane Tradition L2** remains **deferred** in level-up grants until a dedicated slice. |
| **9** | Contract matrix | **YES** — [`RULESET_CONTRACT_MATRIX.md`](RULESET_CONTRACT_MATRIX.md). |
| **10** | `ruleset_v1` re-export | **SKIP** code re-export this pass (would touch `app/engine/`); CI reads engine modules directly. |
| **11** | CI doc sync | **YES** — `tools/validate_ruleset_doc_sync.py`, `tests/test_ruleset_authority_contract.py`, `contracts` job in [`.github/workflows/ci.yml`](../.github/workflows/ci.yml). |

## Deferred mechanical forks (explicit owner approval required)

Do **not** implement without a new owner decision and engine/harness slice:

| Fork | Notes |
|------|--------|
| Revert Hide to **SRD L2** + **opposed Perception** | Would change `try_hide_in_combat` + CONTRADICTIONS |
| Revert cap to **3** | Would break L4–L5 progression contracts |
| Shrink to **11** modeled spells | Superseded by 35-spell MVP contract |
| **Full multi-enemy SRD combat** + death saves | Product fork vs solo MVP profile |
| **Bulk spell** resolver expansion (~pin catalog) | Behavior + scene wiring |
| **New subclass mechanics** (Champion, Evocation, …) | Beyond Life domain |
| **Implement deferred racial traits** | `race_features.py` expansion |
| **Revert house rules** listed in CONTRADICTIONS | GDD + engine alignment pass |

## Verification (this pass)

- `python tools/validate_ruleset_doc_sync.py` — exit **0**
- `pytest tests/test_ruleset_authority_contract.py tests/test_docs_invariants.py -q` — exit **0**
- CI `contracts` job includes ruleset doc sync + authority contract tests

## Supersedes

Audit follow-up rows **9–11** in [`RULESET_AUTHORITY.md`](RULESET_AUTHORITY.md) § Mechanical follow-ups — replaced by this file + matrix + CI gate for doc drift.
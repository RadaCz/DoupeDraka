# Alpha 1.0 — Development Ledger

Handoff between autonomous development sessions. Keep concise. Update after meaningful batches only.

## Current verified application baseline

| Field | Value |
|-------|--------|
| **Branch** | `main` |
| **Git tip (committed)** | `6cd521bf1a4115fbe6a1ad706b2bc3a199141487` — DM-4.3 |
| **Shipped app feature commit** | `6cd521bf1a4115fbe6a1ad706b2bc3a199141487` — DM-4.3 |
| **Working tree** | Uncommitted **DM-4.3.1** (+ Uncanny Dodge reaction slice) on top of tip |
| **CI** | Run [47494639199](https://github.com/RadaCz/DoupeDraka/actions/runs/47494639199) for `6cd521b` was **in_progress** at ledger write — do not claim green until conclusion is SUCCESS |

## Completed player-visible capabilities (recent)

- DM-1…DM-3: ScenePackage, living NPCs, structured campaign facts + provenance
- DM-4.1: Mara waterway warn → River Athletics ferry → Mara ack
- DM-4.2: Corridor Stalker (DEX DC 13); River Acrobatics DC 14; Echo shard river consume
- **DM-4.3 (committed `6cd521b`):** exhausted-location continuity
  - Authored revisit guidance when track+clue are spent
  - Legal travel exits injected into ScenePackage; survey demoted when forward chips exist
  - Random encounters on D6=1 retained
  - Initial keyword negation guard before fallthrough handlers
- **DM-4.3.1 (this batch, uncommitted):**
  - Vault/Crypt/Shrine `build_ui_suggestions_all` merges specialized chips with catalog travel + demoted survey (no early return bypass)
  - Keyword family gate: pure refusal → reject; refusal + alternate request → clarification; handlers also refuse locally (secure/shard/panel)
  - **Uncanny Dodge** implemented as real reaction (Shield-window pattern): engine pending `uncanny_dodge_vs_attack`, halves damage, UI chip only in reaction window

## Important incomplete / broken

- Broader DM-4: revisit can still roll encounters; guidance + travel chips reduce grind but do not eliminate danger loops
- Uncanny Dodge: reaction UX wired; not fully playtested in live combat; MVP level cap may still gate Rogue L5 in char creation UI notes
- Darkvision: data contract only
- Physical Telegram WebView / player playtest / Normal billing smoke: **NOT VERIFIED**
- GEN-1 CampaignBlueprint: not implemented

## Highest-priority remaining work

1. Commit/push DM-4.3.1 when approved; confirm CI for `6cd521b` then for the new tip
2. Main-path clarity / moral refuse chips (Bandit) and any remaining survey-only dead ends
3. Live combat playtest of Shield → Uncanny chain (casters who are also Rogues are rare; Rogue-only path is the primary case)
4. Real player playtest after Railway SHA confirmed

## Decisions not to repeat

- Do not reimplement DM-4.1 / DM-4.2 / DM-4.3 content
- Do not remove D6 encounters entirely to “fix” continuity
- Do not replace Vault/Crypt/Shrine specialized chips with generic-only interactions
- Uncanny Dodge is a **reaction on hit**, not a player-turn Defend substitute — keep it reaction-window only
- River Echo shard consumption vs Vault use is intentional competition
- No GEN-1 without explicit authorization
- No commit/push/deploy from autonomous agent without user request

## Last verification (DM-4.3.1 batch — focused only)

```text
pytest tests/test_dm431_scenepackage_negation.py \
  tests/test_dm431_uncanny_dodge.py \
  tests/test_dm43_exploration_continuity.py \
  tests/test_dm41_mara_waterway.py tests/test_dm42_waterway_arc.py \
  tests/test_intent_negation.py tests/test_sprint33_reactive_spellcasting.py -q
→ 66 passed

git diff --check → clean
```

Not run this batch: full pytest suite, full Vitest, Playwright E2E. Do not claim full regression success.

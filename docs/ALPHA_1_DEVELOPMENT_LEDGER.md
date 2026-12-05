# Alpha 1.0 — Development Ledger

Handoff between autonomous development sessions. Keep concise. Update after meaningful batches only.

## Current verified application baseline

| Field | Value |
|-------|--------|
| **Branch** | `main` |
| **Git tip at last batch** | Working tree on top of `21edbd3` (DM-4.2) + **uncommitted DM-4.3** |
| **Shipped app feature commit** | `21edbd382a34a227d339650a6a8745927c67bc3d` — DM-4.2 |
| **CI** | Do not claim full green for post-`21edbd3` until E2E for that push completes SUCCESS |

## Completed player-visible capabilities (recent)

- DM-1…DM-3: ScenePackage, living NPCs, structured campaign facts + provenance
- DM-4.1: Mara waterway warn → River Athletics ferry → Mara ack
- DM-4.2: Corridor Stalker (DEX DC 13); River Acrobatics DC 14; Echo shard river consume
- **DM-4.3 (this batch, uncommitted):** exhausted-location continuity
  - Authored revisit guidance when track+clue are spent (not fake discoveries)
  - Legal travel exits injected into ScenePackage so survey is not the only chip
  - Survey demoted / relabeled when forward chips exist
  - Random encounters on D6=1 **retained** (world stays dangerous)
  - Negation guard before keyword handlers (`don't secure the chain` cannot secure)

## Important incomplete / broken

- Broader DM-4: revisit can still roll encounters; guidance + travel chips reduce the grind but do not eliminate danger loops
- **Uncanny Dodge:** combat UI chip; no engine resolver (maps toward Defend) — UI/engine mismatch
- Darkvision: data contract only
- Physical Telegram WebView / player playtest / Normal billing smoke: **NOT VERIFIED**
- GEN-1 CampaignBlueprint: not implemented
- Canonical `REPO_STATUS_CURRENT.md` HEAD fields may lag Git tip — prefer this ledger + `git log` mid-session

## Highest-priority remaining work

1. **Uncanny Dodge** — hide chip or implement real reaction (mirror Shield window)
2. Continue DM-4 polish only where a location still collapses to survey-only after injection (verify Pit/Vault UX)
3. Main-path clarity / moral refuse chips (Bandit) — lower than combat trust bugs
4. Real player playtest after Railway SHA confirmed

## Decisions not to repeat

- Do not reimplement DM-4.1 / DM-4.2 waterway content
- Do not remove D6 encounters entirely to “fix” continuity
- River Echo shard consumption vs Vault use is intentional competition
- No new Crypt hard travel gate
- No GEN-1 without explicit authorization
- No commit/push/deploy from autonomous agent without user request

## Last verification (DM-4.3 batch)

```text
pytest tests/test_dm43_exploration_continuity.py \
  tests/test_dm41_mara_waterway.py tests/test_dm42_waterway_arc.py \
  tests/test_exploration_pass1b.py tests/test_intent_negation.py -q
→ 73 passed
```

Not run this batch: full suite, Playwright E2E, Vitest.

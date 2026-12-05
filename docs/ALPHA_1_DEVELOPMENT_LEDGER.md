# Alpha 1.0 — Development Ledger

Handoff between autonomous development sessions. Keep concise. Update after meaningful batches only.

## Current verified application baseline

| Field | Value |
|-------|--------|
| **Branch** | `main` |
| **Git tip (committed)** | `bed53a9` — restore tier gates + fair Bandit fail-forward (`bandit_captain_alerted`) |
| **Working tree** | Uncommitted **location atmosphere continuity** (state-aware arrival / ScenePackage / DM dossier) |
| **CI** | #296 FULL GREEN on `bed53a9` (per session directive) |

## Completed player-visible capabilities (recent)

- Fair L1 Bandit fail-forward via `bandit_captain_alerted`; universal tier gates restored (`bed53a9`)
- **This batch (uncommitted) — world remembers your deeds:**
  - Travel always narrates current location atmosphere (not only first visit)
  - Bandit Camp no longer claims the captain drills recruits after the ledger is taken
  - Shrine / Market / Pit / Cellar atmosphere shifts with quest state
  - ScenePackage description facts + narration dossier use the same state-aware line
  - CS arrival-beat catalog extended for the new lines

## Important incomplete / broken

- Integrated Mini App UI journey (`chapter-one-complete-ui`) still WIP / times out under 720s — separate task
- `bell-warden-ui.spec.ts` still fixture-prep based
- Map reference `arrival_beat` remains static catalog text (play surfaces use state-aware atmosphere)
- Physical Telegram WebView: **NOT VERIFIED**

## Highest-priority remaining work

1. Commit atmosphere continuity when authorized
2. **Next gameplay (player-facing):** Short-rest discoverability on vault→pit — injured + `short_rest_allowed` → clear **Short rest** chip; hub **Rest** stays long rest; stop calling explore cooldown “catch your breath” like healing; optional one-line post-combat recovery hint. (Audit after `bed53a9`: AE prep/NPC continuity largely shipped; this is the highest remaining churn before Bell Warden.)
3. Stabilize continuous Mini App Chapter One UI journey under budget (recovery/combat loops — not timeout inflation)

## Decisions not to repeat

- Do not claim world continuity if only the static `Location.arrival_beat` catalog changed
- Do not early-return past universal encounter tier gates
- No commit/push/deploy without user request

## Last verification (focused)

```text
pytest tests/test_location_atmosphere.py \
  tests/test_narration_dossier.py \
  tests/test_content_expansion.py \
  tests/test_sprint23_skill_challenges.py -q
→ 38 passed

Manual resolve: travel to Bandit Camp with bandit_shrine_evidence
→ narrates empty drill-yard; ScenePackage facts match
```

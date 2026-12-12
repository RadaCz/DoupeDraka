# Skill: Layer source of truth (UI, engine, E2E)

**Mandatory** for any change that touches player-facing UI, authoritative game mechanics, or Playwright player journeys.

**Cursor rule:** [`.cursor/rules/layer-source-of-truth.mdc`](../../.cursor/rules/layer-source-of-truth.mdc).

Canonical: `AGENTS.md` § **Pravidla práce** — layer validation.

## Operator contract

1. **Validate before ship** — every change must be checked against the **single source of truth** for its layer (see table). Read the SOT; do not rely on chat memory or duplicate lists elsewhere.
2. **Fix at the source** — overlap, click interception, illegal state transitions, and journey drift are repaired in the **canonical SOT file(s)** for that layer, not with one-off patches in random components, helpers, or tests-only workarounds.
3. **Same pass** — when a defect is found, **repair it in the same pass** (code + SOT doc + registry/tests that guard the SOT). Do not stop for yes/no permission on obvious repairs.
4. **Decisions for Rada, not questions** — bring **concrete outcomes**: root cause, files/lines, fix landed, verification run (exit code). Reserve questions for product forks only Rada can choose; default to the standing architecture in `AGENTS.md` and GDD.

## Layer map

| Layer | What must stay consistent | Source of truth | Also consult |
|-------|----------------------------|-----------------|--------------|
| **UI** | Layout layers, z-index, sticky/fixed overlap, pointer hit-testing | [`docs/frontend-layout-stacking.md`](../frontend-layout-stacking.md) | `frontend/src/styles/play.css`, `styles.css`, scene chrome in `sharedPlayUI.tsx` |
| **Engine** | State transitions, resolver authority, persistence, rejected/clarification non-mutation | [`docs/GAMEPLAY_CONTRACTS_V1.md`](../GAMEPLAY_CONTRACTS_V1.md) | [`design/GDD.md`](../../design/GDD.md) mechanics; [`app/director/chapter_one_catalog.py`](../../app/director/chapter_one_catalog.py) for Chapter One content graph; domain modules under `app/engine/*` |
| **E2E** | Friend player journey beats, spec ↔ CI job mapping, harness phases | [`docs/friend-player-journey-beats.json`](../friend-player-journey-beats.json) | [`frontend/e2e/e2e-harness-config.mjs`](../../frontend/e2e/e2e-harness-config.mjs); [`docs/quality-gate-16-spine.json`](../quality-gate-16-spine.json); registry tests `tests/test_friend_player_journey_beats_registry.py` |

**Config derivations** (ignore globs, dedicated spec phases) remain under skill **Config dual-end validation** — consumer and source must still match; that skill complements this one, it does not replace journey or layout SOTs.

## Anti-patterns (forbidden)

- Raising `z-index` on a single button to “fix” combat taps without updating [`frontend-layout-stacking.md`](../frontend-layout-stacking.md).
- Gating boss phase transitions only on `hp > 0` (or similar) without updating gameplay contracts and pytest that prove the transition at the authoritative hook.
- Adding E2E steps or API seeds that skip the journey beat registry while claiming spine coverage.
- Asking Rada “should I fix this?” when the fix is dictated by engine authority, an existing contract row, or a documented stacking tier.

## Verification (layer-appropriate)

| Layer | Minimum before claiming fixed |
|-------|--------------------------------|
| UI | Tier doc updated if stack changed; typecheck; relevant Playwright or layout test if combat/chrome touched |
| Engine | Targeted pytest for the contract row; no parallel resolver in UI |
| E2E | Harness validate if config changed; registry test if beats JSON changed; named spec from beats file |

Local pass must still be labeled; CI evidence per **CI as truth**.
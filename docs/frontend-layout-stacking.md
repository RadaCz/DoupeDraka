# Frontend layout stacking (UI layer — source of truth)

**Authority for:** z-index, sticky/fixed layers, and click hit-testing in the Mini App play UI.

**Parent rule:** [`docs/agent-skills/layer-source-of-truth.md`](agent-skills/layer-source-of-truth.md).

**Implementation files (must match this doc):**

| File | Role |
|------|------|
| [`frontend/src/styles/play.css`](../frontend/src/styles/play.css) | Play / combat / composer chrome |
| [`frontend/src/styles.css`](../frontend/src/styles.css) | App shell, nav, global overlays |
| [`frontend/src/styles/map-v2.css`](../frontend/src/styles/map-v2.css) | Map v2 sheets |
| [`frontend/src/styles/polish/layout.css`](../frontend/src/styles/polish/layout.css) | Shared layout polish |

Do **not** add ad-hoc `z-index` or combat-only `pointer-events` hacks in TSX or one-off CSS without updating the tier table below.

## Stacking tiers (low → high)

| Tier | z-index | Typical selectors / surfaces | Pointer policy |
|------|---------|------------------------------|----------------|
| Scene content | 0–1 | `.play-world-stage`, decorative plates | Interactive controls use `pointer-events: auto` on the control only |
| In-scene controls | 2 | Legacy in-scene chips (see play.css) | Must stay above scene art, below sticky chrome unless documented |
| App chrome | 3–6 | `.app-header` (3), `.bottom-nav`, sticky footers (4), **`.play-immersive-bar` (6)** | Sticky top chrome on play/combat: **`pointer-events: none`** on `.combat-screen .play-immersive-bar` — combat header is display-only |
| Combat interaction | 8 | **`.combat-action-deck`** | Must win hit tests over overlapping sticky chrome on 320–430 px viewports |
| Composer sheets | 30–32 | `.composer-sheet-backdrop`, `.composer-action-sheet`, `.composer-help-popover` | Backdrop captures; sheet content interactive |
| Map location sheet | 40 | `.map-location-sheet` | Fixed overlay |
| Inventory detail | 1100 | `.inventory-detail-overlay` | Modal |
| Turn moment / level-up | 1200 | `.turn-moment-overlay` | Blocks play until dismissed |

## Combat-specific invariant

On **`.combat-screen`** / **`.combat-fantasy-screen`**:

1. Sticky **`.play-immersive-bar`** must not intercept taps meant for **`.combat-action-deck`** (hero row, location badge, combat title are non-interactive during combat).
2. **`.combat-action-deck`** tier ≥ combat sticky chrome tier.

Regression signal: Playwright `ensureCombatHub` / `clickCombatActionId` failures with “intercepts pointer events” on `#play-combat-title`, `.play-hero-row`, or `.play-location-badge`.

## Changing this layer

1. Edit the tier table in **this file** first (or in the same commit).
2. Apply CSS in the canonical stylesheet(s) above — not a second shadow stack in a component module.
3. Run mobile-width check (320–430 px) and any touched Playwright combat/journey spec locally when combat chrome changes.
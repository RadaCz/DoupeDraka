# Frontend layout stacking (UI layer — source of truth)

**Authority for:** z-index, sticky/fixed layers, and click hit-testing in the Mini App play UI.

**Layout IA (regions, primary vs secondary chrome, panels):** [`docs/FRONTEND_LAYOUT_SPEC.md`](FRONTEND_LAYOUT_SPEC.md).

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

1. Sticky **`.play-immersive-bar`** is a display-only turn-status banner; hero identity and vitals appear once in **`.combat-hero-strip`** below the arena, the location appears in the world stage, and foe vitals appear in the arena.
2. The combat screen is the single vertical scroll owner between the sticky status banner and the sticky action deck. On a new beat, the latest outcome is moved into that visible band; prior turns remain in the folded chronicle.
3. The latest resolved turn outcome is the first content in **`.combat-v2-story`**.
4. Sticky **`.play-immersive-bar`** must not intercept taps meant for **`.combat-action-deck`**.
5. **`.combat-action-deck`** tier ≥ combat sticky chrome tier.

Regression signal: duplicate hero/location/foe vitals or Playwright `ensureCombatHub` / `clickCombatActionId` failures with “intercepts pointer events” on `.play-hero-row`, or `.play-location-badge`.

## Chapter One adventure layout (exploration)

**Regions (top → bottom, player-facing):**

| Band | Selector | Content |
|------|----------|---------|
| Top bar | `.play-adventure-top-bar` | Location title + current quest objective only |
| Main column | `.play-chapter-main` | Scene illustration, optional collapsed scene details, adventure journal / narrative scroll |
| Status rail | `.play-character-rail` | Name, HP, AC, spell slots, credits; Map / Quests / Inventory shortcuts on wider layouts |
| Actions | `.play-chapter-foot` | Turn delta, outcome panels, moral choice, `ActionComposer` |

**Stacking:** top bar uses the same tier as `.play-immersive-bar` (`z-index: 6`, sticky). Composer + bottom nav policy unchanged.

At 320–430px, the collapsed situation card overlays the lower scene plate at scene tier (z-index 1) and keeps the focal object, one atmosphere line, and the current risk visible before the player chooses. Its Details button shares a non-overlapping header row with the focal object; atmosphere and risk follow in normal grid rows. Opening Details exposes the full context; the composer remains above it.

**Hidden on exploration play:** duplicate hero/class strip in the header, generic scene coaching when persistent Scene Context already covers the place/objective, auto-expanded situation furniture (use **Scene details** toggle), backup storyteller banner, spell “narrative only” dev tags in composer.

**First-turn onboarding exception:** `PlayCoachingStrip` may give the cellar hint “d6 → Shrine travel” when the journal is empty. The `explore-dice-onboarding` coach explains the pinned d6 and sits in `.play-chapter-main`; it scrolls with the scene and stays outside the fixed `.play-chapter-foot` composer budget. It is dismissed by **Got it**, a d6 tap, or the first recorded exploration roll.

Combat keeps `.play-immersive-bar` turn status and one `.combat-hero-strip` hero HUD — not `.play-chapter-one-layout`.

## Play adventure composer (320–430 px)

**Scroll ownership:** on mobile adventure, the Play main column owns the middle scroll between the status rail and the fixed composer; the first viewport keeps the illustration plus collapsed atmosphere, situation, and risk in view. Composer chrome stays a fixed-height bottom budget (chips + input + bottom nav).

At widths ≤430px, the status rail keeps character vitals and hides its duplicate shortcut row. The persistent bottom navigation remains available; Map, Quests, Inventory, Journal and Support remain reachable from the More/Character destinations.

**Suggested chips (`.action-composer-immersive`):**

- At `max-width: 430px`, multi-chip rows use **2-column `flex-wrap`** with readable multi-line labels — no clipped single-line horizontal scroll (P2 market/shrine evidence).
- Short / mid viewports (`max-height: 720px`) keep the same wrap; chip scroller uses a **fixed max-height** (~2 rows, **84px** cap, **~52px** when a pinned **explore d6** row is present) with **internal vertical scroll** so the composer cannot grow upward over the scene plate.
- **Pinned explore d6** (`.explore-dice-chip-row`) sits **below** `.suggested-actions-scroll` so the roll affordance stays visible at 320px; mid-height phones (`641–749px`) re-cap the scroller when that row is present so the composer stays above `.bottom-nav`.
- **Scene-first tap authority (all play widths):** `.play-market-card` and `.play-npc-compact` are **hidden** on `.play-scene-dominant` — Nib/Caldus trade and topic verbs live in composer chips only (no duplicate dashboard row above or below 430px). Situation **inline** Inspect/Talk buttons are hidden when the same verbs are in the composer row. Sticky composer (`z-index: 4`) must not cover `.bottom-nav` on Play (`z-index: 5` on `.app-shell.play-active`).
- **Pending turn recovery (320–430 px):** `.pending-turn-recovery` is in-scene tier **2** (`flex-shrink: 0`, `pointer-events: auto`). The peek-column duplicate `.journal-chronicle-empty` placeholder is **not rendered** while `turnPhase === 'recovering'` — recovery actions must receive taps without a sibling `journal-scene` intercepting.
- **Play feed pacing (320–430 px):** `.play-feed-pacing` on the peek journal collapses duplicate adjacent beats (presentation-only), folds mechanic lines under **Rolls and outcomes** on Play, and renders `.journal-turn-boundary` separators when the player action changes. Category/share chrome hides via `.journal-beat-head-compact` in peek; latest narration stays line-clamped in `.game-play-story-peek`. At ≤430px, `JournalChronicle` **`latestPrimary`** folds older beats under **Earlier story** (`.play-earlier-beats-fold`) so the newest beat dominates Play; full history remains on the Journal tab. Lite narrator wait copy uses `.play-feed-thinking[data-lite-wait='true']` (no cancel affordance).
- **Combat (≤430px):** the combat screen owns vertical scroll; arena (foe) → **`.combat-v2-story`** (latest outcome first) → hero strip → sticky `.combat-action-deck`. The deck stays last in DOM with `margin-top: auto` and `z-index: 8` so arena/story do not cover deck taps. `.combat-economy-status` is display-only (not clickable). Composer spell/action sheets use fixed bottom positioning + backdrop at tier 30–31.
- Regression: `frontend/e2e/play-layout.spec.ts` + `play-layout-composer-truth.ts` — recorded DOM metrics at **320×568** (vertical chip scroller, ~145px half-widths) and **430×932** (full wrap growth, ~199px half-widths); `assertNoHorizontalOverflow`. CI **responsive** job also runs `fantasy-combat-character-visual-slice.spec.ts` for **`.combat-action-deck`** tap authority at 320/375/430. **2025-12-17:** row **17** closed on `baff556d` — `npm run test:e2e:responsive` exit **0** locally (no product CSS delta).

## Changing this layer

1. Edit the tier table in **this file** first (or in the same commit).
2. Apply CSS in the canonical stylesheet(s) above — not a second shadow stack in a component module.
3. Run mobile-width check (320–430 px) and any touched Playwright combat/journey spec locally when combat chrome changes.

# Fantasy Play visual system (P2-0)

Source target: `design/visual-reference/play-screen-fantasy-target.jpg`.  
Active product theme remains Telegram-dark (`frontend/src/styles/theme-dark.css`). Light parchment `tokens.css` stays deferred.

## Language (one system)

1. **Atmosphere wash / chrome** — deep stone/metal surfaces (`--fantasy-stone-*`), brushed wash on Play shell; gold metal for borders and active chrome (`--fantasy-gold`).
2. **Parchment panels** — Scene Context only uses warm parchment ink (`--fantasy-parchment*`) so place / threat / objective read as a “module card,” not another dark tile.
3. **Type pairing** — display/location: Literata (`--font-journal` / `--fantasy-display`); UI chrome: Manrope (`--font-ui`); vitals/numbers: DM Mono tabular.
4. **HP / risk hierarchy** — crimson HP bar first in the hero row; risks in Scene Context use warning accent; objective uses gold; facts stay muted ink.

## First Play-screen slice (375px primary; 320–430 verified)

Scope of this vertical slice (Adventure / Hra only):

- Hero row: monogram + name / class·level + HP bar + location badge (live character + ScenePackage location)
- Scene illustration band: CSS atmosphere keyed by location (no stock art, no text baked into images)
- Atmospheric story prose unchanged in data binding; serif weight/contrast raised
- Scene Context parchment card: place → threat → objective hierarchy
- Composer field + suggested action chips in dark metal + gold accents
- Bottom nav gold active state while Play is active (nav IA unchanged)

Out of scope for this slice: Combat/Character redesign, new binary location art, bottom-nav IA change to five tabs, billing/Lite.

## Follow-on slices

- P2-1 polish overflow/clipping across denser ScenePackages
- P2-2 Combat + Character restyle onto the same tokens
- P2-3 real location illustrations when assets exist

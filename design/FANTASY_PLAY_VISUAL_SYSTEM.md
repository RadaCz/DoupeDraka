# Fantasy Play visual system (P2-0 → P2-2)

Source target: `design/visual-reference/play-screen-fantasy-target.jpg`.  
Active product theme remains Telegram-dark (`frontend/src/styles/theme-dark.css`). Light parchment `tokens.css` stays deferred.

## Language (one system)

1. **Atmosphere wash / chrome** — deep stone/metal surfaces (`--fantasy-stone-*`), brushed wash on Play / Combat / Character shells; gold metal for borders and active chrome (`--fantasy-gold`).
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

## P2-2 Combat + Character restyle (same tokens)

Scope (Souboj + Postava):

- Combat arena / enemy focus / hero strip / action deck restyled onto `--fantasy-*` stone/metal/gold/HP tokens
- Character identity header uses the same monogram + gold location badge language as Play
- Live data contracts unchanged (HP/AC/enemy/actions/sheet fields still engine-bound)
- Screenshots: `docs/pr-screenshots/fantasy-combat-character/`
- Preview: `frontend/fantasy-chrome-preview.html?screen=combat|character`

Out of scope: mechanics changes, billing/Lite, bottom-nav IA change, new location art.

## Hub feel slice (Overview / Map / Inventory)

Same `--fantasy-*` language as Play:

- Overview campaign home: stone wash + gold hero chrome + parchment resume card
- Map: parchment “you are here” + stone known-places list
- Inventory: pack header, larger readable item cards, parchment detail sheet
- Play: location silhouette vignettes (not abstract seal), free-text help (no d6 explore tutorial), larger chips + composer

Screenshots: `docs/pr-screenshots/fantasy-hub-feel/`

## Follow-on slices

- P2-1 polish overflow/clipping across denser ScenePackages
- **P2-3 Cellar painted plate SHIPPED** — `frontend/public/locations/whispering-cellar.webp` + provenance in `design/location-art/`; other Chapter One plates still planned (do not mass-produce until Cellar XP is judged)
- Spell UX / journal presentation polish when they block Alpha fun

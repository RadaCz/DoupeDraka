# Fantasy Play visual system (P2-0 → P2-2)

Source target: `design/visual-reference/play-screen-fantasy-target.jpg`.  
Active product theme remains Telegram-dark (`frontend/src/styles/theme-dark.css`). Light parchment `tokens.css` stays deferred.

## Language (one system)

1. **Atmosphere wash / chrome** — deep stone/metal surfaces (`--fantasy-stone-*`), brushed wash on Play / Combat / Character shells; gold metal for borders and active chrome (`--fantasy-gold`).
2. **Parchment panels** — Scene Context only uses warm parchment ink (`--fantasy-parchment*`) so place / threat / objective read as a “module card,” not another dark tile.
3. **Type pairing** — display/location: Literata (`--font-journal` / `--fantasy-display`); UI chrome: Manrope (`--font-ui`); vitals/numbers: DM Mono tabular.
4. **HP / risk hierarchy** — crimson HP bar first in the hero row; risks in Scene Context use warning accent; objective uses gold; facts stay muted ink.

## Complete Play composition (Hra reference)

Hierarchy (one world stage — no dashboard card stack):

1. Hero HUD — monogram + name / class·level + HP (+ AC); **no** location badge
2. **World** — single location title + painted/SVG plate with soft edge fade into the shell
3. **Situation** — focal object/NPC, risk, objective from ScenePackage (not a parchment “Scene” card)
4. **Dungeon Master** — real journal beats only; empty first visit hides the peek (no coaching placeholders)
5. Composer — short `Co uděláš?` / `What will you do?` + contextual chips
6. Bottom nav — Přehled / Hra / Postava / Více; visually quiet

Out of scope: Combat/Character redesign, new binary location art for other rooms, bottom-nav IA change to five tabs, billing/Lite.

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
- **P2-3 Chapter One painted plates SHIPPED (9/9)** — each canonical location maps to a distinct WebP with a retained source master in `design/location-art/`. Asset mapping and browser image-load proofs cover all nine; physical Telegram WebView crop review remains part of human device QA.
- Spell UX / journal presentation polish when they block Alpha fun

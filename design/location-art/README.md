# Chapter One location art

**Shipped Chapter One art inventory and provenance.** All nine canonical locations have individual painted WebP plates wired into Play.
Style contract: [`FANTASY_PLAY_VISUAL_SYSTEM.md`](../FANTASY_PLAY_VISUAL_SYSTEM.md) + fantasy target JPG.  
Runtime assets live under `frontend/public/locations/*.webp`. Sources + provenance stay here.

**Commission briefs (composition + EN/CS prompts):** [`docs/LOCATION_ART_BRIEFS.md`](../docs/LOCATION_ART_BRIEFS.md). Style anchor: `frontend/public/locations/whispering-cellar.webp`.

## Runtime inventory

| Location (EN) | `sceneKind` | Runtime WebP | Source master | Status |
|----------------|-------------|--------------|---------------|--------|
| The Whispering Cellar / Šeptající sklep | `cellar` | `frontend/public/locations/whispering-cellar.webp` | `design/location-art/whispering-cellar-source.jpg` | **SHIPPED** |
| The Sunken Corridor | `river` | `frontend/public/locations/sunken-corridor.webp` | `design/location-art/sunken-corridor-source.png` | **SHIPPED** |
| The Underground River | `river` | `frontend/public/locations/underground-river.webp` | `design/location-art/underground-river-source.png` | **SHIPPED** |
| The Shrine of the Forgotten | `shrine` | `frontend/public/locations/shrine-forgotten.webp` | `design/location-art/shrine-forgotten-source.png` | **SHIPPED** |
| The Goblin Market | `market` | `frontend/public/locations/goblin-market.webp` | `design/location-art/goblin-market-source.png` | **SHIPPED** |
| The Bandit Camp | `bandit` | `frontend/public/locations/bandit-camp.webp` | `design/location-art/bandit-camp-source.png` | **SHIPPED** |
| The Vault of Echoes | `crypt` | `frontend/public/locations/vault-of-echoes.webp` | `design/location-art/vault-of-echoes-source.png` | **SHIPPED** |
| The Forgotten Crypt | `crypt` | `frontend/public/locations/forgotten-crypt.webp` | `design/location-art/forgotten-crypt-source.png` | **SHIPPED** |
| The Bell Warden's Pit | `crypt` | `frontend/public/locations/bell-warden-pit.webp` | `design/location-art/bell-warden-pit-source.png` | **SHIPPED** |

**Runtime wiring:** `PlaySceneIllustration.tsx` uses each canonical English location name to select a distinct plate, with an SVG fallback if the location is unknown or its image fails to load. Vitest verifies all nine mappings, unique filenames, and files on disk. The Playwright scene preview checks each plate's URL and successful browser image load. These browser checks do not certify physical Telegram WebView crop or rendering; human phone QA remains a separate release check.

**Asset provenance:** the eight PNG source masters were generated for this repository on 2026-12-13; the cellar JPG was generated on 2026-12-06. Each runtime WebP is an optimized derivative. The art is original to this product; no third-party stock image was used.

## Framing rules

- Landscape plate (~16:9), slab/hero object centered for `object-fit: cover`.
- No baked UI text, logos, watermarks, or readable fake UI.
- Dark fantasy palette: cold blue fill light + warm torch accents + charcoal stone.
- SVG silhouettes remain fallback when a location has no plate or its plate fails to load.

## Provenance — Whispering Cellar

| Field | Value |
|-------|--------|
| Source file | `design/location-art/whispering-cellar-source.jpg` |
| Runtime | `frontend/public/locations/whispering-cellar.webp` (~1100px wide, WebP q≈82) |
| Origin | Original agent-generated plate for Doupě Draka (Cursor GenerateImage), 2026-12-06 |
| Reference | `design/visual-reference/play-screen-fantasy-target.jpg` (composition/mood only) |
| License | Created for this repository / product; no third-party stock scrape |
| Motifs | Sealed stone slab + dragon crest, arches, torch, barrels, floor mist, cold rear light |

## Additional source provenance — 2026-12-13

The following source masters and WebP derivatives were created for this repository from the composition briefs in [`docs/LOCATION_ART_BRIEFS.md`](../../docs/LOCATION_ART_BRIEFS.md):

| Location | Source master | Runtime derivative |
|----------|---------------|--------------------|
| The Sunken Corridor | `design/location-art/sunken-corridor-source.png` | `frontend/public/locations/sunken-corridor.webp` |
| The Underground River | `design/location-art/underground-river-source.png` | `frontend/public/locations/underground-river.webp` |
| The Shrine of the Forgotten | `design/location-art/shrine-forgotten-source.png` | `frontend/public/locations/shrine-forgotten.webp` |
| The Goblin Market | `design/location-art/goblin-market-source.png` | `frontend/public/locations/goblin-market.webp` |
| The Bandit Camp | `design/location-art/bandit-camp-source.png` | `frontend/public/locations/bandit-camp.webp` |
| The Vault of Echoes | `design/location-art/vault-of-echoes-source.png` | `frontend/public/locations/vault-of-echoes.webp` |
| The Forgotten Crypt | `design/location-art/forgotten-crypt-source.png` | `frontend/public/locations/forgotten-crypt.webp` |
| The Bell Warden's Pit | `design/location-art/bell-warden-pit-source.png` | `frontend/public/locations/bell-warden-pit.webp` |

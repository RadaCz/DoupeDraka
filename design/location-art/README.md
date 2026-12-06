# Chapter One location art

**Living production plan.** Binary plates ship one location at a time after Play composition is proven.  
Style contract: [`FANTASY_PLAY_VISUAL_SYSTEM.md`](../FANTASY_PLAY_VISUAL_SYSTEM.md) + fantasy target JPG.  
Runtime assets live under `frontend/public/locations/*.webp`. Sources + provenance stay here.

## Priority (ship order)

| Order | Location | Runtime asset | Status |
|------:|----------|---------------|--------|
| 1 | Whispering Cellar / Šepotící sklep | `frontend/public/locations/whispering-cellar.webp` | **SHIPPED** (this slice) |
| 2 | Sunken Corridor | — | Planned |
| 3 | Shrine of Forgotten | — | Planned |
| 4 | Goblin Market | — | Planned |
| 5 | Vault of Echoes / Bell Warden pit | — | Planned |

Do **not** mass-produce plates until Cellar painted viewport is judged a real player-experience upgrade (not only WebP + green CI).

## Framing rules

- Landscape plate (~16:9), slab/hero object centered for `object-fit: cover`.
- No baked UI text, logos, watermarks, or readable fake UI.
- Dark fantasy palette: cold blue fill light + warm torch accents + charcoal stone.
- SVG silhouettes remain fallback when a plate is missing.

## Provenance — Whispering Cellar

| Field | Value |
|-------|--------|
| Source file | `design/location-art/whispering-cellar-source.jpg` |
| Runtime | `frontend/public/locations/whispering-cellar.webp` (~1100px wide, WebP q≈82) |
| Origin | Original agent-generated plate for Doupě Draka (Cursor GenerateImage), 2026-12-06 |
| Reference | `design/visual-reference/play-screen-fantasy-target.jpg` (composition/mood only) |
| License | Created for this repository / product; no third-party stock scrape |
| Motifs | Sealed stone slab + dragon crest, arches, torch, barrels, floor mist, cold rear light |

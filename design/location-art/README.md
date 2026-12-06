# Chapter One location art

**Living production plan.** Binary plates ship one location at a time after Play composition is proven.  
Style contract: [`FANTASY_PLAY_VISUAL_SYSTEM.md`](../FANTASY_PLAY_VISUAL_SYSTEM.md) + fantasy target JPG.  
Runtime assets live under `frontend/public/locations/*.webp`. Sources + provenance stay here.

**Commission briefs (composition + EN/CS prompts):** [`docs/LOCATION_ART_BRIEFS.md`](../docs/LOCATION_ART_BRIEFS.md). Style anchor: `frontend/public/locations/whispering-cellar.webp`.

## Priority (ship order)

| Order | Location (EN) | `sceneKind` | Runtime WebP (commission path) | UI today | Status |
|------:|-----------------|-------------|----------------------------------|----------|--------|
| 1 | The Whispering Cellar / Šepotící sklep | `cellar` | `frontend/public/locations/whispering-cellar.webp` | Painted plate | **SHIPPED** |
| 2 | The Sunken Corridor | `river` | `frontend/public/locations/sunken-corridor.webp` | River SVG silhouette | Planned |
| 3 | The Underground River | `river` | `frontend/public/locations/underground-river.webp` | River SVG (shares kind) | Planned |
| 4 | The Shrine of the Forgotten | `shrine` | `frontend/public/locations/shrine-forgotten.webp` | Shrine SVG | Planned |
| 5 | The Goblin Market | `market` | `frontend/public/locations/goblin-market.webp` | Market SVG | Planned |
| 6 | The Bandit Camp | `bandit` | `frontend/public/locations/bandit-camp.webp` | Bandit SVG | Planned |
| 7 | The Vault of Echoes | `crypt` | `frontend/public/locations/vault-of-echoes.webp` | Crypt SVG (vault/pit group) | Planned |
| 8 | The Forgotten Crypt | `crypt` | `frontend/public/locations/forgotten-crypt.webp` | Crypt SVG | Planned |
| 9 | The Bell Warden's Pit | `crypt` | `frontend/public/locations/bell-warden-pit.webp` | Crypt SVG | Planned |

**Runtime wiring:** add each shipped WebP to `LOCATION_PLATES` in `frontend/src/components/PlaySceneIllustration.tsx` (one entry per `sceneKind` until distinct plates per room are commissioned). Today only `cellar` is wired; other rooms intentionally use inline SVG fallback (`data-has-photo="false"`).

**Repo asset audit (2026-12-06):** only `frontend/public/locations/whispering-cellar.webp` + `design/location-art/whispering-cellar-source.jpg` exist. No other WebP/PNG location plates to apply without commissioning.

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

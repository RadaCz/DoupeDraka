# Privacy & data deletion (closed friends playtest)

**Status:** Draft notice for closed alpha — not legal advice.

## In the Mini App

| Surface | Path |
|---------|------|
| Settings → **Privacy & data** | Mini App screen `settings` |
| **Privacy policy (draft)** | Mini App screen `privacy` |
| Delete active hero | Settings → Privacy & data → **Delete active hero** (confirm dialog) |
| Delete all heroes on account | Settings → type `DELETE` → **Delete all heroes on this account** |

## HTTP API (same backend as gameplay)

| Route | Auth | Purpose |
|-------|------|---------|
| `GET /legal/privacy` | Public | Draft CS+EN JSON policy + operator contact link |
| `DELETE /characters/{character_id}` | Bearer | Remove one hero save, journal, receipts, analytics for that id |
| `DELETE /account/game-data` | Bearer | Body `{"confirm":"DELETE"}` — remove every hero on the account |

When the app is served with `VITE_API_URL=/api`, clients call `/api/legal/privacy`, `/api/characters/{id}`, etc.

## Full account wipe (friends)

In-app deletion removes **game saves** (characters, journals, turn receipts, character-scoped analytics).

It does **not** remove:

- Telegram ↔ account linkage
- API session tokens
- Narrator credit balance / energy transaction history

For a **full wipe**, message the operator (default: [GitHub Issues](https://github.com/RadaCz/DoupeDraka/issues)) with:

- Telegram `@username` **or** browser account username
- Whether you already used **Delete all heroes** in Settings

Owner can clear remaining account rows for the playtest on request.

## Operator configuration

Optional env vars on the API host:

- `PRIVACY_CONTACT_LABEL` — display name (default: `Project maintainer`)
- `PRIVACY_CONTACT_URL` — contact link (default: GitHub Issues URL above)
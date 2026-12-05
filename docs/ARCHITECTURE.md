# Architecture

## Runtime

- Backend: Python 3.11+, FastAPI, Pydantic, SQLAlchemy async, SQLite in development.
- Frontend: React 18 + Vite, served as a Telegram Mini App.
- Bot: aiogram; currently limited to entry-point handlers.
- Narration: `app/narrator.py` composes facts and prose prompts; `app/ai/` provides
  the provider protocol, Ollama streaming/completion, offline fallback, and provider
  selection. SSE prose starts only after the engine turn and journal event have committed.
- Migrations: Alembic. PostgreSQL configuration exists but a live database has not
  been verified in this environment.

## Authority boundaries

`app/engine/` is deterministic Python rules code. It does not call the database,
Telegram, or any LLM. The API loads state, calls the engine, persists the result, and
passes immutable resolved facts to the narrator. The narrator writes prose only and
cannot change dice, HP, XP, spell slots, encounters, locations, or economy.

## ScenePackage and interpretation (Chapter One)

For Chapter One locations, `app/director/scene_package.build_scene_package` builds a
read-only snapshot: `interactions`, `ui_suggestions`, `npcs_present`, `description_facts`,
`campaign_recall`, and quest context from the live `CharacterState`. It does not mutate
game state.

- **Lite (`narration_tier=lite`):** `app/director/lite_interpreter.py` matches player
  text to allowed `interaction_id` values via `aliases.py` (offline). Unknown phrasing
  may return narrative-only stubs that do not touch flags.
- **Normal:** `app/director/interpret.py` may call a configured LLM to propose a single
  allowed interaction; invalid proposals are rejected or clarified — they never apply
  ad-hoc mechanics.
- Resolved interactions run the engine (handlers, quest steps, `engine_intent` talk/travel).

This is **intent interpretation + prose narration**, not a fully autonomous AI Dungeon
Master. Engine owns rolls, HP, inventory, quest flags, progression, and legal actions.

The narrator still receives facts **after** the engine commit; ScenePackage informs
interpretation and UI chips only. Structured Campaign Memory (`app/campaign_facts.py`)
feeds ScenePackage recall, `narration_dossier`, and the narrator system prompt; Lite NPC
talk templates remain quest-flag driven in parallel.

## Turn transaction

1. Authenticate the Telegram `initData` or an API bearer token.
2. Verify character ownership and the submitted idempotency key.
3. Check the character version fence; resolve the action in `GameEngine`.
4. Persist the updated character, journal event, paid-energy ledger entry, and action
   receipt atomically.
5. Commit before narration. Stream SSE prose afterward; if narration fails, return the
   deterministic offline fallback without rolling back the game turn.

The JSON character payload is the versioned snapshot. New optional engine fields must
have defaults so old payloads continue to decode. Concurrency and idempotency must
remain enforced for both standard and streamed actions.

## Resources

- Spell slots are class/level-based game resources.
- `CharacterState.mana` is a legacy character resource and does not power spells.
- `users.energy_tenths` is the Adventure Mana ledger, represented as integer tenths.
- Gold is in-world currency; chapter-one **Nib shop** spends gold on engine-priced items (no payment gateway).

See [REPO_STATUS_CURRENT.md](./REPO_STATUS_CURRENT.md) for HEAD/CI,
[ENGINE.md](./ENGINE.md), [DEPLOYMENT.md](./DEPLOYMENT.md), and
[DECISIONS.md](../DECISIONS.md) for detailed contracts.

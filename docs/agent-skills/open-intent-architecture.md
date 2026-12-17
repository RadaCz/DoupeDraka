# Open Intent architecture (owner directive — HARD GATE)

## Rule

**No new per-location / per-phrase Open Intent parser proliferation.**

- Meaning, social skills, and mechanical resolution stay on **existing engine resolvers** (`social_skill_from_intent`, `parse_action_intent`, skill challenges).
- Location hooks under `app/director/*_open_intent.py` only **propose** `StructuredActionProposal` → ScenePackage interaction IDs.
- New hook files require an explicit allowlist update in `app/director/open_intent_engine.py` and a harness-ci commit.

## Single entry

`app/director/open_intent.py` registers allowlisted hooks and is the only dispatcher wired from `lite_interpreter.py`.

## Gate

```bash
python tools/agent_gates.py open-intent-architecture
```

Runs on `pre-commit`. Fails when:

- A file `app/director/*_open_intent.py` exists but is not in `OPEN_INTENT_HOOK_ALLOWLIST`, or
- The allowlist names a file that does not exist.

Canonical tests: `tests/test_open_intent_architecture.py`.
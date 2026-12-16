# Game design contract gates

**Canonical placement in CI chain:** [`CI_AND_QUEUE_FOUNDATION.md`](../CI_AND_QUEUE_FOUNDATION.md) §7. This file is procedural detail only.

Owner standing (session `695f7ab0-2c98-486e-b828-e4d28a99a3b0`). Wired in CI job **contracts** alongside the agent-gate and queue-contract tests.

## Run locally

```text
python tools/validate_srd_hook_graph.py
python tools/verify_mechanical_registry.py
python -m pytest tests/test_srd_hook_graph.py tests/test_chapter_one_encounter_budget.py tests/test_mechanical_registry.py -q
```

Full bundle: see `Pytest (contract bundle)` step in `.github/workflows/ci.yml`.

## When to update

| Change | Update |
|--------|--------|
| New Ch1 quest flag / location / capability id | `data/design/chapter_one_registry.yaml` + hooks JSON |
| New `ENGINE_MODELED` resolver or cross-layer pin | Layer extract script + `data/srd/srd51_*_hooks.json` |
| New scripted Ch1 combat label | `tests/test_chapter_one_encounter_budget.py` `LABELED_ENCOUNTERS` + tolerance comment |

Mirror rule: [`.cursor/rules/game-design-standing.mdc`](../../.cursor/rules/game-design-standing.mdc).

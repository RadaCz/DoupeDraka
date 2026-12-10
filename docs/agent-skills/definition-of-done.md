# Skill: Definition of done

**Mandatory** before starting any instructed task, queue item, or slice.

## Rules

1. **Write completion criteria first** (chat or STATE amendment) — concrete, verifiable, not “make it better.”
   - Example: “CI run #N on SHA X: `e2e (regression)` job success” / “`validate-e2e-harness.mjs` reports 0 errors and Mara phase lists 1 test on `e2e-dedicated`.”
2. **Do not mark done** or advance autonomous backlog until **every** criterion is met and verified per [`verification-before-claim.md`](verification-before-claim.md).
3. **If the owner gives no criterion**, ask for one **or** propose a short bullet list and treat approval (or STATE queue text) as the contract before coding.
4. **Queue items** inherit criteria from STATE item text + unlock gate (exact-SHA green). Sub-slices need their own sub-criteria (e.g. “harness fix” vs “full matrix green”).
5. **Docs-only tasks** still need done-ness: e.g. “AGENTS lists 15 skills; README index matches; no contradiction with STATE tip.”
6. **Master item 16 / Produktová fronta #5 (quality layers)** — done when:
   - [`docs/quality-gate-16-spine.json`](../quality-gate-16-spine.json) has `"status": "DONE"`.
   - § **Test & quality layers reference** in STATE is signed off (machine vs human explicit).
   - Primary machine spine `frontend/e2e/chapter-one-spine-ui.spec.ts` is scheduled on CI job **`e2e (journey spine)`** (`journey-spine` harness suite).
   - `python tools/agent_gates.py quality-gate-16-contracts` exit **0**; `pytest tests/test_quality_gate_16_spine.py` exit **0**.
   - **Blocks items 17–30:** `clean-commit` → `queue-dod-require` refuses product-path commits matching queue **17–30** until item **16** registry is **DONE** (then still needs `.agent/dod-commit-stamp.json` per item).

## Anti-patterns

- Closing a slice because local pytest passed while CI on the pushed SHA is red.
- Starting item **12** (scene-first UI) while item **0** (exact-SHA green) is unmet — see [`stability-gate.md`](stability-gate.md).
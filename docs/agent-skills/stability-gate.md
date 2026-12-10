# Skill: Stability gate

**Mandatory** before **new feature work**, **structural refactors**, or **large doc/skill expansions** that are not CI repair for the current red.

## Rule

**Do not start** while either is true:

1. **CI on `agent/nightly-development` tip** — relevant workflow for the last pushed SHA is **red** or **unknown** (not yet polled), for jobs your slice depends on; or
2. **Working tree** carries **uncommitted product/harness changes** from a failed slice that are not part of a focused repair in progress.

First return to **green on exact pushed SHA** (per [`ci-as-truth.md`](ci-as-truth.md) + STATE unlock gate), **or** get **explicit caller approval** to proceed on red with documented reasoning in chat.

## What counts as “repair” (allowed on red)

- `ci-fix-only` / `harness-ci` commits targeting the **known failing job/phase**
- Auto-diagnose + fix forward / revert per [`regression-response.md`](regression-response.md)
- Docs-only **classification** updates in STATE (not new queue items downstream of unlock)

## What is blocked on red

- Scene-first UI, new gameplay slices, skill/rule **sprawl** unrelated to the failure, parallel experiments, billing 37.4, new locations.

## Exit gate

- Named **CI run # + SHA + success** on the jobs that were red, **or** owner override recorded in chat.
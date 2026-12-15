# Skill: Stability gate

**Mandatory** before **new feature work**, **structural refactors**, or **large doc/skill expansions** that are not CI repair for the current red.

## Rule

**Do not start unrelated product or engine edits after a completed run confirms that the current origin tip failed.** Interpret the status as follows:

| Tip status | Action |
|---|---|
| Exact-tip workflow `success` | Continue; this is CI evidence for that SHA. |
| `in_progress` | Continue permitted work; do not claim green yet. |
| Query unavailable, no run, `unknown`, `cancelled`, `skipped`, or `neutral` | Treat as **unverified**, not as a failure. Continue per AUTONOMIE without claiming green. A verified green ancestor is baseline evidence only, not proof for the current tip. |
| Completed `failure`, `timed_out`, `action_required`, or `startup_failure` | HALT unrelated product/engine edits. Diagnose and repair/revert the failing cause; focused repair and STATE work may continue. |

Also inspect whether the working tree carries uncommitted changes from a failed slice. Keep them within a focused repair until the cause is resolved; do not misclassify unrelated clean work as a CI failure.

For new product work after a confirmed red tip, first return to **success on the exact pushed SHA** (per [`ci-as-truth.md`](ci-as-truth.md) + STATE unlock gate), or get **explicit caller approval** to proceed on red with documented reasoning in chat. Unverified status does not become green, but it is not an extra stop condition.

## What counts as “repair” (allowed on red)

- `ci-fix-only` / `harness-ci` commits targeting the **known failing job/phase**
- Auto-diagnose + fix forward / revert per [`regression-response.md`](regression-response.md)
- Docs-only **classification** updates in STATE (not new queue items downstream of unlock)

## What is blocked on a confirmed failure

- Scene-first UI, new gameplay slices, skill/rule **sprawl** unrelated to the failure, parallel experiments, billing 37.4, new locations.

## Exit gate

- Named **CI run # + SHA + success** on the jobs that were red, **or** owner override recorded in chat.

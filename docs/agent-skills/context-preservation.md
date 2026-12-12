# Skill: Context preservation (session handoff)

**Mandatory** at end of every agent session (or before long idle), and when **single-writer** may hand off.

## Worker handoff block (mandatory format)

Before finishing, emit the **seven-section block** in [`docs/HANDOFF_TEMPLATE.md`](../HANDOFF_TEMPLATE.md) (exact headings: **Assumptions made**, **What was tried and rejected**, including **Why**). Applies to **Task subagents**, **`nightly-game-dev`**, and **parent coordinators** ending an orchestration turn. Parents paste the prior block into the next Task `prompt` under `## Prior worker handoff`.

## Write / update

1. **`docs/NIGHTLY_DEVELOPMENT_STATE.md`** — snapshot table at minimum (truthful content):
   - **Branch tip** SHA (short) + what it contains
   - **CI** — last run # attempted, conclusion, failed job names if red
   - **Last verified green** — unchanged unless CI proved green on that SHA
   - **Next product work** — queue item + blocker (e.g. “exact-SHA green”)
2. **Landing on branch** — [`CI_AND_QUEUE_FOUNDATION.md`](../CI_AND_QUEUE_FOUNDATION.md) §11: daytime edits → **`.agent/docs-buffer/`** mirror; **no** commit solely for tip/CI line sync; flush or **`docs-rules:` second** after a code slice.
3. **Chat / transcript handoff** — use the canonical template in [`HANDOFF_TEMPLATE.md`](../HANDOFF_TEMPLATE.md), not ad-hoc headings. Optional dated `### Session handoff (YYYY-MM-DD)` in STATE buffer only when flushing docs; content must still include all seven template sections (including **Why**).

## Must capture

- Owner overrides (pause UI, do not amend SHA X)
- Diagnoses without log paste (job, phase, error class)
- Commits landed this session (SHA + one line)
- What was **not** done and why (blocked on auth, two repair limit)

## Cross-session continuity

New agents: **read STATE + `AGENTS.md` Operating contract + full [`README.md`](README.md) skill index** before coding. Do not rely on chat memory alone.
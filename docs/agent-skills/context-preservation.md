# Skill: Context preservation (session handoff)

**Mandatory** at end of every agent session (or before long idle), and when **single-writer** may hand off.

## Worker handoff block (mandatory format)

Before finishing, emit the **seven-section block** in [`docs/HANDOFF_TEMPLATE.md`](../HANDOFF_TEMPLATE.md) (exact headings through **Single next step recommended**, including **Why**). Applies to **Task subagents**, **`nightly-game-dev`**, and **parent / voice root coordinators** (Grok Build Player experience coordinator on `agent/nightly-development`) — after each completed task or before ending when context is at risk, even when **no** Task was spawned. Parents paste the prior block into the next Task `prompt` under `## Prior worker handoff`. Rule: [`.cursor/rules/coordinator-handoff.mdc`](../../.cursor/rules/coordinator-handoff.mdc).

## Write / update

1. **`docs/NIGHTLY_DEVELOPMENT_STATE.md`** — snapshot table at minimum (truthful content):
   - **Branch tip** SHA (short) + what it contains
   - **CI** — last run # attempted, conclusion, failed job names if red
   - **Last verified green** — unchanged unless CI proved green on that SHA
   - **Next product work** — queue item + blocker (e.g. “exact-SHA green”)
2. **Landing on branch** — [`CI_AND_QUEUE_FOUNDATION.md`](../CI_AND_QUEUE_FOUNDATION.md) §4: keep volatile branch-tip-only edits out of commits; substantive docs may ship with their related stage or in a docs-only change.
3. **Chat / transcript handoff** — use the canonical template in [`HANDOFF_TEMPLATE.md`](../HANDOFF_TEMPLATE.md), not ad-hoc headings. Optional dated `### Session handoff (YYYY-MM-DD)` in STATE buffer only when flushing docs; content must still include all seven template sections (including **Why**).

## Must capture

- Owner overrides (pause UI, do not amend SHA X)
- Diagnoses without log paste (job, phase, error class)
- Commits landed this session (SHA + one line)
- What remains open and why (auth, unresolved local proof, or another concrete blocker)

## Cross-session continuity

New agents: **read STATE + `AGENTS.md` Operating contract + full [`README.md`](README.md) skill index** before coding. Do not rely on chat memory alone.

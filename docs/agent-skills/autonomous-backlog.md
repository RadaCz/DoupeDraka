# Skill: Autonomous backlog

**Mandatory.** The agent owns sequencing; the owner owns product direction and explicit gates.

## Living queue (source of truth)

1. **Primary:** [`docs/NIGHTLY_DEVELOPMENT_STATE.md`](../NIGHTLY_DEVELOPMENT_STATE.md) — especially **Post-green ordered queue (single writer)** and the active CPE stage named in that file.
2. **Derived:** Gaps from the inventory audit (scene-first UI, quest navigation, harness/CI recovery, WebView evidence, etc.) belong **in that queue** as numbered/amended items — not as a second backlog in chat or AGENTS.md.

When the audit or a slice reveals new work, **update STATE** (queue item or amendment) in the same session when material; do not wait for the owner to ask for a doc update.

## When to pick the next item

- After completing an instructed task, if no new instruction is in flight.
- When idle between slices on `agent/nightly-development`.
- After a red CI slice is repaired or stopped (max two repairs) — resume queue at the **next** item, not random work.

**Pick the top actionable item** in the STATE queue that is not blocked by:

- Single-writer conflict (another agent on the branch)
- An in-progress owner directive that overrides the queue
- A standing lock in AGENTS.md (e.g. no new rooms, no billing 37.4 without approval)

Do **not** wait for the caller to assign the next task if the queue names the next cut.

## When to pause (ask the owner)

- Product tradeoffs (scope, story, monetization, new chapter content).
- Violating or changing a standing lock.
- Two valid queue orderings with different player value — present a one-paragraph recommendation, then default to STATE order unless the owner answers.

## What “pick” means

Apply the five CPE gates from AGENTS.md, then: scene → wiring → one test (or CI repair with clean-commits). Run **pre-action reflection** before commit/push.

## Anti-patterns

- Inventing a parallel lead (spell catalog, new room, GEN-1) because the queue feels boring.
- Documentation-only sprints with no product slice in the queue.
- Stopping after green local tests without advancing the queue when STATE says CI recovery or the next player stage is next.
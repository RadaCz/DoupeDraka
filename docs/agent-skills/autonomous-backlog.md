# Skill: Autonomous backlog

**Mandatory.** The agent owns sequencing; the owner owns product direction and explicit gates.

## Living queue (source of truth)

1. **Ordered execution:** [`docs/MERGED_WORK_QUEUE.md`](../MERGED_WORK_QUEUE.md) — dependency table **top → bottom**. Canonical priority: **P0** CI → **P1** server backbone → **P2** mobile layout (320–430px) → **P3** Chapter One SRD player-facing → **P4** Assembly / journey E2E → Billing #4 → CPE 23–26 → Release C → Acceptance B (see table in that doc).
2. **Operational snapshot:** [`docs/NIGHTLY_DEVELOPMENT_STATE.md`](../NIGHTLY_DEVELOPMENT_STATE.md) — tip SHA, CI status, blockers, CPE stage mapping. Amend STATE when material; it does **not** override MERGED_WORK_QUEUE **order**.
3. **Derived gaps** (audit, harness, WebView evidence) → amend MERGED_WORK_QUEUE or STATE in the same session; do not invent a second backlog in chat or AGENTS.md.

Cursor rule: [`.cursor/rules/queue-auto-advance.mdc`](../../.cursor/rules/queue-auto-advance.mdc) (**alwaysApply**).

## Persistent auto-advance (no owner ping)

Advance the queue when **any** of these land:

- Commit **pushed** for the current slice (or handoff with no commit)
- **CI completed** on `agent/nightly-development` (pass or fail) for the relevant SHA
- **Worker session ends** (coordinator or implementation agent)

**Immediately** take the next actionable MERGED_WORK_QUEUE row. Do **not** wait for CI green on a prior push to **start** the next slice. Do **not** ask the owner to assign the next task when the queue names it.

**Exception — harness P0 pushes:** Before **push** on `harness-ci` / `ci-fix-only` that touches journey specs listed in MERGED_WORK_QUEUE § P0, run every affected spec locally at **full Playwright timeout**; record command + exit **0** + duration. Do not push unverified harness work (standing from `31748a3`).

## When to pick the next item (summary)

- After completing an instructed task, if no conflicting instruction is in flight.
- When idle between slices on `agent/nightly-development`.
- After a red CI slice is repaired or stopped (max two repairs) — resume at the **next** queue row.

**Pick the top actionable item** in MERGED_WORK_QUEUE that is not blocked by:

- Single-writer conflict (another agent on the branch)
- An in-progress owner directive that overrides the queue
- A standing lock in AGENTS.md (e.g. no new rooms, no billing 37.4 without approval)
- **Stability gate** blocking **unrelated** product/engine edits on a red origin tip (P0 repair and queue **selection** still proceed)

## When to pause (ask the owner)

- Product tradeoffs (scope, story, monetization, new chapter content).
- Violating or changing a standing lock.
- Two valid queue orderings with different player value — present a one-paragraph recommendation, then default to MERGED_WORK_QUEUE order unless the owner answers.
- Destructive ops (force push, hard reset, mass delete, production secrets).
- Queue empty with no standing directive and no clear next slice.

## What “pick” means

Apply the five CPE gates from AGENTS.md, then: scene → wiring → one test (or CI repair with clean-commits). Run **pre-action reflection** before commit/push.

## Anti-patterns

- Inventing a parallel lead (spell catalog, new room, GEN-1) because the queue feels boring.
- Documentation-only sprints with no product slice in the queue.
- Stopping after push or CI completion without advancing MERGED_WORK_QUEUE when the next row is actionable.
- Idling for prior-sha CI green before starting the next queued slice (claims still need ci-as-truth; execution does not wait).
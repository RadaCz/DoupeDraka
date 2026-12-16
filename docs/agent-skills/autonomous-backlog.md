# Skill: Autonomous backlog

**Mandatory.** The agent owns sequencing; the owner owns product direction and explicit gates.

## Living queue (source of truth)

1. **Ordered execution (teď / pak):** [`docs/EXECUTION_SEQUENCE.md`](../EXECUTION_SEQUENCE.md) — **sole** linear queue on `agent/nightly-development`. On order conflict, EXECUTION_SEQUENCE wins.
2. **Row detail:** [`docs/MERGED_WORK_QUEUE.md`](../MERGED_WORK_QUEUE.md) — dependencies, § prose, and acceptance for the **active** MERGED id referenced from EXECUTION_SEQUENCE; **not** a competing “next work” order.
3. **Operational snapshot:** [`docs/NIGHTLY_DEVELOPMENT_STATE.md`](../NIGHTLY_DEVELOPMENT_STATE.md) — tip SHA, CI status, blockers, one-line pointer to *Aktuální krok* in EXECUTION_SEQUENCE. Amend STATE when material; it does **not** override EXECUTION_SEQUENCE **order**.
4. **Product vision / scope:** [`design/GDD.md`](../../design/GDD.md) — Step 0; not execution sequencing.
5. **Derived gaps** (audit, harness, WebView evidence) → amend EXECUTION_SEQUENCE / MERGED / STATE in the same session; do not invent a second backlog in chat or AGENTS.md.

Cursor rule: [`.cursor/rules/queue-auto-advance.mdc`](../../.cursor/rules/queue-auto-advance.mdc) (**alwaysApply**).

**CI-driven SRD tranches:** after green tip, coordinators run autoadvance per [`CI_AND_QUEUE_FOUNDATION.md`](../CI_AND_QUEUE_FOUNDATION.md) §5–§6 before manually picking SRD row **5–9**.

## Stage progression (no owner ping)

Work through related rows as one integrated player stage when they form one experience. Keep commits atomic by class, but do not make a commit or row an automatic push boundary. After the stage is locally verified and batch-pushed, advance without waiting for its CI conclusion.

Continue allowed work while CI is pending or in progress. A red result requires diagnosis; repair or revert according to cause, blast radius, risk, and local proof. There is no arbitrary repair-count stopping rule.

**Exception — harness P0 pushes:** Before **push** on `harness-ci` / `ci-fix-only` that touches journey specs listed in MERGED_WORK_QUEUE § P0, run every affected spec locally at **full Playwright timeout**; record command + exit **0** + duration. Do not push unverified harness work (standing from `31748a3`).

## When to pick the next item (summary)

- After completing an instructed task, if no conflicting instruction is in flight.
- When idle between slices on `agent/nightly-development`.
- After a CI regression is resolved or reverted — resume at the next actionable player stage.

**Pick the next actionable step** in EXECUTION_SEQUENCE that is not blocked by:

- Single-writer conflict (another agent on the branch)
- An in-progress owner directive that overrides the queue
- A standing lock in AGENTS.md (e.g. no new rooms, no billing 37.4 without approval)
- **Stability gate** blocking **unrelated** product/engine edits on a red origin tip (P0 repair and queue **selection** still proceed)

## When to pause (ask the owner)

- Product tradeoffs (scope, story, monetization, new chapter content).
- Violating or changing a standing lock.
- Two valid queue orderings with different player value — present a one-paragraph recommendation, then default to EXECUTION_SEQUENCE order unless the owner answers.
- Destructive ops (force push, hard reset, mass delete, production secrets).
- Queue empty with no standing directive and no clear next slice.

## What “pick” means

Apply the five CPE gates from AGENTS.md, then integrate the needed scene, engine, UI, and persistence work. Verify progressively and together before the stage batch push. Use one scoped pre-action reflection for material shared or cross-layer work.

## Anti-patterns

- Inventing a parallel lead (spell catalog, new room, GEN-1) because the queue feels boring.
- Documentation-only sprints with no product slice in the queue.
- Stopping after push or CI completion without advancing EXECUTION_SEQUENCE when the next step is actionable (Variant A sessions).
- Idling for prior-sha CI green before starting the next queued slice (claims still need ci-as-truth; execution does not wait).

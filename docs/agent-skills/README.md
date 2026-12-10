# Agent skills (mandatory)

Canonical enforcement: [`AGENTS.md`](../../AGENTS.md) § **Operating contract (mandatory — every run)**.

Every skill has a matching [`.cursor/rules/`](../../.cursor/rules/) file with `alwaysApply: true`.

## Planning & landing

| # | Skill | File | When |
|---|--------|------|------|
| 1 | Pre-action reflection | [pre-action-reflection.md](pre-action-reflection.md) | Before commit, push, structural change |
| 2 | Blast radius map | [blast-radius-map.md](blast-radius-map.md) | Reference during reflection / post-action |
| 3 | Clean commits | [clean-commits.md](clean-commits.md) | Staging and every commit |
| 4 | Verification before claim | [verification-before-claim.md](verification-before-claim.md) | Before stating pass/fail/fixed in chat |
| 5 | Post-action verification | [post-action-verification.md](post-action-verification.md) | After implement, before push |

## Backlog & continuity

| # | Skill | File | When |
|---|--------|------|------|
| 6 | Autonomous backlog | [autonomous-backlog.md](autonomous-backlog.md) | Idle, between tasks, after a slice |
| 7 | Context preservation | [context-preservation.md](context-preservation.md) | End of session; STATE snapshot updates |

## CI & cost

| # | Skill | File | When |
|---|--------|------|------|
| 8 | CI as truth | [ci-as-truth.md](ci-as-truth.md) | Any “green/fixed” claim; after push |
| 9 | Auto-diagnose on red | [auto-diagnose-on-red.md](auto-diagnose-on-red.md) | CI or gate failure — agent fetches/repros |
| 10 | Cost awareness | [cost-awareness.md](cost-awareness.md) | Every session; before extra pushes |

Skipping any skill is a process failure. Failure modes these address: mixed UI/harness commits, validator gaps (e.g. DEDICATED_SPECS vs `e2e-smoke`), unpushed “local green”, log paste requests, CI minute burn, fix-one-break-another without pre/post gates.
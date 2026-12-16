# Agent skills (mandatory)

**Unified contract:** [`AGENT_CONTRACT.md`](../../AGENT_CONTRACT.md) (merged rules + skills).  
Entry router: [`AGENTS.md`](../../AGENTS.md); skill **procedures** stay in this folder.

Most skills have a thin [`.cursor/rules/`](../../.cursor/rules/) mirror with `alwaysApply: false` (load on relevance). **Always-on** rules: `agent-contract-router`, `agent-hard-gates`, `autonomy`, `subagent-model`, `verify-data-path-first`, `coordinator-handoff` — see AGENT_CONTRACT §19.

**Mechanical enforcement:** [hard-gates.md](hard-gates.md) + [`tools/agent_gates.py`](../../tools/agent_gates.py). Commit integrity, stability, scoped shared-module reflection, and push readiness have **hard halt** scripts. The remaining skills are agent-enforced.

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
| 13 | Definition of done | [definition-of-done.md](definition-of-done.md) | Before starting work; before marking done |

## CI, cost & stability

| # | Skill | File | When |
|---|--------|------|------|
| 8 | CI as truth | [ci-as-truth.md](ci-as-truth.md) | Any “green/fixed” claim; after push |
| 9 | Auto-diagnose on red | [auto-diagnose-on-red.md](auto-diagnose-on-red.md) | CI or gate failure |
| 10 | Cost awareness | [cost-awareness.md](cost-awareness.md) | Every session; before extra pushes |
| 14 | Regression response | [regression-response.md](regression-response.md) | New failures after a change |
| 15 | Stability gate | [stability-gate.md](stability-gate.md) | Before new feature/structural work |

## Documentation & config

| # | Skill | File | When |
|---|--------|------|------|
| 11 | Documentation coherence | [documentation-coherence.md](documentation-coherence.md) | Edits to living markdown |
| 12 | Config dual-end validation | [config-dual-end-validation.md](config-dual-end-validation.md) | Derived lists (harness, Playwright, phases) |
| 16 | Layer source of truth | [layer-source-of-truth.md](layer-source-of-truth.md) | UI, engine, or E2E/journey changes before ship |

Skipping any skill is a process failure.

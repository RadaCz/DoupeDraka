# Skill: Hard gates (mechanical enforcement)

Companion to the 16 skills. Cursor rules in [`.cursor/rules/agent-hard-gates.mdc`](../../.cursor/rules/agent-hard-gates.mdc).

## Automated (exit non-zero blocks)

| Gate | Command | Skills |
|------|---------|--------|
| Clean commit | `python tools/agent_gates.py clean-commit` (includes **backend-surface** when `alembic/versions`, `app/db.py`, `app/api.py` staged) | #3, #2 |
| Pre-commit hook | `python tools/agent_gates.py pre-commit` — commit integrity only | #3 |
| Stability (red tip) | `python tools/agent_gates.py stability-gate --working-tree` | #15 Stability gate |
| Shared-module reflection | `reflection-stamp` then `reflection-require` | #1, #2 |
| Push integration check | `cost-push` — docs tip-chase and unresolved local-repro checks | #10 Cost awareness |
| No push on local repro | `local-repro-mark`, `cost-push`; local repair commits remain allowed | #10 Cost awareness |

Optional: `git config core.hooksPath .githooks` runs `pre-commit` on every commit; push checks run in the separate `pre-push` hook.

## Agent-only (halt by refusal — not scriptable)

| Skill | Why |
|-------|-----|
| #4 Verification before claim | Judgment + CI run # citation |
| #5 Post-action verification | Path-specific command choice |
| #6 Autonomous backlog | Queue prioritization |
| #7 Context preservation | STATE prose quality |
| #8 CI as truth | GitHub conclusion interpretation |
| #9 Auto-diagnose on red | Log analysis |
| #11 Documentation coherence | Cross-doc editing |
| #12 Config dual-end validation | Paired harness changes |
| #13 Definition of done | Scope agreement |
| #14 Regression response | Revert vs fix-forward |

Agents must still **stop** on violation even when no script exists.

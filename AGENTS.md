# AGENTS.md — Doupě Draka (entry router)

**Binding operations:** [`AGENT_CONTRACT.md`](AGENT_CONTRACT.md) — single merged contract (sixteen skills, HALT gates, AUTONOMIE, Git/CI).  
**Product vision:** [`design/GDD.md`](design/GDD.md) — read **in full** before code, docs, or queue work.

Do not duplicate process prose in this file. Tooling and Cloud prompts may still link here; depth lives in **AGENT_CONTRACT** and linked skills.

---

## Authority hierarchy (on conflict)

| Priority | Source | Role |
|----------|--------|------|
| 1 | **This file** | Short router + hierarchy only |
| 2 | [`design/GDD.md`](design/GDD.md) | Product vision, scope, CPE; do not rewrite to bypass doc gates |
| 3 | [`AGENT_CONTRACT.md`](AGENT_CONTRACT.md) | Agent/operator process, skills, gates, autonomy |
| 4 | [`docs/RULESET_AUTHORITY.md`](docs/RULESET_AUTHORITY.md) | Ruleset / SRD 5.1 pins / approved deviations |
| 5 | [`docs/NIGHTLY_DEVELOPMENT_STATE.md`](docs/NIGHTLY_DEVELOPMENT_STATE.md) | Handoff snapshot (tip, CI evidence, blockers) — **not** a second queue order |
| 6 | **Code, config, Git HEAD, CI on exact SHA** | Implementation truth |
| 7 | **Scoped tech SOT** | e.g. [`docs/frontend-layout-stacking.md`](docs/frontend-layout-stacking.md), [`docs/GAMEPLAY_CONTRACTS_V1.md`](docs/GAMEPLAY_CONTRACTS_V1.md) |
| 8 | **Historical** | [`docs/DOC_TRUTH_MAP.md`](docs/DOC_TRUTH_MAP.md), [`docs/HISTORY_INDEX.md`](docs/HISTORY_INDEX.md), archives |

**Execution order (teď / pak):** [`docs/EXECUTION_SEQUENCE.md`](docs/EXECUTION_SEQUENCE.md) only. Active row detail: [`docs/MERGED_WORK_QUEUE.md`](docs/MERGED_WORK_QUEUE.md). **Tip / CI claims:** STATE + ci-as-truth (Actions run # + `head_sha` + success). Condensed pointer: [`docs/NORTH_STAR.md`](docs/NORTH_STAR.md).

**Not independent “what to build next” authorities:** [`docs/MASTER_PLAN_STATUS.md`](docs/MASTER_PLAN_STATUS.md) (historical), backlog prose that contradicts EXECUTION_SEQUENCE, `.agent/docs-buffer/**` (draft mirror only), sprint archives.

---

## Startup (minimal)

1. [`design/GDD.md`](design/GDD.md) — mandatory full read.  
2. [`docs/NIGHTLY_DEVELOPMENT_STATE.md`](docs/NIGHTLY_DEVELOPMENT_STATE.md) + [`docs/EXECUTION_SEQUENCE.md`](docs/EXECUTION_SEQUENCE.md) §4 (*aktuální krok*).  
3. [`AGENT_CONTRACT.md`](AGENT_CONTRACT.md) — especially §1–§4 when claiming limits, CI, or verification.  
4. [`docs/DOC_TRUTH_MAP.md`](docs/DOC_TRUTH_MAP.md) when editing docs; MERGED § for the **active** id only.

Prior handoff: seven-section block per [`docs/HANDOFF_TEMPLATE.md`](docs/HANDOFF_TEMPLATE.md).

---

## Cursor rules (tiering)

| Tier | Rules | Load |
|------|--------|------|
| **Always** | `agent-contract-router.mdc`, `agent-hard-gates.mdc`, `autonomy.mdc`, `subagent-model.mdc`, `verify-data-path-first.mdc`, `coordinator-handoff.mdc` | Every agent session |
| **On relevance** | Other [`.cursor/rules/`](.cursor/rules/) mirrors + [`docs/agent-skills/`](docs/agent-skills/) | When paths/skills apply; canonical prose in **AGENT_CONTRACT** + skill files |

List and dedup status: [`AGENT_CONTRACT.md` §19](AGENT_CONTRACT.md#19-source-inventory-owner-dedup-complete).

---

## Architecture & product (pointers)

- **Ten immutables**, Open Intent pipeline, engine vs content, player-feel bar → **AGENT_CONTRACT §7**.  
- **Layer SOT** (UI / engine / E2E) → **AGENT_CONTRACT §8**.  
- **Complete Player Experience** locks, five gates, scene-transition hygiene → **AGENT_CONTRACT §14** + GDD CPE mode.  
- **HTTP rate limits** (same-change) → **AGENT_CONTRACT §15**.  
- **Forbidden shortcuts** → **AGENT_CONTRACT §16**.

---

## Git / branch (pointer)

Agents commit on **`agent/nightly-development`** only; never `main` force-push or production deploy. Push discipline and docs buffer → **AGENT_CONTRACT §12–§13** and [`docs/CI_AND_QUEUE_FOUNDATION.md`](docs/CI_AND_QUEUE_FOUNDATION.md).

**Subagent model:** `composer-2.5` for implementation workers; parent **Task** must set `model` explicitly → **AGENT_CONTRACT §17**.
# CI, queue, and push foundation

**Status:** Canonical readable framework for **integrated batch → CI gate → exact-SHA verification → queue**.
**Audience:** Humans and all coding agents (`nightly-game-dev`, coordinators, Cloud Automations).

**Companion docs (do not duplicate their prose here):**

| Role | Doc |
|------|-----|
| Process, sixteen skills, HALT gates, AUTONOMIE | [`AGENT_CONTRACT.md`](../AGENT_CONTRACT.md) |
| Linear **teď / pak** product backlog | [`EXECUTION_SEQUENCE.md`](EXECUTION_SEQUENCE.md) |
| Tip SHA, CI run #, handoff one-liner | [`NIGHTLY_DEVELOPMENT_STATE.md`](NIGHTLY_DEVELOPMENT_STATE.md) |
| Full nightly prompt + Variant A/B | [`NIGHTLY_AGENT_PROMPT.md`](NIGHTLY_AGENT_PROMPT.md) |
| Skill procedures | [`docs/agent-skills/`](agent-skills/) — pointers only |

**Rule:** If this file disagrees with **`.github/workflows/ci.yml`** or **`tools/*.py`**, believe **code + green CI evidence**, then fix this doc in the same docs-rules commit.

---

## 1. Decision flow (single path)

Every push to `agent/nightly-development` (and `main` for baseline) enters **one** workflow: **CI gate** (`.github/workflows/ci.yml`). There is no separate verify workflow on the agent branch.

A coherent player stage may accumulate related atomic commits across layers. Local commits preserve reviewable change classes; the integrated range is verified together and pushed once. CI then validates the resulting branch tip.

```mermaid
flowchart TD
  PUSH[Push integrated batch to agent/nightly-development]
  CLASSIFY[Job: changes — docs_only?]
  CONTRACTS[Job: contracts — pytest bundle + harness]
  ROUTE{Code change?}
  MATRIX[Verify matrix: backend … e2e x14]
  SUCCESS{Workflow conclusion success?}
  NEXT[Continue the active CPE stage or EXECUTION_SEQUENCE]
  REPAIR[Diagnose and repair or revert by cause and evidence]

  PUSH --> CLASSIFY
  CLASSIFY --> CONTRACTS
  CONTRACTS --> ROUTE
  ROUTE -->|yes| MATRIX
  ROUTE -->|no, docs only| SKIP_MATRIX[Matrix jobs skipped]
  MATRIX --> SUCCESS
  SKIP_MATRIX --> SUCCESS
  SUCCESS -->|failure| REPAIR
  SUCCESS -->|success on exact tip SHA| NEXT
  REPAIR --> NEXT
```

The deleted `ci-autoadvance.yml` only prepared and uploaded a payload artifact; repository-wide consumer search found no workflow or active artifact downloader. GitHub Actions does not spawn agents. The local SRD helper remains available only when an actionable legacy SRD row is explicitly the current queue item; normal continuation follows the current CPE stage and EXECUTION_SEQUENCE.

---

## 2. Gate outcomes — what runs

| Stage | Job / step | `docs_only=true` | Code-change push |
|-------|------------|------------------|------------------|
| Classify | `changes` | Only `docs/*`, `.cursor/*`, `AGENTS.md`, `AGENT_CONTRACT.md` in diff | Any other path → not docs-only |
| Contracts | `contracts` | **Runs** | **Runs** |
| Verify anchor | `backend` | **Skipped** | **Runs** — success ⇒ full matrix considered executed |
| Heavy matrix | `docker-alembic`, `backend-postgres`, `backend-slow`, `frontend`, `e2e-deps` | **Skipped** | **Runs** |
| E2E | `e2e` matrix (**14** suites) | **Skipped** | **Runs** |

**Contracts bundle** (representative): harness validate, `backend-surface`, coordinator fixture validate, pytest including `test_agent_gates`, `test_ci_autoadvance_execution_sequence`, `test_docs_invariants`, journey/harness contract tests, and **Chapter One game-design gates** (§7 below).

**Concurrency:** `cancel-in-progress: false` keeps an active run intact. This lets a code matrix finish and provide a verified ancestor if a newer docs-only run skips the matrix. The workflow's per-ref concurrency group may retain only the newest pending run; exact-SHA claims still require the resulting run to complete successfully. `main` remains a baseline only; agents do not push there.

---

## 3. Atomic commits, integrated stages, and batch push

- Each local commit contains one logical change and one commit class. Keep the existing engine/UI and product/harness class boundaries; these protect review clarity and are independent of push batching.
- A coherent player stage may accumulate any reasonable number and combination of related atomic commits. Verify the combined stage locally, then push the range as one integration batch.
- Before pushing, `python tools/agent_gates.py cost-push` checks for the existing STATE branch-tip-only tip-chase and unresolved local-repro marker. It does not impose a count, order, or permitted-pair rule.
- A code batch runs the full CI matrix on the resulting SHA. Docs-only batches run contracts and may skip the heavy matrix under the verified-ancestor rule in §4. A manually triggered docs flush is optional, not a required landing window.
- Do not push an unresolved local reproducer, rewrite shared history, merge to `main`, or deploy production.

### 3.1 Historical incident — ruleset Step 1/2 pushes (#913 / #914)

This incident is retained as historical evidence only. Its former push-count and commit-order restrictions were removed; they are not current rules. Current local commits remain class-atomic, and the complete related range is verified and pushed together.

---

## 4. Verification evidence — tip matrix vs docs-only basis

**Claims:** Skill #8 — green/fixed requires **run # + `head_sha` + success** ([`ci-as-truth.md`](agent-skills/ci-as-truth.md)).

**Matrix evidence for the optional local SRD helper:** when explicitly needed, `ci_autoadvance_matrix_verification(head_sha)` in [`tools/agent_gates.py`](../tools/agent_gates.py) verifies the completed workflow basis:

| Case | `backend` job on tip run | Autoadvance matrix OK? | `basis_sha` stored in pending JSON |
|------|--------------------------|-------------------------|--------------------------------------|
| Code push, matrix green | success | Yes — `tip_full_matrix` | tip SHA; record updated in `.agent/last_full_matrix_green.json` |
| Docs-only push, contracts green | skipped | Yes **if** ancestor basis has verified full matrix | last full-matrix green SHA |
| Docs-only, no ancestor basis | skipped | **No** — `docs_only_no_basis_record` | — |
| Tip matrix failed / in progress | failed / missing | **No** / skip `unverified` | — |

**Persisted basis file:** [`.agent/last_full_matrix_green.json`](../.agent/last_full_matrix_green.json) — fields `sha`, `run_id`, `matrix_verified`, `source`.

**Owner seed** (when file absent but seed is git ancestor of tip): SHA `3b0babc70233f0611b8181b32b9cb265acbb0317`, run **48969794715** — documents the first merged full-matrix green on the unified `ci.yml` chain.

The helper is not automatic: a docs-only success with a verified ancestor can satisfy its matrix-basis check, but no payload or Task is launched unless a coordinator explicitly requests the helper for an active legacy SRD queue row.

---

## 5. Optional local SRD queue helper

[`tools/ci_autoadvance_execution_sequence.py`](../tools/ci_autoadvance_execution_sequence.py) is a local helper for the legacy SRD import rows below. It is not a GitHub Actions runner, does not launch agents, and is not required after every green CI run. The current CPE stage and [`EXECUTION_SEQUENCE.md`](EXECUTION_SEQUENCE.md) remain authoritative.

| EXECUTION_SEQUENCE §2 row | Legacy SRD tranche | Slug |
|---------------------------|--------------------|------|
| 5 | 6 | races |
| 6 | 7 | skills |
| 7 | 8 | combat |
| 8 | 9 | spellcasting |
| 9 | 10 | spells |

Use the helper only if one of those rows is still an actionable current queue item and exact-tip CI eligibility is needed. A prepared payload must still be validated, and a coordinator must explicitly launch any Task. The former `.github/workflows/ci-autoadvance.yml` artifact path was removed after inspection found no active in-repository artifact consumer.

---

## 6. Coordinator and automation safety

- Automation concurrency remains **1**; respect STATE's single-writer rule.
- Identify the exact CI run, branch, and SHA before making a green/fixed claim.
- CI completion triggers a Cursor automation wake only when that external automation is configured; it does not itself start an agent from GitHub Actions.
- Continue the active player stage as one integrated effort. A failure requires diagnosis and evidence-based repair or revert; there is no arbitrary repair-count cap.
- Keep `main` as baseline only. Do not merge to `main`, deploy production, rewrite shared history, or push while a local-repro marker is unresolved.

---

## 7. Chapter content quality gates (mandatory for Ch1 content)

Three **game-design contract** validators run in the **contracts** job pytest bundle (fast; no Playwright). Procedural detail: [`docs/agent-skills/game-design-contract-gates.md`](agent-skills/game-design-contract-gates.md).

| Gate | Tool / tests | Proves |
|------|----------------|--------|
| **(a) SRD hook FK graph** | [`tools/validate_srd_hook_graph.py`](../tools/validate_srd_hook_graph.py), `tests/test_srd_hook_graph.py` | Open5e-style cross-layer pins: `srd51_*_hooks.json`, chapter hooks, `ENGINE_MODELED` resolvers import under `app.engine`, extractor ↔ JSON parity |
| **(b) Chapter One encounter budget** | [`tools/encounter_budget_2024.py`](../tools/encounter_budget_2024.py), `tests/test_chapter_one_encounter_budget.py` | Labeled Ch1 fights stay within 2024 per-level XP budgets (adjusted XP); tolerances in test |
| **(c) Mechanical facts registry** | [`data/design/chapter_one_registry.yaml`](../data/design/chapter_one_registry.yaml), [`tools/verify_mechanical_registry.py`](../tools/verify_mechanical_registry.py), `tests/test_mechanical_registry.py` | UniKit-style verify — quest flags, location ids, capability keys for Ch1 MVP |

**Local proof before Ch1 content landings:**

```text
python tools/validate_srd_hook_graph.py
python tools/verify_mechanical_registry.py
python -m pytest tests/test_srd_hook_graph.py tests/test_chapter_one_encounter_budget.py tests/test_mechanical_registry.py -q
```

**When to update:** new Ch1 flag/location/capability → registry YAML + hooks; new scripted combat label → encounter budget test `LABELED_ENCOUNTERS`; new modeled resolver → hook JSON + graph validator expectations.

Standing mirror: [`.cursor/rules/game-design-standing.mdc`](../.cursor/rules/game-design-standing.mdc) — pointer only.

---

## 8. Agent run loop (Variant A vs B)

| Mode | Where | After batch push |
|------|--------|------------------|
| **A — Local / IDE / parent Task** | Continuous session | Continue the active player stage or next EXECUTION_SEQUENCE step without waiting for prior CI to start the next work. |
| **B — Cursor Automation** | CI completed trigger | End the current wake after the integrated batch; the configured external automation may resume on a later CI completion. |

Both modes preserve local combined verification before push, atomic commit classes, `cost-push`, and the stability gate before unrelated product edits on a red origin tip. A red result is repaired according to cause, blast radius, and evidence, without an arbitrary commit cap.

---

## 9. Superseded / deduplicated surfaces

| Former scattered topic | Now |
|------------------------|-----|
| Separate `ci-verify.yml` workflow_run chain | **Merged** into `ci.yml` post-`contracts` |
| “Docs-only SUCCESS = never autoadvance” | **Replaced** by matrix verification + `last_full_matrix_green` ancestor rules (§4) |
| MERGED / STATE / P0–P4 as execution order | **EXECUTION_SEQUENCE** only; P0 = repair priority, not parallel backlog |
| Queue prose in `AGENTS.md` Git section | **This file** + EXECUTION_SEQUENCE for CI/queue; AGENT_CONTRACT for skills |
| `docs/NIGHTLY_DEVELOPMENT_LOG.md` CI tables | Historical; operational truth = STATE + this foundation |

Update mirrors with **short pointers** only; do not fork second rulebooks.

---

## 10. Resolved contradictions (summary)

| Before | Current rule |
|--------|--------------|
| “Wait for green CI before next slice” vs AUTONOMIE | Begin the next allowed work without waiting; green/fixed claims still require run # + exact `head_sha` + success. |
| Atomically classified commits vs integrated player delivery | Keep commits atomic by class, verify the related stage together, and batch-push it. No count, order, or permitted-pair limit. |
| Daily docs buffer interpreted as a landing gate | Buffer and manual flush are optional conveniences. Substantive docs may ship alone or with related code in any order. |
| SRD work order in MERGED / STATE / GDD | [`EXECUTION_SEQUENCE.md`](EXECUTION_SEQUENCE.md) §2 and the current CPE stage remain the work-order authorities; the local SRD helper is optional. |

Full operating contract: [`AGENT_CONTRACT.md`](../AGENT_CONTRACT.md) §18.

---

## 11. Docs buffer and manual flush (optional convenience)

The mirror under [`.agent/docs-buffer/`](../.agent/docs-buffer/README.md), [`tools/docs_flush.py`](../tools/docs_flush.py), and the manually triggered workflow [`docs-daily-flush.yml`](../.github/workflows/docs-daily-flush.yml) are optional ways to accumulate and apply handoff edits. No scheduled push is configured. They do not define when docs may be committed, a landing quota, commit order, or a push-size limit. Substantive docs may be committed alone or batched with related code in any order.

The docs-buffer CI/local check has one narrow purpose: reject a docs-only change whose only delta is the volatile `| **Branch tip** |` row in [`NIGHTLY_DEVELOPMENT_STATE.md`](NIGHTLY_DEVELOPMENT_STATE.md). Substantive STATE updates, CI/run handoffs, and other docs content are allowed. Keep the existing guard because it prevents a redundant tip-chase commit; do not broaden it into a docs landing policy.

The manual flush utility aggregates available buffered edits in one generated commit as an implementation detail. The workflow no longer checks or limits how many commits are ahead before pushing. Its `cancel-in-progress: false` avoids overlapping manual flush jobs; CI's own per-ref concurrency behavior and exact-SHA evidence remain as described in §2 and §4.

---

*Updated: 2026-12-15 — removed commit-count/order and docs landing-window restrictions; retained atomic commit classes, CI verification, and STATE tip-chase protection.*

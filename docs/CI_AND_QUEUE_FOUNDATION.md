# CI, queue, and push foundation

**Status:** Canonical readable framework for **push → CI gate → verify → autoadvance → queue**.  
**Audience:** Humans and all coding agents (`nightly-game-dev`, coordinators, Cloud Automations).

**Companion docs (do not duplicate their prose here):**

| Role | Doc |
|------|-----|
| Process, sixteen skills, HALT gates, AUTONOMIE | [`AGENT_CONTRACT.md`](../AGENT_CONTRACT.md) |
| Linear **teď / pak** product backlog | [`EXECUTION_SEQUENCE.md`](EXECUTION_SEQUENCE.md) |
| Tip SHA, CI run #, handoff one-liner | [`NIGHTLY_DEVELOPMENT_STATE.md`](NIGHTLY_DEVELOPMENT_STATE.md) |
| Worker ↔ worker context (seven sections: assumptions, rejected paths, incl. **Why**) | [`HANDOFF_TEMPLATE.md`](HANDOFF_TEMPLATE.md) |
| Full nightly prompt + Variant A/B | [`NIGHTLY_AGENT_PROMPT.md`](NIGHTLY_AGENT_PROMPT.md) |
| Skill procedures | [`docs/agent-skills/`](agent-skills/) — pointers only |

**Rule:** If this file disagrees with **`.github/workflows/ci.yml`** or **`tools/*.py`**, believe **code + green CI evidence**, then fix this doc in the same docs-rules commit.

---

## 1. Decision flow (single path)

Every push to `agent/nightly-development` (and `main` for baseline) enters **one** workflow: **CI gate** (`.github/workflows/ci.yml`). There is no separate verify workflow on the agent branch (merged 2025-12-12 — see STATE handoff `3b0babc`).

```mermaid
flowchart TD
  PUSH[Push to agent/nightly-development]
  CLASSIFY[Job: changes — docs_only?]
  ONEPUSH[Job: one-commit-per-push]
  CONTRACTS[Job: contracts — pytest bundle + harness]
  MATRIX[Verify matrix: backend … e2e x14]
  SUCCESS{Workflow conclusion success?}
  MATRIX_OK{Full matrix on tip OR docs_only + ancestor basis?}
  AUTO[ci_autoadvance_execution_sequence.py]
  SPAWN{Exit 0?}
  TASK[Coordinator Task → nightly-game-dev]
  MANUAL[Variant A: next EXECUTION_SEQUENCE step inline]
  STOP[Exit 2 skip or Variant B stop after push]

  PUSH --> CLASSIFY
  CLASSIFY --> ONEPUSH
  ONEPUSH --> CONTRACTS
  CLASSIFY -->|docs_only=true| CONTRACTS
  ONEPUSH -->|skipped if docs_only| CONTRACTS
  CONTRACTS --> MATRIX
  CLASSIFY -->|docs_only=true| SKIP_MATRIX[Matrix jobs skipped]
  CONTRACTS --> SUCCESS
  MATRIX --> SUCCESS
  SKIP_MATRIX --> SUCCESS
  SUCCESS -->|failure| REPAIR[Max 2 repair commits — regression response]
  SUCCESS -->|success on tip SHA| MATRIX_OK
  MATRIX_OK -->|yes| AUTO
  MATRIX_OK -->|no / in progress| STOP
  AUTO --> SPAWN
  SPAWN -->|0 + pending SRD row 5–9| TASK
  SPAWN -->|2| MANUAL
  SPAWN -->|2| STOP
  TASK --> IMPLEMENT[Implement EXECUTION_SEQUENCE §2 SRD row]
  MANUAL --> IMPLEMENT
```

**Coordinator / Variant B:** on **SUCCESS** for tip SHA, run autoadvance **before** guessing the next slice ([`NIGHTLY_AGENT_PROMPT.md`](NIGHTLY_AGENT_PROMPT.md) TRIGGER §5). **GHA cannot spawn** subagents — `ci-autoadvance.yml` only validates and uploads `.agent/ci_autoadvance_pending.json` ([`NIGHTLY_CLOUD_AGENT_SETUP.md`](NIGHTLY_CLOUD_AGENT_SETUP.md) §4.5).

---

## 2. Gate outcomes — what runs

| Stage | Job / step | `docs_only=true` | Code-change push |
|-------|------------|------------------|------------------|
| Classify | `changes` | Only `docs/*`, `.cursor/*`, `AGENTS.md`, `AGENT_CONTRACT.md` in diff | Any other path → not docs-only |
| One-push | `one-commit-per-push` | **Skipped** | **Runs** — `one-push-ci` on `before..after` |
| Contracts | `contracts` | **Runs** (always after classify) | **Runs** |
| Verify anchor | `backend` | **Skipped** | **Runs** — success ⇒ full matrix considered executed |
| Heavy matrix | `docker-alembic`, `backend-postgres`, `backend-slow`, `frontend`, `e2e-deps` | **Skipped** | **Runs** |
| E2E | `e2e` matrix (**14** suites) | **Skipped** | **Runs** |

**Contracts bundle** (representative): harness validate, `backend-surface`, coordinator fixture validate, pytest including `test_agent_gates`, `test_ci_autoadvance_execution_sequence`, `test_one_push_policy`, `test_docs_invariants`, journey/harness contract tests, and **Chapter One game-design gates** (§7 below).

**Concurrency:** `cancel-in-progress: false` on the workflow — do not rely on cancelling an in-flight run when a second push lands; preserves one-push evidence and matrix completion.

---

## 3. Push discipline — one commit per push

**Universal rule on `agent/nightly-development`:** each push advances the branch by **at most two commits**, and only when the second is a **sanctioned tranche closure**.

| Commits in push | Allowed? | Mechanism |
|-----------------|----------|-----------|
| **1** | Yes (default) | Product, harness, `ci-fix-only`, or **sanctioned** `docs-rules: daily docs flush` only (§11 — no other daytime docs-only) |
| **2** | Yes **only** if pair | (1) product/engine/harness slice, then (2) `docs-rules:` STATE/EXECUTION_SEQUENCE closure referencing the slice or tranche |
| **3+** | **No** | CI `one-commit-per-push` and local `cost-push` → `one-push` gate fail |

**Implementation:** [`tools/one_push_policy.py`](../tools/one_push_policy.py) — `MAX_COMMITS_PER_PUSH = 2`, `DOC_RULES_SUBJECT_PREFIX = "docs-rules:"`, `check_one_push` / `check_local_commits_ahead`.

**Local before push:** `python tools/agent_gates.py cost-push` includes **one-push** ahead of origin.

**Docs-only pushes:** one-push job is **skipped** (STATE/contract-only tips are expected to be single-commit); agents still prefer **one logical docs-rules commit** per landing.

**Contradiction removed:** “One reviewable commit per slice” (AGENTS / nightly prompt) **means one push unit** — either one commit, or the sanctioned **slice + docs-rules** pair — not unbounded multi-commit pushes.

### 3.1 Incident — ruleset Step 1/2 pushes (#913 / #914)

**Fix-forward (2025-12-12):** do **not** rewrite history on `329ae52` / `8b149eb`; land a **single** `docs-rules:` note commit so the next tip CI is workflow-**success** while keeping an honest audit of the offending pushes.

| Run | `head_sha` | Push range | Violation |
|-----|------------|------------|-----------|
| **#913** / `48976746142` | `8b149eb` | `4b2b277..8b149eb` (**3** commits) | `max 2` — `docs-rules:` + `engine-backend:` + `harness-ci:` in one push |
| **#914** / `48977210290` | `329ae52` | `8b149eb..329ae52` (**2** commits) | Unsanctioned pair — `docs-rules:` (`8cfe005`) **before** `harness-ci:` (`329ae52`); policy requires **slice first**, `docs-rules:` **second** only |

**Future discipline (ruleset / multi-layer slices):**

1. **Never 3+ commits** on one push — split into separate pushes or squash locally **before** push.
2. **Two-commit push** = **`engine-backend` / `harness-ci` / product slice** → then **`docs-rules:`** closure referencing the slice SHA, tranche id, or `closure` in the subject.
3. **Wrong order cannot be fixed by pairing** — `docs-rules` then `harness-ci` always fails `validate_sanctioned_tranche_commits`.
4. **Deposit §11 buffer** for daytime STATE / EXECUTION_SEQUENCE edits; **flush** one `docs-rules:` commit, or include the `docs-rules:` row in the **same sanctioned pair** as the code slice.
5. **Matrix basis** on a code tip that failed only `one-commit-per-push`: record full-matrix green on the harness SHA in `.agent/last_full_matrix_green.json` when `backend` **success**; land **one** docs-only commit forward for green workflow conclusion on the new tip.

Prior partial closeout: `05ae18f` — `docs-rules: daily docs flush (Ruleset Step 2 closed)` — CI **#915** **`success`** (`before=329ae52`, one commit). This section records the **#913 / #914** audit and agent pairing rules explicitly (Fix D).

---

## 4. Verification evidence — tip matrix vs docs-only basis

**Claims:** Skill #8 — green/fixed requires **run # + `head_sha` + success** ([`ci-as-truth.md`](agent-skills/ci-as-truth.md)).

**Autoadvance eligibility** (stricter than chat claims): after workflow **success**, `ci_autoadvance_matrix_verification(head_sha)` in [`tools/agent_gates.py`](../tools/agent_gates.py):

| Case | `backend` job on tip run | Autoadvance matrix OK? | `basis_sha` stored in pending JSON |
|------|--------------------------|-------------------------|--------------------------------------|
| Code push, matrix green | success | Yes — `tip_full_matrix` | tip SHA; record updated in `.agent/last_full_matrix_green.json` |
| Docs-only push, contracts green | skipped | Yes **if** ancestor basis has verified full matrix | last full-matrix green SHA |
| Docs-only, no ancestor basis | skipped | **No** — `docs_only_no_basis_record` | — |
| Tip matrix failed / in progress | failed / missing | **No** / skip `unverified` | — |

**Persisted basis file:** [`.agent/last_full_matrix_green.json`](../.agent/last_full_matrix_green.json) — fields `sha`, `run_id`, `matrix_verified`, `source`.

**Owner seed** (when file absent but seed is git ancestor of tip): SHA `3b0babc70233f0611b8181b32b9cb265acbb0317`, run **48969794715** — documents the first merged full-matrix green on the unified `ci.yml` chain.

**Important:** Docs-only **workflow success** does **not** automatically mean “skip autoadvance.” Autoadvance **may proceed** when matrix verification inherits the last full-matrix green ancestor. Exit **2** with reason `docs_only_*` is **not** the same as “docs-only push” alone — read script stderr.

---

## 5. EXECUTION_SEQUENCE ↔ CI autoadvance ↔ SRD tranches

| Concept | Authority |
|---------|-----------|
| **What to build next (product order)** | [`EXECUTION_SEQUENCE.md`](EXECUTION_SEQUENCE.md) §2 — sole execution SOT |
| **MERGED row detail** | [`MERGED_WORK_QUEUE.md`](MERGED_WORK_QUEUE.md) for active id only |
| **What autoadvance spawns** | **Only** EXECUTION_SEQUENCE §2 table rows **5–9** = **SRD import tranches 6–10** (races → spells) |

**Mapping** (table row → tranche) — from [`tools/ci_autoadvance_execution_sequence.py`](../tools/ci_autoadvance_execution_sequence.py):

| EXECUTION_SEQUENCE §2 row | SRD tranche | Slug |
|---------------------------|-------------|------|
| 5 | 6 | races |
| 6 | 7 | skills |
| 7 | 8 | combat |
| 8 | 9 | spellcasting |
| 9 | 10 | spells |

**Row 10** (Ch1 SRD closure) and rows **11+** (backbone, Assembly, layout, billing, …) are **not** selected by autoadvance — Variant A workers take them from EXECUTION_SEQUENCE directly; coordinators do not spawn from script alone.

**After green tip CI:**

```text
python tools/ci_autoadvance_execution_sequence.py --head-sha <tip_sha>
```

| Exit | Meaning | Action |
|------|---------|--------|
| **0** | Pending JSON + validated `coordinator-task-payload.json` | Coordinator **`Task`** → `nightly-game-dev`, `composer-2.5` |
| **2** | Skip (sha mismatch, CI not success, matrix basis failed, stability gate, no actionable SRD row 5–9, pending already prepared) | No spawn; Variant A may continue queue manually |
| **1** | Validate/write error | Fix tooling or payload; do not spawn |

**SRD tranche product pattern** (EXECUTION_SEQUENCE §2 footer): manifest → parity pytest → engine `app/engine/srd_*` **after** green parity — typically **product commit** then optional **`docs-rules:`** closure commit in **one sanctioned push**.

**P0 table in `queue-auto-advance.mdc`:** still applies for **repair priority** (CI red blocks unrelated product), but **execution order** for SRD backlog is EXECUTION_SEQUENCE §2, not a parallel P3 numbering.

---

## 6. Spawn rules (coordinator)

1. CI **SUCCESS** on `head_sha` == `origin/agent/nightly-development` tip (workflow file `ci.yml`).
2. Run `ci_autoadvance_execution_sequence.py` with `--head-sha` (default: require CI success + matrix verification).
3. Exit **0** → load `.agent/ci_autoadvance_pending.json` + `coordinator-task-payload.json`; `python tools/validate_coordinator_task.py` must pass **before** Task invoke ([`task-spawn-require-prompt.mdc`](../.cursor/rules/task-spawn-require-prompt.mdc)).
4. Set `spawned: true` in pending after successful Task spawn.
5. Worker prompt must include AUTONOMIE + stability gate + active tranche ([`subagent-model.mdc`](../.cursor/rules/subagent-model.mdc)).
6. **Single-writer:** refuse if another agent owns the tip (STATE § Single-writer limit).

Mirror: [`.cursor/rules/ci-autoadvance-on-green.mdc`](../.cursor/rules/ci-autoadvance-on-green.mdc) — procedural stub; **this section is canonical** for spawn eligibility tables.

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

| Mode | Where | After push |
|------|--------|------------|
| **A — Local / IDE / parent Task** | This subagent inline | Continue next EXECUTION_SEQUENCE step without waiting for prior CI to **start** coding ([`player-experience-continuous.mdc`](../.cursor/rules/player-experience-continuous.mdc)) |
| **B — Cursor Automation** | CI completed trigger | **Stop** after one slice + push; next wake on SUCCESS |

Shared: green **local** proof before push; `clean-commit` / `cost-push`; stability gate before **new** product edits when origin tip CI is red; max **2** repair commits per failure class.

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

| Before | After |
|--------|--------|
| Autoadvance exit 2 described as “docs-only CI” | Exit 2 = any skip reason; docs-only tips **can** autoadvance with §4 basis |
| “Wait for green CI before next slice” vs AUTONOMIE | **Start** next slice without waiting; **claims** still need run # + `head_sha` |
| Multiple commits per push for “slice + docs” | **Sanctioned pair** only (`one_push_policy`); otherwise one commit |
| SRD work order in MERGED vs STATE vs GDD | **EXECUTION_SEQUENCE** §2; autoadvance rows **5–9** only |

Full table: [`AGENT_CONTRACT.md`](../AGENT_CONTRACT.md) §18.

---

## 11. Docs buffer and daily flush (standing)

**Binding** for all agents on `agent/nightly-development`. Pairs with §3 push discipline and [`tools/docs_buffer_policy.py`](../tools/docs_buffer_policy.py) / [`tools/docs_flush.py`](../tools/docs_flush.py). Mirrors: [`AGENT_CONTRACT.md`](../AGENT_CONTRACT.md) §13, [`.cursor/rules/context-preservation.mdc`](../.cursor/rules/context-preservation.mdc), [`.cursor/rules/documentation-coherence.mdc`](../.cursor/rules/documentation-coherence.mdc).

### 11.0 Standing rules (owner-approved loop fix)

| # | Rule |
|---|------|
| **(1) Buffer by day** | During the calendar day (**Europe/Prague**), **buffer** doc edits — do **not** land them on the branch tip until flush. **One flush per calendar day** (cron + at most one manual `workflow_dispatch` if cron missed). **Never** create a commit whose **only** purpose is syncing STATE **branch tip**, **CI run #**, or **handoff** lines; **deposit** those edits under **`.agent/docs-buffer/`** (mirror tree) until flush or until they ship as the **second** commit of a §3 sanctioned pair after a code slice. |
| **(2) `docs-rules:` placement** | `docs-rules:` commits **only** as the **second** commit in a push, **after** a product / `engine-backend` / `harness-ci` / `ci-fix-only` slice. **No** standalone docs-only push during the day except the sanctioned subject **`docs-rules: daily docs flush`** from `tools/docs_flush.py` / [`.github/workflows/docs-daily-flush.yml`](../.github/workflows/docs-daily-flush.yml) `workflow_dispatch` (**once per day**). |
| **(3) One push unit** | **Max 2 commits per push**; if both code and docs ship together: **code commit first**, **`docs-rules:` second** — never three commits; never `docs-rules:` before harness / engine / product. Local `cost-push` and CI `one-commit-per-push` enforce the same logic as §3. |

Agents **do not** push standalone docs-only commits to `agent/nightly-development` during the day (except daily flush). Deposit bufferable paths under **`.agent/docs-buffer/`** using the **mirror tree** (repo-relative paths preserved — see [`.agent/docs-buffer/README.md`](../.agent/docs-buffer/README.md)).

| Topic | Rule |
|--------|------|
| **Bufferable paths** | `docs/**`, `.cursor/**`, root `AGENT_CONTRACT.md`, `AGENTS.md` — classifier: [`tools/docs_buffer_policy.py`](../tools/docs_buffer_policy.py) |
| **Non-bufferable** | e.g. `design/GDD.md`, `design/**`, app/frontend — **not** a bypass for daytime STATE churn (see §11.1) |
| **Reading** | Main tree and buffer copy are both valid for agents; flush applies buffer → main tree |
| **Flush schedule** | **00:00 Europe/Prague** calendar boundary; GHA cron **`23:00 UTC`** ([`docs-daily-flush.yml`](../.github/workflows/docs-daily-flush.yml)) + `workflow_dispatch` |
| **Flush commit** | Exactly **one** `docs-rules: daily docs flush (…)` commit + **one push** (`tools/docs_flush.py flush`; `DOCS_FLUSH_BYPASS=1` only inside that workflow) |
| **Off-window gate** | CI job `docs-buffer-gate` + local `cost-push` → message contains **`wait for daily flush`** |
| **Unaffected** | Code-change pushes; **sanctioned tranche pair** (product + `docs-rules:` closure — push is not `docs_only`) |
| **SRD tranche docs half** | Prefer product push first; queue **STATE / EXECUTION_SEQUENCE** edits in buffer unless part of the **same push** as the product slice (second commit only) |

**CI chain:** `changes` job still sets `docs_only` (via `docs_buffer_policy.py ci-classify`). Docs-only flush tips still skip the heavy matrix and may autoadvance on §4 ancestor basis — unchanged.

**Loop audit (2025-12-12):** the docs-rules **spin** came from **agent session handoffs** (STATE tip / CI # / handoff lines pushed off-window) and **manual / repeated flushes** — **not** from `ci_autoadvance_execution_sequence.py`, **not** from a GitHub Actions bot rewriting STATE.

### 11.1 Docs-rules loop halt (standing)

**HALT** the following — they recreate CI noise and violate §11.0:

| Forbidden | Why |
|-----------|-----|
| Repeated manual `python tools/docs_flush.py flush --day-label …` | At most **one** flush landing per calendar day (cron or single `workflow_dispatch`). Extra flushes fight one-push and matrix cadence. |
| **STATE tip-chase** commits | Example: `e3b0686` — `docs-rules:` whose sole delta is fixing **branch tip** / **CI run #** after a prior slice. Use **buffer** until daily flush or **`docs-rules:` second commit** after the referenced product SHA. |
| **Mixed-path evasion** | Editing `design/GDD.md` or other **non-bufferable** files **only** so a push is not `docs_only` and `docs-buffer-gate` skips — while the real intent is daytime STATE / contract batching. Land GDD/product doc changes in **product commits**; land STATE / EXECUTION_SEQUENCE / skills in **buffer** or sanctioned pair **second** row. |
| **docs-rules before slice** | Always fails `validate_sanctioned_tranche_commits` (CI **#914** class). Reorder locally before push; history rewrite on shared tip requires owner approval. |
| **3+ commits per push** | Always fails `MAX_COMMITS_PER_PUSH` (CI **#913** class). Split pushes or squash locally **before** push. |

**Sanctioned pair reminder:** second subject must start with `docs-rules:`; first must **not**; closure should cite the first commit short SHA, `tranche`, or `closure` in the message ([`tools/one_push_policy.py`](../tools/one_push_policy.py) `is_sanctioned_tranche_second_commit`).

**Gate replay (#913 / #914):** with §11.0 discipline, **#913** (three commits in one push) still **fails** — split into ≤2 commits per push. **#914** ( `docs-rules:` before `harness-ci:` ) **fails** until reordered; **`harness-ci:` then `docs-rules:`** referencing the harness SHA **passes** `one-commit-per-push` (matrix already green on harness tip). No CI workflow change required for that replay.

---

*Last consolidated: 2025-12-12 — §11 standing docs-rules loop fix (owner-approved).*
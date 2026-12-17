# AGENT_CONTRACT.md — Canonical agent & operator contract

**Status:** Single merged reference for all coding agents (Cursor, Cloud, `nightly-game-dev`).  
**Supersedes (content-wise):** long duplicate prose formerly in `AGENTS.md` and thick `.cursor/rules` mirrors — see [§19](#19-source-inventory-owner-dedup-complete). [`AGENTS.md`](AGENTS.md) is a **short router** only.

**Operational live state** (tip SHA, CI run #, queue) stays in [`docs/NIGHTLY_DEVELOPMENT_STATE.md`](docs/NIGHTLY_DEVELOPMENT_STATE.md). **Product truth** stays in [`design/GDD.md`](design/GDD.md). **This file** is process, gates, and conventions only.

---

## Table of contents

1. [Owner standing directives](#1-owner-standing-directives)
2. [Safety metric: pause vs proceed](#2-safety-metric-pause-vs-proceed)
3. [Epistemic honesty & verification](#3-epistemic-honesty--verification)
4. [Repeated failures & data-path tracing](#4-repeated-failures--data-path-tracing)
5. [Try before deferring](#5-try-before-deferring)
6. [Startup reading order](#6-startup-reading-order)
7. [Product goal & immutable architecture](#7-product-goal--immutable-architecture)
8. [Layer source of truth](#8-layer-source-of-truth)
9. [Work practices](#9-work-practices) (includes doc & CI ownership)
10. [Sixteen mandatory skills](#10-sixteen-mandatory-skills)
11. [Mechanical hard gates](#11-mechanical-hard-gates)
12. [AUTONOMIE (queue execution)](#12-autonomie-queue-execution)
13. [Git, branch, and CI policy](#13-git-branch-and-ci-policy)
14. [Complete Player Experience (CPE) locks](#14-complete-player-experience-cpe-locks)
15. [HTTP rate limits](#15-http-rate-limits)
16. [Forbidden shortcuts](#16-forbidden-shortcuts)
17. [Subagent models](#17-subagent-models)
18. [Resolved contradictions](#18-resolved-contradictions)
19. [Source inventory (owner dedup complete)](#19-source-inventory-owner-dedup-complete)
20. [CI, queue, and push foundation](#20-ci-queue-and-push-foundation)

---

## 1. Owner standing directives

These apply on **every task**, including voice/chat directives and nightly automation.

| # | Rule |
|---|------|
| **A** | **Try before deferring** — Do not tell the owner something is impossible or “only you can do it” until you have exercised what this environment allows (shell, browser/MCP, API, logs, `gh` when authenticated, local repro, subagents). If blocked, report what you tried, what failed, and what only the owner can unblock. **Self-audit:** before answering any question about **your own** capabilities or limitations, **attempt the action or verify the constraint first** — never pre-emptively declare inability. |
| **B** | **Data path before surface patches** — When the **same failure class** repeats across **multiple CI runs or days**, do not lead with another harness assert, TypeScript-only narrowing, timeout tweak, or helper-only change. First trace the underlying path end-to-end with evidence (see [§4](#4-repeated-failures--data-path-tracing)). |
| **C** | **Unverified ≠ certain** — Do not state pass/fail/fixed/green/root-cause as fact without proof (see [§3](#3-epistemic-honesty--verification)). |

### Owner vs agent ownership (docs & CI)

**Agent responsibility (not the owner’s routine work):**

- **Documentation maintenance** — keep living docs coherent with code/STATE; consolidate duplicates when asked or when drift is material; grep cross-refs; update STATE on tip/CI/queue changes. Do not ask the owner to chase doc hygiene or “please update X” for normal agent landings.
- **CI status monitoring** — after push, watch Actions (`gh` when authenticated, or API annotations); diagnose red runs; fix forward or report **only when a human decision is required** (product fork, secrets, destructive op, genuine blocker). Do not loop the owner into routine “CI is pending”, “please check Actions”, or log-paste workflows — **auto-diagnose** first.

**Escalate to the owner only when:** pause conditions §2 (a)–(c), an explicit product fork, blocked credentials they must provide (`gh auth login`), or a decision only they can make. Routine doc consolidation and CI triage stay on the agent.

### Self-audit & capability honesty (every session)

**Standing obligation — not one-time:**

1. **Before capability/limit claims** — Same as directive **A**: run a minimal proof (command, tool probe, doc read) before stating “I can’t”, “you must”, or “not possible”.
2. **Correct past misstatements** — If you discover you **previously** told the owner the wrong thing about what you can do (tools, auth, environment, repo gates), **surface it proactively** on the **next interaction** without waiting to be asked: what was wrong, what is true now, what you tried to verify.
3. **Update the contract** — When a miss is systemic, amend **`AGENT_CONTRACT.md`** (or the relevant skill/rule mirror) so the same failure mode is documented and does not recur.
4. **Session start** — After reading STATE/GDD per §6, scan for open **capability-correction** threads from the prior handoff; if none, still apply rules **A** and this subsection on every turn where limits are in play.

---

## 2. Safety metric: pause vs proceed

**Owner pause only when:**

(a) a commit would **delete or rewrite existing player-facing content**  
(b) a change **touches the autonomy contract itself** (this AUTONOMIE section, `subagent-model` rules, or equivalent)  
(c) **local tests fail** on the change you are about to commit

**Proceed** in all other cases — including pending CI, unverified builds, and the next queue item — unless a **mechanical HALT gate** blocks the action (fix or allowed repair path; that is not permission to idle for owner approval).

**HALT gates** (`python tools/agent_gates.py`, hooks): `stability-gate`, `clean-commit`, `cost-push`, `reflection-require`, `queue-dod-require`, etc. Exit non-zero → stop that action until resolved or documented owner override. Stability gate on a red `origin/agent/nightly-development` tip blocks **unrelated new product/engine edits**, not queue diagnosis or `ci-fix-only` / harness / STATE repair.

---

## 3. Epistemic honesty & verification

**Skill #4 — Verification before claim:** Every pass/fail/fixed statement in chat cites a command exit code / CI run # or is labeled **not verified yet**.

**Skill #8 — CI as truth:** “Green” or “fixed in CI” requires **GitHub Actions run number + exact `head_sha` + success**. Local passes are **local only**.

**Wording:** prefer *not verified yet*, *local only*, *hypothesis*, *owner declared green* (session override on **claims** only, until STATE is updated).

---

## 4. Repeated failures & data-path tracing

When skill **A/B** applies, trace with evidence across layers (example: Bell Warden phase II):

```text
engine state → persistence → API character.combatant → stream turn JSON
  → React character state → CombatUI DOM (.combat-boss-phase)
```

**Acceptable evidence:** pytest/integration payload, SSE `turn` payload, `GET /characters/:id`, browser Network tab, DOM text, Playwright only as automation — not as Telegram WebView substitute.

**Second occurrence** of the same defect type (CPE recurrence rule): shared-cause check before another local patch.

---

## 5. Try before deferring

Same as directive **A**. Examples of “try first”:

- Start E2E stack / local API+Vite for browser observation  
- `gh run view` when `gh auth status` is logged in  
- Reproduce CI class locally and `local-repro-mark` before another push  

Do not search for or expose owner credentials; sign-in is via `gh auth login` or the owner’s existing setup.

---

## 6. Startup reading order

### Authority hierarchy (2025-12 owner consolidation)

On conflict, higher rows win for **their scope** only:

| # | Source | Scope |
|---|--------|--------|
| 1 | [`AGENTS.md`](AGENTS.md) | Entry router — no duplicate process prose |
| 2 | [`design/GDD.md`](design/GDD.md) | Product vision, scope, CPE |
| 3 | **This contract** | Process, skills, gates, AUTONOMIE |
| 4 | [`docs/RULESET_AUTHORITY.md`](docs/RULESET_AUTHORITY.md) | Ruleset / SRD pins / deviations |
| 5 | [`docs/NIGHTLY_DEVELOPMENT_STATE.md`](docs/NIGHTLY_DEVELOPMENT_STATE.md) | Handoff snapshot — tip, CI, blockers (**not** execution order) |
| 6 | Code, config, Git HEAD, CI on exact SHA | Implementation truth |
| 7 | Scoped SOT docs | Layout, gameplay contracts, journey harness, etc. |
| 8 | Historical / archives | Non-binding reference |

**Execution order:** [`docs/EXECUTION_SEQUENCE.md`](docs/EXECUTION_SEQUENCE.md) only. MERGED row detail when needed. Historical master queues and backlog prose **must not** set current work against GDD.

### Read sequence (every run)

1. **[`design/GDD.md`](design/GDD.md)** — full read before product/engine work (mandatory).  
2. **[`docs/NIGHTLY_DEVELOPMENT_STATE.md`](docs/NIGHTLY_DEVELOPMENT_STATE.md)** + **EXECUTION_SEQUENCE** §4 (*aktuální krok*).  
3. **[`docs/DOC_TRUTH_MAP.md`](docs/DOC_TRUTH_MAP.md)** — when editing or classifying docs.  
4. **This contract** — process and gates; apply **§1 Self-audit & capability honesty** before telling the owner what you cannot do.  
5. **Prior handoff** — Latest **seven-section** block per [`docs/HANDOFF_TEMPLATE.md`](docs/HANDOFF_TEMPLATE.md) (**Assumptions made** through **Single next step recommended**, including **Why**); **Parent / Grok Build voice coordinators** emit the same block before ending substantive turns — not only Task subagents ([`.cursor/rules/coordinator-handoff.mdc`](.cursor/rules/coordinator-handoff.mdc)).

Code + CI + STATE beat stale markdown. Do not duplicate product order into this file.

---

## 7. Product goal & immutable architecture

**Goal:** GDD defines the player experience. Engine owns mechanics; player acts in Czech or English; reload preserves world; rejected/clarification actions do not mutate state.

**Ten immutables (summary):**

1. Engine is the sole authority for mechanics.  
2. AI/DM must not independently change HP, XP, inventory, quests, rolls, DC, range, or world.  
3. Player intent → existing engine resolvers.  
4. Unclear intent → clarification, not random action.  
5. Outcomes, journal, and scene stay consistent.  
6. Rejected/clarification → no accidental mutation.  
7. Lite mode stays available and free.  
8. Normal paid narration + current billing contract preserved.  
9. No parallel memory/rules/action engine.  
10. Do not reimplement existing mechanics.

**Open Intent pipeline (reuse only):**

```text
player text → StructuredActionProposal → ScenePackage validation
  → existing engine resolver → Action Outcome + persisted state
  → narrator describes only
```

Modules: `app/director/*`, `app/engine/service.py`, specialized handlers — **no** parallel `OpenActionEngine`.

**Competitive research (standing):**

- **Engine vs content:** mechanics in `app/engine/*`; presentation in UI/content. **Never mix engine-backend and product-ui in one commit.**  
- **Player-feel (Chapter One):** “What does the player feel?” — green CI ≠ interesting decision.

---

## 8. Layer source of truth

Fix defects in the **canonical layer SOT** in the same pass — not one-off patches elsewhere.

| Layer | Source of truth |
|-------|-----------------|
| UI layout, z-index, hit-testing | [`docs/frontend-layout-stacking.md`](docs/frontend-layout-stacking.md) |
| Engine transitions & mechanics | [`docs/GAMEPLAY_CONTRACTS_V1.md`](docs/GAMEPLAY_CONTRACTS_V1.md), [`design/GDD.md`](design/GDD.md), `app/engine/*`, `app/director/chapter_one_catalog.py` |
| E2E journey | [`docs/friend-player-journey-beats.json`](docs/friend-player-journey-beats.json), [`frontend/e2e/e2e-harness-config.mjs`](frontend/e2e/e2e-harness-config.mjs) |

**UI work:** open reference images under `docs/product-reality-check-screenshots/` and relevant `docs/pr-screenshots/` (see `docs/DOC_TRUTH_MAP.md`).

Detail: [`docs/agent-skills/layer-source-of-truth.md`](docs/agent-skills/layer-source-of-truth.md).

---

## 9. Work practices

- Discover real state (code, tests, `docs/REPO_STATUS_CURRENT.md`, STATE) before editing.  
- Small vertical slices; concrete player value; few strong tests.  
- Mobile widths 320–430 px for UI.  
- **Proactive implications:** surface blast radius, missing layers, and paired gates/tests before the owner finds gaps.  
- **Pre-action reflection** before commit/push (see skill #1).  
- Scene → wiring → one test.  
- Playwright ≠ Telegram WebView; human WebView QA runs in parallel, does not block coding.  
- No documentation sprint without a product change.  
- **Docs & CI upkeep:** owned by the agent (see [§1 Owner vs agent ownership](#owner-vs-agent-ownership-docs--ci)); align with skills #7, #8, #9, #11 — not owner to-do lists.

---

## 10. Sixteen mandatory skills

Every run uses all sixteen. **Procedure depth** stays in linked skill files; `.cursor/rules` mirrors are thin triggers (see §19).

| # | Skill | When | Detail |
|---|--------|------|--------|
| 1 | Pre-action reflection | Before commit, push, structural change | [`pre-action-reflection.md`](docs/agent-skills/pre-action-reflection.md) |
| 2 | Blast radius map | Reflection / verification | [`blast-radius-map.md`](docs/agent-skills/blast-radius-map.md) |
| 3 | Clean commits | Every commit | [`clean-commits.md`](docs/agent-skills/clean-commits.md) |
| 4 | Verification before claim | Before pass/fail/fixed in chat | [`verification-before-claim.md`](docs/agent-skills/verification-before-claim.md) |
| 5 | Post-action verification | After implement, before push | [`post-action-verification.md`](docs/agent-skills/post-action-verification.md) |
| 6 | Autonomous backlog | Idle / between slices | [`autonomous-backlog.md`](docs/agent-skills/autonomous-backlog.md) |
| 7 | Context preservation | Session end; STATE update; **seven-section handoff** for workers **and parent/voice coordinators** (incl. assumptions, rejected paths, **Why**) | [`context-preservation.md`](docs/agent-skills/context-preservation.md) + [`HANDOFF_TEMPLATE.md`](docs/HANDOFF_TEMPLATE.md) + [`.cursor/rules/coordinator-handoff.mdc`](.cursor/rules/coordinator-handoff.mdc) |
| 8 | CI as truth | Green/fixed claims; after push | [`ci-as-truth.md`](docs/agent-skills/ci-as-truth.md) |
| 9 | Auto-diagnose on red | CI failure | [`auto-diagnose-on-red.md`](docs/agent-skills/auto-diagnose-on-red.md) |
| 10 | Cost awareness | Session; before push | [`cost-awareness.md`](docs/agent-skills/cost-awareness.md) |
| 11 | Documentation coherence | Living markdown edits | [`documentation-coherence.md`](docs/agent-skills/documentation-coherence.md) |
| 12 | Config dual-end validation | Derived harness/config lists | [`config-dual-end-validation.md`](docs/agent-skills/config-dual-end-validation.md) |
| 13 | Definition of done | Before/after work; queue items 17–30 | [`definition-of-done.md`](docs/agent-skills/definition-of-done.md) |
| 14 | Regression response | New failures after change | [`regression-response.md`](docs/agent-skills/regression-response.md) |
| 15 | Stability gate | Product edits on red origin tip | [`stability-gate.md`](docs/agent-skills/stability-gate.md) |
| 16 | Layer source of truth | UI / engine / E2E changes | [`layer-source-of-truth.md`](docs/agent-skills/layer-source-of-truth.md) |

Index mirror: [`docs/agent-skills/README.md`](docs/agent-skills/README.md).

---

## 11. Mechanical hard gates

Run `python tools/agent_gates.py` — **exit ≠ 0 means STOP** (unless owner override documented in chat).

| When | Command |
|------|---------|
| Every commit | `pre-commit` |
| Staged commit | `clean-commit` (includes queue-dod, backend-surface when applicable) |
| Before push | `cost-push` + reflection block |
| Product/engine edit while tip CI red | `stability-gate --working-tree` |
| Shared module edit | reflection in chat → `reflection-stamp --paths …` → `reflection-require` |
| Local repro on tip | `local-repro-mark` |

Optional hook: `git config core.hooksPath .githooks`.

**Never:** `--no-verify`, mixed commit classes, push to re-run CI when local repro file exists.

Full table: [`docs/agent-skills/hard-gates.md`](docs/agent-skills/hard-gates.md), [`tools/agent_gates.py`](tools/agent_gates.py).

**Shared modules (reflection):** include paths in `SHARED_MODULE_GLOBS` in `agent_gates.py` (e.g. `chapter-one-complete-ui-helpers.ts`, `sharedPlayUI.tsx`, `service.py`, `ci.yml`, STATE).

---

## 12. AUTONOMIE (queue execution)

**Branch:** `agent/nightly-development` only for agent commits.

**Roll&Die — autonomous product delivery (owner Dec 2025, non-duplicative):**

- **Agent owns verification** — run gates, reproduce CI, update living docs; do not defer routine doc/CI hygiene to the owner.  
- **Autonomous execution beats historical queues** — follow EXECUTION_SEQUENCE + STATE handoff; do not idle for permission on queued or approved slices.  
- **Missing WebView / human playtest feedback** does not block other safe engineering work; keep proof-type distinctions (Playwright ≠ WebView; CI ≠ fun).  
- **Owner brings ideas; agent triages** — implement integrated player stages across layers; report decisions, not yes/no permission loops.

On **slice or queue-item completion** (commit pushed or explicit no-commit handoff):

- Take the **next actionable** step from **EXECUTION_SEQUENCE** / STATE (**Produktová fronta**, **Kapitola 1 — Ekonomika**, **Acceptance vrstvy** when queued) **without** owner ping and **without** waiting for prior CI green to **start** the next stage.  
- Do **not** idle after push because CI is pending/red; continue queue progression or regression repair.  
- On CI failure: diagnose and repair or revert from cause and evidence — **no arbitrary repair-commit cap**.  
- **Stability gate** still HALT unrelated product/engine edits on red tip (`ci-fix-only` / harness / STATE repair allowed).  
- **Owner pause** only §2 (a)–(c).  
- **Owner green override:** when owner declares green for the session, do not block **claims** on re-fetching CI until STATE is updated.  
- **Single-writer:** one active agent on `agent/nightly-development` at a time (STATE § Single-writer limit).

Parent **Task** workers: model **`composer-2.5`**; pass AUTONOMIE block in prompt (see `.cursor/agents/nightly-game-dev.md`, `.cursor/rules/subagent-model.mdc`).

---

## 13. Git, branch, and CI policy

- **`main`:** no agent commits, no force-push.  
- **Agent branch:** `agent/nightly-development`.  
- One logical change per commit; separate `ci-fix-only` / `harness-ci` / `product-ui` / `engine-backend` / `docs-rules`.  
- **Never** stage `frontend/src/**` with `frontend/e2e/**` harness fixes in one commit.  
- **Never** merge to `main` or deploy production from agent runs.  
- Repair until cause resolved (paired with §12 — no arbitrary commit-count stop).  
- Tests ≠ game quality; green CI ≠ acceptance; API/E2E ≠ Mini App WebView.

**Push → gate → verify → queue (canonical):** [`docs/CI_AND_QUEUE_FOUNDATION.md`](docs/CI_AND_QUEUE_FOUNDATION.md) — decision flow, one-push discipline, docs-only vs full matrix, autoadvance, SRD tranches, Ch1 design gates. Do not restate that chain in chat or STATE prose.

**Docs-rules loop (standing — HALT):** Buffer daytime doc edits under `.agent/docs-buffer/`; **one flush per calendar day**; **never** a commit solely for STATE tip / CI run # / handoff lines; `docs-rules:` **only** as **second** commit after a code slice (max **2** commits per push) or as **`docs-rules: daily docs flush`**. Forbidden: tip-chase commits (e.g. `e3b0686`), repeated manual `docs_flush.py flush`, mixing `design/GDD.md` only to evade `docs-buffer-gate`. Full table: CI foundation §11.0–§11.1.

---

## 14. Complete Player Experience (CPE) locks

- Product line: Roll&Die campaign; **Chapter One** current delivery.  
- Live stage name: STATE + GDD CPE section — no Chapter Two rooms before Chapter One delivery complete.  
- **Five gates per stage:** player value; system integration; mechanical consequences; full Mini App path + engine + persistence (primary journey without API story/inventory seeds); quality vs checkbox.  
- Standing locks: no new locations/Open Intent room modules/GEN-1/second engine/combat rewrite; do not lower vault or Bell Warden gates; scene transitions must hide previous screen (test must catch leaks).  
- Human playtest in parallel; does not block coding.

---

## 15. HTTP rate limits

New/changed routes in the **same commit**:

1. SlowAPI in `app/api.py` / `app/settings.py`  
2. Inventory in `app/rate_limit_policy.py`  
3. Contract in `tests/test_api_rate_limits.py`  

Gate: `tests/test_rate_limit_route_gate.py`.

---

## 16. Forbidden shortcuts

- Production secrets / Railway from agent runs  
- Overwriting `docs/pr-screenshots/**` outside CI/`E2E_WRITE_PR_SCREENSHOTS`  
- `git reset --hard`, `git clean`, force push, stash as cleanup  
- Weakening assertions for green CI  
- GEN-1 / parallel action engine / billing 37.4 without approval  
- Routes without rate-limit inventory + tests  
- Commit/push without reflection; mixed commit classes; engine+UI in one commit  
- Green/fixed claims without CI evidence; ask owner for CI logs instead of diagnose  
- New feature on red tip without stability gate; derived config without dual-end validation  
- “Done” without DoD; regression without revert/fix-forward decision  

---

## 17. Subagent models

Implementation workers: **`composer-2.5`** (`nightly-game-dev`, `generalPurpose`, `explore`, custom `.cursor/agents/*`). Parent must set `model` on every **Task** invocation.

---

## 18. Resolved contradictions

| Topic | Sources disagreed | **Canonical resolution** |
|-------|-------------------|---------------------------|
| Skill count | `agent-hard-gates.mdc` says “15 skills”; README lists 16 | **16 skills** — layer source of truth is #16; update mirrors when deduping. |
| AUTONOMIE vs pause | “Proceed on pending CI” vs “ask owner” | **Proceed** on queue/repair; **pause** only §2 (a)–(c); HALT gates are tool blocks, not owner idle. |
| AUTONOMIE vs stability | Queue advance vs red tip | Advance execution (next row, diagnose, allowed repairs); **HALT** unrelated product edits on red tip until green or override. |
| Commit autonomy vs Cursor user rule | Nightly “commit+push” vs “commit only when user asks” | **Interactive Cursor sessions:** follow explicit owner commit instruction. **Nightly/cloud workers:** AUTONOMIE + clean-commit unless owner says otherwise in chat. |
| Verification vs data-path rule | Separate skills | **Merged here** as §1 + §3–§4; same obligation as skills #4, #8, #14 recurrence. |
| CI claims vs owner override | ci-as-truth vs proceed | Owner may declare green for **claims** in session; still update STATE; do not fabricate run #. |
| `AGENTS.md` vs this file | Duplicate operating contract | **This file** is canonical prose; **`AGENTS.md`** is router + hierarchy only (dedup 2025-12-16). |
| Docs-only CI vs autoadvance | “Exit 2 = docs-only” in cursor mirrors | **docs-only** tips may autoadvance when `last_full_matrix_green` ancestor verifies — see CI foundation §4. |
| One commit vs slice+docs | Nightly “one commit” vs two-commit tranche landings | **One push unit:** 1 commit, or sanctioned product + `docs-rules:` pair (`one_push_policy.py`). |
| STATE tip vs buffer | Session handoff updates STATE vs daytime pushes | **Buffer** tip/CI/handoff until daily flush or `docs-rules:` **second** after slice — §11 CI foundation; no tip-chase commits. |
| Execution order | MERGED / STATE / P0–P4 tables | **EXECUTION_SEQUENCE** §2; autoadvance only SRD rows **5–9**. |

---

## 19. Source inventory (owner dedup complete)

**Owner approved 2025-12-16** (`agent/nightly-development`). Canonical process prose lives in **this file** + skill procedures; [`AGENTS.md`](AGENTS.md) is a router; `.agent/docs-buffer/` no longer mirrors full living doc trees.

### Deduplicated / removed

| Action | Paths |
|--------|--------|
| **Trimmed** | [`AGENTS.md`](AGENTS.md) — router + hierarchy only (was full operating-contract duplicate) |
| **Removed from buffer** | Exact copies under `.agent/docs-buffer/` of `AGENT_CONTRACT.md`, `docs/CI_AND_QUEUE_FOUNDATION.md`, ruleset/gameplay contract docs, HANDOFF template, and three `.cursor/rules` mirrors — buffer keeps **README** + optional **active drafts** only |
| **Tiered** | `.cursor/rules/*.mdc` — six **alwaysApply** (below); remaining rules **on relevance** (thin mirrors → skills + this contract) |

### Cursor rules — load tier

| alwaysApply | Rule file | Role |
|-------------|-----------|------|
| **true** | `agent-contract-router.mdc` | Hierarchy + AGENT_CONTRACT entry |
| **true** | `agent-hard-gates.mdc` | `agent_gates.py` HALT table |
| **true** | `autonomy.mdc` | Extended AUTONOMIE / pause vs proceed |
| **true** | `subagent-model.mdc` | Task model slugs + worker AUTONOMIE block |
| **true** | `verify-data-path-first.mdc` | Owner standing: try first / trace data path |
| **true** | `coordinator-handoff.mdc` | Seven-section parent capstone |
| **false** | All other `.cursor/rules/*.mdc` | Skill/path triggers; detail in `docs/agent-skills/` + §10 here |

### Living doc roles (no second queue order)

| Path | Role |
|------|------|
| [`AGENT_CONTRACT.md`](AGENT_CONTRACT.md) | **Binding ops contract** |
| [`docs/CI_AND_QUEUE_FOUNDATION.md`](docs/CI_AND_QUEUE_FOUNDATION.md) | CI gate, one-push, buffer §11, autoadvance scope |
| [`docs/EXECUTION_SEQUENCE.md`](docs/EXECUTION_SEQUENCE.md) | Sole **teď / pak** execution order |
| [`docs/NIGHTLY_DEVELOPMENT_STATE.md`](docs/NIGHTLY_DEVELOPMENT_STATE.md) | Tip, CI evidence, handoff — maintain with ci-as-truth |
| [`docs/MERGED_WORK_QUEUE.md`](docs/MERGED_WORK_QUEUE.md) | Active row detail (subordinate to SEQUENCE) |
| [`docs/NORTH_STAR.md`](docs/NORTH_STAR.md) | Condensed product/release pointer |
| [`docs/DOC_TRUTH_MAP.md`](docs/DOC_TRUTH_MAP.md) | Living vs historical taxonomy |
| [`docs/NIGHTLY_AGENT_PROMPT.md`](docs/NIGHTLY_AGENT_PROMPT.md) | Cloud automation prompt (trigger checklist) |
| [`docs/agent-skills/README.md`](docs/agent-skills/README.md) + `*.md` | Sixteen skill procedures |
| [`docs/MASTER_PLAN_STATUS.md`](docs/MASTER_PLAN_STATUS.md) | **Historical** — not current work authority |

### Agents & tooling (unchanged consumers)

| Path |
|------|
| `.cursor/agents/nightly-game-dev.md` |
| [`tools/agent_gates.py`](tools/agent_gates.py) |
| [`tools/docs_buffer_policy.py`](tools/docs_buffer_policy.py) |
| [`.githooks/pre-commit`](.githooks/pre-commit) |

Owner **Cursor user rules** (commit/PR workflow) apply in addition; see [§18](#18-resolved-contradictions) for commit scope vs nightly AUTONOMIE.

---

## 20. CI, queue, and push foundation

Full framework (diagrams, tables, tool paths): **[`docs/CI_AND_QUEUE_FOUNDATION.md`](docs/CI_AND_QUEUE_FOUNDATION.md)**.

**One-line:** push → `ci.yml` classifies **docs-only** vs code → **contracts** always → verify matrix unless docs-only → on tip **success**, autoadvance uses full matrix or **last_full_matrix_green** ancestor → spawn **SRD tranches 6–10** only when EXECUTION_SEQUENCE rows **5–9** are actionable → everything else follows EXECUTION_SEQUENCE manually (Variant A continuous).

---

*Last consolidated: 2025-12-16 — §19 owner dedup; AGENTS router; cursor rule tiering; AUTONOMIE alignment (no repair-commit cap).*
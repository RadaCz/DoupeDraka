# Skill: Documentation coherence

**Mandatory** whenever editing project markdown: `docs/**/*.md`, root `AGENTS.md`, `README.md` / `frontend/**/README.md`, and `docs/agent-skills/**`.

Living operational truth order: **code + CI + [`NIGHTLY_DEVELOPMENT_STATE.md`](../NIGHTLY_DEVELOPMENT_STATE.md) (STATE)** > other docs > sprint history. See [`DOC_TRUTH_MAP.md`](../DOC_TRUTH_MAP.md).

## 1. Canonical terminology

Use these terms consistently. Do not introduce synonyms without updating this list and cross-references.

| Concept | Use | Avoid / notes |
|---------|-----|----------------|
| E2E scheduler unit | **phase** (`Phase 6/57`, `SUITE_PHASES`) | **step** for runner phases (GitHub Actions **step** is OK for workflow jobs only) |
| Backlog unit | **queue item** — label queue: **MERGED item 1–10**, **master #**, **Produktová #** | random “task” / “ticket”; bare “#3” without label |
| Execution order | **MERGED items 1–10** ([`MERGED_WORK_QUEUE.md`](../MERGED_WORK_QUEUE.md)) | duplicating order in AGENTS; unqualified **P0–P4** in new prose |
| North star (condensed) | [`NORTH_STAR.md`](../NORTH_STAR.md) | a third parallel “vision” doc |
| Terminology | [`TERMINOLOGY_GLOSSARY.md`](../TERMINOLOGY_GLOSSARY.md) | ambiguous *layer*, *vrstva*, *L2* |
| SRD shipped slice | **SRD import tranche** (damage, equipment) | “equipment import layer” as queue lead |
| Work delivery unit | **slice** or **vertical slice** | “batch” without context |
| Ship readiness (implementation) | **built** / **partial** / **missing** / **shipped** / **accepted** | “done” alone; “complete” without player/CI qualifier |
| Product line | **Complete Player Experience** (CPE) | parallel product tracks in STATE |
| Play UI pattern | **scene-first** (hyphenated) | “scene first”, “dashboard Play” as goal |
| Branch pointer | **tip** or **branch tip** + short SHA | “HEAD” in user-facing STATE without SHA |
| CI evidence | **CI run #** + **`head_sha`** + job name | “green” without run number |
| STATE unlock | **exact-SHA green** | “CI passed” on another SHA |
| Human release gate | **invite gate** (WebView W1–W11, Railway SHA) | claiming invite gate = CI green |
| Product bible | [`design/GDD.md`](../../design/GDD.md) | **`MASTER_PRODUCT_SPEC.md`** (rejected; do not recreate) |
| Agent rules hub | **`AGENTS.md`** § Operating contract | duplicating full queue in AGENTS |
| Handoff doc | **STATE** (`NIGHTLY_DEVELOPMENT_STATE.md`) | stale tip in `SPRINT_*` bodies |
| Commit intent class | **harness-ci**, **product-ui**, **engine-backend**, **docs-rules**, **ci-fix-only** | mixed-class commits |
| Dedicated E2E specs | **`e2e-dedicated`** project, **`dedicatedSpecPhase()`** | `--project=e2e-smoke` + ignored dedicated file |
| Skills | **agent skill** (file under `docs/agent-skills/`) | one-off rules only in chat |
| UI stacking SOT | **`frontend-layout-stacking.md`** (`docs/`) | undocumented `z-index` bumps in components |
| Engine contract SOT | **`GAMEPLAY_CONTRACTS_V1.md`** | behavior changed only in tests/helpers |
| Journey SOT | **`friend-player-journey-beats.json`** | spine claims without beat registry row |
| Cross-layer rule | **layer source of truth** skill | one-off fixes outside layer SOT |

**Czech/English:** Operating docs may use Czech in `AGENTS.md` / GDD-linked sections; skill names and CI identifiers stay English for searchability.

## 2. Heading and structure

| Level | Use for |
|-------|---------|
| `#` | Document title (one per file) |
| `##` | Major sections (Snapshot, Queue, Operating contract) |
| `###` | Subsections (queue items, CI classification, skill detail) |
| `####` | Rare; tables or sub-bullets only |

- STATE **Snapshot** table: keep field names stable (`Branch tip`, `Last verified green`, `Next product work`).
- New control docs: add a row or pointer in [`DOC_TRUTH_MAP.md`](../DOC_TRUTH_MAP.md) when they become living (not for one-off notes).

## 3. Required on any doc edit

1. **Grep cross-references** for renamed concepts, paths, or SHA examples:
   - `rg -n "old_term|old/path" docs/ AGENTS.md README.md`
2. **Update inbound links** in other living docs if the concept moved (STATE, DOC_TRUTH_MAP, agent-skills README, AGENTS).
3. **STATE dated log:** material product/CI/decision changes append under STATE (Snapshot and/or `### Session handoff` / `## CI #NNN classification`) with **date (UTC or local, be consistent within file)** and evidence (run #, SHA). `.agent/docs-buffer/` and manual flush are optional conveniences; substantive entries may ship in any related batch — see [`CI_AND_QUEUE_FOUNDATION.md`](../CI_AND_QUEUE_FOUNDATION.md) §11.
4. **Contradiction check:** tip/CI/queue claims must match code + CI evidence. Avoid empty or tip-chase commits. The narrow docs-buffer gate blocks only a docs-only diff that solely changes the STATE branch-tip row; do not broaden it into a docs landing policy.

## 4. Flag contradictions (do not silently leave them)

Treat as **process failure** to merge docs that conflict with STATE on:

| Topic | STATE wins unless you update STATE |
|-------|-------------------------------------|
| Branch tip SHA / CI run # | Snapshot table |
| Post-green queue order / item numbers | § Post-green ordered queue |
| Last verified green | Snapshot |
| Standing locks (no new rooms, single-writer) | STATE + AGENTS |
| WebView / Railway tested? | Snapshot honesty fields |

If historical `docs/SPRINT_*` or backlog files disagree, add no new false claims there; fix living docs only (see DOC_TRUTH_MAP “stale pointers”).

## 5. Stale reference hygiene

Before committing docs:

- No links to deleted paths (`MASTER_PRODUCT_SPEC.md`, removed modules).
- Replace outdated SHAs in **living** docs when you touch the file (historical classification sections may keep old SHA as evidence).
- README / AGENTS pointers to skills: match [`README.md`](README.md) skill count and names.

## 6. Relation to other skills

- **Context preservation** — STATE snapshot + session handoff (this skill defines *how* to write them).
- **CI as truth** — terminology for evidence in STATE.
- **Clean commits** — `docs-rules` class for doc-only coherence passes.

## Checklist (paste when large doc edit)

```markdown
### Documentation coherence
- [ ] Terminology matches canonical table
- [ ] Headings follow # / ## / ###
- [ ] Cross-refs grep’d and updated
- [ ] STATE Snapshot / dated log aligned (or STATE updated same commit)
- [ ] No contradiction with STATE on tip / queue / green / gates
- [ ] DOC_TRUTH_MAP touched if new living doc
```

# AGENTS.md — Doupě Draka

**Unified canonical contract:** [`AGENT_CONTRACT.md`](AGENT_CONTRACT.md) — merged standing rules, sixteen skills, owner directives (try first / data-path tracing / explicit uncertainty), gates, and conventions. **Prefer that file** for a single read; sections below remain as legacy mirrors until owner confirms dedup ([`AGENT_CONTRACT.md` § Source inventory](AGENT_CONTRACT.md#19-source-inventory-pending-owner-dedup)).

Legacy index for tooling that still links here (local or Cursor Cloud):

## Safety metric (pause vs proceed)

Permanent **owner pause list** — reconciled with **AUTONOMIE** and agent **HALT** gates below. When a gate script exits non-zero, fix or take the allowed repair path; that is a **tool block**, not permission to idle for owner approval unless **(a)–(c)** also applies.

**PAUSE only when:**

(a) a commit would **delete or rewrite existing player-facing content**  
(b) a change **touches the autonomy rule itself** (`.cursor/rules/autonomy.mdc`, `subagent-model.mdc` AUTONOMIE, AGENTS § AUTONOMIE, etc.)  
(c) **local tests fail**

**PROCEED in all other cases** — including **pending CI**, **unverified builds**, and **new queue items**.

**No other pause conditions allowed.**

### HALT gates (not owner pauses)

`python tools/agent_gates.py` **HALT** (`stability-gate`, `clean-commit`, `cost-push`, `reflection-require`, hooks, …) blocks the gated action until exit **0** — **PROCEED** by fixing locally or via allowed `ci-fix-only` / harness / STATE repair, not by waiting on the owner. **Stability gate** on a red origin tip **HALT**s unrelated new product/engine edits; it does **not** add pause conditions beyond this section. Queue progression and repair slices still **PROCEED** without owner ping per **AUTONOMIE**.

## Startup — reading order

### Step 1 — GDD (mandatory)

Before any work on this repo — code, docs, tasks, or anything else — read [`design/GDD.md`](design/GDD.md) **in full**. Not optional. Not a suggestion. First reading obligation after § **Safety metric** above. Skipping it is a process failure and should be caught in review.

### Step 2 — operational docs

**Then:** `docs/NORTH_STAR.md`, `docs/EXECUTION_SEQUENCE.md` (teď / pak), `docs/TERMINOLOGY_GLOSSARY.md` (MERGED **1–10** index / master / Produktová labels), `docs/DOC_TRUTH_MAP.md`, `docs/NIGHTLY_DEVELOPMENT_STATE.md`, `docs/MERGED_WORK_QUEUE.md` (row detail only). Past milestones → `docs/HISTORY_INDEX.md` or `git log` — not every `docs/SPRINT_*`.  
Before new **inventory / audit / SRD gap** work: [`.cursor/rules/prevent-redundant-rework.mdc`](.cursor/rules/prevent-redundant-rework.mdc) (STATE + `ENGINE_EXTENSION_MAP` + existing manifests/tests).  
**Code + CI + STATE beat every other markdown.** This file is operating rules only. Do not copy a second product order into it.

### AUTONOMIE — every worker (read before coding)

Every coding worker (local, Cursor Cloud, `nightly-game-dev`, other subagents) must read **in full** before product or operational work:

- [`.cursor/rules/autonomy.mdc`](.cursor/rules/autonomy.mdc) — continuous execution from STATE (on branch; canonical with commits `c535561`, `e8e3ce7`).
- [`.cursor/rules/subagent-model.mdc`](.cursor/rules/subagent-model.mdc) — implementation model slugs + **AUTONOMIE** expectations for parent **Task** prompts.

**Execution contract (mandatory):**

- Work through related actionable STATE rows as one **integrated player stage** when they contribute to the same experience. Keep each commit atomic by class, then push the stage as one batch after combined local verification; do not make a commit or queue row an automatic push boundary.
- On **player-stage completion** (batch pushed, or explicit handoff when there is no commit): immediately take the next actionable stage from STATE — **Produktová fronta**, **Kapitola 1 — Ekonomika**, **Acceptance vrstvy** when queued — without an owner ping and without waiting for CI success on the prior push.
- **Do not pause for the owner** and **do not idle** when CI is **pending**, **in progress**, or **red** on a push you already made — keep **executing** the STATE queue for items that are **QUEUED**, **ACTIVE**, or owner-approved.
- After the integrated stage batch is pushed, **begin** the next actionable player stage; queue progression does **not** wait for Actions to finish or turn green on the previous SHA.
- On CI **failure** on your tip: diagnose the cause and choose revert or fix-forward from impact, risk, and local evidence. Keep repairing until the cause is resolved and verified; there is no commit-count limit.
- Before **product/engine file edits** while origin tip CI is **red**: stability gate (Operating contract #15) still **HALT**s unrelated new product work — only `ci-fix-only` / harness / STATE repair paths until exact-SHA green (or documented owner override). Auto-advance applies to **execution** (next item, diagnosis, allowed repair commits), not bypassing stability gate for new feature edits on a red tip.
- **Owner pause** is only § **Safety metric (pause vs proceed)** — no extra “ask first” for queue items, CI state, or empty queue. Destructive ops (force push, hard reset, production secrets, …) **PROCEED** under tool/policy constraints unless they match pause **(a)**–**(c)** (e.g. mass delete of player-facing content → **(a)**; editing autonomy sources → **(b)**).

This complements Operating contract § **AUTONOMIE** and skill #6; it does **not** waive HALT gates (stability, clean-commit, cost-push, reflection-require), verification-before-claim, or ci-as-truth (owner green override still applies to **claims** when documented).

## Subagent models

Implementation workers (`nightly-game-dev`, `generalPurpose`, `explore`, and custom `.cursor/agents/*`): canonical slug **`composer-2.5`**. Parent coordinators must set `model` on every **Task** invocation — see [`.cursor/rules/subagent-model.mdc`](.cursor/rules/subagent-model.mdc).

## Parent coordinator checklist

| Rule | Use |
|------|-----|
| [`.cursor/rules/coordinator-workflow.mdc`](.cursor/rules/coordinator-workflow.mdc) | **When** to spawn `nightly-game-dev` vs work inline |
| [`.cursor/rules/task-spawn-require-prompt.mdc`](.cursor/rules/task-spawn-require-prompt.mdc) | Non-empty Task `prompt` + `model` + `subagent_type` |
| [`.cursor/rules/queue-auto-advance.mdc`](.cursor/rules/queue-auto-advance.mdc) | MERGED_WORK_QUEUE order; advance without owner ping |
| [`.cursor/rules/player-experience-continuous.mdc`](.cursor/rules/player-experience-continuous.mdc) | Green local proof → commit → push → next slice |

## Produktový cíl

The player-facing goal is the GDD. Operating contract while you code: the engine owns the outcome, the player can act in Czech or English, reload keeps the world, and a rejected or unclear action does not mutate it.

## Neměnné architektonické zásady

1. Engine je jedinou autoritou mechaniky.
2. AI/DM nesmí samostatně měnit HP, XP, inventory, questy, hody, DC, dosah ani svět.
3. Interpretace hráčského záměru musí vést k existujícím engine resolverům.
4. Nejasný záměr musí vést ke smysluplnému upřesnění, ne k náhodné akci.
5. Action Outcome, EventRecord, uložený stav, journal a další scéna musí být konzistentní.
6. Rejected/clarification akce nesmí způsobit nechtěnou mutaci stavu.
7. Lite režim musí zůstat dostupný a bezplatný.
8. Normal placená narrace a její současný billing kontrakt musí zůstat zachované.
9. Nepřidávat druhou paralelní vrstvu paměti, pravidel ani action engine.
10. Neimplementovat existující mechaniky znovu.

Open Intent pipeline (reuse only):

```text
player text → StructuredActionProposal → ScenePackage validation
  → existing engine resolver → Action Outcome + persisted state
  → narrator describes only
```

Canonical modules: `app/director/*`, `app/engine/service.py`, specialized handlers (`cellar_passage`, `npc_interactions`, `quests`, `skill_challenges`, …). Do **not** invent a parallel `OpenActionEngine`.

## Competitive research principles (standing rules)

Mandatory for every worker — not a footnote, not optional competitive note-taking. Complements **Neměnné architektonické zásady** (engine authority) and **Pravidla práce** (vertical slices).

### (1) Engine vs content separation

- **Engine = kosti; content = maso** — mechanics, resolvers, persistence, and authoritative state live in `app/engine/*`, director/validators, and data modules; narration, plates, copy, and presentation live in content/UI layers.
- **Strict layering:** no worker may **mix the data/engine layer with the UI layer in one commit**. Engine-backend + product-ui stay split per [`docs/agent-skills/clean-commits.md`](docs/agent-skills/clean-commits.md) (Operating contract § **3**); this rule makes that separation an explicit **standing product/architecture** constraint, not only a harness hygiene habit.
- Content slices consume engine APIs and existing resolvers; they do not reimplement mechanics inline in React or duplicate quest/map state beside the engine.

### (2) Player-feel test — Chapter One

- Every meaningful choice in Chapter One must be reviewed against: **„Co hráč cítí, když to vybere?“** — not only whether pytest or Playwright pass.
- Green CI proves wiring; it does **not** replace the player-feel bar (interesting decision vs checkbox). When tests pass but the fork feels flat, the slice is not done — tighten consequences, copy, or mechanical feedback through existing resolvers before the next queue item.

## Pravidla práce

- Před úpravou nejprve zjisti skutečný stav implementace (kód + testy + `docs/REPO_STATUS_CURRENT.md` + `docs/NIGHTLY_DEVELOPMENT_STATE.md`).
- Používej existující architekturu a existující resolvery.
- Dokončuj souvislé hráčské celky napříč vrstvami; zachovej malé atomické commity, ale neproměňuj je v samostatné produktové cíle.
- Každá změna musí mít konkrétní hráčský přínos.
- Preferuj několik hodnotných testů před nafukováním počtu testů.
- U UI změn ověř reálný browser flow a mobilní šířky (320–430 px).
- **Layer source of truth (celá hra):** Každá změna UI, engine nebo E2E musí být ověřená proti jedinému SOT pro danou vrstvu — layout/z-index [`docs/frontend-layout-stacking.md`](docs/frontend-layout-stacking.md), přechody stavu a mechanika [`docs/GAMEPLAY_CONTRACTS_V1.md`](docs/GAMEPLAY_CONTRACTS_V1.md) + GDD + `app/engine/*`, journey flow [`docs/friend-player-journey-beats.json`](docs/friend-player-journey-beats.json) + `frontend/e2e/e2e-harness-config.mjs`. Defekt oprav v **tom samém SOT a stejném průchodu**, ne jednorázovým patchem jinde. Rada dostává **rozhodnutí a výsledek**, ne ano/ne otázky — viz [`docs/agent-skills/layer-source-of-truth.md`](docs/agent-skills/layer-source-of-truth.md).
- U každé UI změny **povinně otevři a prohlédni** obrázky v `docs/product-reality-check-screenshots/` a relevantní podsložku `docs/pr-screenshots/` (+ fantasy target JPG) — viz `docs/DOC_TRUTH_MAP.md`. Cesta v markdownu nestačí.
- Nikdy nevydávej Playwright za skutečný Telegram WebView.
- Neprováděj dokumentační sprint bez návaznosti na skutečnou změnu produktu.
- Po souvislém řezu pokračuj hned dalším. Na CI mezi řezy nečekej. Červené CI zastaví jen ten řez, ne celou linii.

### Proactive implications (standing rule)

The owner brings ideas and direction; the agent owns **thinking through all implications** of any change — not only the immediate surface fix.

**Before starting work:**

- Surface what else could break (CI shards, harness budgets, persistence, narration/billing, WebView vs Playwright, rate limits, migrations).
- Name missing or disconnected layers (config vs spec vs runner vs product contract).
- State what should be built **alongside** the asked slice (validation gates, tests, docs truth) when omission would recreate silent failure.

**Do not wait for the owner to discover a gap.** Flag it first — in chat or STATE when material — then implement or sequence it in the vertical slice unless explicitly out of scope.

Pre-action reflection (below) is the **landing** counterpart: proactive implications before coding; reflection before commit/push.

## Operating contract (mandatory — every run)

**Sixteen skills** apply on **every** agent run. Index: [`docs/agent-skills/README.md`](docs/agent-skills/README.md). Cursor rules under [`.cursor/rules/`](.cursor/rules/) mirror them (`alwaysApply: true`). Skipping any skill is a process failure.

### 1. Pre-action reflection (once per coherent change set)

1. List the intended files and boundaries for the integrated change set.
2. Predict blast radius using [`docs/agent-skills/blast-radius-map.md`](docs/agent-skills/blast-radius-map.md).
3. **Flag predicted breakage before executing** — job, suite, phase, or gate and why.
4. Post one reflection before starting material shared, risky, or cross-layer work. Repeat it only if scope or risk materially changes; routine `git add`, commit, and push steps do not need duplicate reports.

### 2. Blast radius map (reference)

Canonical job/suite/gate map and silent-config patterns: [`blast-radius-map.md`](docs/agent-skills/blast-radius-map.md). Used by pre-action and post-action verification — not a separate chat ritual.

### 3. Clean commits (every `git commit`)

One commit = one logical change + one commit class ([`clean-commits.md`](docs/agent-skills/clean-commits.md)). **Never mix** `frontend/src/**` with harness/CI. Verify `git status` + `git diff --cached --name-only` before commit; refuse unrelated staged paths.

### 4. Verification before claim

Before stating pass, fail, or fixed: run the proof in [`verification-before-claim.md`](docs/agent-skills/verification-before-claim.md). Local pass must be labeled; it is not CI green.

### 5. Post-action verification (after implement, before push)

Run path-specific gates from [`post-action-verification.md`](docs/agent-skills/post-action-verification.md) (harness validate, `typecheck:e2e`, targeted pytest/Playwright). Post what ran and exit codes; then push if appropriate.

### 6. Autonomous backlog (between tasks)

Living queue: [`docs/NIGHTLY_DEVELOPMENT_STATE.md`](docs/NIGHTLY_DEVELOPMENT_STATE.md). When idle or after a slice, take the **next actionable queue item** without waiting for assignment. **PROCEED** per § **Safety metric**; standing locks and owner override on **claims** do not add pause conditions ([`autonomous-backlog.md`](docs/agent-skills/autonomous-backlog.md)).

### AUTONOMIE (mandatory — parent + workers)

Cursor rules: [`.cursor/rules/autonomy.mdc`](.cursor/rules/autonomy.mdc) (extended continuous execution) + [`.cursor/rules/subagent-model.mdc`](.cursor/rules/subagent-model.mdc) § **AUTONOMIE** (Task worker prompts). Complements skill #6; does not replace hard gates (stability, verification-before-claim, ci-as-truth) except the documented owner green override on **claims**.

- Group related actionable STATE rows into one integrated player stage when that produces a more complete Chapter One experience. Keep commits atomic by class and verify the combined stage locally before one batch push.
- Work continuously through the active player stage; do not ask permission between its implementation steps or commits.
- After the stage batch push, do **not** stop because CI is pending or in progress; begin the next stage while Actions run. A red result still invokes the stability gate and regression response.
- **Queue progression** (next item, read/plan, `ci-fix-only` / harness / STATE repair) does not require green CI on a previous slice’s push. **Product/engine edits** on a red origin tip still require stability gate (#15) — repair/regression work is allowed queue execution on red tip.
- If **your** push made tip red: diagnose the failure class and repair or revert according to cause, blast radius, and verification evidence. Do not ignore a regression or use commit count as a stopping rule.
- Do **not** re-verify CI when the owner declares green; proceed (owner override on ci-as-truth for **claims** until STATE is updated).
- Parent coordinators invoking **Task** must pass the § **Task worker prompts** block in `subagent-model.mdc` to `nightly-game-dev` prompts.
- **Owner pause** only § **Safety metric (pause vs proceed)** — see Startup reconciliation above.

### 7. Context preservation (session handoff)

Update STATE snapshot per skill #7 and emit the mandatory seven-section block (assumptions, rejected paths, incl. **Why**) ([`HANDOFF_TEMPLATE.md`](docs/HANDOFF_TEMPLATE.md), [`context-preservation.md`](docs/agent-skills/context-preservation.md)). Applies to **Task workers and parent / voice root coordinators** (Grok Build Player experience coordinator) before ending substantive turns — see [`.cursor/rules/coordinator-handoff.mdc`](.cursor/rules/coordinator-handoff.mdc). New runs read STATE + prior **HANDOFF_TEMPLATE** block — not chat memory alone.

### 8. CI as truth

Never claim green without **CI run # + exact `head_sha` + success**. [`ci-as-truth.md`](docs/agent-skills/ci-as-truth.md). STATE “last verified green” only from completed green CI on that SHA.

### 9. Auto-diagnose on red

On CI failure: agent fetches jobs/annotations, reproduces locally, classifies, reports job/phase/error — **do not ask the owner to paste logs** ([`auto-diagnose-on-red.md`](docs/agent-skills/auto-diagnose-on-red.md)). Repair or revert based on cause and evidence; no arbitrary commit-count limit.

### 10. Cost awareness

Investigate locally first; push to verify. Track workflow runs triggered this session and report material CI burn ([`cost-awareness.md`](docs/agent-skills/cost-awareness.md)).

### 11. Documentation coherence (any doc edit)

Use canonical terminology, heading hierarchy, and status vocabulary ([`documentation-coherence.md`](docs/agent-skills/documentation-coherence.md)). On concept/path renames, grep and update cross-references. Doc claims about tip, CI, queue, or build status must match STATE or update STATE in the same commit. No stale links to removed docs (e.g. `MASTER_PRODUCT_SPEC.md`).

### 12. Config dual-end validation (derived config)

Lists that derive runtime config (e.g. `DEDICATED_SPECS` → ignore globs, suite phases, Playwright projects) must be validated at **source and consumer** in the same change ([`config-dual-end-validation.md`](docs/agent-skills/config-dual-end-validation.md)). Extend `validate-e2e-harness.mjs` + pytest when adding derivations.

### 13. Definition of done (before / after work)

Write explicit, verifiable completion criteria before starting; do not mark done or take the next queue item until verified ([`definition-of-done.md`](docs/agent-skills/definition-of-done.md)). If none given, ask or propose criteria first.

### 14. Regression response (when red increases)

When a change adds CI failures: diagnose, choose **revert vs fix forward** with stated reasoning, and address the cause before unrelated work ([`regression-response.md`](docs/agent-skills/regression-response.md)). Repair count is not a stopping rule.

### 15. Stability gate (before new work)

Do not start new feature or structural work while CI is red on tip or a prior slice is unresolved ([`stability-gate.md`](docs/agent-skills/stability-gate.md)). Restore exact-SHA green first, or get explicit caller approval to proceed on red (documented). This is a **HALT** on disallowed **edit class**, not an § **Safety metric** owner pause — **PROCEED** with allowed repair / queue rows without idle.

## Git a CI (nightly / cloud)

**CI gate → verify → autoadvance → queue (canonical):** [`docs/CI_AND_QUEUE_FOUNDATION.md`](docs/CI_AND_QUEUE_FOUNDATION.md). Process skills remain in [`AGENT_CONTRACT.md`](AGENT_CONTRACT.md).

- Stabilní základ: `main` (žádný agentní commit ani force-push na `main`).
- Vývojová větev: `agent/nightly-development` only.
- Jeden souvislý hráčský stage může zahrnovat více atomických commitů napříč vrstvami. Ověř související změny společně a po dokončení stage je pushni v jednom batchi, aby plná CI matice běžela na integrovaném tipu. Pak pokračuj dalším stage bez čekání na CI. Červená CI pozastaví nové produktové úpravy pouze podle stability gate; oprava běží dál. Konec jen když je Chapter One handoff hotový nebo blocker nejde obejít. Owner dává nápady; agent třídí. Žádný denní cron.
- Jen **jeden** aktivní agentní běh; ignoruj starší CI, `main` a cizí workflow.
- **Single-writer limit:** Only one worker may edit or commit on branch `agent/nightly-development` at a time. Any other agent must stop and report rather than touch the same files. No agent may start a new parallel stream without the owner explicitly asking. Section: `docs/NIGHTLY_DEVELOPMENT_STATE.md` § Single-writer limit.
- Neopakuj stejnou práci na SHA, které už je ověřeně zelené.
- Žádné prázdné commity jen kvůli retriggeru CI.
- Jeden commit = jedna logická změna a jedna commit class; související atomické commity integrovaného stage posílej společně v jednom pushi. CI fix zůstává samostatný commit.
- Push na vývojovou větev. Další řez začíná hned; CI téhož SHA běží na pozadí.
- Opravuj CI regresi podle její příčiny a rozsahu, dokud není vyřešená a lokálně ověřená; při nebezpečném směru změnu revertuj. Počet commitů není rozhodovací kritérium.
- **Nikdy** automaticky neslučuj do `main`. **Nikdy** nenasazuj produkci.
- Kvalita: testy ≠ kvalita hry; zelené CI ≠ acceptance; API ≠ Mini App playpass; Playwright ≠ Telegram WebView; docs ≠ produkt.
- Playwright ≠ Telegram WebView; fyzické QA zůstává manuální gate.

### Product line — Complete Player Experience

The persistent Roll&Die campaign is the product line. Chapter One is the current primary delivery. Shared engine foundations may progress alongside it when justified by concrete Chapter One player value or demonstrated campaign-wide reuse, using existing architecture. Do not expand story locations or implement Chapter Two content before the current Chapter One delivery is complete.

Follow [`design/GDD.md`](design/GDD.md) **Complete Player Experience** mode. Progress = a finished player stage with real consequences and a UI-through-engine proof — not another Caldus sentence, pack button, or catalog spell. The live stage is whatever [`docs/NIGHTLY_DEVELOPMENT_STATE.md`](docs/NIGHTLY_DEVELOPMENT_STATE.md) names (Phase 1 A–C closed; Phase 2 Class Identity shipped; Phase 3A Open Intent accepted; **alternate Chapter One playthrough accepted** — next cuts deepen replay/adventure on the existing chapter, not new rooms or Market Phase 3B as the lead). Human playtest runs in parallel and does **not** block coding. Do not revive Bandit-echo / four-class spell-catalog / Nib / “next NPC sword glance” as the lead.

**Every stage states five gates before work:** (1) player value, (2) integration of existing systems, (3) mechanical consequences in world state, (4) proof via full Mini App path + engine + persistence (primary journey must not API-seed story/inventory/flags), (5) quality — interesting decision vs checkbox.

**Recurrence:** the second independent occurrence of the same defect type triggers a shared-cause check before another local patch. Supporting unit/e2e stay; they do not replace the primary journey.

**Commit shape:** one coherent product stage (or necessary CI repair). Docs update only when they record real state/decisions for that stage — no documentation sprint.

Standing locks that stay here:

- Owner gives ideas. The agent triages. Do not ask permission between slices.
- Start from the player value, integrate the needed layers, and verify progressively within the active CPE stage.
- Do not stop-wait-repeat on CI. After a coherent stage, start the next allowed work. A red CI requires a cause-based repair; the stability gate still blocks unrelated product edits.
- No new locations, further Open Intent room modules, GEN-1, second engine, chapter/consequence/E2E framework, or combat rewrite. Do not lower the vault or Bell Warden gates.
- WebView and Railway SHA are the human invite gate. They do not block the next slice. Human playtest remains required before calling the product foundation done; it runs in parallel and does **not** block alternate-path coding.
- Chapter One Stages A–C (Alpha rooms) are done on `main`. Fix regressions only. Do not reopen shipped rooms without one.
- Every scene transition closes or hides the previous screen first — combat cards, journals, intros — before the next scene is shown. A test must fail if that previous DOM or state is still visible or active. Do not rely on noticing the leak later.

## HTTP rate limits (same-change rule)

New or changed HTTP endpoints/routes must ship **in the same PR/commit** with:

1. SlowAPI registration matching the existing pattern in `app/api.py` / `app/settings.py`, **and**
2. An inventory entry in `app/rate_limit_policy.py`, **and**
3. Contract coverage in `tests/test_api_rate_limits.py`.

Incomplete vertical slices (tests without API parity, or routes without limits) are forbidden. CI gate: `tests/test_rate_limit_route_gate.py` (fails when a required route lacks a SlowAPI entry, when a new route is unclassified, or when the named contract test is missing). Intentional exemptions belong only in the narrow `RATE_LIMIT_ALLOWLIST`.

PR reviewers: use `.github/PULL_REQUEST_TEMPLATE.md` blast-radius + rate-limit checkboxes (inventory, spells, classes, telemetry, rate limits / billing / Open Intent).

## Zakázané zkratky

- Měnit produkční secrets / Railway konfiguraci z agentního běhu
- Mazat nebo přepisovat uživatelské `docs/pr-screenshots/**` mimo explicitní CI/`E2E_WRITE_PR_SCREENSHOTS`
- `git reset --hard`, `git clean`, stash jako „uklid“, force push
- Oslabovat test assertions jen kvůli zelenému CI
- Spouštět GEN-1 / nový action engine / billing settlement 37.4 bez výslovného schválení
- Shipovat nové HTTP route bez rate-limit inventory + contract test ve stejném commitu (viz výše)
- Materiální sdílená/riziková/cross-layer změna bez svého scoped pre-action reflection bloku; míchat commit classy (zejm. UI + harness/CI); **mixovat datovou/engine vrstvu s UI vrstvou v jednom commitu** (viz § **Competitive research principles**); čekat na ownera pro další položku fronty, když STATE queue má akční krok
- Tvrdit „green“ / „fixed“ bez CI run # na přesném SHA; tvrdit výsledek bez verification-before-claim; žádat ownera o CI log místo auto-diagnose; pushovat bez post-action verification gateů pro dotčené cesty
- Novou feature / strukturální práci při červeném CI na tipu bez stability gate schválení; měnit derived config bez dual-end validation; „hotovo“ bez definition-of-done; nechat regresi bez revert/fix-forward rozhodnutí

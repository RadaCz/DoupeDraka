# Skill: Pre-action reflection

**Mandatory for material changes.** Turn avoidable CI surprises into an explicit prediction before changing a shared contract, risky boundary, or cross-layer player stage.

## Triggers

Run this skill once before the coherent change set when it includes:

- Shared engine, UI, persistence, or public-contract changes
- Refactors that move modules, rename public entrypoints, or change CI/E2E wiring
- Migrations, new HTTP routes, security-sensitive changes, or harness phase changes
- A cross-layer player stage where the combined blast radius needs explicit review

Do not repeat the same text before `git add`, each atomic commit, and the batch push. Refresh the reflection only if scope or risk materially expands.

## Steps

1. List intended paths and boundaries for the full integrated change set. Refine the list as implementation reveals concrete files.
2. **Predict blast radius** — which systems each path touches (see map below).
3. **Flag predicted breakage** — name the job, suite, or gate that will fail and **why** (e.g. `typecheck:e2e` if `playwright.config.ts` imports `.mjs` without types).
4. State the prediction once in chat before material edits. Keep the existing reflection stamp for shared paths; add paths to it only when the change scope expands.

If prediction is “unknown”, treat as high risk: inspect the consumers or run the smallest local repro before proceeding.

## Output template (paste in chat)

```markdown
### Pre-action reflection
**Files:** (list)
**CI / systems touched:** (list)
**Predicted breakage:** (none | job X because …)
**Mitigation / split plan:** (one logical commit per clean-commits classes)
**Proceeding:** yes | no — (reason)
```

## CI & system touch map

Use the full [**blast-radius map**](blast-radius-map.md) (jobs, suites, silent-config patterns). Predictions must name concrete job/step names from that doc.

## Relation to “Proactive implications”

Proactive implications run before starting work. Pre-action reflection is a scoped impact check, not a repeated report at each Git command. The per-commit clean-class gate and pre-push integration gate remain independent.

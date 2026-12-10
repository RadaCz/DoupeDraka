# Skill: Pre-action reflection

**Mandatory.** Turn post-hoc CI surprises into an explicit prediction **before** mutating git or repo structure.

## Triggers

Run this skill immediately before:

- `git add` / `git commit` / `git push`
- Refactors that move modules, rename public entrypoints, or change CI/E2E wiring
- Migrations, new HTTP routes, or harness phase plan changes

## Steps (do not skip)

1. **List every file** that will change (staged + unstaged you intend to include). Use `git status` and `git diff --name-only`.
2. **Predict blast radius** — which systems each path touches (see map below).
3. **Flag predicted breakage** — name the job, suite, or gate that will fail and **why** (e.g. `typecheck:e2e` if `playwright.config.ts` imports `.mjs` without types).
4. **State the prediction in chat** using the template below. Only then execute the commit/push/structural change (or split/repair first).

If prediction is “unknown”, treat as **high risk**: fetch or run the smallest local repro before proceeding.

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

Proactive implications run **before starting work**. Pre-action reflection runs **before landing work** in git/CI. Both are required.
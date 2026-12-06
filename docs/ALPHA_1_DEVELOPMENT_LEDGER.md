# Alpha 1.0 — Development Ledger

Handoff between autonomous development sessions. Keep concise. Update after meaningful batches only.

## Current verified application baseline

| Field | Value |
|-------|--------|
| **Branch (stable)** | `main` @ **`48bfe37`** (PR #49 merge — Alpha 1.0 Chapter One Mini App) |
| **Merge CI** | [#47641720403](https://github.com/RadaCz/DoupeDraka/actions/runs/47641720403) **GREEN** (10/10) on merge SHA |
| **Agent branch** | `agent/nightly-development` — RC UX/docs; never auto-merge |
| **Phase** | Closed Alpha **1.0 RC** — stop new systems/rooms; human WebView + Railway SHA |

## Completed (on main via merge)

1. Alpha Stage A/B/C Mini App vertical slices + `chapter-one-complete-ui` critical gate
2. Open Intent Ch1 rooms through River (**STOP further rooms**)
3. Fantasy Play / Combat / Character chrome
4. Combat↔exploration continuity; bandit/altar moral aftermaths; Mara→River
5. Lite free + Normal billing contract preserved

## RC batch (nightly)

1. Verified merge-commit CI on `48bfe37` (not only prior PR tip) — **DONE**
2. Play UX: Scene Context min-height / no fade-amputated chips / location-keyed scenic CSS — CI green via `091afaa`
3. Responsive play-layout asserts + `docs/pr-screenshots/rc-responsive/` @ 320/375/430
4. Docs honesty: REPO_STATUS / STATE / CLOSED_ALPHA / TELEGRAM_PHONE_QA + [`DOC_TRUTH_MAP.md`](DOC_TRUTH_MAP.md) (living vs historical; mandatory screenshot gates)

## Highest-priority remaining work

1. Human: Railway SHA confirm vs `main`
2. Human: Android + iOS WebView smoke (CLOSED_ALPHA W1–W11)
3. Then closed invites (Lite); Normal monetization later

## Decisions not to repeat

- Do not expand Open Intent into more rooms for coverage
- Do not invent parallel action engines / GEN-1 without approval
- Green PR CI ≠ green merge-commit CI until verified on merge SHA
- Playwright ≠ Telegram WebView; do not claim device PASS from Chromium
- Railway EXISTS ≠ runtime SHA verified

## Last verification (evidence)

```text
origin/main: 48bfe37
merge CI: #47641720403 success (10 jobs)
chapter-one-complete-ui: in critical suite — PASS on merge
alpha stage A/B/C: in regression suite — PASS on merge
Railway runtime SHA: NOT VERIFIED
Physical Telegram WebView: NOT TESTED
Ready for human playtest: CONDITIONAL
```

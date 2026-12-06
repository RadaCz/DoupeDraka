# Nightly development log

Chronological append-only notes for autonomous nightly runs. Do not rewrite older entries.

## 2026-12-06 — CI repair `ddbba48` → `5285207` + Phase 3 UI playpass

### Trigger
- Tip `ddbba48` (Open Intent Phase 3 Mara talk) CI run [#47613968419](https://github.com/RadaCz/DoupeDraka/actions/runs/47613968419) **FAILURE**.
- Sole red job: `e2e (extended)` — `open-intent-npc-mara.spec.ts` character create rejected (`fighter must choose exactly 2 class skills` / rogue class skills duplicated background skills).

### Repair
- Commit `5285207` — valid fighter/rogue payloads matching existing E2E fixtures.
- CI [#47615099315](https://github.com/RadaCz/DoupeDraka/actions/runs/47615099315) @ `5285207` — **all jobs success**.

### Phase 3 UI (player-complete slice)
- Added `frontend/e2e/open-intent-npc-mara-ui-playpass.spec.ts`: wizard → cellar panel → corridor travel chips → Mara present in Scene Context → absent Caldus / ambiguous clarify without mutation → Czech composer ask → `mara_warned` → English ask → reload persistence + journal.
- Wired into regression suite via `run-tests.mjs` (`DEDICATED_SPECS.openIntentMaraUi`).
- **Local:** pytest `test_open_intent_npc.py` PASS; Mara API E2E PASS; Mara UI playpass PASS.
- **CI for UI tip:** pending after push (do not mark P1-2 complete until green on that SHA).
- **Telegram WebView:** NOT VERIFIED (Playwright ≠ WebView).

### Next
- After UI tip green → World continuity vertical chain (Mara remembers warning → later reaction via existing flags/facts).

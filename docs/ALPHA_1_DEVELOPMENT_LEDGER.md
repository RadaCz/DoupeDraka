# Alpha 1.0 — Development Ledger

Handoff between autonomous development sessions. Keep concise. Update after meaningful batches only.

## Current verified application baseline

| Field | Value |
|-------|--------|
| **Branch** | `main` |
| **Git tip (committed)** | `4a2edba5c67aae99b4ab33192ddb108efba71145` — DM-4.3.2 |
| **Shipped app feature commit** | `4a2edba` — DM-4.3.2 |
| **Working tree** | Uncommitted **Bandit moral + main-path clarity** |
| **CI** | Tip `4a2edba` — confirm GitHub run separately; local focused suites green for this batch |

## Completed player-visible capabilities (recent)

- DM-4.1…DM-4.3.2: waterway arc, continuity, ScenePackage merge, clause-aware negation, Uncanny applied damage
- **This batch (uncommitted) — Bandit moral / main-path clarity:**
  - Unresolved wounded-bandit moral stays visible after `bandit_shrine_evidence` (Help + Refuse chips)
  - Phrase-level refuse keywords (no bare `leave`/`walk` hijacking travel)
  - Labeled `bandit.return_with_ledger` → Market (dedupes generic travel chip)
  - Aliases + CS i18n for new labels

## Important incomplete / broken

- Refuse still has no NPC/economy consequence beyond campaign fact (by design for now)
- Help-without-potion still leaves Help chip sticky until potion or refuse (intentional)
- Live Uncanny Dodge combat playtest still pending
- Darkvision / Destroy Undead deferred
- Physical Telegram WebView / billing smoke: **NOT VERIFIED**

## Highest-priority remaining work

1. Commit/push Bandit moral clarity when approved
2. **Market→Shrine ledger presentation clarity** or **live combat smoke (Uncanny)** — next player-visible friction after Bandit camp
3. Real player playtest of Chapter One main path end-to-end

## Decisions not to repeat

- Do not hide Bandit moral UI when evidence is found
- Do not remove travel to satisfy survey-only assertions; update tests to the new contract
- Do not use bare travel verbs as moral decline keywords
- No Darkvision / Destroy Undead before main-path polish continues
- No commit/push/deploy without user request

## Last verification (Bandit moral batch — focused)

```text
pytest tests/test_bandit_moral_main_path.py tests/test_moral_choices.py \
  tests/test_exploration_pass1b.py::test_bandit_help_chip_waits_for_camp_engagement \
  tests/test_ae1_consequences.py tests/test_dm43_exploration_continuity.py \
  tests/test_bandit_evidence_payoff.py -q
→ focused suites green (see session)

git diff --check → clean
```

Full backend suite / Playwright E2E not re-run this cycle (proportionate verification).

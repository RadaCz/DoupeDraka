# Alpha 1.0 — Development Ledger

Handoff between autonomous development sessions. Keep concise. Update after meaningful batches only.

## Current verified application baseline

| Field | Value |
|-------|--------|
| **Branch** | `main` |
| **Git tip (committed)** | `082ebb0` — combat economy + continuous Chapter One UI |
| **Working tree** | Uncommitted Product Experience Revamp 1.0 batch (below) |
| **CI** | #305 green on `082ebb0`. Revamp batch not pushed. |

## Completed this session (uncommitted)

1. **Audit + redesign spec** — `docs/PRODUCT_EXPERIENCE_REVAMP_1_AUDIT.md`
2. **Combat P0** — `resolve_action` now finalizes structured resolution beats (hit/miss chips can populate)
3. **Combat P1** — enemy HP in turn delta; live SSE event carries `resolution`
4. **Narration P0** — Czech fact-lock for Nib closed-bell; journal CS pattern
5. **Overview slice** — campaign-home focus (location/objective/beat/Continue; demoted dashboard chrome)

## Important incomplete / broken

- Adventure travel/chip dominance not fully redesigned
- Broader English NPC engine lines still need fact-locked CS
- **New mobile screenshots of redesigned Overview/Combat** — NOT captured this session
- **Physical Telegram WebView** — NOT VERIFIED

## Highest-priority remaining work

1. Capture 320–430 Overview + Combat screenshots after UI settle
2. Adventure free-text dominance + scene-relevant chips
3. Remaining Czech NPC fact locks without regex sprawl
4. Commit/push when authorized

## Decisions not to repeat

- Never ship Combat V2 UI that depends on `resolution.beats` without finalizing on `resolve_action`
- Offline CS variety talk must not override fact-locked outcomes
- Continuous `chapter-one-complete-ui` remains the honesty bar for Chapter One completion
- No commit/push/deploy without user request

## Last verification (evidence)

```text
Committed tip: 082ebb0
pytest resolve_action resolution + Nib CS → 2 passed
vitest turnDelta + gameDisplay + combatV2 + ac15 → 37 passed
frontend tsc --noEmit → OK
chapter-one-complete-ui / full E2E matrix → not re-run
Physical Telegram WebView → NOT verified
New redesign screenshots → NOT captured
```

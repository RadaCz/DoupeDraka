# Product Experience Revamp 1.0 — Audit + Redesign Spec

**Baseline HEAD inspected:** `082ebb0` (+ local uncommitted revamp fixes)  
**Method:** current code, focused reproduction, historical docs as evidence only  
**Physical Telegram WebView:** NOT VERIFIED

## Executive verdict

CI green does not mean the product is ready. A returning Czech player can create a character and finish Chapter One in automation, but the live experience still feels like a dashboard with an RPG attached: Overview repeats objectives, combat often hides hit/miss behind empty “structured facts,” and some engine NPC lines still leak English into Czech locale.

**Would a new player clearly understand where they are, what is happening, what they can do, and why continue?**  
Not yet — closer after the P0 combat resolution + Nib CS fixes in this working tree, but Overview/Adventure/Combat polish and remaining English leaks still block that answer.

---

## Confirmed P0 / P1 defects

| ID | Sev | Area | Finding | Evidence | Status |
|----|-----|------|---------|----------|--------|
| C-RES | **P0** | Combat | `_record_resolution_beat` runs, but `resolve_action` never called `_finalize_turn_result`, so `TurnResult.resolution` stayed `{}`. CombatMoment chips empty → “Structured turn facts unavailable.” Hits still mutate HP; misses spend action with weak feedback. Matches Chulimanga/Direwolf report. | `app/engine/service.py` `resolve_action`; repro: attack → `resolution {}` before fix; tests previously called `_finalize_turn_result` manually | **Fixed** in working tree |
| C-DELTA | **P1** | Combat | `formatTurnDelta` ignored enemy HP — successful hit with unchanged hero HP showed no strip delta | `frontend/src/game/turnDelta.ts` | **Fixed** |
| C-LIVE | **P1** | Combat | Live SSE journal event omitted `resolution` until refresh | `frontend/src/App.tsx` turn handler | **Fixed** |
| N-NIB | **P0** | Narration CS | Engine line `Nib keeps his distance. The shrine bell affair is closed.` had no CS offline fact lock; variety talk could win; journal localization missing | `npc_interactions.py:372`; `offline_cs.py`; `gameDisplay.ts` | **Fixed** fact-lock + CS pattern |
| O-DASH | **P1** | Overview | Hub showed mana/adventurer dashboard, static “Whispering Cellar” tagline, duplicated quest/beat blocks | `GameScreens.tsx` `HomeScreen` | **Partial** campaign-home slice |
| A-LOC | **P1** | Adventure | Free-text exists but chips still dominate; travel sheet can overwhelm scene | `sharedPlayUI.tsx` ActionComposer | Open |
| N-ENG | **P1** | Narration | Many English NPC/engine lines still lack CS fact locks (beyond Nib closed-bell) | `npc_interactions.py` | Open |
| T-TG | **P1** | Telegram | Safe-area / keyboard / physical WebView unverified | docs + no device run | Open |
| H-REV | **P2** | Overview | “Revive hero” only navigated to Fallen | `HomeScreen` + `onContinue` | **Fixed** label → Continue to revive |
| H-LITE | **P2** | Overview/i18n | EN lite hint said paid narration can be enabled in Settings | `i18n.tsx` EN vs CS mismatch | **Fixed** closed-beta EN copy |
| C-LOC | **P2** | Combat | Hero strip showed raw English location | `CombatHeroStrip` | **Fixed** `displayLocation` |
| T-SEND | **P2** | Telegram | MainButton hard-coded `"Send"` | `telegramWebApp.ts` | **Fixed** localized label |
| A-CANCEL | **P2** | Adventure | Cancel-turn UI never wired from App | `PlayJournal` / `App` | Open |
| A-MORAL | **P2** | Adventure | Moral choice scrapes English-quoted options | `AdventureScreen` | Open |
| L-FLIP | **P2** | i18n | First-run locale can flip from `character.narration_language` | `App` effects | Open |

Supplemental frontend audit: [Frontend UX audit](78187b7a-0041-4225-8692-b3fedd7dd933) (note: that pass missed the combat `resolution` finalize P0 already fixed above).

Combat attack HP investigation: [Combat attack HP path](47b11a18-89f9-4569-a3b2-ecc763861ad3) — agrees no hit/stale-HP engine bug; miss spends Action; range denial does not; Cleric bonus-action availability keeps the turn open. Remaining gap closed here: `formatJournalStreamResult` now shows mechanics while narration is still empty.

Czech narration audit: [Czech narration leaks](55885101-e8f7-4480-97b4-cc6680a05f1b) — engine EN dialogue + Lite CS variety ignoring facts. Mitigations shipped: Nib/Caldus fact-locks, Caldus vault relationship mapping, Mara relationship pools, journal CS patterns for vault-open lines. Full bilingual dialogue-key system still Phase-next.

### Combat incident conclusion

Not a silent HP mutation bug. Engine hits always reduce `monster.hp` and API writes `character.combatant`. Against Dire wolf (AC 14) a L3 cleric (~+3) misses often; misses spend the action; range denial does **not** spend. The player-facing failure was **missing structured outcome chips** because resolution was never finalized on the public resolve path, plus no enemy HP turn delta.

### Narration incident conclusion

English Nib closed-bell string is authoritative engine text. Offline CS previously preferred generic `npc_talk_prose_v2_cs` variety over fact-locked Czech, and journal patterns did not localize that line. Rest-before-fact-lock ordering also risked wrong talk beats; rest is now checked before variety talk when facts match.

---

## Screen-by-screen redesign proposal

### Přehled (campaign home)
- One hero identity + HP
- Actual location (not a static cellar line)
- One objective + one last beat
- One primary Continue
- Map / Quests / Journal as secondary shortcuts only
- Defer credits/adventurer counts until no hero

### Hra (Adventure)
- Scene chrome + journal dominate
- Free-text first-class; chips as suggestions
- Travel behind sheet, not an endless primary list
- Clear Czech feedback after every action

### Combat (distinct mode)
- Enemy identity, HP/AC bar from authoritative `combatant`
- Economy strip + movement
- **Turn outcome chips required** (hit/miss/damage/enemy HP)
- Enemy HP delta in strip
- Defeat/recovery overlays unchanged in contract

### Postava / Více
- Phase 4: tighten sheet readability; collapse duplicate Map/Quests/Journal entry points

---

## Visual system (first slice)
- Keep dark fantasy tokens already in CSS
- Prefer one focus card on Overview (`home-screen-campaign`)
- No new card sprawl; remove duplicate pulse blocks

---

## Verification plan
- Focused pytest: resolve_action attaches resolution beats; Nib CS offline
- Frontend: turnDelta enemy HP; gameDisplay Nib line
- Existing combat vitest acceptance
- Screenshot pass at 320–430 for Overview/Combat when UI ready
- Do not claim Telegram WebView

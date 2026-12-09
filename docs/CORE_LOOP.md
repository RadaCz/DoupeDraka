# Core loop — owner brief (Closed Alpha RC)

**Living.** One-page product truth for “is our loop the right one?”  
**Not** a feature backlog. Code + `NIGHTLY_DEVELOPMENT_STATE.md` beat this file.  
**Sibling:** fun/retention checklist in [`PRODUCT_FUN_THESIS.md`](PRODUCT_FUN_THESIS.md).

**Date:** 2026-12-09 · Branch context: `agent/nightly-development` (UI feel WIP may be dirty — this doc is analysis only).

---

## Actual loop today (what the player does)

### Minute-to-minute (Adventure / Play)

1. **See place** — location badge + short atmosphere (+ optional scenic plate).
2. **See goal** — Scene Context objective (e.g. shrine bell / ask Nib / vault).
3. **Act** — tap a suggestion chip **or** type Czech/English free text in the composer.
4. **Resolve** — Lite/Normal interpret → ScenePackage validate → **engine** resolver → Action Outcome (success / fail / clarify / reject).
5. **Feel the answer** — journal/story beat, scene/NPC/object update, sometimes combat.
6. **In combat** — separate chip grid (attack / move / defend / flee…) until back to exploration.

Pipeline (canonical):  
`player text/chip → StructuredActionProposal → ScenePackage → engine → Action Outcome + save → narrator describes only`

### Session-to-session

Create hero → Whispering Cellar clues → talk/travel (Mara, Caldus, Market/Nib, morals) → vault / Bell Warden → tell Caldus → **close Telegram → reopen same hero/scene**.  
Retention engines already in product: unfinished quest, moral residue, XP/loot, NPC memory, resume.

---

## Verdict

**REFINE — double-down on this loop; do not replace it.**

It is the right competitive shape for “best Telegram solo D&D RPG”: Mini App place + free-text agency + engine-owned dice + continuity. That beats chatbot wallpaper and button prisons.

It is **not yet excellently tuned**. The architecture is correct; the *default verbs and presentation* still dilute the fantasy table rhythm.

### Strengths

- Engine owns truth (HP, loot, quests) — trust moat vs AI Dungeon-class bots.
- Composer + chips on one surface — agency without abandoning D&D structure.
- Chapter One has a clear campaign spine (bell → vault → Warden → Caldus).
- Combat has real stakes (range, economy, flee) when it triggers.
- Resume / Lite-free path exists for friends play.

### Failure modes (tune these, don’t invent a new loop)

| Failure | Why it hurts |
|---------|----------------|
| **Explore-as-d6** | “Survey the area” / generic `_explore` → random encounter roll feels like filler, not clever play. |
| **Chip soup** | Many suggestions that don’t map to *distinct* world changes; chips become a menu prison again. |
| **Unclear goal** | Objective exists in Scene Context but can lose to empty journal floor / chrome density. |
| **Weak fantasy presentation** | Still closer to dark admin cards than the painted scene target; Playwright ≠ Telegram feel. |
| **Soft agency** | Unsupported free text → `narrative_only` / vague clarify — “my words mattered” fails. |

---

## Sharpened core loop (1–2 sentences)

**EN:** In a concrete place with one clear goal, you act in your own words (or a true shortcut chip); the engine rolls and changes the world; the scene and journal show what stuck — then you chase the next obligation tomorrow.  
**CS:** Na konkrétním místě s jedním jasným cílem jednáš vlastními slovy (nebo pravým chipem-zkratkou); engine hodí a změní svět; scéna a deník ukážou, co zůstalo — zítra pokračuješ za dalším závazkem.

North star (unchanged): *“I played a dungeon, my words mattered, the dice were real, and when I came back my hero was still there.”*

---

## Minimum tune list (max 5) — make *that* loop excellent

1. **One visible goal on Play** — player can answer “what next?” without Overview/More.
2. **Every primary chip = distinct engine outcome** — object/NPC/quest-tied; demote or remove “Survey the area” as the hero verb.
3. **Generic d6 explore is fallback, never the *feel* of progress** — focused inspect / Open Intent / quest steps own the spotlight.
4. **Free-text honesty on Chapter One supported intents** — clarify concrete choices; never fake success (`narrative_only` that pretends the world moved).
5. **Fantasy first glance + real Telegram resume** — atmosphere that reads as a dungeon in 60s; Android/iOS WebView + Railway SHA remain the **invite/release** gate (not the coding lead).

### STOP polishing / adding (explicit)

- Further Open Intent **rooms** / new locations / new systems / GEN-1  
- Second action engine or parallel memory store  
- Endless chrome/feel passes that don’t fix goal clarity or action honesty  
- More combat crunch UI as the lead  
- Normal monetization before friends Lite playtest gates  
- Doc-only theater without a player-facing delta  

---

## Next single ship (if any)

**Coding lead:** Complete Player Experience gaps on Chapter One (prep→Warden, alternate consequences, honest Open Intent on existing rooms) — see [`NIGHTLY_DEVELOPMENT_STATE.md`](NIGHTLY_DEVELOPMENT_STATE.md).

**Invite/release gate (human, does not block coding):** Railway runtime SHA confirm + Android/iOS Telegram WebView smoke (`CLOSED_ALPHA_PLAYTEST_NOTES.md`), then Lite invites.

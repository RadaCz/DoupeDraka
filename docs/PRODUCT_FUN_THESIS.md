# Product Fun Thesis — Doupě Draka

**Living brief.** Actionable fun/retention thesis for Closed Alpha RC.  
**Not** a feature backlog and **not** permission to expand rooms/systems.  
Code + `REPO_STATUS_CURRENT.md` + `NIGHTLY_DEVELOPMENT_STATE.md` beat this file.  
**Core loop (owner one-pager):** [`CORE_LOOP.md`](CORE_LOOP.md) — actual verbs, verdict, stop-doing list.

**Job:** beat chatbot RPGs by feeling like a real solo fantasy RPG in Telegram — agency, drama, continuity — in the first session and again tomorrow.

**Sources for this pass:** product invariants in `AGENTS.md` / `PROJECT_BRAIN.md`; known D&D play motivations (agency, co-created story, character fantasy); recurring AI Dungeon / chatbot / Telegram RPG-bot failure modes (hallucinated state, button cages, no save, thin combat). External web fetch was unavailable in the drafting session — refresh with player interviews after first friends playtest.

---

## 1. Why people love D&D (steal these feelings)

- **Agency** — “I said it, so it happened.” Free choice beats a menu of three canned options.
- **Co-created story** — the world answers *my* idea, not a fixed script branch.
- **Character fantasy** — class, gear, spells, and tone make *this* hero feel mine.
- **Meaningful tension** — dice, HP, and risk make success taste better than guaranteed win text.
- **Progress fantasy** — XP, levels, loot, and quest flags prove time invested mattered.
- **Social presence (solo substitute)** — NPCs who remember, react, and push back replace the table.
- **Discovery** — looking under the board, listening at the door, finding the clever path.
- **Consequence** — mercy, betrayal, and shortcuts leave a mark the next scene respects.
- **Table rhythm** — scene → intent → resolution → new scene; not endless chat without beats.

**Product translation:** engine-owned outcomes + free-text intent + visible Action Outcome + narrator that *describes* only.

---

## 2. Common complaints — digital / solo / Telegram RPG bots

- **Chat wallpaper** — long prose, no place, no HUD, no “I am in a dungeon.”
- **Button prison** — three chips forever; free text ignored or randomly reinterpreted.
- **Fake agency** — bot invents loot/HP/quests; reload contradicts last turn.
- **No mechanical spine** — “you hit” with no AC, range, slots, or inventory truth.
- **Amnesia NPCs** — same greeting every visit; no quest or moral memory.
- **Soft-lock / dead ends** — unclear goal; stuck with no hint that is still player-driven.
- **Paywall narration** — charged for flavor while Lite/core play feels broken or empty.
- **Telegram friction** — keyboard covers composer; safe-area cutoffs; Send/MainButton weirdness; resume after kill fails.
- **Samey rooms** — every location is a text blob; no map, objects, or risk hierarchy.
- **Combat as coin-flip chat** — no distance, turns, or drama; fight ends in one purple paragraph.

**Product translation:** Mini App shell > chat log; ScenePackage + resolvers > improvisational god-mode; Lite must stay fun and free.

---

## 3. First 60 seconds & first 15 minutes

### First 60 seconds (install → “this is a game”)

Must nail:

1. **Fantasy first glance** — one atmospheric composition (scene/hero), not a settings dashboard.
2. **Hero ownership** — name/class/race readable immediately (quick path OK; wizard optional).
3. **Where am I** — place name + one sensory hook (Cellar darkness, not “Welcome to bot”).
4. **What can I do** — visible chips *and* an open composer that invites Czech/English free text.
5. **One clear hook** — primary objective in plain language (bell / danger / who to talk to).
6. **Trust signal** — HP/credits/mode don’t scream pay-to-win; Lite feels complete.

Kill shots in 60s: blank chat, English-only wall for Czech player, keyboard covering Send, “type anything” with no scene context.

### First 15 minutes (hook → proof of RPG)

Must deliver at least one of each:

| Beat | Player feels |
|------|----------------|
| **Intent lands** | Free-text or chip → clear Action Outcome (success / fail / clarify) |
| **World answers** | Object/NPC/risk changes; journal or scene updates |
| **Tension** | Skill check or combat beat with visible stakes (HP, DC flavor, range) |
| **Fantasy toy** | Equip, potion, cantrip, or loot that changes capability |
| **Continuity tease** | NPC line or flag that implies tomorrow’s return matters |
| **No soft-lock** | If unclear, clarification — not silent noop or random teleport |

15-minute success metric (friends playtest): player can retell *where they were, what they tried, what changed*.

---

## 4. Retention hooks — why return tomorrow

- **Unfinished obligation** — active quest with a concrete next place (map node / NPC waiting).
- **Open loop after a win** — victory creates a new question (bell acquired → what/who next).
- **Character investment** — XP near level, unused spell slots, unequipped loot, gold for Nib.
- **NPC appointment** — Mara/Caldus/Nib remembered promise or warning.
- **Moral residue** — aftermath the player wants to see play out (mercy vs steel).
- **Safe resume** — kill Telegram → reopen → same scene, HP, inventory, journal beat.
- **Session-sized chunks** — one location resolve in ~10–20 min; natural stop without losing the thread.
- **Lite reliability** — tomorrow works offline-narration quality; Normal is bonus, not gate.

Avoid fake retention: energy gates that block *core* actions; daily login stamps with no story; reset-on-reload.

---

## 5. Concrete checklist by product layer

Use in playtest notes and RC feel gates. Mark each: **PASS / WEAK / FAIL**.

### UI first glance

- [ ] First viewport reads as fantasy play surface, not admin console
- [ ] Scene/place hierarchy obvious at 320–430 px
- [ ] Composer + chips share one job: act here; neither hides the other
- [ ] Combat/Character chrome matches fantasy target language (Alpha feel blockers only)
- [ ] Telegram safe-area + keyboard do not bury primary action (manual WebView)

### Goal clarity

- [ ] Primary objective visible without hunting Overview/More
- [ ] ScenePackage risks/objects/NPCs readable after turn and after reload
- [ ] Player can answer “what should I try next?” in one sentence
- [ ] Clarification prompts are concrete (listen vs peek), not vague “try again”

### Free-text agency

- [ ] Czech and English intents reach existing resolvers (no parallel engine)
- [ ] Rejected / unclear intent shows why — **no silent state mutate**
- [ ] Chips are accelerators, not the only language the game understands
- [ ] Narrator describes engine outcome; never invents HP/loot/travel

### Combat drama

- [ ] Turn/action economy visible (chips / range / denial)
- [ ] Hit/miss/damage readable in UI, not only buried prose
- [ ] Flee/disengage/position feel like choices, not flavor
- [ ] Exit combat → exploration continuity without amnesia

### NPC memory

- [ ] Return visit references prior deal, warning, or moral choice when facts exist
- [ ] Campaign recall / dossier consistent with engine flags
- [ ] Lite NPC lines still coherent without paid model
- [ ] No “first meeting” reset after reload mid-quest

### Inventory / spells fantasy

- [ ] Equipped gear and usable potions obvious on Character / combat path
- [ ] Spell slots / prepared picks feel like power fantasy, not form fields
- [ ] Loot and shop spends gold via engine — visible before/after
- [ ] Using an item produces Action Outcome the player can trust

### Save / resume

- [ ] Mid-adventure reload restores scene, stats, journal beat, composer availability
- [ ] Idempotent turns: double-tap / reconnect does not duplicate harm or loot
- [ ] Defeat/revive path explained; not a hard wipe without consent
- [ ] Physical Telegram resume verified on Android + iOS before broad invites

---

## 6. Alpha decision filter (use before any polish task)

Ship / fix only if it improves one of:

1. First-glance fantasy credibility  
2. Goal clarity in the active scene  
3. Trusted free-text → engine → outcome loop  
4. Combat readability / drama  
5. NPC or quest continuity across sessions  
6. Inventory/spell fantasy payoff  
7. Resume reliability in real Telegram  

**Do not:** new locations, second action engines, GEN-1, billing settlement, or doc-only theater without a player-facing delta.

**North star line for invites:**  
*“I played a dungeon, my words mattered, the dice were real, and when I came back my hero was still there.”*

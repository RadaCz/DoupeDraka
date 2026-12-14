# Frontend layout spec — Chapter One human play screen

**Authority:** Product-facing layout contract for the Telegram Mini App **Play** experience at **320–430 px** width. Implements the exploration/combat regions already named in [`docs/frontend-layout-stacking.md`](frontend-layout-stacking.md); this doc adds **information architecture**, **primary vs secondary chrome**, and **panel presentation** rules.

**Stacking / z-index / hit-testing:** [`docs/frontend-layout-stacking.md`](frontend-layout-stacking.md) remains the sole source of truth for tiers and combat invariants.

**Visual target:** [`design/visual-reference/play-screen-fantasy-target.jpg`](../design/visual-reference/play-screen-fantasy-target.jpg) and [`design/FANTASY_PLAY_VISUAL_SYSTEM.md`](../design/FANTASY_PLAY_VISUAL_SYSTEM.md).

**Screenshot gates:** [`docs/DOC_TRUTH_MAP.md`](DOC_TRUTH_MAP.md) — verify UI changes against `docs/product-reality-check-screenshots/` and relevant `docs/pr-screenshots/`.

**Implementation gate:** In-flight visual cleanup **[Chapter One play UI redesign](6f30a1b6-b368-4164-a99c-a7d977512c20)** must **follow this spec** once this file is on branch tip (during that refactor or in an immediate follow-up pass). If that worker already landed `product-ui`, treat this spec as the gate for the next layout pass — do not ship further top-chrome experiments without reconciling here and in `frontend-layout-stacking.md`.

---

## 1. Research synthesis (external references)

Compared patterns from three solo / text-forward RPG families plus platform touch baselines. Doupě Draka is **engine-authoritative + free-text intent** (not a MUD command line), but the **region model** and **tool surfacing** translate directly.

| Source | What they optimize | Layout pattern (mobile) | Takeaway for Doupě Draka |
|--------|-------------------|-------------------------|---------------------------|
| **[Luggage](https://luggage.gg/docs/mobile/interface.php)** (Discworld MUD client) | Thumb reach, always-readable output | **Three constants:** slim status bar (connection + 4 shortcuts + menu), **scrollable game output** center, **command line** bottom; all other tools behind **one menu**; tools open as **full-width slide-up panel** in portrait | **Scene/narrative owns the middle**; cap persistent chrome; **bundle secondary tools** behind explicit entry points, not the top bar |
| **[Written Realms](https://docs.writtenrealms.com/playing/interface-and-commands/)** (browser RPG) | Same game state, divided mobile UI | **Bottom mode tabs:** Look (story/map/exits), Info (vitals — auto-opens in combat), Type (command), Menu (settings/quests); **map tap → expanded overlay**, dismiss tap-outside | **Combat elevates vitals on demand**; **map is overlay**, not inline chrome; **bottom band** reserved for play modes + input |
| **[Choice of Games](https://forum.choiceofgames.com/t/beta-test-the-new-version-of-our-android-app/177129)** (ChoiceScript apps) | Readable long-form text + choices | Phone: **main = story + choices**; stats via **toolbar “Show Stats”** (popover). Tablet landscape: **optional live stats sidebar** | **Stats/settings off the main column** on phones; **short choice lines** (~120 chars) to avoid vertical bloat in the action band |
| **[Apple HIG — Buttons / Accessibility](https://developer.apple.com/design/human-interface-guidelines/buttons)** | Touch accuracy | **44×44 pt minimum hit region**; ~12 pt padding between controls | Align Mini App tap targets with **44 CSS px** minimum at 320 px (see §6) |

**Rejected for primary chrome:** Quest Viva–style **persistent inventory/object panes beside text** on phones ([drawer pattern](https://questviva.com/customise/player-interface/)) — correct for parser IF, but would **steal horizontal space** from scene art and journal on 320 px; our equivalents belong in **slide-overs** triggered from the status rail or bottom nav.

---

## 2. Design principles

1. **Scene-first:** The player reads the world in the **narrative band**; mechanics surface as **outcomes + composer**, not as duplicate dashboards in the header.
2. **One scroll owner per axis:** Middle column scrolls; top bar, status rail, composer, and bottom nav stay **fixed height** (see §5).
3. **Primary chrome is sparse:** If information is not needed to decide the **next action**, it is **secondary** (panel, badge count, or single overflow affordance).
4. **No top-bar junk drawer:** Location, quest, class fantasy, drafts, alerts, interactable tags (e.g. “sealed stone”), and coaching copy **must not stack** in the sticky top region (§4.4).
5. **Telegram WebView parity:** Layout must work in embedded WebView at 320–430 px; Playwright proofs are necessary but not sufficient ([`DOC_TRUTH_MAP.md`](DOC_TRUTH_MAP.md)).

---

## 3. Viewport and column model (320–430 px)

Single **full-width column** under the global app shell (`Overview | Play | Character | More` bottom nav per existing shell).

Approximate **vertical budget** on a 568 px-tall phone (320×568), excluding OS/WebView chrome:

| Region | CSS class (exploration) | ~Height / flex | Role |
|--------|-------------------------|----------------|------|
| **A — Top bar** | `.play-adventure-top-bar` | **48–56 px** fixed, sticky (`z-index: 6`) | Wayfinding only (§4.1) |
| **B — Scene + narrative** | `.play-chapter-main` / `.game-play-story` | **flex: 1 1 auto**, min ~40% viewport | Illustration + scrollable journal/outcomes |
| **C — Character status rail** | `.play-character-rail` | **56–72 px** fixed | Compact vitals + **secondary panel triggers** |
| **D — Action area** | `.play-chapter-foot` / `.action-composer-wrap` | **~28–38%** viewport cap (chips + input) | Turn delta, choices, `ActionComposer` |
| **E — Bottom nav** | `.bottom-nav` | **~56 px** | App shell (tier 4–5; must remain tappable — see stacking doc) |

**Combat** swaps B/C/D for `.combat-fantasy-screen` layout: scene and foe occupy the arena; one hero identity/vitals strip follows; the latest resolved outcome leads the story chronicle above `.combat-action-deck`. The combat screen owns vertical scrolling and keeps the new outcome above the pinned action deck after each turn. The sticky `.play-immersive-bar` shows turn status only; it does not repeat hero, location, or foe stats. See [`frontend-layout-stacking.md`](frontend-layout-stacking.md) for stacking and tap behavior.

---

## 4. Primary vs secondary chrome

### 4.1 Primary — always visible during exploration play

| Element | Allowed content | Max presentation |
|---------|-----------------|------------------|
| **Top bar** | **(1)** Location title (one line, ellipsis) **(2)** Current **primary** quest objective (one line, ellipsis) | Two text lines or title + single pill; **no** third row |
| **Scene band** | Location plate (scene-dominant mode), collapsed **Scene details** toggle, journal stream / narrative | Scene art may shrink when journal grows; details **collapsed by default** |
| **Status rail** | Name, HP (bar + fraction), AC if in combat context, **one** resource strip (e.g. spell slots **or** credits — not both expanded), icon buttons: Map, Quests, Inventory | Icons + minimal text; counts as badges on icons |
| **Action area** | Suggested chips (wrapped per stacking doc), moral/structured choices, text input, send | Fixed-height budget; chip scroller **internal** scroll only |
| **Bottom nav** | Shell tabs | Unchanged |

### 4.2 Secondary — on demand only

| Element | Default state | Entry |
|---------|---------------|--------|
| Full quest log & stage breakdown | Hidden | Quests slide-over or Play bottom-nav deep link |
| Map (full) | Hidden / thumbnail optional in scene | Map icon → slide-over (`z-index: 40` sheet) |
| Journal archive (full chronicle) | Peek in narrative; full history in panel | Journal icon or “Chronicle” in Quests/Character |
| Spell list & prep | Hidden | Character tab or in-combat action deck categories |
| Rules reference / SRD help | Hidden | Composer help popover or Settings |
| Class identity blurb / coaching | Hidden | Character tab or first-run modal only |
| Draft storyteller / backup narrator banners | Hidden unless error | **Toast or inline banner inside narrative**, not top bar |
| Pending-turn recovery | Visible **only** when `turnPhase === 'recovering'` | In-scene tier 2 block per stacking doc |
| Interactable situation tags (“sealed”, NPC chips, market cards) | **Not in top chrome** | Composer chips + optional **Scene details** lines only |
| Settings, privacy, language | Hidden | More tab |

### 4.3 Primary vs secondary — decision rule

> **Primary** = needed to answer “Where am I?”, “What am I trying to do right now?”, “Can I act?”, and “Am I in danger?” without opening a panel.  
> **Secondary** = reference, inventory depth, map topology, build fantasy, dev/draft state, or historical log.

### 4.4 Forbidden top-chrome stacking (owner pain)

The following **must not** appear together in `.play-adventure-top-bar`, `.play-immersive-bar` (exploration), or any **sticky header row** above the narrative:

- Location title **and** long class tagline **and** quest paragraph **and** draft/alert strip **and** situational object labels (e.g. stone panel / sealed) **and** hero identity duplicate of Character tab.

**Normative split:**

| Today-clutter candidate | Required home |
|-------------------------|---------------|
| Class / ancestry blurb | Character tab; optional one-time modal |
| Quest body text | Quests slide-over; top bar = **objective headline only** |
| Drafts / storyteller alerts | Narrative inline alert or composer-adjacent toast |
| “Sealed stone”, interactable chips | Scene details (collapsed) + composer verbs |
| Hero name row + credits + spell narrative tags | Status rail + Character; **no** duplicate hero strip in header (stacking doc: hidden on exploration) |
| Coaching strip | Dismissible; Character or Settings — not sticky |

**Acceptance:** At 320 px width, sticky region above `.game-play-story` is **≤ 56 px** on exploration (single bar); no second sticky strip unless combat HUD (combat-only).

---

## 5. Scrolling behavior

| Region | Scrolls? | Notes |
|--------|----------|-------|
| Top bar | No | Sticky; text truncates |
| Scene illustration | No (usually) | May `object-fit` crop; not a scroll container |
| Narrative / journal (`.game-play-story`, journal peek) | **Yes — main owner** | Vertical scroll between top bar and composer; **no** horizontal page scroll |
| Scene details expando | Internal if long | Prefer collapse to keep middle band for journal |
| Status rail | No | Single row; overflow → icon-only |
| Suggested chips | **Internal vertical** (~2 rows, max-height cap per stacking doc) | Prevents composer growing over scene |
| Composer input | No | Grows vertically only within D band cap |
| Bottom nav | No | Fixed |
| Slide-over panels | **Independent** | Panel body scrolls; backdrop fixed |
| Modals (inventory detail, turn moment, level-up) | Independent | Block play until dismissed — tiers 1100+ / 1200 |

**Invariant:** Scrolling the narrative must **not** move the top bar, status rail, composer, or bottom nav ([`frontend-layout-stacking.md`](frontend-layout-stacking.md) § Play adventure composer).

---

## 6. Touch and click targets (320–430 px)

| Rule | Value | Source |
|------|-------|--------|
| Minimum interactive hit box | **44×44 CSS px** | Apple HIG; [Written Realms](https://docs.writtenrealms.com/playing/interface-and-commands/) / [TalesMUD mobile](https://github.com/TalesMUD/talesmud/blob/master/PROJECT.md) same 44 px convention |
| Spacing between adjacent tappables | **≥ 8 px** gutter; **≥ 12 px** when visually bezel-less | Apple HIG Accessibility spacing guidance |
| Primary text (narrative body) | **≥ 16 px** effective (user may use OS larger text) | Readable long-form; CoG stats-on-demand pattern |
| Composer chips (430 px) | Two-column wrap, multi-line labels | [`frontend-layout-stacking.md`](frontend-layout-stacking.md) |
| Bottom nav + combat deck | Deck `z-index: 8` must win over sticky chrome | Stacking doc combat invariant |

**Regression:** `frontend/e2e/play-layout.spec.ts` at **320×568** and **430×932**; no horizontal overflow.

---

## 7. Secondary panels — presentation choice

| Panel | Pattern | Rationale |
|-------|---------|-----------|
| **Map** | **Dedicated More-screen destination**; selecting a place opens the existing location sheet (`z-index: 40`) | Map topology needs space and stays outside the Play scroll. The screen begins with the current location and next legal hop; the graph follows, with its legend and location archive available on demand. |
| **Journal (full chronicle)** | **Slide-over** | Long scroll content; peek stays in narrative band. |
| **Quests** | **Slide-over** | Multiple stages, text-heavy; top bar keeps **one** objective line. |
| **Inventory (list)** | **Slide-over** or **Character tab inline** | List browsing fits sheet; equip/detail → **modal** overlay (`z-index: 1100`). |
| **Inventory item detail** | **Modal** | Focused actions (use, equip, read); blocks mis-taps. |
| **Spells (reference)** | **Slide-over** in play; **inline** on Character | Out of combat: Character; in combat: deck categories — not a permanent play column. |
| **Rules / SRD help** | **Popover** from composer (tier 30–32) | Small, contextual; not a permanent pane. |
| **Settings** | **More tab screen** | Infrequent; avoids play chrome. |
| **Turn moment / level-up** | **Modal** (`z-index: 1200`) | Narrative beat must complete before play continues. |
| **NPC / market verbs** | **Composer chips only** on scene-dominant | No duplicate `.play-market-card` / NPC row (stacking doc scene-first rule). |
| **Combat Info** | **Auto-open slide-over or deck section** when combat starts | Written Realms “Info opens in combat” — vitals detail on demand, deck stays primary. |

**Menu vs tabs:** Do **not** add a second bottom tab row on Play. Secondary tools: **status-rail icons** + existing **bottom nav** (Character, More). Optional “overflow” (⋯) opens the same slide-over menu if rail is crowded — max **four** rail icons at 320 px.

---

## 8. Mode-specific notes

### Exploration (Chapter One)

- Layout: `.play-chapter-one-layout` per stacking doc bands A–D.
- **Scene-dominant:** Hide duplicate dashboard NPC/market rows; verbs in composer only.

### Map screen

- Start with **You are here** and, when an active objective supplies one, the **next legal stop**. Keep the existing graph immediately after this orientation line so the player can read the route without opening a reference panel.
- Keep the color and route legend in a collapsed disclosure; the map’s current/next/quest marks and the location sheet remain usable without opening it.
- Keep reachable-route and known-place archives collapsed. They are references, not the first decision the player needs to make.

### Combat

- Keep `.play-immersive-bar` **non-interactive** (`pointer-events: none`) except documented controls.
- Chronicle scrolls **above** `.combat-action-deck`; deck pinned bottom with `margin-top: auto`.

### Market / shrine / composer-heavy scenes

- Chip wrap and max-height rules from stacking doc override local one-offs.

---

## 9. Checklist for implementers

- [ ] Top bar ≤ 2 information units (location + quest headline).
- [ ] No class blurb, sealed/object tags, or draft banners in sticky top chrome.
- [ ] Middle band is the only vertical scroll for story content.
- [ ] Map / quests / full journal use slide-overs, not permanent panes.
- [ ] Tap targets ≥ 44 px on all play actions at 320 px.
- [ ] Z-index changes paired with [`frontend-layout-stacking.md`](frontend-layout-stacking.md) tier table.
- [ ] Screenshots updated per [`DOC_TRUTH_MAP.md`](DOC_TRUTH_MAP.md) when visuals change.

---

## 10. Related documents

| Doc | Relationship |
|-----|----------------|
| [`docs/frontend-layout-stacking.md`](frontend-layout-stacking.md) | Z-index, combat hit-testing, exploration selectors |
| [`docs/DOC_TRUTH_MAP.md`](DOC_TRUTH_MAP.md) | Screenshot and visual SOT gates |
| [`design/FANTASY_PLAY_VISUAL_SYSTEM.md`](../design/FANTASY_PLAY_VISUAL_SYSTEM.md) | Color, type, fantasy chrome |
| [`docs/MERGED_WORK_QUEUE.md`](MERGED_WORK_QUEUE.md) | P2 mobile layout evidence (320/375/430) |

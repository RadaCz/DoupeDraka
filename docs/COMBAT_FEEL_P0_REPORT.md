# Combat Feel P0 + Gameplay Direction Review

**Repo:** [RadaCz/DoupeDraka](https://github.com/RadaCz/DoupeDraka)  
**Baseline HEAD (audit start):** `140189886cdb622775a88d3fd9d1eccaded6019f` (`test: level 3 spell catalog and Fireball cast (Batch 4)`)  
**Review date:** 2026-12-03  
**Deploy:** none (per instructions)  
**Git commit / push:** none (local WIP only)

## Executive verdict

| Area | Verdict |
|------|---------|
| Engine combat rules (Sprint, range deny, flee, positioning) | **READY** — verified by existing + new tests |
| Combat mobile UX hierarchy & tactical copy | **NOT READY** for closed beta until P0 UI lands in a commit and device QA runs |
| Adventure loop cohesion (P1) | **PARTIAL** — systems exist; moral choice + hardcore overlays need playtest proof |

After this review, **P0 UI fixes are implemented locally (uncommitted)**. Treat **NOT READY** until merge, CI green, and Telegram-width screenshots from a real device or Playwright harness.

---

## 1. Audit summary (HEAD verified)

### Already implemented (do not re-build)

| Capability | Evidence |
|------------|----------|
| Universal **Sprint** (Action Dash) | `service._resolve_sprint` → `use_dash_action` (`class_features.py:426+`) |
| Weapon range denial before roll | `evaluate_player_attack_range`, `test_sprint27_ranged_combat.py` |
| Spell range gate (modeled combat spells) | `test_combat_p0a_spell_range.py` |
| Kobold **60 ft** opening (ranged skirmisher) | `combat_positioning.ENCOUNTER_START_DISTANCE_FT['kobold']=60` |
| Metric CZ display | `formatWizardSpeedFt`, `combat-tiles-320` E2E |
| Combat V2 deck, economy chips, battlefield track | `CombatUI.tsx`, `CombatBattlefieldTrack.tsx` |
| Flee rules, reactions, disengage | Sprint 29–30 tests + E2E |

Historical docs `COMBAT_COMPLETE_AUDIT.md` (HEAD `bfa4048`) and `COMBAT_RULES_COMPLIANCE.md` (HEAD `87a097a`) **overstate gaps** (e.g. “universal Dash missing”). See refreshed notes appended in those files.

### Real problems found (P0)

1. **DOM order:** `CombatActionDeck` sat *below* scrollable `CombatMoment` + chronicle — primary controls not visible without scrolling on short viewports.
2. **Tactical hints:** `suggestNextCombatAction` was generic (“Přibliž se”); no use of `movement_remaining_ft`, speed, or Sprint math.
3. **Range denial duplication:** Long denial in tactics strip + deck denial + attack `title` — same copy up to 3×.
4. **Battlefield:** Distance readable but melee-reach state and “out of melee” not obvious at a glance.
5. **Mobile:** 4-column action grid on &lt;430px — cramped taps; story block ate vertical space above sticky deck.

### Encounter pacing (kobold @ 60 ft)

| Class | Melee at 60 ft | First-turn options | Assessment |
|-------|----------------|-------------------|------------|
| Fighter | Denied | Move 30 + Sprint 30 → melee (tested) | **Fair** — teaches Sprint |
| Rogue | Denied | Same; bonus Disengage later | **Fair** |
| Cleric | Denied | Sacred Flame **allowed** at 60 ft (`test_combat_p0a`) | **Fair** — ranged spell path |
| Wizard | Denied | Fire Bolt **allowed** at 60 ft | **Fair** — intended ranged opener |

No global distance change required. Kobold profile: ranged 80/320 ft, melee=false (`MONSTER_COMBAT_PROFILES`).

---

## 2. Changes made (local WIP)

| File | Change |
|------|--------|
| `frontend/src/screens/CombatScreen.tsx` | Action deck **above** story fold |
| `frontend/src/combat/combatTacticalHint.ts` | **New** engine-backed hint (distance, move, sprint, spells) |
| `frontend/src/combat/CombatUI.tsx` | `CombatTacticalHintStrip`; short denial + optional “Why?” detail |
| `frontend/src/combat/combatWeaponRange.ts` | `formatWeaponRangeDenialShort` / `Detail` |
| `frontend/src/combat/combatActions.ts` | Short denial on disabled Attack |
| `frontend/src/combat/combatResolution.ts` | `suggestNextCombatAction` → tactical hint |
| `frontend/src/combat/CombatBattlefieldTrack.tsx` | Melee line, in/out-of-melee tag |
| `frontend/src/styles/play.css` | Tactical hint, battlefield emphasis, `@media` 430/360 |
| Tests | `combatTacticalHint.test.ts`, `CombatScreen.layout.test.ts`, `test_combat_feel_kobold_encounter.py` |

---

## 3. Tests run

| Suite | Result |
|-------|--------|
| `pytest tests/test_combat_feel_kobold_encounter.py` | **6 passed** |
| `pytest tests/test_sprint27_ranged_combat.py` + `test_combat_p0a_spell_range.py` | **20 passed** (subset run) |
| Vitest: `combatTacticalHint`, `combatWeaponRange`, `combatV2.acceptance`, `CombatScreen.layout` | **12 passed** |

**Not re-run this session:** full `pytest tests/`, full Vitest 344, Playwright E2E, physical 320–430 px Telegram Mini App, reconnect/retry manual QA.

---

## 4. Screenshots & mobile QA

**Independent device screenshots:** NOT CAPTURED in this session.

**Harness available (maintainer):**

```bash
cd frontend && E2E_PYTHON=../.venv/Scripts/python.exe npm run test:e2e -- e2e/combat-v2-screenshots.spec.ts
cd frontend && npm run test:e2e -- e2e/combat-tiles-320-screenshots.spec.ts
```

Prior artifacts may exist under `docs/product-reality-check-screenshots/`; they reflect an older HEAD unless regenerated after merge.

---

## 5. P1 — Adventure experience (evaluation only)

Loop: **Explore → event → choice → encounter → combat → reward → progress**

| Link | Status |
|------|--------|
| Moral choice quick-actions (`AdventureScreen` quote parser) | **Shipped** Batch 4 — needs playtest: do journal prompts consistently match `‘a’ / ‘b’` pattern? |
| Monster-aware narration / cellar pool | Batch 1 — engine-driven |
| L4–L5 progression, hardcore, share cards | Batch 3–4 — **features present**, not proven as cohesive “runs” without facilitator playtest |
| Quest / bell / vault arc | Existing chapter one — still primary spine |

**Recommendation:** One facilitated session focused on *one* moral hook → kobold at 60 ft → reward → quest step; score fun/clarity 1–5. No new content until that loop scores ≥4.

---

## 6. Remaining issues

| ID | Severity | Notes |
|----|----------|-------|
| R1 | P1 | i18n keys `Melee range`, `Out of melee`, `Why?` may fall back to key until `i18n.tsx` updated |
| R2 | P1 | Wizard hint uses spell list from `combat_tactics.spells` when API sends it; verify API always hydrates in combat |
| R3 | P2 | `COMBAT_COMPLETE_AUDIT` N2/N1 marked open in body text — superseded by later sprints; doc refresh partial |
| R4 | P0 QA | Telegram safe-area + one-thumb reach requires device pass after commit |
| R5 | P2 | Bell Warden UI loop timeout (historical PRODUCT_REALITY_CHECK) — out of scope for this P0 |

---

## 7. READY / NOT READY

**NOT READY** for “combat feel complete” sign-off until:

1. P0 UI WIP is **reviewed, committed, pushed**, CI green.  
2. Playwright screenshot specs or device QA at **320, 360, 375, 390, 430** px.  
3. CZ diacritics pass on new strings.

**READY** for **engine-side** kobold pacing and range/Sprint mechanics — tests confirm design intent.

---

## P0.1 FINAL VALIDATION (2026-12-03, local WIP)

Baseline unchanged: `1401898` + uncommitted Combat Feel changes.

| # | Area | Verdict | Evidence |
|---|------|---------|----------|
| 1 | i18n CZ/EN | **PASS** | 15 new keys in `frontend/src/i18n.tsx` (`Melee range`, `Combat hint: …`, `Why?`, …); EN = identity via `t()`; Vitest **376/376** |
| 2 | Tactical hints | **PASS** | `combatTacticalHint.ts` uses `combat_tactics`, `readCombatEconomy`, `slotAvailableForSpell`, spell catalog; `combatTacticalHint.test.ts` (7); `test_combat_feel_kobold_encounter.py` (6); `combat-sprint.spec.ts` E2E (2) |
| 3 | Range denial | **PASS** | Short line on deck; detail in `<details>`; tactics strip without long denial; button `title` = description only |
| 4 | Mobilní QA / screenshots | **FAIL** | `combat-tiles-320-screenshots.spec.ts`: 1/15 — `waitForResponse /actions/stream` 120s timeout + Vite `EBUSY` on Windows; prior PNGs in `docs/pr-screenshots/combat-tiles-320/` **not regenerated** this run |
| 5 | Test gate | **PASS** (E2E partial) | pytest **1092** passed (skip billing WIP); Vitest **376**; `vite build` OK; E2E `combat-sprint.spec.ts` **2/2** |
| 6 | Dokumentace | **PASS** | Refresh blocks in combat audits; `PROJECT_BRAIN` / `ROADMAP` point at this report |
| 7 | Git | **PASS** | No commit/push; WIP preserved |
| 8 | Celkový Combat Feel P0 | **NOT READY** | Blocker: screenshot harness green at all widths **after** UI WIP; optional device QA |

### Screenshot artifacts (this run)

- Partial: `frontend/.playwright-results/.../attachments/kobold-18m-320px-*.png` (pre-stream timeout)
- Historical set (may predate WIP): `docs/pr-screenshots/combat-tiles-320/*.png` (20 files)

### Zbývající před merge

1. Opravit / znovu spustit `combat-tiles-320-screenshots` (stream timeout, Windows EBUSY) na čistém běhu.
2. Vizuelně ověřit nové tactical hinty a deck order na PNG.
3. Commit + CI po schválení.

---

## P0.2 SCREENSHOT HARNESS RECOVERY (2026-12-03)

### Příčina timeoutu (120 s na `/actions/stream`)

**Root cause (kaskáda, ne flaky backend):**

1. Spec volal `testInfo.attach({ path: outfile })` **mezi** prvním screenshotem a kliknutím na Advance.
2. Playwright kopíroval PNG do `frontend/.playwright-results/.../attachments/`.
3. Běžící Vite dev server (port 5174) sledoval tento soubor; na Windows `fs.watch` skončil **EBUSY** a Vite spadl (`node:internal/fs/watchers`).
4. Po pádu frontendu UI neodeslalo stream / nedokončilo ho → `playStreamResponse()` čekal 120 s.

**Nešlo o:** rozbitý stream enginu, jinou auth oproti `combat-sprint.spec.ts` (ten jede čistě přes REST `/actions`, ne UI stream), ani sdílená DB mezi paralelními workery (běh je `serial`, `workers: 1`).

### Příčina EBUSY

Souběh zápisu PNG do `frontend/.playwright-results` (attach) a Vite file watcher v `frontend/` rootu. `docs/pr-screenshots/` je mimo Vite root — problém způsoboval attach do výsledků testů, ne commitované screenshoty.

### Opravy (soubory)

| Soubor | Změna |
|--------|--------|
| `frontend/vite.config.ts` | `server.watch.ignored` → `**/.playwright-results/**` |
| `frontend/e2e/combat-tiles-320-screenshots.spec.ts` | Attach až po UI akcích; `attachPng()` z bufferu; stejný flow jako `combat-units-metres-screenshots.spec.ts` |

### Výsledek screenshot suite

```text
e2e/combat-tiles-320-screenshots.spec.ts — 15/15 passed (~84 s)
```

Šířky **320, 360, 375, 390, 430** — všechny scénáře: kobold 18 m (+ advance), attack denied, paralyzed.

**Artefakty:** `docs/pr-screenshots/combat-tiles-320/*.png` (20 souborů, nově přegenerováno).

### Vizuální QA (vzorek 320 / 375 px)

| Kontrola | Stav |
|----------|------|
| Action deck nad příběhem / denial „Mimo dosah (18 m)“ + Proč? | OK |
| Battlefield track, vzdálenost, „Mimo dosah na blízko“ | OK |
| Tactical hint (TAKTIKA) — čeština, diakritika, Sprint math | OK |
| Raw i18n klíče | Nevidět |
| Sticky deck / scroll | OK na 320; na 375 mírně ořez spodní řady taktik (vizuálně zkontrolovat na zařízení) |

### Verdikt P0.2

**Combat Feel P0 harness + screenshot QA: READY** (čeká jen commit schválení od vlastníka).
# Alpha 1.0 — Development Ledger

Handoff between autonomous development sessions. Keep concise. Update after meaningful batches only.

## Current verified application baseline

| Field | Value |
|-------|--------|
| **Branch** | `main` |
| **Git tip (committed)** | `5dc78f7` — green-hand one-attempt study, smudged-fact fulfill, fragment fiction, Bandit prep copy, victory overlay verify |
| **Working tree** | Uncommitted Vault-entry UI journey sync fix (`mapHopToNamed` combat-before-journal) |
| **CI** | #301 on `5dc78f7` — **all jobs passed** (verified). Regular e2e phase list still **excludes** `chapter-one-complete-ui.spec.ts`. |

## Completed player-visible capabilities (recent)

- Fair L1 Bandit fail-forward + tier gates (`bed53a9`)
- State-aware location atmosphere (`a9cc7cb`)
- Short vs long rest UX (`403d267`)
- Czech recovery diacritics + evidence +50 XP + Caldus victory report (`2b2ac7c`)
- Green-hand shrine follow-up + Bandit chip primacy + victory overlay auto-dismiss (`7483d27`)
- Green-hand study one-attempt + campaign-fact fulfill + fragment-as-evidence + Bandit prep narration (`5dc78f7`)
- **This working tree (uncommitted):** `mapHopToNamed` fetches state after Set out; if `in_combat`, `syncPlayScreen` + `resolveOpenCombatViaUi` **before** any `backToAdventure` / Adventure Journal assert

## Important incomplete / broken

- **Integrated Mini App UI journey (`chapter-one-complete-ui`) still unverified green**
  - Prior: Bandit moral-chip bury → Victory soft-lock → fixed in `7483d27`
  - After `5dc78f7` (pre-sync): FAIL ~60s — journal assert during Vault Kobold combat (**test sync**)
  - After sync fix (this tree): **TIMEOUT 721s** — got past journal assert; last captured UI was Vault Kobold fight (Action available, movement spent at 30 ft, Sprint offered). Runner killed Playwright before a dump; **no further `/actions/stream` after ~23s of play**. Next blocker: combat-UI automation stall inside/after vault-entry fight (not journal sync). `chapter_one_complete` **NOT** verified.
- **Action-already-spent on Vault arrival (observed, not fixed here):** killing blow leaves `combat_flags.action_used=true`; `_exit_combat` does **not** call `clear_economy_on_combat_end`; `begin_vault_first_descent` does **not** call `mark_player_turn_start`. Leftover flag can carry into the next fight. Not an intentional “travel spends Action” rule. Separate engine fix if authorized. This honesty-run frame showed Action **available** (clean path).
- Physical Telegram WebView: **NOT VERIFIED**
- Other post-discovery loops outside shrine/bandit still thin

## Highest-priority remaining work

1. Diagnose vault-entry / early-combat UI automation stall (stream or deck wait) after sync fix — one focused pass, no timeout inflation
2. Optionally fix leftover `action_used` across combat end / scripted encounter start
3. Commit when authorized

## Decisions not to repeat

- Do not present explore cooldown as healing language
- Do not hide short rest behind free-text only
- Do not weaken `i18nCsDiacritics` to pass CI
- Do not claim full UI Chapter One completion without a fresh-character UI journey pass
- Do not bury fail-forward combat under moral chips
- Do not leave combat victory modal blocking chips indefinitely
- Do not allow free Investigation re-rolls after a smudged fragment
- Do not assert Adventure Journal while authoritative state says `in_combat`
- Do not inflate journey timeouts or replace UI play with API progression shortcuts
- Do not mix unrelated combat-economy engine fixes into pure test-sync patches without authorization
- No commit/push/deploy without user request

## Last verification (focused)

```text
Committed baseline: 5dc78f7
GitHub CI #301 on 5dc78f7 → all jobs passed (verified)

npm run typecheck:e2e → passed
chapter-one-complete-ui.spec.ts (after mapHopToNamed sync) → TIMEOUT 721s (NOT GREEN)
  past prior journal sync failure; last UI: Vault Kobold combat
  chapter_one_complete → NOT verified
```

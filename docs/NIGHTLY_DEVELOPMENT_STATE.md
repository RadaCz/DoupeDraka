# Nightly development state

Living handoff. **Update after every completed nightly task** (only when acceptance + matching CI are true).

## Snapshot (owner-readable)

| Field | Value |
|-------|--------|
| **Last verified green commit** | `2baae73` — Bandit Camp post-chapter moral echo |
| **Last green CI run (nightly tip)** | [#47685282797](https://github.com/RadaCz/DoupeDraka/actions/runs/47685282797) — `success` @ `2baae73` |
| **Branch tip (docs may trail)** | `87172ea` — docs handoff only; CI verified on product SHA `2baae73` |
| **Active development branch** | `agent/nightly-development` |
| **Last completed nightly task** | Bandit Camp post-chapter moral echo (help/refuse + ledger trail) — CI green @ `2baae73` |
| **Current in-progress task** | Combat UI rebuild + creation spell picks pushed — **awaiting CI** on new tip (Vitest/pytest green locally; Playwright E2E in CI) |
| **Orchestration** | **Sole lead for coding agents = playability gap closure** (class/spell/economy/inventory + Bandit continuity). **Invite ops** = human WebView + Railway SHA (final gate before invites only). |
| **Visual reference** | `design/visual-reference/play-screen-fantasy-target.jpg` |
| **Doc truth map** | `docs/DOC_TRUTH_MAP.md` (+ [`HISTORY_INDEX.md`](HISTORY_INDEX.md) chronology spine) |

### Owner product decisions (2026-12-06) — active development mandate

Strategic review is now the **ordering** for autonomous nightly work. WebView/Railway SHA remain the **final gate before closed invites** — they must **not** block the next coding tasks.

**Active development priorities (in order):**

1. **Finish Bandit Camp post-chapter continuity echo** — core echo shipped CI green @ `2baae73`; close any **proven** remaining help/refuse/ledger gaps only (no new rooms).
2. **Close four-class mechanical gaps** — cleric Destroy Undead + level-two spells; rogue holes (and peers as evidenced in code/tests).
3. **Expand combat-spell coverage** beyond ~20 modeled spells — reuse existing resolvers / D21; **no** new casting engine.
4. **Add Nib sell-loop skeleton** to partial economy (Market reuse).
5. **Harden inventory verbs** + eliminate false `narrative_only` on free text for supported Chapter One intents.

**Then (later, not the next coding lead):** Alpha feel blockers → owner WebView/Railway confirm → merge discipline → Lite invites → Normal monetization.

**Freeze clarification:** “Freeze new systems” still applies to **room sprawl**, new locations, further Open Intent modules, GEN-1, parallel engines, and other non-goals below. It **no longer** steers agents away from finishing MVP **class / spell / economy / inventory** playability on the existing Chapter One path.

**Still forbidden (unchanged — do not lift in docs as “now allowed”):**

- New locations / new Open Intent room modules
- GEN-1 / CampaignBlueprint
- Parallel OpenActionEngine / second memory layer
- Billing settlement 37.4 without explicit owner approval
- Auto-merge to `main` / production deploy from agent runs
- Weakening Lite free or the Normal billing contract

**RC context (unchanged):** PR #52 merged to **`main` as `ba247ab`** (Play world-stage + E2E migration). Agent work remains on `agent/nightly-development` only (no auto-deploy).

### What a player can do now (Mini App, CI-verified)

1. Create a hero → Whispering Cellar free-text (Stage A) with **painted** scene plate (`whispering-cellar.webp`, ≥140px typical / ≥100px short) — other locations still SVG fallback.
2. Mara → Caldus → altar respect → Market Nib + pilgrim favor → vault unlock (Stage B).
3. Bandit refuse → ledger → vault descent → Bell Warden → chapter complete → reload → tell Caldus (Stage C).
4. On Overview at 0 HP: clear setback banner + Continue to revive (not “chapter over”).
5. Free text CS/EN on supported intents; engine owns outcomes; Lite free.
6. Caldus’s Warden report + Scene Context echo altar / bandit / captive / ledger-hush path (CI green @ `7b24bb9`).
7. Mara corridor coda after chapter complete — Warden/waterway/captive path (CI green @ `99beb52`).
8. Captive fate readable before the Pit (atmosphere + ScenePackage) — CI green @ `f8d0c3b`.
9. Nib post-chapter talk/Scene Context echoes ledger hush/discount + captive/bandit path — CI green @ `ef8fa56`.
10. Bandit Camp after chapter complete still echoes help/refuse + ledger trail — CI green @ `2baae73`.

### Verification honesty

| Layer | Status |
|-------|--------|
| **`origin/main` HEAD** | `ba247ab` — Merge PR #52 (Play world-stage Hra + E2E migration) |
| **Merge-commit CI @ `ba247ab`** | **GREEN** — [#47679217900](https://github.com/RadaCz/DoupeDraka/actions/runs/47679217900) (main push) |
| Nightly tip CI @ `ba247ab` | **GREEN** — [#47679758860](https://github.com/RadaCz/DoupeDraka/actions/runs/47679758860) |
| Nightly product tip CI @ `2baae73` | **GREEN** — [#47685282797](https://github.com/RadaCz/DoupeDraka/actions/runs/47685282797) |
| Cellar painted plate screenshots | `docs/pr-screenshots/play-composition/` (refreshed) + provenance `design/location-art/` |
| Physical Telegram WebView | **NOT TESTED** — invite ops gate, not next coding task |
| Railway runtime SHA | **NOT VERIFIED** — confirm equals `ba247ab` / deploy tip before invites |
| Closed human playtest | Invites **CONDITIONAL** on WebView + Railway SHA (after playability mandate progress) |

## Canonical product order

**Coding agents — sole lead:** playability mandate #1–5 above (reuse engine/director; no room/OI sprawl).  
**Humans — sole lead before invites:** Android + iOS Telegram WebView smoke + Railway runtime SHA confirm (`CLOSED_ALPHA_PLAYTEST_NOTES.md`, `TELEGRAM_PHONE_QA.md`).  
**Then:** closed invites (Lite free) → Normal DM monetization. Open Intent rooms **STOPPED** for new modules. Detail: [`NIGHTLY_DEVELOPMENT_BACKLOG.md`](NIGHTLY_DEVELOPMENT_BACKLOG.md), [`DOC_TRUTH_MAP.md`](DOC_TRUTH_MAP.md).

## Known blockers

| Blocker | Impact | Owner |
|---------|--------|-------|
| Physical Telegram WebView **NOT TESTED** | Cannot claim device-ready closed alpha / send invites | Human (invite ops) |
| Railway runtime SHA unverified | Confirm build players receive matches intended deploy SHA | Human (invite ops) |

## Future vision / deferred (not backlog)

**NFT auction items (real-money economy):** A possible later layer where players earn distinctive in-game items (including class-specific drops), list them on an in-game auction, and cash out or spend real money — **explicitly deferred** until engine-owned item value, sinks/sources, and the Chapter One economy (Nib sell-loop, inventory verbs, no pay-to-win) are solid and play-tested. Not a nightly task, not part of the active playability mandate #1–5, and not authorized before owner review of economy integrity and legal/compliance gates.

**Shard ladder / item decomposition & crafting (economy depth):** A deferred vertical where white (common) gear drops first, breaks into white shards, five white shards fuse into one green shard, five green shards craft a random green item, seven green items break into one blue shard, and the same pattern continues up the rarity ladder (five shards → next tier, bulk breaks → shard of the tier above). This chain would feed the in-game economy and give inventory real sink/source value; class-specific drops would decide which shard types each class accumulates; and distinctive crafted outcomes are the same class of items that could later be listed as **NFT auction** lots. **Explicitly deferred** — design vision only, not backlog, not mandate #1–5, and not implementation until Chapter One economy and engine-owned inventory verbs are proven in play.
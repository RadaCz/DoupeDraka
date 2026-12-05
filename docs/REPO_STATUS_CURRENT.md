# Repository status — current truth

**Canonical snapshot:** read this file first for HEAD, CI, and milestone status. Other docs should link here instead of competing. Older sprint acceptance docs are **historical** unless they link here.

| Field | Value |
|-------|--------|
| **Primary branch** | **`main`** |
| **Git `main` HEAD** | `67348f0239d24c30dc1e2dace860e2f28a948a4a` — `docs: rebaseline status to 617c8ac (DM-3, DM-4.1)` (documentation-only) |
| **Application feature baseline** | `617c8ac385b9669630d2c568e52cd52a6b4709f7` — `feat: DM-4.1 Mara waterway warn-to-secure payoff thread` |
| **Application CI** | [47487730761](https://github.com/RadaCz/DoupeDraka/actions/runs/47487730761) @ `617c8ac` — **6/6 SUCCESS** (`backend`, `backend-slow`, `backend-postgres`, `docker-alembic`, `frontend`, `e2e`) |
| **Documentation commit CI** | [47490036399](https://github.com/RadaCz/DoupeDraka/actions/runs/47490036399) @ `67348f0` — **not completed successfully at last check** (run still in progress / e2e unfinished); do **not** treat as verified green until the run finishes SUCCESS |
| **Alembic head (ship)** | **`v006`** — `events.resolution_json`; CI runs `alembic upgrade head` |
| **Billing Sprint 37.4** | **`billing_settlement`** flow **DEFERRED** (not in app tree) |
| **Railway deployment** | **EXISTS** (GitHub-connected). **Runtime commit SHA was not independently verified** — confirm in Railway dashboard or deploy logs. Do **not** infer Railway SHA from GitHub CI. |
| **Android / iOS Telegram WebView QA** | **NOT TESTED** (physical devices) |
| **Player playtest** | **NOT TESTED** |
| **Normal provider / billing smoke** | **NOT TESTED** on production-like hosting |

## Branch policy

- **`main` is the only active development branch.**
- Do not use `clean-main` (remote removed).

## Adventure Director (product truth)

| Milestone | Status (application feature baseline `617c8ac`) |
|-----------|---------------------|
| **DM-1** | ScenePackage + scene-aware NL actions (Chapter One) — **IMPLEMENTED** (`01c70ee`) |
| **DM-1.1** | Free-form narrative turns; engine-first mechanical resolution — **IMPLEMENTED** (`52239be`) |
| **DM-2A** | Persistent Whispering Cellar stone panel puzzle — **IMPLEMENTED** (`3b7eedf`) |
| **DM-2B** | Living first session: Mara/Caldus/Nib contextual talk + NPC presence — **IMPLEMENTED** (`c7c2e16`) |
| **DM-3 — Structured Campaign Memory** | Stable `campaign_facts`, CharacterState persistence, event provenance, ScenePackage/dossier/narrator recall — **IMPLEMENTED** (`991ce85` and related). Lite NPC talk remains **flag-driven templates** (does not iterate every recall fact). |
| **DM-4 — Exploration continuity (milestone)** | **PARTIAL** — DM-4.3 exhausted revisit guidance + travel chips shipped in working tree; D6 encounters on survey still possible. |
| **DM-4.1 — Mara Waterway Thread** | Warn → Corridor guidance → River ferry secure → Mara acknowledgement — **IMPLEMENTED** (`617c8ac`). |
| **DM-4.2 — Waterway Arc Completion** | Corridor stalker + River Acrobatics/Echo-shard alternatives — **IMPLEMENTED** (`21edbd3`). |
| **DM-4.3 — Exhausted-location continuity** | Authored revisit guidance, injected travel exits, survey demotion, keyword negation guard — **IMPLEMENTED** (working tree; see `ALPHA_1_DEVELOPMENT_LEDGER.md`). |
| **GEN-1 — Seed-based generation** | Persistent `CampaignBlueprint` / procedural adventures — **NOT IMPLEMENTED** |

**Boundaries (unchanged):** engine owns mechanics and persisted state; ScenePackage is read-only context; Lite interpreter stays offline; Normal uses configured provider + existing billing contract. This is **not** a fully autonomous AI Dungeon Master.

## Campaign Memory (DM-3) — what exists

| Concern | Reality |
|---------|---------|
| Schema | `app/campaign_facts.py` — `CampaignFact` with stable `fact_id` |
| Persistence | `CharacterState.campaign_facts`; hydrate/backfill on load for legacy saves |
| Provenance | New facts may use pending `source_event_id=-1`; `stamp_campaign_fact_provenance` after `EventRecord` flush in `commit_action_turn` |
| Retention | `MAX_CAMPAIGN_FACTS = 48`; dedupe by `fact_id` |
| Consumers | ScenePackage `campaign_recall`; `narration_dossier`; narrator system prompt (describe only listed memories) |
| Lite NPC dialogue | Parallel **quest-flag** templates in `npc_interactions.py` — not a missing persistence layer |

## Exploration model (do not overclaim)

| Layer | Role |
|-------|------|
| ScenePackage chips / UI suggestions | Contextual, flag-gated; disappear when irrelevant |
| Deterministic primary discoveries | Tracks/clues/focused inspect/listen; location-specific handlers |
| Focused handlers | e.g. cellar panel, river chain secure, crypt relic chain |
| Generic D6 `_explore` | **Still present** after primary one-shots are exhausted (encounter / atmosphere / once-per-loc gold) |

## DM-4.1 — Mara waterway thread (shipped)

Player journey: Mara warning → Corridor `follow_waterway` chip → Underground River → inspect ferry chain → Athletics DC 13 secure → success (`river_chain_secured`) or recoverable slip (`river_chain_slipped`, retry, **no combat**) → return to Mara (engine talk reflects outcome) → Crypt **travel suggestion** chip when secured.

- Campaign facts recorded for warning / slip / secure transitions.
- **No new map edge** and **no hard travel gate** on Crypt↔River (`travel_allowed` unchanged).
- Alternative crossings: Acrobatics DC 14 + Echo shard consume — **IMPLEMENTED** (DM-4.2); Athletics path retained.

## Verification layers (do not conflate)

| Layer | Status from repo evidence |
|-------|---------------------------|
| **GitHub Actions (6 jobs)** | **Application baseline verified** green @ `617c8ac` — [47487730761](https://github.com/RadaCz/DoupeDraka/actions/runs/47487730761). Docs commit `67348f0` CI [47490036399](https://github.com/RadaCz/DoupeDraka/actions/runs/47490036399) — **not verified green** until that run completes SUCCESS. |
| **Playwright E2E** | **Verified** in CI (Chromium Mini App + isolated API; synthetic Telegram `initData`) — **not** real Telegram WebView |
| **Physical Telegram WebView** | **NOT VERIFIED** |
| **Real player pilot** | **NOT VERIFIED** |
| **Normal provider / billing smoke** | **NOT VERIFIED** |
| **Railway runtime SHA** | **NOT VERIFIED** from CI |

## Confirmed code-level gaps (documented, not fixed here)

1. **Uncanny Dodge:** frontend `combatActions.ts` exposes a reaction chip; backend `_resolve_class_feature` / `intent.py` have no matching resolver/pattern — **UI/engine mismatch**.
2. **Darkvision:** Elf/Dwarf 60 ft data contract exists; **no** complete lighting-based exploration mechanic.
3. **DM-4 remainder:** exhausted surveys still can roll encounters (intentional); further location polish possible. **Uncanny Dodge** UI/engine mismatch remains.
4. **GEN-1:** no `CampaignBlueprint` in `app/`.

## Beta defaults

- **Lite-first:** `LLM_PROVIDER=fallback` — no paid provider required for closed beta.
- Playwright / Vitest **≠** physical Telegram QA.

## Release gates (closed beta)

Closed beta still needs: confirmed production/Railway deploy health, physical Telegram WebView QA on target devices, and facilitator-led player playtest. **Local development on `main` is not blocked on device QA.**

## Deferred (do not ship mixed)

- Sprint **37.4 billing settlement** (`billing_settlement`, `test_sprint37_4_*`) — not in app tree

## Historical docs

Sprint acceptance reports under `docs/SPRINT_*`, the original AE audit baseline (`9fa1001`), and the AI DM architecture audit (`e9651fc`) are **historical snapshots**. Prefer this file for current HEAD/CI/milestones.

## Next operator actions

1. Confirm Railway deploy SHA matches intended `main` commit (dashboard / deploy hook).
2. Physical WebView QA when validating Telegram UX ([`SPRINT_38_TELEGRAM_QA_PROTOCOL.md`](SPRINT_38_TELEGRAM_QA_PROTOCOL.md)).
3. Pilot playtest (3–5), then cohort 10–15.
4. Next gameplay: **Uncanny Dodge** fix (hide or implement); then remaining DM-4 polish. See [`ALPHA_1_DEVELOPMENT_LEDGER.md`](ALPHA_1_DEVELOPMENT_LEDGER.md). **Do not** start GEN-1 until authorized.

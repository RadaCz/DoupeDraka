# CANONICAL.md — cross-call memory seed

**Date:** 2026-12-06  
**Restored:** 2026-12-06 after wrongful removal at tip `38f2426` (owner-requested seed; original land `c461e83` / tip-at-seed `5802872`).  
**Parent tip before this restore commit:** `38f2426d49f7817414702f9be25ac54d1e8a0c44` (`agent/nightly-development`).  
**Branch reality:** nightly was ahead of `main` @ `4c4b341` (not `ba247ab`; that merge is an ancestor of current `main`).  
**Status:** Seed for hygiene pass — other docs not modified yet; hygiene audit results remain unapplied.

This file is the persistent cross-call memory seed for agents and owner sessions.  
It does **not** rewrite [`docs/DOC_TRUTH_MAP.md`](docs/DOC_TRUTH_MAP.md); it points at the single canonical source per topic and records contested-term meanings.

**Hierarchy reminder (aligned with DOC_TRUTH_MAP):** code + CI + STATE > every other markdown.

---

## 1) Markdown doc map — single canonical source per topic

| Topic | Canonical source | Notes |
|-------|------------------|-------|
| **Architecture** (engine authority, ScenePackage, turn transaction, resources) | [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) + immutable rules in [`AGENTS.md`](AGENTS.md) | Structural honesty snapshot: [`docs/ARCHITECTURE_ASSESSMENT.md`](docs/ARCHITECTURE_ASSESSMENT.md) (2026-12-06) |
| **Current product / CI state / handoff** | [`docs/NIGHTLY_DEVELOPMENT_STATE.md`](docs/NIGHTLY_DEVELOPMENT_STATE.md) | Snapshot companion: [`docs/REPO_STATUS_CURRENT.md`](docs/REPO_STATUS_CURRENT.md). Hierarchy: STATE tip+CI → REPO_STATUS → DOC_TRUTH_MAP |
| **Agents rules** (immutable architecture + work rules) | [`AGENTS.md`](AGENTS.md) | Orientation entry: [`docs/DOC_TRUTH_MAP.md`](docs/DOC_TRUTH_MAP.md) |
| **Billing / Normal DM / Lite** | [`README.md`](README.md) (player-facing contract) + billing contract tests | Living ops: keep Lite free; Normal paid narration; settlement 37.4 deferred per STATE/REPO_STATUS |
| **Game rules / engine authority / spellcasting** | Engine code (`app/engine/*`) + [`AGENTS.md`](AGENTS.md) authority rules; resource contract in [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) | Player beat: [`docs/CORE_LOOP.md`](docs/CORE_LOOP.md) |
| **Living vs historical docs map** | [`docs/DOC_TRUTH_MAP.md`](docs/DOC_TRUTH_MAP.md) | This file seeds memory; DOC_TRUTH_MAP remains the living index |
| **Prioritized backlog** | [`docs/NIGHTLY_DEVELOPMENT_BACKLOG.md`](docs/NIGHTLY_DEVELOPMENT_BACKLOG.md) | Nightly coding lead still comes from STATE playability mandate |
| **Privacy / data** | [`docs/PRIVACY_AND_DATA.md`](docs/PRIVACY_AND_DATA.md) | |
| **Closed alpha / invite checklist** | [`docs/CLOSED_ALPHA_PLAYTEST_NOTES.md`](docs/CLOSED_ALPHA_PLAYTEST_NOTES.md) | Friends handout: [`docs/FRIENDS_PLAYTEST_GUIDE.md`](docs/FRIENDS_PLAYTEST_GUIDE.md) |
| **Device / Telegram phone QA** | [`docs/TELEGRAM_PHONE_QA.md`](docs/TELEGRAM_PHONE_QA.md) | Human gate; does not block nightly coding |
| **Decision log** | [`DECISIONS.md`](DECISIONS.md) | Present at repo root |
| **Chronology spine** | [`docs/HISTORY_INDEX.md`](docs/HISTORY_INDEX.md) | Prefer this (or `git log`) over reading every `SPRINT_*` |
| **Nightly agent operating prompt** | [`docs/NIGHTLY_AGENT_PROMPT.md`](docs/NIGHTLY_AGENT_PROMPT.md) | Cloud/CI safety: [`docs/NIGHTLY_CLOUD_AGENT_SETUP.md`](docs/NIGHTLY_CLOUD_AGENT_SETUP.md) |
| **Nightly run log** | [`docs/NIGHTLY_DEVELOPMENT_LOG.md`](docs/NIGHTLY_DEVELOPMENT_LOG.md) | Append-only |

**Not present / not canonical here:** no root `CONTRIBUTING.md` at write time.

### Secondary / historical (do not drive nightly priority)

- `docs/SPRINT_*`, old acceptance/combat audits, closed-beta release packs — museum; use HISTORY_INDEX then open one file if needed
- `docs/MASTER_PLAN_STATUS.md`, `docs/PRODUCT_REALITY_CHECK.md` (Nov 2025) — historical pointers; screenshots folder remains a living visual gate
- `docs/OPEN_INTENT_GAMEPLAY_ROADMAP.md` — architecture contract still valid; room-expansion phases **frozen**
- `ROADMAP.md`, `PROJECT_BRAIN.md`, `CHANGELOG.md`, `ALPHA_1_DEVELOPMENT_LEDGER.md` — living companions / owner summaries; not a sixth “current status”
- Older `design/miniapp-*.md` briefs — archive unless REPO_STATUS says otherwise

---

## 2) Contested terms — current meaning (owner direction)

| Term | Intended meaning | Do not confuse with |
|------|------------------|---------------------|
| **mana** (README / Adventure Mana / ⚡) | **Billing credits** for the LLM narrator / paid **Normal** narrate. Player-facing contract lives in README. **Do not treat README mana as something to delete.** | Character combat resource; spell fuel |
| **spellcasting** | Uses **spell slots only** (consume on cast; recover on rest per class rules). | Billing mana; a second “mana pool” powering spells |

**Known tension (flag only — do not “fix” in this seed):** code may still contain **character-mana** fields (e.g. `CharacterState.mana`) coexisting with spell slots and Adventure Mana (`users.energy_tenths`). That coexistence is reserved for **Rada review**; documenting intended meanings here is the only change in this commit.

Aligned sketch already in tree (not rewritten here): [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) Resources — spell slots = game resource; `CharacterState.mana` = legacy; `users.energy_tenths` = Adventure Mana ledger.

---

## 3) Update rule

**This file must be updated in the same commit** as any change to:

1. these contested terms (mana / spellcasting / character-mana meanings), or
2. the canonical doc structure / map above (which file is sole source for a topic).

Do not silently drift CANONICAL while editing README mana prose, ARCHITECTURE resources, or DOC_TRUTH_MAP living-set roles.

---

## 4) Contradiction / hygiene audit pointer

A **read-only** hygiene / contradiction audit was delivered **2026-12-06** for Rada review (session chat). Results are **unapplied**.

- **Pending:** owner acceptance in chat; durable home **after** acceptance → `docs/DOC_HYGIENE_AUDIT.md`
- **Do not** invent a completed audit file here. That path is **not created** in this seed commit.
- Agents must **not** apply audit “fixes” until the owner accepts them.

---

## 5) Meta

| Field | Value |
|-------|-------|
| Seed date | 2026-12-06 |
| Original seed tip / commit | tip `5802872` / land `c461e83` |
| Wrongful removal tip | `38f2426` |
| Parent tip at restore | `38f2426` (this restore is the next commit) |
| vs `main` | ahead of `main` @ `4c4b341` (`ba247ab` is ancestor, not tip) |
| Scope of this commit | **Only this file** |
| Intent | Restore cross-call memory seed — other docs not modified; hygiene audit unapplied |

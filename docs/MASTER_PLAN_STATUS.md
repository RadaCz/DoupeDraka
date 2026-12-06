# Master plan — stav (sync s DOUPEDRAKA_MASTER_PLAN.md v1.0)

> **HISTORICAL — prefer [`REPO_STATUS_CURRENT.md`](REPO_STATUS_CURRENT.md) + [`DOC_TRUTH_MAP.md`](DOC_TRUTH_MAP.md) + [`NIGHTLY_DEVELOPMENT_STATE.md`](NIGHTLY_DEVELOPMENT_STATE.md).**  
> This file keeps the **historical master-plan etapa table** (Sprint 39 era) plus a thin current pointer. Do not treat SHAs below as deploy baselines or nightly leads.

**Current pointer revision:** 2026-12-06 (redirect only; etapy body unchanged).

| Current field | Value |
|---------------|--------|
| **Git `main` HEAD** | See [`REPO_STATUS_CURRENT.md`](REPO_STATUS_CURRENT.md) — `48bfe37` (Alpha 1.0 Chapter One Mini App merge) |
| **Sole product lead** | Friends-ready Closed Alpha RC (WebView + Railway SHA) — **not** further Open Intent rooms |
| **Nightly tip** | [`NIGHTLY_DEVELOPMENT_STATE.md`](NIGHTLY_DEVELOPMENT_STATE.md) |
| **Railway** | **EXISTS**; runtime SHA **not verified** |
| **Closed alpha invites** | **CONDITIONAL** — WebView + Railway SHA still open |

## Adventure Director (on `main`; detail in REPO_STATUS_CURRENT)

| Milestone | Commit | Status |
|-----------|--------|--------|
| DM-1 ScenePackage + NL | `01c70ee` | Shipped |
| DM-1.1 Narrative / engine-first | `52239be` | Shipped |
| DM-2A Cellar panel | `3b7eedf` | Shipped |
| DM-2B Living first session | `c7c2e16` | Shipped |
| DM-3 Structured Campaign Memory | `991ce85` | **Shipped** (Lite NPC talk remains flag templates) |
| DM-4 Exploration continuity | — | **Incomplete** (D6 fallback remains) |
| DM-4.1 Mara Waterway Thread | `617c8ac` | **Shipped** (vertical slice; not full DM-4) |
| DM-4.2 Waterway Arc Completion | (pending commit) | **Shipped** — stalker + Acrobatics/Echo river paths |
| GEN-1 Seed-based generation | — | **Not implemented** (`CampaignBlueprint` absent) |

---

## HISTORICAL — etapy 0–9 (2026-11-13 snapshot)

The block below is **not updated** for every sprint. Etapy 7–9 remain blocked on staging + physical QA.

**Obsolete pointers in this snapshot:** older `HEAD` / CI values — superseded by the current pointer table above (and [`REPO_STATUS_CURRENT.md`](REPO_STATUS_CURRENT.md)).

| Etapa | Název | Stav (snapshot) | Poznámka |
|------:|-------|-----------------|----------|
| 0 | Security & clean package | Hotovo (uživatel) | Secret scan v CI, clean export script; token rotován |
| 1 | P0 correctness | Hotovo v kódu | Idempotence, atomická energie, pending klíč ve frontendu; spell testy sjednocené s kontraktem `resolve_action` |
| 2 | Deploy & DB lifecycle | Hotovo v kódu | Alembic chain through **`v006`** in CI; Docker, health 503, PG job |
| 3 | Ruleset v1 | Průběžně | SRD 5.1 AC + saving throws; Action/Bonus; rasové vlastnosti; OA + Disengage; reaction spells backlog; MVP level cap **5** in code |
| 4 | First campaign slice | Průběžně | `quests.py` + `/reference` katalog; DM-2A/2B/3/4.1 chapter-one agency on `main` |
| 5 | AI DM CZ | P2 + P2.1 + P3 + DM arc | ScenePackage / Lite-Normal interpret; Campaign Memory facts; narrator prose only; **not** full autonomous DM |
| 6 | Mini App & Telegram QA | Kód připraven; fyzicky NOT TESTED | `TELEGRAM_MOBILE_QA_V1.md` |
| 7 | Closed beta | E2E boss verified; playtest PENDING | Blocker = staging + fyzický Telegram |
| 8 | Co-op MP | Nezačato | Po sólo kapitole |
| 9 | Monetizace | Nezačato | Žádné platby před playtestem |

## Backlog §13 (zkráceně, historical)

| # | Položka | Stav |
|---|---------|------|
| 1 | Rotace tokenů | Uživatel |
| 2 | Concurrency + location testy | Hotovo |
| 3–4 | Idempotence / dual-character energy | Hotovo + `tests/test_concurrency.py` |
| 5 | Frontend pending SSE | Hotovo (`pendingTurn`, retry) |
| 6 | Alembic + Docker | Hotovo |
| 7 | CI clean checkout | Hotovo (tento repo) |
| 8 | Telegram launcher QA | Checklist připraven |
| 9 | Ruleset 5.1 lock | `design/RULESET_v1.md` |
| 10 | CZ locale + tiers | CZ tok + lite-only bez AI |

## Ověření (release gate)

```powershell
.\scripts\run_tests.ps1 fast      # diagnostika bez slow simulací
.\scripts\run_tests.ps1 full      # včetně Sprint 15 parametrizovaných simů
python scripts/secret_scan.py
cd frontend; npm run test -- --run; npm run build; npm run test:e2e
```

Deploy baseline: latest **`main`** commit with green CI (application features through **`617c8ac`**; see [`REPO_STATUS_CURRENT.md`](REPO_STATUS_CURRENT.md) for Git HEAD vs app baseline).

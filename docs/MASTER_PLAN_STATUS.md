# Master plan — stav (sync s DOUPEDRAKA_MASTER_PLAN.md v1.0)

> **Canonical project status:** [`REPO_STATUS_CURRENT.md`](REPO_STATUS_CURRENT.md) and [`../PROJECT_BRAIN.md`](../PROJECT_BRAIN.md).
> This file keeps the **historical master-plan etapa table** (Sprint 39 era). Do not treat its old SHAs as deploy baselines.

**Last etapa-table revision:** 2026-11-13 (Sprint 39 + repo audit).

| Current field | Value |
|---------------|--------|
| **`main` HEAD** | `c7c2e16b722827198d5dcadf7b6964506e7f3a1b` — DM-2B |
| **CI** | [47348334479](https://github.com/RadaCz/DoupeDraka/actions/runs/47348334479) @ `c7c2e16` — 6/6 SUCCESS |
| **Railway** | **EXISTS**; runtime SHA **not verified** here |
| **Closed beta** | **NOT READY** — physical Telegram WebView **NOT TESTED**, playtest **NOT TESTED** |

## Adventure Director (on `main`; detail in REPO_STATUS_CURRENT)

| Milestone | Commit | Status |
|-----------|--------|--------|
| DM-1 ScenePackage + NL | `01c70ee` | Shipped |
| DM-1.1 Narrative / engine-first | `52239be` | Shipped |
| DM-2A Cellar panel | `3b7eedf` | Shipped |
| DM-2B Living first session | `c7c2e16` | Shipped |
| DM-3 Campaign Memory | — | **Planned** (structured memory; not `campaign_memory.py` LTM only) |
| GEN-1 Seed-based generation | — | **Planned** (`CampaignBlueprint` not in code) |

---

## HISTORICAL — etapy 0–9 (2026-11-13 snapshot)

The block below is **not updated** for every sprint. Etapy 7–9 remain blocked on staging + physical QA.

**Obsolete pointers in this snapshot:** `HEAD` `2f0669c`, CI `#43493374882` — superseded by `c7c2e16` / run `47348334479`.

| Etapa | Název | Stav (snapshot) | Poznámka |
|------:|-------|-----------------|----------|
| 0 | Security & clean package | Hotovo (uživatel) | Secret scan v CI, clean export script; token rotován |
| 1 | P0 correctness | Hotovo v kódu | Idempotence, atomická energie, pending klíč ve frontendu; spell testy sjednocené s kontraktem `resolve_action` |
| 2 | Deploy & DB lifecycle | Hotovo v kódu | Alembic chain through **`v006`** in CI; Docker, health 503, PG job |
| 3 | Ruleset v1 | Průběžně | SRD 5.1 AC + saving throws; Action/Bonus; rasové vlastnosti; OA + Disengage; reaction spells backlog |
| 4 | First campaign slice | Průběžně | `quests.py` + `/reference` katalog; DM-2A/2B chapter-one agency on `main` |
| 5 | AI DM CZ | P2 + P2.1 + P3 + DM arc | ScenePackage / Lite-Normal interpret; narrator prose only; **not** full autonomous DM |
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

Deploy baseline: latest **`main`** commit with green CI (now **`c7c2e16`**).
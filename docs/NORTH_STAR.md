# North Star (canonical condensate)

**Read this** for product direction and **which doc wins** on queue conflicts. Full bible: [`design/GDD.md`](../design/GDD.md). Live tip and next row: [`NIGHTLY_DEVELOPMENT_STATE.md`](NIGHTLY_DEVELOPMENT_STATE.md). Vocabulary: [`TERMINOLOGY_GLOSSARY.md`](TERMINOLOGY_GLOSSARY.md).

---

## Product north star

From GDD § Product vision (lines 19–24): **the player opens the Telegram Mini App for another adventure, not another AI feature.**

They act in a living situation (Czech or English, typed or contextual). The **engine** decides outcomes; NPCs and the world respond to real consequences; return visits keep hero, facts, and relationships consistent.

**Testable promise:** *I understood the situation, chose how to act, saw the real consequence, and when I returned my hero and the world still remembered.*

Do not duplicate GDD mechanics, SRD maps, or CONTRADICTIONS here — link GDD when implementing.

### CPE stage bar (five gates)

Before a **player-facing stage**, satisfy the five gates in [`AGENTS.md`](../AGENTS.md) Complete Player Experience section: (1) player value, (2) integration of existing systems, (3) mechanical consequences in world state, (4) proof via Mini App path + engine + persistence (primary journey without API story/inventory seeds), (5) quality — interesting decision vs checkbox.

---

## Release north star

**Master #30** (CPE skupina **C**): Rada completes the primary Chapter One vertical slice on **production Telegram WebView**; Railway runtime SHA matches the tested tip; release checklist complete; owner merges `main`.

Operational checklists: [`CLOSED_ALPHA_PLAYTEST_NOTES.md`](CLOSED_ALPHA_PLAYTEST_NOTES.md), [`FRIENDS_PLAYTEST_GUIDE.md`](FRIENDS_PLAYTEST_GUIDE.md). **Playwright ≠ WebView.**

Human playtest (**master 27**) may run in parallel with **23–26**; invite gate (**29**) and **30** remain owner-gated.

---

## Queue authority (who wins)

Aligned with [`AGENT_CONTRACT.md`](../AGENT_CONTRACT.md) §6 and [`AGENTS.md`](../AGENTS.md) hierarchy:

```text
Product vision & scope      →  design/GDD.md
Agent process & gates       →  AGENT_CONTRACT.md
Teď / pak (execution ladder) →  EXECUTION_SEQUENCE.md (linear SOT)
MERGED items 1–10           →  row detail only (subordinate to SEQUENCE)
Tip, CI evidence, handoff   →  NIGHTLY_DEVELOPMENT_STATE.md (not a second order)
Condensed pointer           →  this file (NORTH_STAR.md)
Implementation truth        →  code + CI on exact SHA
```

**On conflict:** Execution **order** → [`EXECUTION_SEQUENCE.md`](EXECUTION_SEQUENCE.md). Row detail → [`MERGED_WORK_QUEUE.md`](MERGED_WORK_QUEUE.md). Process/gates → **AGENT_CONTRACT**. **`MASTER_PLAN_STATUS.md`** and historical backlog prose are **not** current-work authorities. If markdown disagrees with **code + exact-SHA CI**, fix the doc or STATE in the same slice.

**Day-to-day agents:** After GDD, read **this file** + [`EXECUTION_SEQUENCE.md`](EXECUTION_SEQUENCE.md) + **GLOSSARY**; then **DOC_TRUTH_MAP** → **STATE** Snapshot → **MERGED** § for the active row only.

---

## Billing vs vision (one operational sentence)

GDD states the product vision **does not authorize** open-ended billing experiments ([`design/GDD.md`](../design/GDD.md) — preserve Lite free and the existing Normal narration contract). **MERGED item 6** (*Billing #4*) **proved** settlement **37.4** on `backend-postgres` each push (`0fa410b6` / CI **50093389317**) — not monetization expansion. Structural master **12** **DONE** on that evidence; human release (**27–30**) remains open — see STATE § Produktová **#4**.

---

## What is not the lead (standing)

- New Chapter One rooms, further Open Intent room modules, GEN-1, second action engines.
- Bulk SRD import beyond Chapter One needs.
- Equipment/damage **SRD import tranches 2–3** — **landed**; not repeated as queue work.

**Bulk SRD** beyond tranche pattern (319 spells / 334 monsters at once) — **not** the lead; tranches **4–10** follow data → parity test → engine ([`EXECUTION_SEQUENCE.md`](EXECUTION_SEQUENCE.md)).

**Current execution head (2025-12-17):** [`EXECUTION_SEQUENCE.md`](EXECUTION_SEQUENCE.md) § **4** — MERGED **8** CPE **27–30** (human) + řádek **19** WebView prep; machine MERGED **6–7** closed on tip `73e07ee6`. Tip/CI: STATE Snapshot only.

---

## Changelog

| Date | Change |
|------|--------|
| 2025-12-12 | SRD tranches 4–10 before billing; tranche 4 monsters HOTOVO; head = classes tranche 5. |
| 2025-12-12 | EXECUTION_SEQUENCE as execution ladder; MERGED index subordinate. |
| 2025-12-12 | Initial NORTH_STAR — GDD condensate, queue authority, billing sentence (owner docs rebuild). |
| 2025-12-16 | Queue authority aligned with AGENTS router + AGENT_CONTRACT §6; MASTER_PLAN explicitly non-authority. |
| 2025-12-17 | Billing MERGED **6** done; execution head → CPE skupina **C** + WebView prep. |
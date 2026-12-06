# Open Intent Gameplay Roadmap

**Datum:** 2026-12-05  
**Produktový cíl:** Doupě Draka má přijímat přirozeně napsané záměry v češtině i angličtině a smysluplně je vyhodnocovat v existujícím deterministickém enginu.

## 1. Produktová teze

Hráč nemá hádat správný příkaz ani správný chip. Může napsat vlastní záměr:

> „Zasunou dýku do škvíry a zkusím vypáčit kamennou desku.“

Systém z něj odvodí pouze interpretaci záměru:

```text
hráčský text
  -> StructuredActionProposal
  -> deterministická validace proti ScenePackage
  -> existující engine resolver / skill check / handler
  -> Action Outcome a uložený world state
  -> vypravěč pouze popíše výsledek
```

Engine zůstává jedinou autoritou pro hod, DC, úspěch, neúspěch, HP, inventář,
quest flags, gold, vztahy a další stav světa.

## 2. Co už existuje a musí se znovu použít

| Vrstva | Kanonický kód | Úloha |
|---|---|---|
| Scéna | `app/director/scene_package.py`, `chapter_one_catalog.py` | Read-only seznam objektů, NPC, rizik, interakcí a návrhů |
| Návrh akce | `StructuredActionProposal` v `app/director/models.py` | Typovaný překlad textu hráče; nikdy nemění state |
| Lite interpretace | `app/director/lite_interpreter.py` | Offline aliasy, obecné intent patterns, clarification |
| Normal interpretace | `app/director/normal_interpreter.py` | Volitelný LLM propose-only klasifikátor omezený na package |
| Orchestrace | `app/director/interpret.py` | Lite/Normal → validace → passthrough/narrative/clarification |
| Validace | `app/director/validator.py` | Kontrola interaction id, preconditions a bezpečných hranic |
| Obecný intent | `app/engine/intent.py` | Útok, kouzlo, průzkum, cestování, rozhovor, předměty, combat akce |
| Mechanické vyhodnocení | `app/engine/service.py` | Jediný autoritativní resolver tahů |
| Specializované handlery | `app/engine/cellar_passage.py`, `discoveries.py`, `skill_challenges.py`, `moral_choices.py`, `npc_interactions.py`, `quests.py` a další | Existující mechaniky pro scénické záměry |
| Výsledek | `app/engine/action_outcome.py`, `turn_resolution.py` | Verzionovaný stav `resolved/rejected/clarification/narrative_only` a beats |
| Paměť | `campaign_facts.py`, `campaign_memory.py`, `memory_summarizer.py` | Kanonická fakta, provenance a dlouhodobý recall |
| Persistování | `app/api.py`, `EventRecord.resolution_json` | Uložení pouze skutečně vyhodnocených výsledků |

### Závazné omezení

Nevytvářet druhý `OpenActionEngine`, nový paralelní resolver ani druhý systém
quest flags. Nová práce má pouze rozšířit mapování do stávajících intentů,
interakcí a handlerů.

## 3. Zjištěný skutečný problém

Současná cesta je v zásadě bezpečná, ale příliš často skončí před enginem:

1. `lite_interpret()` hledá přesný text, alias nebo obecný intent.
2. Když text neodpovídá ScenePackage interakci ani známému intentu, vznikne
   `narrative_only` nebo clarification.
3. `interpret_player_text()` v takovém případě úmyslně nevolá mechaniku.
4. Hráč tak dostane hezkou odpověď, ale jeho konkrétní záměr nezmění svět.

To je správná bezpečnostní výchozí pozice, ale špatná produktová hranice pro
scény, kde už engine příslušnou mechaniku zná.

## 4. Fáze roadmapy

### Fáze 0 — opravit měření a lokální CI

**Cíl:** Než se začne s novou hratelností, odstranit známý E2E regres a získat
reprodukovatelný baseline.

- opravit duplicitní nadpis lokace z posledního Scene Context UI;
- spustit celý backend, PostgreSQL, frontend a E2E matrix;
- zachovat existující `chapter-one-complete-ui` jako release gate;
- zaznamenat přesné testované cesty, ne pouze počet zelených testů.

**Stav (2026-12-05):** CI #312 @ `39bde6b` E2E **failed** (duplicate heading). **Local fix applied** in working tree (`adventure-scene-place` → non-heading; E2E uses `.play-immersive-place`). Full remote green **not yet verified**.

**Hotovo, když:** CI je zelené a první kapitolu lze otevřít bez API helperů.

### Fáze 1 — Open Intent vertical slice: Whispering Cellar

**Nejvyšší priorita.** Jeden prostor, jeden objekt, několik skutečně odlišných
záměrů.

**Stav (2026-12-06):** Cellar **M1.3 ON MAIN**. **Phase 2 Bandit** (#322) + **Phase 3 Mara** (#326) + **Mara→river** (#327) **DONE**. Corridor/Market/Crypt/Vault/River Open Intent shipped on nightly. **Owner stop:** no further location Open Intent expansion for coverage. Canonical next: **Alpha 1.0** Stage B (Market/NPC/moral → vault) shipping → Stage C (Vault → Warden) → closed alpha / Normal monetization.

Podporované formulace:

- „Prohlédnu si škrábance kolem desky.“
- „Přiložím ucho ke škvíře.“
- „Zkusím ji vypáčit dýkou.“
- „Zatlačím na ni celou vahou.“
- „Najdu něco, čím bych ji mohl podepřít.“

Implementační postup:

1. Rozšířit `ScenePackage` o stabilní target/object refs a synonymní intent
   metadata, nikoli o nový resolver.
2. Rozšířit `lite_interpreter.py` o deterministickou extrakci:
   `intent_kind`, `target_refs`, přístup a použitý předmět.
3. Normal interpreter smí pouze doplnit návrh, pokud Lite nedokáže záměr
   rozlišit; výstup se stále validuje proti ScenePackage.
4. `validator.py` musí přiřadit návrh pouze k existující interakci nebo vrátit
   smysluplné clarification.
5. Napojit návrh na již existující `try_cellar_panel_action`, focused inspect,
   obecný ability check a Action Outcome.
6. Přidat české i anglické testy pro úspěch, neúspěch, chybějící předmět,
   nejasný cíl a negaci („nechci desku otevřít“).

**Akceptace:** Každý z pěti příkladů vede k odlišnému engine-owned výsledku nebo
ke konkrétní otázce. Žádný výsledek nesmí být pouze falešný narativní úspěch.

### Fáze 2 — Obecná volná akce přes existující skill systém

**Cíl:** Záměr, který není speciální puzzle, ale je legitimní schopnostní akce,
se dostane do stávajícího skill-check mechanismu.

- zmapovat všechny existující `ACTION_ABILITIES`, `SKILL_ABILITIES`, skill
  proficiencies a `GameEngine.skill_check()`;
- aktivovat existující `_explore_skill_for_text()` / `_ability_for_action()` tam,
  kde jsou dnes mrtvé nebo obcházené;
- zavést deterministickou strukturu návrhu pro `skill`, `target`, `approach` a
  `risk`, ale DC stále volí engine/handler;
- nepoužívat LLM pro volbu DC ani výsledku;
- při nízké jistotě se zeptat na cíl nebo přístup místo náhodného hodu.

**Akceptace:** „přesvědčím stráž“, „proplížím se kolem banditů“, „prozkoumám
mechanismus“ a české ekvivalenty používají správný existující skill resolver,
ne pouze keyword odmítnutí.

### Fáze 3 — Přirozený text napříč Chapter One

Rozšířit stejný pipeline na již existující handlery:

- NPC: `npc_interactions.resolve_npc_talk`;
- quest kroky: `quests.resolve_main_quest_step`;
- moral choices: `moral_choices.try_moral_choice`;
- vodní cesta: `waterway_arc.py` a `discoveries.py`;
- krypta, echo shard, vault hazard a cellar panel;
- shop a použití předmětů.

Každý handler dostane testovací sadu přirozených formulací, ale mechanika zůstane
na jediném místě v enginu.

### Fáze 4 — Reaktivní svět

Použít stávající `campaign_facts`, `campaign_memory` a `ScenePackage`:

- NPC reakce čtou skutečné flags/facts, ne pouze poslední text;
- již vyřešené objekty a lokace se v package změní;
- důležitá fakta mají provenance na event;
- journal ukládá `resolution_json` a narrative text pouze jako prezentaci;
- reload test ověřuje, že stejný world state vede ke stejné nabídce záměrů.

Nezavádět nový vector/RAG systém pro tento milestone.

### Fáze 5 — Chapter One playtest jako hráč

Po dokončení vertical slice přestat hodnotit pouze API a unit testy.

Playtest musí proběhnout:

- bez API zásahů, teleportu nebo testovacích flagů;
- s vlastním psaním česky i anglicky;
- přes reload a návrat v pozdějším sezení;
- přes celou kapitolu až po finále;
- s logem každého místa, kde hráč hledal správné slovo nebo nevěděl, co se stalo.

Metriky:

| Metrika | Cíl pro první slice |
|---|---:|
| Vlastní záměry, které dosáhnou správného resolveru | ≥ 80 % |
| Záměry vyřešené jako falešný `narrative_only` | 0 u podporovaných mechanik |
| Nejasné záměry s konkrétní otázkou | ≥ 90 % |
| Mechanické změny bez odpovídajícího Action Outcome | 0 |
| Situace, kdy hráč musí hledat přesný keyword | klesající trend, kvalitativně zaznamenat |

## 5. Kontrakt pro Open Intent

`StructuredActionProposal` má zůstat návrhem, ne výsledkem. Minimální význam:

```text
interaction_id: existující ScenePackage interaction nebo null
intent_kind: existující engine intent
target_refs: pouze refs přítomné v ScenePackage
normalized_action: bezpečný text pro stávající resolver
confidence: heuristická jistota interpretace
needs_clarification: true, pokud chybí cíl/přístup
```

Interpretace nesmí obsahovat:

- hod, DC nebo výsledek;
- přidání/odebrání předmětu;
- změnu HP, XP, gold nebo flagů;
- nový route nebo interaction id;
- tvrzení, že se akce podařila.

## 6. Testovací plán

### Unit

- EN/CZ paraphrases → stejný `StructuredActionProposal`;
- negace a kontradikce → clarification/rejected;
- target binding pouze na aktuální ScenePackage;
- missing item / wrong location / wrong quest phase;
- žádný RNG advance při clarification nebo narrative-only.

### Integration

- návrh → validator → existující handler → `TurnResult`;
- state, event, `resolution_json` a campaign facts se zapíší atomicky;
- opakovaný request je idempotentní;
- reload zachová následky akce;
- Lite a Normal produkují stejný mechanický výsledek při stejném návrhu.

### E2E / playtest

- jeden scénář „přirozený text → cellar panel → skutečný následek“;
- jeden český scénář a jeden anglický scénář;
- celý Chapter One bez ručního nastavování state;
- návrat k NPC po změně světa;
- fyzický Telegram WebView až po zeleném lokálním scénáři.

## 7. Co nyní nedělat

- nebudovat procedurální generování ani nový campaign system;
- nepřidávat další questy dříve, než hráč přirozeně zvládne stávající kapitolu;
- neřešit volný text generováním delších narací;
- nepřesouvat mechaniku do LLM promptu;
- nevytvářet nový action engine vedle `GameEngine.resolve_action`;
- neměřit úspěch pouze počtem zelených testů.

## 8. Nejbližší konkrétní sprint

1. Opravit E2E regres z posledního Scene Context UI.
2. Zmapovat pět cellar formulací na existující handlers a napsat acceptance testy.
3. Doplnit pouze chybějící proposal metadata a aliases.
4. Spustit stejný scénář v Lite a Normal režimu.
5. Ověřit persistenci, reload a journal `resolution_json`.
6. Teprve podle playtestu rozhodnout, zda je potřeba další interpreter logika.

**Definition of Done:** Hráč napíše vlastní český nebo anglický záměr ve Whispering
Cellar, systém ho buď spojí s existující mechanikou a engine vrátí skutečný
výsledek, nebo položí konkrétní doplňující otázku. Nikdy nesmí předstírat
mechanický úspěch pouze pomocí narace.

# Chapter One location art briefs

**Shipped art inventory and composition record** for Roll&Die / Doupě Draka Mini App Play scene plates. All nine Chapter One locations have their own painted plate. The briefs below preserve the original composition intent and prompts as provenance; future replacement or variant art should still be judged one location at a time.

## Style anchor (match this)

**Primary reference:** `frontend/public/locations/whispering-cellar.webp`  
**Provenance / motifs:** `design/location-art/README.md` (sealed slab, dragon crest, torch warmth, cold rear fill, floor mist, no UI text)  
**Composition target:** `design/visual-reference/play-screen-fantasy-target.jpg` (world-stage band only — not HUD chrome)  
**Visual system:** `design/FANTASY_PLAY_VISUAL_SYSTEM.md`

Shared palette (Telegram-dark Play shell):

| Role | Hex / token | Use on plate |
|------|-------------|--------------|
| Void / deep shadow | `#07090c` (`--fantasy-stone-0`) | Vignette edges, crushed blacks |
| Stone mass | `#10141a` – `#1a212b` | Walls, arches, floors |
| Metal trim | `#242b36` | Chains, grates, armor hints |
| Torch / warm accent | `#c9a45c`, `#e8d5a3`, ember orange | Key lights only — sparse |
| Cold fill / water / magic | `#4a7a9a`, muted teal | Rear light, river, shrine gloom |
| Mist / atmosphere | blue-grey wash at 15–35% opacity | Floor haze, depth |

## Technical contract (all plates)

- Landscape **~16:9** (export **~1100px wide** WebP q≈82), filename under `frontend/public/locations/`.
- **Hero focal object centered** for `object-fit: cover` in a short viewport band (≥100px tall on small phones).
- **No** baked text, logos, watermarks, readable fake UI, or modern objects.
- Painted dark fantasy illustration — **not** photoreal, **not** cartoon flat vector.
- Soft top/side vignette so the plate fades into stone Play chrome (edges darker than center).
- Source masters + license notes belong in `design/location-art/` (mirror cellar provenance table).

## Runtime mapping (`PlaySceneIllustration.tsx`)

| `sceneKind` | Canonical Chapter One locations grouped today | Shipped WebP |
|-------------|-----------------------------------------------|--------------|
| `cellar` | The Whispering Cellar | **yes** — `whispering-cellar.webp` |
| `river` | The Sunken Corridor | **yes** — `sunken-corridor.webp` |
| `river` | The Underground River | **yes** — `underground-river.webp` |
| `shrine` | The Shrine of the Forgotten | **yes** — `shrine-forgotten.webp` |
| `market` | The Goblin Market | **yes** — `goblin-market.webp` |
| `bandit` | The Bandit Camp | **yes** — `bandit-camp.webp` |
| `crypt` | The Vault of Echoes | **yes** — `vault-of-echoes.webp` |
| `crypt` | The Forgotten Crypt | **yes** — `forgotten-crypt.webp` |
| `crypt` | The Bell Warden's Pit | **yes** — `bell-warden-pit.webp` |

**Integration:** each canonical location name has a distinct runtime WebP mapping in `frontend/src/components/PlaySceneIllustration.tsx`; `design/location-art/README.md` records source provenance. The scene-preview E2E checks the mapped URL and confirms the image loads. Physical phone/WebView crop QA remains open.

Engine catalog (9 nodes): `app/engine/locations.py` — must match `frontend/src/game/scenePackage.ts` `CHAPTER_ONE_SCENE_LOCATIONS`.

---

## Shipped inventory (real art)

| Location (EN) | CS display | Runtime file | Status |
|---------------|------------|--------------|--------|
| The Whispering Cellar | Šeptající sklep | `frontend/public/locations/whispering-cellar.webp` | **SHIPPED** |
| The Sunken Corridor | Potopená chodba | `frontend/public/locations/sunken-corridor.webp` | **SHIPPED** |
| The Underground River | Podzemní řeka | `frontend/public/locations/underground-river.webp` | **SHIPPED** |
| The Shrine of the Forgotten | Svatyně zapomenutých | `frontend/public/locations/shrine-forgotten.webp` | **SHIPPED** |
| The Goblin Market | Gobliní trh | `frontend/public/locations/goblin-market.webp` | **SHIPPED** |
| The Bandit Camp | Tábor banditů | `frontend/public/locations/bandit-camp.webp` | **SHIPPED** |
| The Vault of Echoes | Komnata ozvěn | `frontend/public/locations/vault-of-echoes.webp` | **SHIPPED** |
| The Forgotten Crypt | Zapomenutá krypta | `frontend/public/locations/forgotten-crypt.webp` | **SHIPPED** |
| The Bell Warden's Pit | Jáma Zvonového strážce | `frontend/public/locations/bell-warden-pit.webp` | **SHIPPED** |

**Count shipped:** 9 / 9 Chapter One locations.

---

## Original composition briefs

These eight briefs document why each source image looks the way it does; they are not a list of missing assets.

Each brief below is **baseline first-visit mood** (`Location.arrival_beat`); quest-specific atmosphere stays in prose (`app/engine/location_atmosphere.py`), not in the bitmap.

---

### 1. The Sunken Corridor

| Field | Detail |
|-------|--------|
| **CS name** | Potopená chodba |
| **Scene / mood** | Flooded ankle-deep passage; something stalks the waterway. Mara’s warning hangs in damp air — lantern glow vs cold depths. Tense hub between cellar, shrine, vault, and river. |
| **Engine anchor** | *“Mara, a lantern-bearing scavenger, warns that something follows the waterway.”* — wet footprints toward shrine light; brass token in silt. |
| **Composition** | Low eye level down a **sunken stone channel** receding to a **pale door-light** (shrine direction) off-center right. **Left third:** Mara as **small silhouette** with **hooded lantern** (face not readable). **Center foreground:** rippling water over worn flags. **Background:** half-submerged arches, dripping ceiling. |
| **Palette** | Cold teal rear glow `#4a7a9a`; warm lantern pool `#c9a45c`; charcoal stone `#10141a`; algae green accents in water. |
| **Key props / figures** | Lantern, flooded floor, brass moon token glint on silt, distant shrine doors as light slit, optional faint wake in water (stalker implication — no creature reveal). |
| **Suggested filename** | `frontend/public/locations/sunken-corridor.webp` |

**Image prompt (EN)** — paste ready:

```text
Painted dark fantasy landscape plate, 16:9, no text. Sunken underground corridor with ankle-deep murky water reflecting a hooded scavenger's lantern on the left; central path leads toward a pale golden slit of light from distant shrine doors. Worn stone arches, dripping ceiling, brass coin glint in silt. Cold blue-teal fill light from ahead, warm amber lantern glow, charcoal shadows, floor mist. Center-weighted focal path for mobile crop. Soft edge vignette into black. Style match: moody D&D underground scene, similar brushwork to whispering cellar dungeon plate — painterly, not photoreal.
```

**Image prompt (CS)** — paste ready:

```text
Malovaná dark fantasy krajina 16:9, bez textu. Potopená podzemní chodba po kolena ve kalné vodě; vlevo silueta plašičky s lucernou, uprostřed cesta k bledému zářivému štěrbinovému světlu vzdálených dveří svatyně. Ošlapané kamenné klenby, kapající strop, mosazná mince v bahně. Studené modrozelené světlo vpředu, teplé jantarové od lucerny, uhlíkové stíny, mlha u země. Centrální ohnisko pro mobilní ořez. Měkká vinětace do černa. Styl: atmosphereická D&D podzemí, štětcová malba jako u šepotícího sklepa, ne fotoreal.
```

---

### 2. The Shrine of the Forgotten

| Field | Detail |
|-------|--------|
| **CS name** | Svatyně zapomenutých |
| **Scene / mood** | Forgotten faith — quiet plea, not cathedral grandeur. Caldus keeps vigil; stolen bell lore. Intimate stone chapel, cracked altar. |
| **Engine anchor** | *“A quiet caretaker named Caldus asks you to return a stolen shrine bell.”* — offering bowl with map fragment; tracks toward market. |
| **Composition** | **Three-quarter view** of modest underground **chapel nave**. **Center:** **cracked stone altar** with empty bell-shaped depression (bell stolen). **Right midground:** Caldus as **bent caretaker silhouette** in simple robes, hands stilled — no portrait detail. **Left:** twin narrow pillars framing a shallow apse. **Overhead:** single weak candle line (warm) vs cool ambient fill. |
| **Palette** | Cool shrine gloom `#1a212b`; altar warm candle `#e8d5a3`; faint gold trim `#c9a45c` on cracked brass fittings; muted parchment dust motes. |
| **Key props / figures** | Cracked altar, empty bell mount, offering bowl with torn map scrap, extinguished incense, Caldus silhouette, boot prints in dust toward exit. |
| **Suggested filename** | `frontend/public/locations/shrine-forgotten.webp` |

**Image prompt (EN)**:

```text
Painted dark fantasy interior 16:9, no text. Small forgotten underground shrine chapel: cracked stone altar at center with empty brass bell-shaped mount, offering bowl with torn parchment scrap. Quiet caretaker silhouette in plain robes to the right, head bowed. Twin stone pillars, dust motes, single warm candle glow on altar, cool blue-grey ambient light. Modest scale, intimate not cathedral. Charcoal stone, antique gold accents, soft vignette. Mobile center crop on altar. Painterly D&D shrine mood matching whispering cellar plate style.
```

**Image prompt (CS)**:

```text
Malovaná dark fantasy interior 16:9, bez textu. Malá zapomenutá podzemní kaple: uprostřed popraskaný kamenný oltář s prázdným mosazným uchycením na zvon, miska s utrženým kouskem pergamenu. Vpravo tiše silueta správce v prosté róbě, skloněná hlava. Dva kamenné sloupy, prach ve světle, jedna teplá svíčka na oltáři, studené modrošedé okolní světlo. Kamenné tóny, staré zlaté akcenty, měkká vinětace. Centrální ořez na oltář. Štětcová D&D atmosféra v duchu šepotícího sklepa.
```

---

### 3. The Goblin Market

| Field | Detail |
|-------|--------|
| **CS name** | Gobliní trh |
| **Scene / mood** | Crooked bazaar under stone — charms, stolen bells, wary trade. Nib’s stall as focal greed. Busy but claustrophobic underground market aisle. |
| **Engine anchor** | *“Goblin trader Nib watches from a stall of mismatched charms and stolen bells.”* — copper scale trail; Nib knows shrine bell provenance. |
| **Composition** | **Market alley one-point perspective** narrowing slightly. **Center foreground:** **Nib’s cluttered stall** — mismatched trinkets, **small shrine bells** hanging, bent copper scales. **Midground:** 2–3 **goblin silhouettes** as shapes only (no comic faces). **Background:** canvas awnings, shuttered competing stalls, warm brazier smoke wisps. |
| **Palette** | Warm brazier oranges + `#c9a45c` brass glitter; shadowed stone `#242b36`; teal shadow pockets; occasional risky crimson cloth scraps (not blood). |
| **Key props / figures** | Charm strings, stolen bells, Nib hunched behind counter (silhouette), copper scales, narrow stall awnings, packed shelves. |
| **Suggested filename** | `frontend/public/locations/goblin-market.webp` |

**Image prompt (EN)**:

```text
Painted dark fantasy underground market scene 16:9, no text. Narrow bazaar aisle in stone tunnel, center focus on a goblin trader's cluttered stall: mismatched charms, hanging small brass bells, crooked copper scales. Hunched trader silhouette behind counter, distant goblin shapes only as shadows. Canvas awnings, warm brazier glow, teal shadows in recesses, glittering brass highlights. Crooked perspective, crowded but readable focal stall for mobile crop. No readable signage. Painterly, charcoal stone and antique gold, soft vignette. Match whispering cellar dungeon painting style.
```

**Image prompt (CS)**:

```text
Malovaná dark fantasy podzemní tržiště 16:9, bez textu. Úzká tržní ulička v kamenném tunelu, střed záběru gobliní stánek: nesourodé amulety, visící malé mosazné zvony, křivé měděné váhy. Shrbená silueta obchodníka za pultem, v dálce jen stíny goblinů. Plátěné markýzy, teplé světlo zbrasně, modrozelené stíny v koutech, třpyt mosazi. Křivá perspektiva, čitelné ohnisko stánku pro mobil. Bez čitelného textu. Štětcová malba, uhlíkový kámen a staré zlato, vinětace jako u šepotícího sklepa.
```

---

### 4. The Vault of Echoes

| Field | Detail |
|-------|--------|
| **CS name** | Komnata ozvěn |
| **Scene / mood** | Damp acoustic dread — every step returns. Broken bells on chains; descent toward Bell Warden. Hazard tone without showing combat UI. |
| **Engine anchor** | *“Damp stone amplifies every footstep; broken bells hang from rusted chains.”* — spiral bell scratches; shrine tag on keyring. |
| **Composition** | **Tall vault chamber** with **spiral stair or ramp** sinking toward **darker pit mouth** at bottom center (pit implied, not detailed boss). **Foreground:** **3–5 broken bells** on **rusted chains** at varied heights, one cracked bell as hero object. **Walls:** moisture sheen, echo-haze. **Top:** feeble cold shaft light. |
| **Palette** | Wet stone blues `#1a212b`; rust orange on chains; cold top light `#4a7a9a`; sparse warm rust `#c45a48` accents (not gore). |
| **Key props / figures** | Broken bells, chains, spiral scratch marks on wall, rusted keyring with shrine tag (illegible), damp floor reflection, distant pit darkness. |
| **Suggested filename** | `frontend/public/locations/vault-of-echoes.webp` |

**Image prompt (EN)**:

```text
Painted dark fantasy underground vault 16:9, no text. Amplified echo chamber: broken brass bells hanging from rusted chains in foreground center, damp stone walls with spiral scratch marks, wet floor reflections. Spiral descent toward a dark circular pit mouth at lower center, faint cold light from above. Moody blue-grey ambient, rust orange metal, charcoal shadows, light floor mist. Hero focal bell cracked but ornate. Mobile center crop. No text on props. Painterly D&D dungeon, style consistent with whispering cellar webp plate.
```

**Image prompt (CS)**:

```text
Malovaná dark fantasy podzemní klenba 16:9, bez textu. Komnata ozvěn: v popředí rozbité mosazné zvony na rezavých řetězech, vlhké kamenné stěny se spirálovými škrábanci, mokrý lesklý podlahový odraz. Spirálový sestup k tmavému kruhovému ústí jámy dole, slabé studené světlo shora. Modrošedá atmosféra, rezavě oranžová kov, uhlíkové stíny, mlha u země. Centrální prasklý zvon. Ořez pro mobil. Bez textu na rekvizitách. Štětcová D&D malba jako šepotící sklep.
```

---

### 5. The Bell Warden's Pit

| Field | Detail |
|-------|--------|
| **CS name** | Jáma strážce zvonu |
| **Scene / mood** | Chapter boss arena — scorched ring, shackled bells, hulking warden stirring. Ominous circle, not full monster portrait (silhouette mass only). |
| **Engine anchor** | *“A hulking Bell Warden stirs, shackled bells rattling on its rusted armor.”* — scorched brazier ring; wall carving about death tolls. |
| **Composition** | **Circular pit arena** from slightly elevated angle. **Center:** **massive armored silhouette** (Bell Warden) backlit — bells fused into armor suggested as bulk, **no clear face**. **Floor:** **scorched ring** around shattered brazier. **Foreground rim:** chains dangling into pit. **Background:** carved stone wall with worn relief (abstract, not readable text). |
| **Palette** | Scorched umber ring; steel `#242b36`; ember glow under Warden `#c45a48` / `#a8322a` hint; cold rim light `#4a7a9a`; gold bell glints `#c9a45c`. |
| **Key props / figures** | Bell Warden silhouette, shackled bells on armor, shattered brazier, scorch marks, pit chains, carved wall glyph (abstract). |
| **Suggested filename** | `frontend/public/locations/bell-warden-pit.webp` |

**Image prompt (EN)**:

```text
Painted dark fantasy boss pit arena 16:9, no text. Circular stone fighting pit viewed from above: scorched ring on floor around shattered brazier, foreground chains dangling over edge. Center backlit hulking armored humanoid silhouette with bells embedded in rusted plate armor, face hidden in shadow, menacing scale but no gore. Faint red ember glow from below, cold blue rim light on stone walls with worn carved relief. Charcoal and antique gold bell highlights. Mobile crop centered on pit and silhouette. Painterly D&D encounter mood, match whispering cellar plate brushwork.
```

**Image prompt (CS)**:

```text
Malovaná dark fantasy aréna boss jámy 16:9, bez textu. Kruhová kamenná jáma shora: na podlaze spálený kruh kolem rozbité žárnice, v popředí řetězy visící přes okraj. Uprostřed podsvícená mohutná silueta v rezavé zbroji se zvonky vpletenými v plátu, tvář ve stínu, bez krve. Slabé červené žhnutí zdola, studené modré světlo na stěnách s ošlapaným reliéfem. Uhlík a zlaté odlesky zvonů. Centrální ořez na jámu. Štětcová D&D malba v duchu šepotícího sklepa.
```

---

### 6. The Bandit Camp

| Field | Detail |
|-------|--------|
| **CS name** | Tábor loupežníků |
| **Scene / mood** | Outdoor-underground drill yard — whetstones, laughter, captain training recruits. Threat of social/combat paths; ledger theft tension. |
| **Engine anchor** | *“Rough laughter and whetstones — a bandit captain drills recruits by firelight.”* — cookfire smoke; bounty notice for shrine goods. |
| **Composition** | **Semi-enclosed cavern camp:** **central cookfire** (left-mid) casting **orange core light**; **right:** **captain's tent** pole silhouette and **drill yard** stakes. **Foreground:** whetstone spark hint, stacked crates, **bounty parchment** shape on crate (no readable text). **Background:** hidden tent peaks in stone nook. |
| **Palette** | Fire core amber; smoke blue-grey; stone `#10141a`; steel glint on weapons; muted crimson cloth `#a8322a` on tent flap only. |
| **Key props / figures** | Cookfire, tent, training posts, whetstone, crate with notice silhouette, 2–3 recruit silhouettes drilling (optional, minimal). |
| **Suggested filename** | `frontend/public/locations/bandit-camp.webp` |

**Image prompt (EN)**:

```text
Painted dark fantasy bandit camp in underground cavern 16:9, no text. Cookfire casting warm amber light on stone drill yard, captain's tent silhouette to the right with crossed spear poles, stacked crates in foreground with unreadable bounty parchment scrap. Whetstone spark, distant tent shapes in cave recess. Charcoal stone, smoke haze, steel weapon glints, soft vignette. No readable writing. Center-weighted fire and tent for mobile crop. Painterly D&D camp mood, consistent with whispering cellar dungeon art style.
```

**Image prompt (CS)**:

```text
Malovaná dark fantasy tábor loupežníků v jeskyni 16:9, bez textu. Ohniště s teplým jantarovým světlem na kamenném cvičišti, vpravo silueta velitelova stanu, v popředí bedny s nečitelným papírem odměny. Jiskra z brousku, stany v koutě jeskyně. Uhlíkový kámen, kouř, lesk zbraní, vinětace. Bez čitelného textu. Centrální ohnisko oheň/stan pro mobil. Štětcová D&D malba jako šepotící sklep.
```

---

### 7. The Forgotten Crypt

| Field | Detail |
|-------|--------|
| **CS name** | Zapomenutá krypta |
| **Scene / mood** | Burial rite gone wrong — collapsed biers, cracked skulls, clawed sarcophagus. Optional path echo relic beat; somber horror, not jump-scare gore. |
| **Engine anchor** | *“Collapsed biers and cracked skulls remember a burial rite gone wrong.”* — claw marks from inside nameless sarcophagus. |
| **Composition** | **Low crypt chamber:** **center-right** tilted **sarcophagus lid** with **claw scratches from inside** as focal horror. **Left:** **collapsed bier** and **scattered skull** (stylized, not hyper-gore). **Background:** niches with bone dust swirl in draft. **Lighting:** single cold side light, no warm torch (contrast to shrine). |
| **Palette** | Bone ivory muted; stone `#1a212b`; sickly green draft `#3d5a4a` at 20%; deep shadow `#07090c`. |
| **Key props / figures** | Sarcophagus with interior claw marks, collapsed bier, cracked skulls, bone dust swirl, empty niches. |
| **Suggested filename** | `frontend/public/locations/forgotten-crypt.webp` |

**Image prompt (EN)**:

```text
Painted dark fantasy burial crypt 16:9, no text. Collapsed stone bier and stylized cracked skulls left of center, hero focus on tilted sarcophagus lid with deep claw scratches from the inside. Bone dust swirling in cold side light, empty wall niches, damp stone floor. Muted bone ivory, charcoal stone, faint sickly green draft glow, heavy vignette. Restrained horror, no gore splatter. Mobile center on sarcophagus. Painterly D&D crypt, brush style like whispering cellar location plate.
```

**Image prompt (CS)**:

```text
Malovaná dark fantasy pohřební krypta 16:9, bez textu. Zřícené kamenné lůžko a stylizované prasklé lebky vlevo, hlavní ohnisko nakloněné víko sarkofágu s hlubokými škrábanci zevnitř. Vířící kostní prach ve studeném bočním světle, prázdné výklenky, vlhký kámen. Tlumená kostěná bílá, uhlíkový kámen, slabé nazelenalé světlo průvanu, silná vinětace. Bez krevních skvrn. Centrální sarkofág pro mobil. Štětcová D&D malba v duchu šepotícího sklepa.
```

---

### 8. The Underground River

| Field | Detail |
|-------|--------|
| **CS name** | Podzemní řeka |
| **Scene / mood** | Black current, echoing wet stone, broken ferry chain — Mara waterway arc, crossing tension. |
| **Engine anchor** | *“Black water whispers past echoing stone; the current tugs at your boots.”* — broken ferry chain dragged into dark; cold water trail. |
| **Composition** | **Wide river cavern:** **S-curve black water** across lower two-thirds. **Left bank foreground:** **rusted broken ferry chain** disappearing into water as hero prop. **Right far bank:** low tunnel mouth. **Ceiling:** distant stalactite silhouettes. **Figure:** none required (or tiny boot at edge only). |
| **Palette** | Water near-black with teal highlights `#4a7a9a`; wet stone specular; faint gold rust on chain `#c9a45c`; mist above water. |
| **Key props / figures** | Broken chain, swift dark current, mossy bank, tunnel mouth, boot scrape on stone (optional). |
| **Suggested filename** | `frontend/public/locations/underground-river.webp` |

**Image prompt (EN)**:

```text
Painted dark fantasy underground river cavern 16:9, no text. Wide black water river curving through echoing stone, strong current suggested by ripples. Foreground left: heavy rusted ferry chain broken and sinking into water as focal object. Mossy bank, distant tunnel mouth on far right, mist above water, teal reflections on wet stone. Charcoal shadows, antique gold rust on chain, soft vignette. No boats with text. Mobile crop on chain and river bend. Painterly D&D subterranean river, match whispering cellar plate style.
```

**Image prompt (CS)**:

```text
Malovaná dark fantasy podzemní řeka 16:9, bez textu. Široká černá řeka v křivce skrz ozvěnnou jeskyni, proud zvýrazněný vlnkami. V popředí vlevo: těžký rezavý přerušený řetěz trajektu zapadající do vody jako hlavní rekvizita. Mechový břeh, vzdálené ústí tunelu vpravo, mlha nad vodou, modrozelené odlesky na mokrém kameni. Uhlíkové stíny, zlatý rez na řetězu, vinětace. Bez textu na plavidlech. Ořez na řetěz a oblouk řeky. Štětcová D&D malba jako šepotící sklep.
```

---

## Asset acceptance checklist (for future replacements or variants)

1. Generate or commission using EN or CS prompt above; iterate against **`whispering-cellar.webp`** side-by-side.
2. Export WebP to suggested `frontend/public/locations/*.webp` path.
3. Save lossless source + row in `design/location-art/README.md`.
4. Wire `LOCATION_PLATES` + Vitest in `PlaySceneIllustration.test.ts`.
5. Capture Play composition screenshots (`docs/pr-screenshots/play-composition/`).

For future replacement art or variants, generate and judge one location at a time against the shipped scene and mobile crop.

import type { Locale } from '../i18n';
import { localizeCombatRangeDenialLine } from '../combat/combatRangeDenialJournal';
import chapterCatalog from '../../../localization/chapter_one_display.json';

type LocationEntry = string | { nom: string; gen?: string; loc?: string; acc?: string; ins?: string; dat?: string };

function locationNom(key: string): string {
  const entry = (chapterCatalog.locations as Record<string, LocationEntry>)[key];
  if (!entry) return key;
  return typeof entry === 'string' ? entry : entry.nom;
}

/** Canonical engine location id → Czech display label (UI only). Synced with localization/chapter_one_display.json */
export const LOCATION_CS: Record<string, string> = Object.fromEntries(
  Object.keys(chapterCatalog.locations).map(key => [key, locationNom(key)]),
);

const LOCATION_SHORT: Record<string, { en: string; cs: string }> = {
  'The Whispering Cellar': { en: 'Cellar', cs: 'Sklep' },
  'The Sunken Corridor': { en: 'Corridor', cs: 'Chodba' },
  'The Shrine of the Forgotten': { en: 'Shrine', cs: 'Svatyně' },
  'The Goblin Market': { en: 'Market', cs: 'Trh' },
  'The Bandit Camp': { en: 'Camp', cs: 'Tábor' },
  'The Vault of Echoes': { en: 'Vault', cs: 'Ozvěny' },
  'The Forgotten Crypt': { en: 'Crypt', cs: 'Krypta' },
  'The Underground River': { en: 'River', cs: 'Řeka' },
  "The Bell Warden's Pit": { en: 'Pit', cs: 'Jáma' },
  'The Moonbroken Landing': { en: 'Landing', cs: 'Přístaviště' },
  'The Soft Ledger Cut': { en: 'Ledger Cut', cs: 'Měkký výřez' },
  'The North Brass Yard': { en: 'Brass Yard', cs: 'Mosazný dvůr' },
  'The Broken Moon Wharf': { en: 'Broken Moon Wharf', cs: 'Molo zlomeného měsíce' },
};

/** Canonical engine creature id → Czech display label. Synced with localization/chapter_one_display.json */
export const CREATURE_CS: Record<string, string> = {
  ...(chapterCatalog.creatures as Record<string, string>),
};

// Match a complete creature name once. In particular, "orc" is not a part
// of "force", and the shorter Goblin alias must not retranslate "Gobliní".
const sceneNames = new Map(Object.entries(CREATURE_CS).map(([name, label]) => [name.toLowerCase(), label]));
for (const [location, label] of Object.entries(LOCATION_CS)) {
  sceneNames.set(location.toLowerCase(), label);
  sceneNames.set(location.replace(/^The /, '').toLowerCase(), label);
}
const sceneNamePattern = new RegExp(
  '(^|[^\\p{L}\\p{N}_])('
    + [...sceneNames.keys()].sort((a, b) => b.length - a.length)
      .map(name => name.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')).join('|')
    + ')(?![\\p{L}\\p{N}_])',
  'giu',
);

const ITEM_LABEL_CS: Record<string, string> = {
  shortsword: 'krátký meč',
  'shortsword +1': 'krátký meč +1',
  longsword: 'dlouhý meč',
  longbow: 'dlouhý luk',
  dagger: 'dýka',
  mace: 'palcát',
  rapier: 'rapír',
  'healing potion': 'léčivý lektvar',
  "traveler's clothes": 'cestovní oblečení',
  'leather armor': 'kožená zbroj',
  'shrine bell': 'chrámový zvon',
  'echo shard': 'střep ozvěny',
  shield: 'štít',
  'chain mail': 'kroužková zbroj',
  "artisan's tools": 'řemeslnické nářadí',
  'common clothes': 'obyčejné oblečení',
  'iron pot': 'železný hrnec',
  shovel: 'lopata',
  'pouch with 10 gp': 'měšec s 10 zl',
  ...(chapterCatalog.items as Record<string, string>),
};

const WEAPON_INSTRUMENTAL_CS: Record<string, string> = {
  shortsword: 'krátkým mečem',
  'shortsword +1': 'krátkým mečem +1',
  longsword: 'dlouhým mečem',
  longbow: 'dlouhým lukem',
  dagger: 'dýkou',
  mace: 'palcátem',
  rapier: 'rapírem',
};

function normalizeKey(value: string): string {
  return value.trim().toLowerCase();
}

export function displayLocation(canonical: string, locale: Locale): string {
  if (locale !== 'cs') return canonical;
  return LOCATION_CS[canonical] ?? canonical;
}

export function displayLocationShort(canonical: string, locale: Locale): string {
  const short = LOCATION_SHORT[canonical];
  if (short) return short[locale];
  const full = displayLocation(canonical, locale);
  if (locale !== 'cs') return full.replace(/^The /, '').replace(/'/g, '');
  return full;
}

export function displayArrivalBeat(beat: string, locale: Locale): string {
  if (locale !== 'cs' || !beat.trim()) return beat;
  const mapped = (chapterCatalog as { arrival_beats_cs?: Record<string, string> }).arrival_beats_cs?.[beat.trim()];
  return mapped ?? beat;
}

/** Localized label for the read-only, engine-authored choice summaries in scene context. */
export function displaySceneApproachesHeading(locale: Locale): string {
  return locale === 'cs' ? 'Možnosti postupu' : 'Ways forward';
}

export function displayCreature(name: string, locale: Locale): string {
  if (locale !== 'cs') return name;
  return CREATURE_CS[name] ?? CREATURE_CS[name.trim()] ?? name;
}

export function displayInventoryLabel(canonical: string, locale: Locale): string {
  if (locale !== 'cs') return canonical;
  const key = normalizeKey(canonical);
  return ITEM_LABEL_CS[key] ?? canonical;
}

const SPELL_CS: Record<string, string> = (chapterCatalog as { spells?: Record<string, string> }).spells ?? {};

export function displaySpell(name: string, locale: Locale): string {
  if (locale !== 'cs') return name;
  const trimmed = name.trim();
  return SPELL_CS[trimmed] ?? SPELL_CS[trimmed.replace(/\s+/g, ' ')] ?? trimmed;
}

/** Weapon label from resolution beats (may include “thrown …” or English item keys). */
export function displayWeaponLabel(weapon: string, locale: Locale): string {
  if (locale !== 'cs') return weapon;
  const trimmed = weapon.trim();
  if (/^your weapon$/i.test(trimmed)) return 'tvoje zbraň';
  const thrown = /^thrown\s+/i.test(trimmed);
  const core = thrown ? trimmed.replace(/^thrown\s+/i, '') : trimmed;
  const label = displayInventoryLabel(core, locale);
  if (thrown) return `hozená ${label}`;
  return label;
}

const ABILITY_ABBREV_CS: Record<string, string> = {
  strength: 'SIL',
  dexterity: 'OBR',
  constitution: 'ODL',
  intelligence: 'INT',
  wisdom: 'MDR',
  charisma: 'CHA',
};

export function displayAbilityAbbrev(ability: string | undefined, locale: Locale): string {
  if (!ability?.trim()) return '';
  if (locale !== 'cs') return ability;
  const key = ability.trim().toLowerCase();
  return ABILITY_ABBREV_CS[key] ?? ability;
}

function combatResultCs(result: string): string {
  const lower = result.toLowerCase();
  if (lower.includes('critical hit')) return 'kritický zásah';
  if (lower.includes('critical miss')) return 'kritické minutí';
  if (lower.includes('miss')) return 'minutí';
  if (lower.includes('hit')) return 'zásah';
  return result;
}

/** Exact engine event and discovery lines → Czech (presentation only; DB stays EN). */
const DISCOVERY_BODY_CS: Record<string, string> = {
  'You do not know Guidance — try crossing without the spell or use another approach.': 'Kouzlo Guidance neznáš — zkus přejít bez něj nebo zvol jiný postup.',
  'You do not know Guidance — force the chains without the spell or choose another approach.': 'Kouzlo Guidance neznáš — zkus vynutit řetězy bez něj nebo zvol jiný postup.',
  'Secure the ferry chain': 'Zajistit přívozní řetěz',
  'Secure the ferry chain with Guidance': 'Zajistit přívozní řetěz Vedením',
  'Carefully balance along the chain': 'Opatrně přejít po řetězu',
  'Balance the ferry chain with Guidance': 'Přejít přívozní řetěz Vedením',
  'Part the water with the Echo shard': 'Rozestoupit vodu střepem ozvěny',
  'Follow the waterway to the Underground River': 'Následovat tok vody do Podzemní řeky',
  'A failed Athletics attempt leaves the chain loose without damage. A balancing slip costs 1d6 damage.': 'Neúspěšný pokus Atletikou nechá řetěz volný, ale nezpůsobí zranění. Uklouznutí při balancování způsobí zranění za 1k6.',
  'Your last attempt left the chain loose; Mara will remember the setback. A balancing slip costs 1d6 damage.': 'Po posledním pokusu zůstal řetěz volný; Mara si nezdar zapamatuje. Uklouznutí při balancování způsobí zranění za 1k6.',
  'Athletics miss costs no HP; if unassisted, one retry with Guidance remains. Balance slip costs 1d6 HP.': 'Neúspěch Atletikou neubere životy; pokud neuspěješ bez Vedení, zbývá jeden pokus s Vedením. Uklouznutí při balancování způsobí zranění za 1k6.',
  'Athletics miss costs no HP; if unassisted, one retry with Guidance remains. Balance slip costs 1d6 HP. Echo shard: consumed if used.': 'Neúspěch Atletikou neubere životy; pokud neuspěješ bez Vedení, zbývá jeden pokus s Vedením. Uklouznutí při balancování způsobí zranění za 1k6. Použitý střep ozvěny se spotřebuje.',
  'Athletics miss with active Guidance costs no HP; this approach is spent. Balance slip costs 1d6 HP.': 'Neúspěch Atletikou s aktivním Vedením neubere životy; tento postup je vyčerpaný. Uklouznutí při balancování způsobí zranění za 1k6.',
  'Athletics miss with active Guidance costs no HP; this approach is spent. Balance slip costs 1d6 HP. Echo shard: consumed if used.': 'Neúspěch Atletikou s aktivním Vedením neubere životy; tento postup je vyčerpaný. Uklouznutí při balancování způsobí zranění za 1k6. Použitý střep ozvěny se spotřebuje.',
  'Athletics miss costs no HP; this approach is spent. Balance slip costs 1d6 HP.': 'Neúspěch Atletikou neubere životy a tento postup je vyčerpaný. Uklouznutí při balancování způsobí zranění za 1k6.',
  'Athletics miss costs no HP; this approach is spent. Balance slip costs 1d6 HP. Echo shard: consumed if used.': 'Neúspěch Atletikou neubere životy a tento postup je vyčerpaný. Uklouznutí při balancování způsobí zranění za 1k6. Použitý střep ozvěny se spotřebuje.',
  'Chain loose; one Guidance retry remains. Balance slip costs 1d6 HP.': 'Řetěz zůstává volný; zbývá jeden pokus s Vedením. Uklouznutí při balancování způsobí zranění za 1k6.',
  'Chain loose; one Guidance retry remains. Balance slip costs 1d6 HP. Echo shard: consumed if used.': 'Řetěz zůstává volný; zbývá jeden pokus s Vedením. Uklouznutí při balancování způsobí zranění za 1k6. Použitý střep ozvěny se spotřebuje.',
  'Chain loose; Athletics spent. Balance slip costs 1d6 HP.': 'Řetěz zůstává volný; Atletika už další pokus nemá. Uklouznutí při balancování způsobí zranění za 1k6.',
  'Chain loose; Athletics spent. Balance slip costs 1d6 HP. Echo shard: consumed if used.': 'Řetěz zůstává volný; Atletika už další pokus nemá. Uklouznutí při balancování způsobí zranění za 1k6. Použitý střep ozvěny se spotřebuje.',
  'The ferry chain is already secured to the stone.': 'Řetěz přívozu už je připevněný ke kameni.',
  'The crossing is already open; lashing the ferry again will not change it.': 'Přechod už je otevřený; další přivazování řetězu nic nezmění.',
  'You lash the chain to a cracked pillar. The current still whispers, but the ferry line holds.': 'Přivážeš řetěz k popraskanému sloupu. Proud dál ševelí, ale cesta přes vodu drží.',
  'The secured crossing opens a safer path toward the Forgotten Crypt — Mara will want to hear this.': 'Zajištěný přechod otevírá bezpečnější cestu do Zapomenuté krypty — Mara se o tom bude chtít dozvědět.',
  'Your knot slips in the wet dark. You pull back soaked and shaken — the chain is still loose in the current.': 'Uzel ti v mokré tmě povolí. Stáhneš se promočený a otřesený; řetěz zůstává v proudu volný.',
  'The chain is still loose. Adjust the knot and try again, or choose another way across — Mara will remember that the ferry fought you.': 'Řetěz zůstává volný. Uprav uzel a zkus to znovu, nebo zvol jinou cestu přes vodu — Mara si zapamatuje, že přívoz vzdoroval.',
  'Another unassisted Athletics attempt will not hold the chain. Use Guidance once, balance across at 1d6 risk, or use an Echo shard if you carry one.': 'Další pokus bez Vedení řetěz neudrží. Použij jednou Vedení, přejdi přes řetěz s rizikem zranění za 1k6, nebo použij střep ozvěny, pokud ho máš.',
  'The Athletics approach is spent. Balance across at 1d6 risk or use an Echo shard if you carry one.': 'Atletika už další pokus nemá. Přejdi po řetězu s rizikem zranění za 1k6, nebo použij střep ozvěny, pokud ho máš.',
  'The chain is still loose. One Athletics retry with Guidance remains; a miss spends that approach. Balance across at 1d6 risk or use an Echo shard if you carry one. Mara will remember the setback.': 'Řetěz zůstává volný. Zbývá jeden pokus Atletikou s Vedením; neúspěch tento postup vyčerpá. Přejít řetěz můžeš s rizikem zranění za 1k6, případně použij střep ozvěny, pokud ho máš. Mara si nezdar zapamatuje.',
  'The chain is still loose. This Athletics approach is spent. Balance across at 1d6 risk or use an Echo shard if you carry one. Mara will remember the setback.': 'Řetěz zůstává volný. Atletika už další pokus nemá. Přejít řetěz můžeš s rizikem zranění za 1k6, případně použij střep ozvěny, pokud ho máš. Mara si nezdar zapamatuje.',
  'Athletics check: a miss leaves the chain loose without damage; you may try again. Success secures a safer crossing.': 'Atletika: neúspěch nechá řetěz volný, ale nezpůsobí zranění; můžeš to zkusit znovu. Úspěch zajistí bezpečnější přechod.',
  'Guidance adds 1d4 to Athletics and requires concentration; a miss leaves the chain loose without damage, success secures a safer crossing.': 'Vedení přidá k Atletice 1k4 a vyžaduje soustředění; neúspěch nechá řetěz volný bez zranění, úspěch zajistí bezpečnější přechod.',
  'An unassisted miss costs no HP; one retry with Guidance remains. A guided miss spends Athletics.': 'Neúspěch bez Vedení tě nezraní; zbývá jeden pokus s Vedením. Neúspěch s Vedením Atletiku vyčerpá.',
  'A miss with active Guidance costs no HP; this Athletics attempt is spent.': 'Neúspěch s aktivním Vedením tě nezraní; tento pokus Atletikou je vyčerpaný.',
  'A miss loosens the knot without HP loss; this Athletics attempt is spent.': 'Neúspěch povolí uzel, ale nevezme životy; tento pokus Atletikou je vyčerpaný.',
  'One retry with Guidance remains (+1d4; concentration). A miss spends Athletics.': 'Zbývá jeden pokus s Vedením (+1k4; soustředění). Neúspěch Atletiku vyčerpá.',
  'Guidance adds 1d4 and uses concentration. A miss spends Athletics.': 'Vedení přidá 1k4 a vyžaduje soustředění. Neúspěch Atletiku vyčerpá.',
  'Acrobatics check crosses without securing the chain; a slip deals 1d6 damage. You can try again or choose another way.': 'Akrobacií přejdeš bez zajištění řetězu; uklouznutí způsobí zranění za 1k6. Můžeš to zkusit znovu nebo zvolit jinou cestu.',
  'Guidance adds 1d4 to Acrobatics and requires concentration; a slip still deals 1d6 damage.': 'Vedení přidá k Akrobacii 1k4 a vyžaduje soustředění; uklouznutí přesto způsobí zranění za 1k6.',
  'No check is needed; the Echo shard is consumed to open the crossing.': 'Není třeba házet; střep ozvěny se spotřebuje a otevře přechod.',
  'You already balanced across the ferry chain — the crypt route is open to you.': 'Po řetězu už jsi přešel — cesta do krypty je otevřená.',
  'The crossing is already yours; another balance attempt will not change it.': 'Přechod už máš za sebou; další pokus o přechod nic nezmění.',
  'You edge along the slick links and reach the far stones without lashing the ferry down.': 'Opatrně přejdeš po kluzkých článcích a dostaneš se na protější břeh, aniž bys řetěz zajišťoval.',
  'The crypt side is reachable — Mara will recognize a careful crossing when she sees you dry.': 'Cesta ke kryptě je volná — Mara pozná, že ses dostal na druhý břeh bezpečně.',
  'You haul yourself back to the near bank. You can try the balance again, secure the chain with Athletics, or find another way.': 'Vytáhneš se zpět na bližší břeh. Můžeš přechod zkusit znovu, zajistit řetěz Atletikou, nebo najít jinou cestu.',
  'You haul yourself back to the near bank. You can retry the balance (each slip deals 1d6 damage) or secure the chain with Athletics.': 'Vytáhneš se zpět na bližší břeh. Můžeš přechod zkusit znovu (každé uklouznutí způsobí zranění za 1k6) nebo zajistit řetěz Atletikou.',
  'You haul yourself back to the near bank. Retry the balance (each slip deals 1d6 damage) or use your one Guidance retry.': 'Vytáhneš se zpět na bližší břeh. Zkus znovu balancovat (každé uklouznutí způsobí zranění za 1k6), nebo jednou použij Vedení.',
  'You haul yourself back to the near bank. Retry the balance (each slip deals 1d6 damage) or spend an Echo shard.': 'Vytáhneš se zpět na bližší břeh. Zkus znovu balancovat (každé uklouznutí způsobí zranění za 1k6), nebo spotřebuj střep ozvěny.',
  'You haul yourself back to the near bank. You can retry the balance; each slip deals 1d6 damage.': 'Vytáhneš se zpět na bližší břeh. Můžeš zkusit přechod znovu; každé uklouznutí způsobí zranění za 1k6.',
  "The shard's resonance already parted this stretch — the insight is spent.": 'Ozvěna střepu už tuto část řeky rozestoupila — jeho síla je vyčerpaná.',
  'The crossing is already open; the echo shard is not needed here.': 'Přechod už je otevřený; střep ozvěny tu nepotřebuješ.',
  'You need an Echo shard in your pack to resonate with the black water.': 'K rezonanci s černou vodou potřebuješ v batohu střep ozvěny.',
  'You press the Echo shard to the ferry links. The water shudders aside in a brief corridor of silence.': 'Přitiskneš střep ozvěny k řetězu přívozu. Voda se zachvěje a na okamžik ustoupí, až vznikne tichá cesta.',
  "The Echo shard crumbles to dust — spent on the crossing rather than the vault's bells.": 'Střep ozvěny se rozpadne na prach — spotřeboval jsi ho na přechod místo na zvony v kryptě.',
  'The crypt side stands clear. Mara will hear how you parted the current.': 'Cesta ke kryptě je volná. Mara se dozví, jak jsi rozestoupil proud.',
  "The ferry chain you secured strains against the current. Water breaks against the anchor stone, but the way across holds.":
    "Řetěz přívozu, který jsi zajistil, se napíná v proudu. Voda se tříští o kotevní kámen, ale cesta na druhý břeh drží.",
  "Water beads on the slick stones where you found your footing. You recognize the narrow way across to the crypt.":
    "Na kluzkých kamenech, kde jsi našel pevnou půdu pod nohama, se třpytí kapky vody. Poznáváš úzkou cestu ke kryptě.",
  "Pale traces of the Echo shard mark the crossing you opened. The black current murmurs beside the path to the crypt.":
    "Bledé stopy střepu ozvěny značí přechod, který jsi otevřel. Černý proud ševelí podél cesty ke kryptě.",
  "The current claws at the broken ferry chain. The stones are still slick where you slipped; the far bank remains out of reach.":
    "Proud lomcuje přetrženým řetězem přívozu. Kameny, na nichž jsi uklouzl, jsou stále kluzké; protější břeh zůstává nedosažitelný.",
  "The Bell Warden has fallen. Its bells are silent; no further battle preparation is needed.":
    "Strážce zvonu padl. Jeho zvony umlkly; další příprava na boj už není potřeba.",
  "The Bell Warden has fallen. The silent bells mark your victory.":
    "Strážce zvonu padl. Umlklé zvony připomínají tvé vítězství.",
  "The Bell Warden has fallen. The pit is quiet.":
    "Strážce zvonu padl. V jámě vládne ticho.",
  "You do not know Detect Magic. The wards remain untouched.":
    "Kouzlo Detekce magie neovládáš. Magické ochrany zůstávají nedotčené.",
  'Fresh tracks cross the dust and lead toward the sunken corridor.':
    'Čerstvé stopy kříží prach a vedou k potopené chodbě.',
  'Fresh tracks cross the wet stone toward the shrine light ahead.':
    'Čerstvé stopy křižují mokrý kámen ke světlu svatyně vpředu.',
  'Wet footprints lead toward a pale light beneath the shrine doors.':
    'Mokré otisky míří k bledému světlu pod dveřmi svatyně.',
  'Cookfire smoke hangs under the cave lip; a ledger scrap flutters by a crate.':
    'Kouř z ohniště visí pod okrajem jeskyně; u bedny vlaje útržek ledgeru.',
  'Hanging bells shiver above a cold spiral pit.':
    'Visící zvony se chvějí nad studenou spirálovou jámou.',
  'Black water still whispers past the stone, but the corridor feels like a road already walked — the shrine light ahead no longer holds the chapter\'s question.':
    'Černá voda stále šeptá kolem kamene, ale chodba už působí jako prošlá cesta — světlo svatyně vpředu už nedrží otázku kapitoly.',
  'Wet stone remembers hurried boots. The shrine light ahead waits for brass that already changed hands.':
    'Mokrý kámen pamatuje spěšné boty. Světlo svatyně vpředu čeká na mosaz, která už změnila majitele.',
  'Fresh draft from the cellar panel cools the flooded passage; wet footprints still trail toward the shrine light ahead.':
    'Čerstvý průvan z panelu sklepa chladí zaplavenou chodbu; mokré stopy stále vedou ke světlu svatyně vpředu.',
  'Hanging bells hang quieter now. The spiral pit remembers the Warden\'s fall, and every echo comes back thinner.':
    'Visící zvony teď zní tišeji. Spirálová jáma pamatuje pád Strážce a každá ozvěna se vrací tenčí.',
  'Broken bells hang from rusted chains. Empty shackles mark where the captive scribe slipped free — the pit rim still waits below.':
    'Rozbité zvony visí na zrezivělých řetězech. Prázdná pouta značí, kde písař unikl — okraj jámy stále čeká dole.',
  'Broken bells hang from rusted chains. A distant scrape answers from the prisoner you left — the Warden\'s pit still waits below.':
    'Rozbité zvony visí na zrezivělých řetězech. Vzdálené škrábání odpovídá z vězně, kterého jsi nechal — jáma Strážce stále čeká dole.',
  'Damp stone amplifies every footstep; the unlocked descent hums like a held breath.':
    'Vlhký kámen zesiluje každý krok; odemčený sestup hučí jako zadržený dech.',
  'Collapsed biers and cracked skulls keep their quiet. The burial rite\'s wrongness feels finished — only dust answers now.':
    'Zřícené márnice a popraskané lebky drží ticho. Křivda pohřebního rituálu působí uzavřeně — teď odpovídá jen prach.',
  'Collapsed biers lean toward the vault route. Cold draft from the unlocked echo chamber stirs bone dust across the floor.':
    'Zřícené márnice se naklánějí k cestě do komnaty. Studený průvan z odemčené ozvěnové síně víří kostní prach po podlaze.',
  'Black water still tugs at your boots, but the current no longer pulls toward an unanswered shrine theft.':
    'Černá voda ti stále tahá za boty, ale proud už netáhne k nezodpovězené krádeži zvonu.',
  'The underground current slides past mossy stone — the shrine bell\'s trail has already left this waterway behind.':
    'Podzemní proud klouže kolem mechovitého kamene — stopa chrámového zvonu už tuhle vodní cestu opustila.',
  'Black water whispers past echoing stone; the current tugs at your boots.':
    'Černá voda šeptá kolem ozvěnovitého kamene; proud ti tahá za boty.',
  'Collapsed biers and cracked skulls remember a burial rite gone wrong.':
    'Zřícené márnice a popraskané lebky pamatují pohřební rituál, který se zvrtl.',
  'Chalk scrapes mark a frantic route down the pit rim — the freed vault scribe passed this way.':
    'Škrábance křídou značí zběsilou cestu po okraji jámy — tudy prošel osvobozený písař z komnaty.',
  'Chalk scrapes mark a frantic route down the pit rim — the freed vault scribe passed this way. Below, the Bell Warden stirs, bells rattling as if searching for a voice that already escaped.':
    'Škrábance křídou značí zběsilou cestu po okraji jámy — tudy prošel osvobozený písař z komnaty. Dole se hýbe Strážce zvonu a zvony řinčí, jako by hledaly hlas, který už unikl.',
  'A second set of chains scrapes somewhere above the pit — the vault prisoner you left behind still answers when the Bell Warden\'s bells toll. The Warden itself stirs in the ring of scorched stone.':
    'Druhá sada řetězů skřípe někde nad jámou — vězeň z komnaty, kterého jsi nechal, stále odpovídá, když Strážce zvoní. Sám Strážce se hýbe v kruhu vypáleného kamene.',
  'The pit is quiet. Shackled bells hang still where the Bell Warden fell.':
    'Jáma je tichá. Spoutané zvony visí nehybně tam, kde padl Strážce zvonu.',
  'Boot prints cross the shrine dust and continue toward a crowded bazaar.':
    'Otisky bot procházejí prachem svatyně a míří k rušnému tržišti.',
  "A trail of copper scales vanishes behind the market's shuttered stalls.":
    'Stopy měděných šupin mizí za zataženými stánky trhu.',
  'Bell scratches mark a spiral path deeper into the vault.':
    'Škrábance od zvonů vyznačují spirálovitou cestu hlouběji do komnaty.',
  'The pit floor is scorched in a ring around a shattered brazier.':
    'Dno jámy je vypálené kruhem kolem rozbitého ohniště.',
  'Bone dust swirls in a draft from deeper niches.':
    'Kostní prach se víří v průvanu z hlubších výklenků.',
  'Cookfire smoke stains the tree line above hidden tents.':
    'Kouř z ohniště kazí obzor nad skrytými stany.',
  'Cold water trails toward a tunnel mouth slick with moss.':
    'Studená voda stéká k ústí chodby pokryté mechem.',
  "Scratches around a stone panel mark the cellar's hidden passage.":
    'Škrábance kolem kamenného panelu označují skrytý průchod sklepa.',
  'A brass token stamped with a broken moon lies in the silt.':
    'V bahně leží mosazná žetona s otiskem rozbitého měsíce.',
  'An offering bowl hides a map fragment marked with a green hand.':
    'Obětní mísa skrývá fragment mapy označený zelenou rukou.',
  'Nib, a goblin trader, claims the stolen shrine bell changed hands at this market.':
    'Gobliní kupec Nib tvrdí, že ukradený chrámový zvon se na tomto trhu prodal dál.',
  "A rusted key ring holds a shrine tag that reads 'return what was stolen'.":
    'Rezavý svazek klíčů nese štítek chrámu: „Vrať, co bylo ukradeno.“',
  "Carved into the wall: 'The Warden keeps tolls even in death.'":
    'Vyryto ve zdi: „Strážce vybírá mýto i po smrti.“',
  'A nameless sarcophagus lid bears claw marks from the inside.':
    'Víko bezejmenného sarkofágu nese stopy drápů zevnitř.',
  'A bounty notice lists stolen shrine goods headed for the market.':
    'Odměna na plakátu uvádí ukradené chrámové věci mířící na trh.',
  'A ferry chain hangs broken; something dragged it into the dark.':
    'Zdvižný řetěz je přetržený; něco ho táhlo do tmy.',
  'Danger follows the waterway.': 'Nebezpečí sleduje tok vody.',
  'Something heavy sloshes against the stones downstream.':
    'Něco těžkého šplouchá o kameny po proudu.',
  "Nib's stall smells of tarnished brass — gossip says a shrine bell changed hands here.":
    'Nibův stánek páchl po matné mosazi — povídá se, že tu změnil majitele chrámový zvon.',
  'Behind a cracked sarcophagus you find an echo shard and 15 gold from a forgotten burial.':
    'Za prasklým sarkofágem najdeš střep ozvěny a 15 zlatých z dávno zapomenutého pohřbu.',
  'You gain 10 XP for uncovering the relic.':
    'Získáváš 10 XP za nalezení relikvie.',
  'You gain 50 XP for uncovering the vault route.':
    'Získáváš 50 XP za odhalení cesty do krypta.',
  "You gain 85 XP for surviving the vault's first descent.":
    'Získáváš 85 XP za přežití prvního sestupu do krypta.',
};

const BELL_WARDEN_LEVEL_BLOCK =
  /^(.+) is beyond your current experience \(you are level (\d+); reach at least level (\d+) by winning fights and exploring before you attack\)\.?$/i;

const MECHANIC_PATTERNS_CS: Array<[RegExp, string | ((...args: string[]) => string)]> = [
  [
    /^(Persuasion|Deception|Intimidation) check: (\d+) vs DC (\d+) [-—] (success|failure)\.(.*)$/i,
    (skill, total, dc, outcome, detail) => {
      const skillName = {
        persuasion: 'Přesvědčování',
        deception: 'Klamání',
        intimidation: 'Zastrašování',
      }[skill.toLowerCase()] ?? skill;
      const verdict = outcome.toLowerCase() === 'success' ? 'úspěch' : 'neúspěch';
      const localizedDetail = detail
        .replace(/Halfling Lucky: 1 → (\d+)\./gi, 'Šťastný půlčík: 1 → $1.')
        .replace(/Guidance \+(\d+) \(the spell ends\)\./gi, 'Vedení +$1 (kouzlo končí).');
      return `Test ${skillName}: ${total} proti ST ${dc} — ${verdict}.${localizedDetail}`;
    },
  ],
  [
    /^Choose how to approach Nib: (.+)\. A failed approach is spent; a bluff or threat ends any later ledger bargain\.$/i,
    (approaches) => {
      const localized = approaches
        .replace(/\breason\b/gi, 'přesvědčit')
        .replace(/\bbluff\b/gi, 'blafovat')
        .replace(/\bthreaten\b/gi, 'zastrašit')
        .replace(/\bshow proof\b/gi, 'předložit důkaz');
      return `Zvol přístup k Nibovi: ${localized}. Neúspěšný přístup se vyčerpá; blafování nebo hrozba zruší možnost pozdější dohody o účetní knize.`;
    },
  ],
  [
    /^That approach is spent\. Survey the cellar to learn how the tracks open the panel without a roll\.$/i,
    'Tento postup je vyčerpaný. Prozkoumej sklep a zjisti, jak desku otevřít podle stop bez hodu.',
  ],
  [
    /^That approach is spent\. Use the cellar tracks to open the panel without another roll\.$/i,
    'Tento postup je vyčerpaný. Použij stopy ve sklepě a otevři desku bez dalšího hodu.',
  ],
  [
    /^The panel does not budge; the stone remains sealed\. That approach is spent\.$/i,
    'Deska se ani nehne a kámen zůstává uzavřený. Tento postup je vyčerpaný.',
  ],
  [
    /^The pins slip back into place — the panel remains closed\. That approach is spent\.$/i,
    'Kolíky zapadnou zpět a deska zůstává zavřená. Tento postup je vyčerpaný.',
  ],
  [
    /^LEVEL UP! You are now level (\d+)\. Your maximum and current HP increase by (\d+)\.$/i,
    (level, hp) => `POSTUP! Nyní jsi na ${level}. úrovni. Maximum i aktuální životy se zvýšily o ${hp}.`,
  ],
  [
    /^New class features: Ability Score Improvement \(choose \+2 or \+1\/\+1\)\.$/i,
    'Nová schopnost: můžeš rozdělit 2 body vlastností (+2 k jedné, nebo +1 ke dvěma).',
  ],
  [
    /^You travel to (.+)\.$/i,
    (place) => `Cestuješ do místa ${displayLocation(place, 'cs')}.`,
  ],
  [
    /^Strength Drain: your Strength drops by (\d+) \(now (\d+)\)\.$/i,
    (loss, now) => `Vysátí Síly: Síla klesá o ${loss} (teď ${now}).`,
  ],
  [
    /^Your Strength is gone — the shadow's touch kills you\.$/i,
    'Síla je pryč — dotek stínu tě zabíjí.',
  ],
  [
    /^Your (strength|dexterity|constitution|intelligence|wisdom|charisma) returns to (\d+)\.$/i,
    (ability, score) => {
      const labels: Record<string, string> = {
        strength: 'Síla',
        dexterity: 'Obratnost',
        constitution: 'Odolnost',
        intelligence: 'Inteligence',
        wisdom: 'Moudrost',
        charisma: 'Charisma',
      };
      return `Tvoje ${labels[ability.toLowerCase()] ?? ability} se vrací na ${score}.`;
    },
  ],
  [
    /^Caldus notices the magic weapon still resting on your (.+)\.$/i,
    (weapon) =>
      `Caldus si všímá magické zbraně, kterou stále neseš: ${displayInventoryLabel(weapon, 'cs')}.`,
  ],
  [
    /^Caldus notices the enchantment still resting on your (.+)\.$/i,
    (weapon) =>
      `Caldus si všímá očarování, které stále neseš: ${displayInventoryLabel(weapon, 'cs')}.`,
  ],
  [
    /^Caldus notices the weapon you crafted still at your side, your (.+)\.$/i,
    (weapon) =>
      `Caldus si všímá zbraně, kterou jsi vyrobil a stále neseš: ${displayInventoryLabel(weapon, 'cs')}.`,
  ],
  [
    /^Nib's eyes stick on the magic weapon still resting on your (.+)\.$/i,
    (weapon) =>
      `Nibovi utkví pohled na magické zbrani, kterou stále neseš: ${displayInventoryLabel(weapon, 'cs')}.`,
  ],
  [
    /^Nib's eyes stick on the enchantment still resting on your (.+)\.$/i,
    (weapon) =>
      `Nibovi utkví pohled na očarování, které stále neseš: ${displayInventoryLabel(weapon, 'cs')}.`,
  ],
  [
    /^Nib's eyes stick on the weapon you crafted still at your side, your (.+)\.$/i,
    (weapon) =>
      `Nibovi utkví pohled na zbrani, kterou jsi vyrobil a stále neseš: ${displayInventoryLabel(weapon, 'cs')}.`,
  ],
  [
    /^On the vault's first descent, the magic weapon still resting on your (.+) catches the bell-light\.$/i,
    (weapon) =>
      `Při prvním sestupu do krypty chytá světlo zvonů magická zbraň, kterou stále neseš: ${displayInventoryLabel(weapon, 'cs')}.`,
  ],
  [
    /^On the vault's first descent, the enchantment still resting on your (.+) catches the bell-light\.$/i,
    (weapon) =>
      `Při prvním sestupu do krypty chytá světlo zvonů očarování, které stále neseš: ${displayInventoryLabel(weapon, 'cs')}.`,
  ],
  [
    /^On the vault's first descent, the weapon you crafted still at your side, your (.+), catches the bell-light\.$/i,
    (weapon) =>
      `Při prvním sestupu do krypty chytá světlo zvonů zbraň, kterou jsi vyrobil a stále neseš: ${displayInventoryLabel(weapon, 'cs')}.`,
  ],
  [
    /^The magic weapon still resting on your (.+) is still in your hand beside the captive\.$/i,
    (weapon) =>
      `Magická zbraň, kterou stále neseš, je pořád v ruce vedle vězně: ${displayInventoryLabel(weapon, 'cs')}.`,
  ],
  [
    /^The enchantment still resting on your (.+) is still in your hand beside the captive\.$/i,
    (weapon) =>
      `Očarování, které stále neseš, je pořád v ruce vedle vězně: ${displayInventoryLabel(weapon, 'cs')}.`,
  ],
  [
    /^The weapon you crafted still at your side, your (.+), is still in your hand beside the captive\.$/i,
    (weapon) =>
      `Zbraň, kterou jsi vyrobil a stále neseš, je pořád v ruce vedle vězně: ${displayInventoryLabel(weapon, 'cs')}.`,
  ],
  [
    /^On this survey, the magic weapon still resting on your (.+) is still at your side\.$/i,
    (weapon) =>
      `Při tomhle průzkumu je magická zbraň, kterou stále neseš, pořád po tvém boku: ${displayInventoryLabel(weapon, 'cs')}.`,
  ],
  [
    /^On this survey, the enchantment still resting on your (.+) is still at your side\.$/i,
    (weapon) =>
      `Při tomhle průzkumu je očarování, které stále neseš, pořád po tvém boku: ${displayInventoryLabel(weapon, 'cs')}.`,
  ],
  [
    /^On this survey, the weapon you crafted still at your side, your (.+), is still with you\.$/i,
    (weapon) =>
      `Při tomhle průzkumu je zbraň, kterou jsi vyrobil a stále neseš, pořád s tebou: ${displayInventoryLabel(weapon, 'cs')}.`,
  ],
  [
    /^On the pit's rim, the magic weapon still resting on your (.+) is still at your side\.$/i,
    (weapon) =>
      `Na okraji jámy je magická zbraň, kterou stále neseš, pořád po tvém boku: ${displayInventoryLabel(weapon, 'cs')}.`,
  ],
  [
    /^On the pit's rim, the enchantment still resting on your (.+) is still at your side\.$/i,
    (weapon) =>
      `Na okraji jámy je očarování, které stále neseš, pořád po tvém boku: ${displayInventoryLabel(weapon, 'cs')}.`,
  ],
  [
    /^On the pit's rim, the weapon you crafted still at your side, your (.+), is still with you\.$/i,
    (weapon) =>
      `Na okraji jámy je zbraň, kterou jsi vyrobil a stále neseš, pořád s tebou: ${displayInventoryLabel(weapon, 'cs')}.`,
  ],
  [
    BELL_WARDEN_LEVEL_BLOCK,
    (_name, current, needed) =>
      `${displayCreature('Bell Warden', 'cs')} je na tvoji současnou zkušenost příliš nebezpečný (jsi úroveň ${current}; dosáhni alespoň úrovně ${needed} vítěznými souboji a průzkumem, než zaútočíš).`,
  ],
  [
    /^The Bell Warden waits in the Bell Warden's Pit\. Travel to the pit before you challenge it\.$/,
    () =>
      `${displayCreature('Bell Warden', 'cs')} čeká v Jámě strážce zvonu. Nejdřív tam dojdi přes mapu, až ho budeš chtít vyzvat.`,
  ],
  [
    /^The Bell Warden's Pit is sealed until you unlock the Vault route with Caldus\.$/,
    () => 'Jáma strážce zvonu je zamčená, dokud u Calduse neodemkneš cestu do Komnaty ozvěn.',
  ],
  [
    /^That route is not open\. Nearby destinations:\s*(.+)\.?$/i,
    (destinations) => `Tahle cesta není otevřená. Blízké cíle: ${destinations}.`,
  ],
  [
    /^No one here answers to that\. Name an NPC \(Caldus, Nib\) or use a suggested conversation chip\.?$/i,
    'Nikdo tady na to neodpoví. Pojmenuj NPC (Caldus, Nib) nebo použij nabízený čip rozhovoru.',
  ],
  [
    /^That quest step cannot be resolved here\.?$/i,
    'Tento krok úkolu tady nejde vyřešit.',
  ],
  [
    /^Nib keeps his distance\. The shrine bell affair is closed\.(.*)$/i,
    (_rest) => `Nib si drží odstup. Záležitost s chrámovým zvonem je uzavřená.${_rest || ''}`,
  ],
  [
    /^Caldus smiles quietly\. The vault route is open; the Bell Warden still waits in the pit\.$/i,
    'Caldus se tiše usměje. Cesta do krypta je otevřená; Strážce zvonu stále čeká v jámě.',
  ],
  [
    /^Caldus is ready to reveal the vault — ask him about the vault of echoes to hear the path\.$/i,
    'Caldus je připraven odhalit kryptu — zeptej se ho na Komnatu ozvěn, ať uslyšíš cestu.',
  ],
  [
    /^That action cannot be resolved here\. Try a clearer command or a UI chip\.?$/i,
    'Tuhle akci tady nejde provést. Zkus jasnější příkaz nebo čip v UI.',
  ],
  [
    /^No enemy is in front of you\. Explore the area or wait for a threat to appear\.?$/i,
    'Před tebou není nepřítel. Prozkoumej okolí, nebo počkej, až se objeví hrozba.',
  ],
  [
    /^Attack with (.+?): (\d+) \(d20\s*\+(\d+)\) vs AC (\d+) — (critical miss|miss|hit|critical hit)\.?$/i,
    (weapon, total, mod, ac, result) => {
      const wKey = normalizeKey(weapon);
      const instr = WEAPON_INSTRUMENTAL_CS[wKey] ?? displayInventoryLabel(weapon, 'cs');
      return `Útok ${instr}: ${total} (k20+${mod}) proti OZ ${ac} — ${combatResultCs(result)}.`;
    },
  ],
  [
    /^Attack with (.+?): (\d+) \(d20\s*\+(\d+)\) — (critical miss|miss|hit|critical hit)\.?$/i,
    (weapon, total, mod, result) => {
      const wKey = normalizeKey(weapon);
      const instr = WEAPON_INSTRUMENTAL_CS[wKey] ?? displayInventoryLabel(weapon, 'cs');
      return `Útok ${instr}: ${total} (k20+${mod}) — ${combatResultCs(result)}.`;
    },
  ],
  [/Exploration roll: (\d+) on a six-sided die\.(.*)/i, 'Průzkum: $1 na šestistranné kostce.$2'],
  [
    /^You explore the area but find no immediate threat\.?$/i,
    'Prohledáváš okolí, ale nezahlédneš bezprostřední hrozbu.',
  ],
  [/^You find nothing new here\.?$/i, 'Nenacházíš nic nového.'],
  [
    /^You already logged these tracks here; nothing new stands out\.?$/i,
    'Tyto stopy už znáš — nic nového tě neupoutá.',
  ],
  [
    /^You already logged these clue here; nothing new stands out\.?$/i,
    'Tuto stopu už máš zapsanou — nic nového tě neupoutá.',
  ],
  [
    /^You already logged these clues here; nothing new stands out\.?$/i,
    'Tyto stopy už znáš — nic nového tě neupoutá.',
  ],
  [
    /^You find (\d+) gold pieces tucked beneath loose stones \(a one-time find here\)\.?$/i,
    'Najdeš $1 zlatých pod volnými kameny (v této lokaci jen jednou).',
  ],
  [
    /^You pick over stones and debris, but this area has no loose coin left to find\.?$/i,
    'Prohledáváš kamení a sutiny, ale v této oblasti už nenajdeš volné mince.',
  ],
  [
    /^You take a moment to catch your breath\. No new threat appears\.?$/i,
    'Na chvíli zastavíš a oddychneš. Žádná nová hrozba se neobjeví.',
  ],
  [
    /^You pause to watch and listen\. Searching again so soon reveals nothing new\.?$/i,
    'Zastavíš se a nasloucháš. Hledat znovu tak brzy nic nového neodhalí.',
  ],
  [
    /^You broke away from the fight — surveying again so soon will not find a new threat\.?$/i,
    'Unikl jsi z boje — prohledávat znovu tak brzy žádnou novou hrozbu neodhalí.',
  ],
  [
    /^The fight just ended — surveying again so soon will not find a new threat\.?$/i,
    'Souboj právě skončil — prohledávat znovu tak brzy žádnou novou hrozbu neodhalí.',
  ],
  [
    /^Surveying again so soon will not check for a new threat\.?$/i,
    'Prohledávat znovu tak brzy neověří novou hrozbu.',
  ],
  [
    /^You are hurt — take a short rest here, or a long rest at the Cellar, shrine, or market\.?$/i,
    'Jsi zraněný — dopřej si zde krátký odpočinek, nebo dlouhý odpočinek ve sklepě, svatyni či na trhu.',
  ],
  [
    /^You are hurt — take a long rest here to recover fully\.?$/i,
    'Jsi zraněný — dopřej si zde dlouhý odpočinek a obnov se plně.',
  ],
  [
    /^You are hurt — retreat to the Cellar, shrine, or market for a long rest before pressing deeper\.?$/i,
    'Jsi zraněný — stáhni se do sklepa, svatyně nebo na trh na dlouhý odpočinek, než půjdeš hlouběji.',
  ],
  [
    /^You already took a short rest\. Take a long rest at the Cellar, shrine, or market before another short rest\.?$/i,
    'Už jsi měl krátký odpočinek. Dopřej si dlouhý odpočinek ve sklepě, svatyni či na trhu, než znovu krátce odpočineš.',
  ],
  [
    /^(.+) hits you for (\d+)\. Your HP: (\d+)\/(\d+)\.?$/i,
    (name, dmg, hp, max) => `${displayCreature(name, 'cs')} tě zasáhne za ${dmg}. Tvoje HP: ${hp}/${max}.`,
  ],
  [
    /^You take a long rest and recover (\d+) HP\.?$/i,
    'Dopřeješ si dlouhý odpočinek a obnovíš $1 HP.',
  ],
  [
    /^The creature has not attacked yet\. Choose your next action\.?$/i,
    'Tvor zatím neútočil. Zvol další akci.',
  ],
  [
    /^You cannot take a short rest while a fight is raging\.?$/i,
    'Během boje nelze krátký odpočinek.',
  ],
  [
    /^You already caught your breath recently\. Take a long rest in a safe camp to recover fully\.?$/i,
    'Nedávno jsi už oddychoval. Pro plné obnovení si dopřej dlouhý odpočinek v bezpečném táboře.',
  ],
  [
    /^You finish a short rest\. (.+)$/i,
    'Dokončíš krátký odpočinek. $1',
  ],
  [
    /^You are already at full health — a short rest changes nothing\.?$/i,
    'Máš plné zdraví — krátký odpočinek nic nezmění.',
  ],
  [
    /^You take a short rest and recover (\d+) HP\. Your HP: (\d+)\/(\d+)\.?$/i,
    'Krátký odpočinek: obnovíš $1 životů. Životy: $2/$3.',
  ],
  [
    /^Hit die: 1d(\d+) \+ Constitution\.?$/i,
    'Kostka životů: 1k$1 + Odolnost.',
  ],
  [
    /^You cannot rest while a fight is still raging\.?$/i,
    'Dokud zuří boj, nemůžeš odpočívat.',
  ],
  [
    /^You cannot take a long rest here — the ruins are too exposed\. Retreat to the Whispering Cellar, the shrine, or Nib's market\.?$/i,
    'Tady nelze dlouhý odpočinek — ruiny jsou příliš vystavené. Vrať se do Šeptajícího sklepa, ke svatyni nebo na Gobliní trh.',
  ],
  [
    /^You cannot take a long rest here — the ruins are too exposed\. Take a short rest if you still can, or retreat to the Whispering Cellar, the shrine, or Nib's market for a long rest\.?$/i,
    'Tady nelze dlouhý odpočinek — ruiny jsou příliš vystavené. Dopřej si krátký odpočinek, pokud ještě můžeš, nebo se vrať do Šeptajícího sklepa, ke svatyni či na Gobliní trh na dlouhý odpočinek.',
  ],
  [
    /^You are already at full health and all spell slots are restored\.?$/i,
    'Máš plné zdraví a všechny kouzelné sloty jsou obnovené.',
  ],
  [
    /^You take a long rest and recover (\d+) HP; all spell slots are restored\.?$/i,
    'Dlouhý odpočinek: obnovíš $1 životů; všechny kouzelné sloty jsou doplněné.',
  ],
  [
    /^You take a long rest and recover (\d+) HP\.?$/i,
    'Dlouhý odpočinek: obnovíš $1 životů.',
  ],
  [/Intelligence check: (\d+) vs DC (\d+) [-—] (success|failure)\.?/i, 'Test inteligence: $1 proti ST $2 — $3.'],
  [/Wisdom check: (\d+) vs DC (\d+) [-—] (success|failure)\.?/i, 'Test moudrosti: $1 proti ST $2 — $3.'],
  [/Charisma check: (\d+) vs DC (\d+) [-—] (success|failure)\.?/i, 'Test charismy: $1 proti ST $2 — $3.'],
  [/Strength check: (\d+) vs DC (\d+) [-—] (success|failure)\.?/i, 'Test síly: $1 proti ST $2 — $3.'],
  [/Dexterity check: (\d+) vs DC (\d+) [-—] (success|failure)\.?/i, 'Test obratnosti: $1 proti ST $2 — $3.'],
  [/Constitution check: (\d+) vs DC (\d+) [-—] (success|failure)\.?/i, 'Test výdrže: $1 proti ST $2 — $3.'],
  [
    /^(Athletics|Acrobatics) check (\d+) vs DC (\d+) [-—] (success|failure)\.(.*)$/i,
    (skill, total, dc, outcome, detail) => {
      const skillName = skill.toLowerCase() === 'athletics' ? 'Atletiky' : 'Akrobacie';
      const verdict = outcome.toLowerCase() === 'success' ? 'úspěch' : 'neúspěch';
      const localizedDetail = detail
        .replace(/Halfling Lucky: 1 → (\d+)\./gi, 'Šťastný půlčík: 1 → $1.')
        .replace(/Guidance \+(\d+) \(the spell ends\)\./gi, 'Vedení +$1 (kouzlo končí).')
        .replace(/hermit insight — the broken chain's telltale grip/gi, 'poustevnický vhled — bezpečný úchop zlomeného řetězu');
      return `Test ${skillName}: ${total} proti ST ${dc} — ${verdict}.${localizedDetail}`;
    },
  ],
  [
    /^You slip into the current and slam against the stones\. You take (\d+) damage\. Your HP: (\d+)\/(\d+)\.?$/i,
    (damage, hp, maxHp) => `Proud tě strhne a udeříš o kameny. Utrpíš ${damage} poškození. Životy: ${hp}/${maxHp}.`,
  ],
  [/Saving throw — (\w+)\. DC (\d+)/i, 'Záchranný hod — $1. ST $2.'],
  [/(.+) saving throw — (\w+)\. DC (\d+)/i, '$1 — záchranný hod na $2. ST $3.'],
  [
    /Roll (\d+)(?:\/(\d+) \((advantage|disadvantage)\))? ([+\-]?\d+) total save modifier = (\d+) — (success|failure)/i,
    (natural, second, mode, modifier, total, outcome) => {
      const dice = second
        ? `${natural}/${second} (${mode === 'advantage' ? 'výhoda' : 'nevýhoda'})`
        : natural;
      const verdict = outcome === 'success' ? 'úspěch' : 'neúspěch';
      return `Hod ${dice} ${modifier} celkový bonus záchrany = ${total} — ${verdict}`;
    },
  ],
  [/Roll (\d+) \+ (-?\d+) save = (\d+) — (success|failure)/i, 'Hod $1 + $2 = $3 — $4.'],
  [/You are paralyzed \(incapacitated\)\./i, 'Jsi paralyzovaný (neschopný jednat).'],
  [/The target loses focus — disadvantage on its next attack roll\./i,
    'Cíl ztrácí soustředění — nevýhoda na příští útok.'],
  [/Roll (\d+) \+ (-?\d+) ability(?: \+(\d+) proficiency)? = (\d+) — (success|failure)/i,
    'Hod $1 + $2 síla$3 = $4 — $5.'],
  [/Attack roll: (.*)/i, 'Útočný hod: $1'],
  [
    /^Damage (\d+)(?: \(([^)]+)\))?; (.+) has (\d+)\/(\d+) HP\.?$/i,
    (amount, dice, name, hp, maxHp) => {
      const foe = displayCreature(name, 'cs');
      const dicePart = dice
        ? ` (${dice.replace(/d/gi, 'k').replace(/modifier/gi, 'úprava')})`
        : '';
      return `Poškození ${amount}${dicePart}; ${foe} má ${hp}/${maxHp} životů.`;
    },
  ],
  [
    /^Damage (\d+)(?: \(([^)]+)\))? —(?: the )?(.+) has (\d+)(?:\/(\d+))? HP(?: left)?\.?$/i,
    (amount, dice, name, hp, maxHp) => {
      const foe = displayCreature(name, 'cs');
      const dicePart = dice
        ? ` (${dice.replace(/d/gi, 'k').replace(/modifier/gi, 'úprava')})`
        : '';
      const hpPart = maxHp ? `${hp}/${maxHp}` : hp;
      return `Poškození ${amount}${dicePart}; ${foe} má ${hpPart} životů.`;
    },
  ],
  [/^Damage (\d+)(.*)$/i, 'Poškození: $1$2'],
  [/^(.+) takes (\d+) damage\.?$/i, '$1 utrpí $2 poškození.'],
  [/^An enemy appears: (.+?)\.?$/i, 'Objevuje se nepřítel: $1.'],
  [/^Initiative: (.*)$/i, 'Iniciativa: $1'],
];

function localizeDiscoveryLine(line: string): string {
  const trimmed = line.trim();
  const match = /^New discovery:\s*(.+)$/i.exec(trimmed);
  if (!match) return trimmed;
  const body = match[1].trim();
  const cs = DISCOVERY_BODY_CS[body] ?? body;
  return `Nový nález: ${cs}`;
}

/**
 * Localize a single engine event line for journal/combat UI (facts unchanged in DB).
 */
export function presentEngineEventLine(line: string, locale: Locale): string {
  if (locale !== 'cs' || !line.trim()) return line;
  const trimmed = line.trim();
  if (/^New discovery:/i.test(trimmed)) return localizeDiscoveryLine(line);
  if (DISCOVERY_BODY_CS[trimmed]) return DISCOVERY_BODY_CS[trimmed];
  const knownNarration = presentKnownNarrationLine(trimmed, locale);
  if (knownNarration !== trimmed) return knownNarration;
  const arrival = displayArrivalBeat(trimmed, locale);
  if (arrival !== trimmed) return arrival;
  return localizeMechanicsLine(line, locale);
}

const CHAPTER_ONE_KNOWN_LINES_CS: Record<string, string> = {
  "The scribe's chalk tip has already been spent.": "Radu z písařových poznámek už jsi využil.",
  "Caldus taps the rhythm he already taught from the Warden's toll lore — you already used that coaching; it will not ease another save.": "Caldus vyťuká známý rytmus Strážcových zvonů. Jeho radu už jsi využil, další záchranný hod ti neusnadní.",
  "Level 3+ boss fight.": "Souboj se strážcem pro 3. a vyšší úroveň.",
  "Ready: ": "Připraveno — ",
  "Still optional before you strike: ": "Před útokem ještě můžeš využít — ",
  "Already resolved: ": "Už vyhodnoceno — ",
  "earlier Bell Chorus preparation": "dřívější příprava na Sbor zvonů",
  "Echo shard first-strike advantage": "výhoda při prvním úderu ze střepu ozvěny",
  "abandonment guilt tremor": "otřes způsobený výčitkami za opuštění vězně",
  "No active preparation remains — you can still fight.": "Žádná příprava už nepůsobí. Přesto můžeš bojovat.",
  "No special preparation recorded — you can still fight.": "Zatím nemáš zvláštní přípravu. Přesto můžeš bojovat.",
  "Bell Chorus DC 11 once": "jednorázová záchrana proti Sboru zvonů se SO 11",
  "Caldus ledger briefing": "Caldusova rada k účetní knize",
  "study scribe chalk for Chorus tip": "prostudovat písařovy poznámky ke Sboru zvonů",
  "Detect Magic on vault bells": "Odhalení magie na zvony v komnatě",
  "Echo shard on vault bells": "střep ozvěny na zvony v komnatě",
  "first-strike advantage": "výhoda při prvním úderu",
  "scribe freed (noisy — Warden keeps round-1 reaction)": "písař osvobozen hlučně, Strážce si v prvním kole ponechá reakci",
  "no Warden reaction in round 1": "Strážce nemá v prvním kole reakci",
  "vault hazards DC +2": "SO nebezpečí v komnatě zvýšené o 2",
  "She already watched you study the wet footprints toward the shrine doors — that trail still matters more than idle talk.":
    'Mara tě viděla zkoumat mokré stopy. Podle ní mají větší cenu než všechny pověsti. Vedou ke dveřím svatyně.',
  "She adds that bandits have been hauling fenced shrine goods through these tunnels.":
    'Bandité těmito chodbami pašují kradené zboží ze svatyně.',
  "She notes the old cellar passage is open again — the scratches by the panel were not rumor.":
    'Stará cesta ze sklepa je zase otevřená. Škrábance u panelu nelhaly.',
  "She caught Caldus's Bell Chorus tip on you — press into the Vault while that easier first Wisdom save still holds.":
    'Poznává rytmus, který tě naučil Caldus. Vydej se do Komnaty ozvěn, dokud ti při první záchraně na Moudrost proti Sboru zvonů může pomoct.',
  "She can feel the scribe's chalk rhythm on you — press the Pit while that easier first Bell Chorus Wisdom save (DC 11) still holds.":
    'Poznává rytmus z písařových značek. V Jámě ti usnadní první záchranný hod na Moudrost proti Sboru zvonů (SO 11).',
  "She saw the freed scribe's chalk marks — and she knows you already studied their Bell Chorus tip before the Pit.":
    'Mara si všimla značek osvobozeného písaře. Ví, že už znáš jeho radu, jak vzdorovat Sboru zvonů v Jámě.',
  "She saw chalk ruin where the noisy free smeared the scribe's notes — that Chorus tip is lost.":
    'Při hlučném osvobození se křídové poznámky rozmazaly. Písařovu radu o Sboru zvonů už nepřečteš.',
  "She saw a freed vault scribe dash past with chalk on their sleeves — and she heard the yank that freed them ring the vault. Follow the marks and study them before the Pit.":
    'Kolem proběhl osvobozený písař s rukávy od křídy. Rachot řetězu zněl celou komnatou. Než sestoupíš do Jámy, sleduj jeho značky a přečti si poznámky.',
  "She saw a freed vault scribe dash past her lantern with chalk still on their sleeves — follow those marks and study the notes if you want their Bell Chorus tip.":
    'Kolem lucerny proběhl osvobozený písař s křídou na rukávech. Jeho značky tě dovedou k radě, jak vzdorovat Sboru zvonů.',
  "She also heard Nib softens healing potions while word of that quiet free holds — take the shrine road to his stall if you need the mercy price.":
    'U Niba jsou díky tichému osvobození levnější léčivé lektvary. Ke stánku se dostaneš přes svatyni.',
  "She adds that Nib heard the vault ring — that noisy free buys no mercy price at his stall.":
    'Rámus v komnatě zaslechl i Nib. Za tak hlučné osvobození slevu nedá.',
  "She saw you study the answering scrapes — the prisoner you left still listens. Return to the Vault before the Pit, or face Nib's abandon heat at the Market.":
    'Viděla tě zkoumat škrábance. Opuštěný vězeň pořád naslouchá. Vrať se do komnaty před sestupem do Jámy, jinak si Nib na trhu připočte přirážku.',
  "She hears answering chain scrapes from the Vault when the bells stir — the prisoner you left still listens; study those scrapes if guilt will not wait.":
    'Když se zvony pohnou, z komnaty se ozve řetěz. Opuštěný vězeň pořád naslouchá. Prozkoumej škrábance.',
  "She warns Nib already charges heat for those answering chains — potions cost more at his stall until the chapter ends.":
    'Nib už o opuštěném vězni ví. Do konce kapitoly u něj za lektvary zaplatíš víc.',
  "She heard camp mercy and the green-hand slip pressed on Nib — both still cool the market.":
    'Na trhu se pořád mluví o tvém milosrdenství v táboře i o lístku se zelenou rukou. Obojí ti u Niba pomohlo.',
  "She heard you pulled a packing slip from Nib's fence board — take the shrine road and press it on him before that green-hand proof cools.":
    'Slyšela o dodacím listu zpoza prkna u Nibova stánku. Vydej se přes svatyni a ukaž mu značku zelené ruky, dokud má důkaz váhu.',
  "She heard you spared a wounded bandit — take the shrine road to Nib's stall and search the loose fence board he tipped before that mercy cools.":
    'Mara ví, že jsi ušetřil zraněného banditu. Přes svatyni se dostaneš k Nibovu stánku. Prohledej uvolněné prkno, o kterém ti bandita řekl.',
  "She heard Nib paid hush gold for a bloodstained IOU after you refused the wounded runner.":
    'Po tvém odmítnutí zraněného posla ti Nib za zakrvácený úpis zaplatil, abys mlčel. Zvěst už dorazila i k Maře.',
  "She heard you carry a bloodstained IOU from hard justice at camp — take the shrine road and press Nib for hush gold before he shrugs it off.":
    'Mara slyšela o zakrváceném úpisu z tábora. Vydej se přes svatyni a žádej po Nibovi peníze za mlčení, dokud máš příležitost.',
  "She heard you refused a wounded bandit — hard justice that still trails toward the market.":
    'Zpráva o tom, že jsi odmítl pomoc zraněnému banditovi, se šíří k trhu.',
  "She can feel a spent Echo tone on you — Vault bells already answered that shard; spend the flaw on your first strike against the Warden.":
    'Mara rozeznává dozvuk použitého střepu. Zvony odhalily slabinu Strážce. Využij ji při prvním úderu.',
  "She heard Caldus trusts the offering you left untouched — take the shrine road to Nib if you mean to collect pilgrim charity before that favor cools.":
    'Caldus ti důvěřuje, protože obětiny zůstaly nedotčené. Jdi přes svatyni za Nibem, dokud ti může vyplatit poutnický dar.',
  "She smells pilgrim-marked coin on you — the shrine road still leads to Nib if you mean to wash the heat before potions cost more.":
    'Mara pozná mince se značkou poutníků. Zajdi přes svatyni za Nibem a nech značky odstranit, než se ti prodraží lektvary.',
  "Mara's lantern dips toward the black water. She heard the ferry line hold — the Underground River crossing is yours to use toward the Forgotten Crypt.":
    'Mara skloní lucernu k černé vodě. Ví, že řetěz přívozu drží. Přes Podzemní řeku se teď dostaneš k Zapomenuté kryptě.',
  "She already sent word down the shrine road — Nib softens healing potions while that safer ferry route holds. Take the market road if you need the price.":
    'Po cestě přes svatyni už poslala zprávu. Dokud je přívoz bezpečný, Nib na trhu prodává léčivé lektvary levněji.',
  "Mara eyes the empty place at your belt where an Echo shard once hung. She knows you parted the river with that resonance — costly, but the crypt side is open.":
    'Mara se zadívá na prázdné místo po střepu ozvěny u tvého pasu. Ví, čím jsi rozdělil proud. Byla to vysoká cena, ale cesta ke kryptě je volná.',
  "Mara notes you are still mostly dry. She knows you balanced the ferry chain rather than lashing it — the crypt route is still open to you.":
    'Mara si všimne tvých skoro suchých šatů. Ví, že jsi přešel po řetězu bez uvázání přívozu. Cesta ke kryptě zůstává otevřená.',
  "Mara glances at your wet boots. She knows the ferry still fought you — try securing it, balancing the links, or another approach.":
    'Mara se podívá na tvé promočené boty. Přívoz ti dal zabrat. Můžeš ho zajistit, přebalancovat po řetězu nebo hledat jinou cestu.',
  "She also saw you mark the stalker's trail toward the shrine — that disturbance will not fool you twice.":
    'Viděla, jak sis označil stopu číhajícího tvora u cesty ke svatyni. Podruhé tě stejný pohyb vody neoklame.',
  "She can tell the flooded stalker rattled you once — stay sharp if something springs in this corridor.":
    'Mara pozná, že tě tvor ve vodě vylekal. Radí ti dávat pozor, kdyby v chodbě něco zaútočilo.',
  "Mara's lantern dips toward the black water. The Underground River crossing is already yours.":
    'Mara skloní lucernu k černé vodě. Cesta přes Podzemní řeku už je volná.',
  "Mara adjusts her lantern. She already warned you about the waterway.":
    'Mara pozvedne lucernu. Připomene ti své varování před nebezpečím ve vodě.',
  "Listen for the stalker in this corridor, or follow the current to the Underground River — secure the ferry, balance the chain, or spend an Echo shard if you carry one.":
    'Naslouchej, co v chodbě číhá, nebo jdi po proudu k Podzemní řece. Tam můžeš zajistit přívoz, přejít po řetězu nebo obětovat střep ozvěny, pokud ho máš.',
  "Caldus brightens when he sees the shrine bell in your possession. Return it to the altar when you are ready.":
    'Když Caldus zahlédne chrámový zvon, rozjasní se mu tvář. Až budeš chtít, vrať zvon na oltář.',
  "He adds quietly that the altar still feels lighter than it should.":
    'Tiše dodá, že oltář je pořád lehčí, než by měl být.',
  "He still watches the offering bowl when you turn to leave.":
    'Když odcházíš, pohledem se stále vrací k obětní misce.',
  "The shrine feels steadier for your earlier respect.":
    'Tvá dřívější úcta dodává svatyni klid.',
  "Caldus nods toward the Goblin Market. Nib traded in stolen bells.":
    'Caldus ukáže směrem ke Goblinímu trhu. Nib obchodoval s kradenými zvony.',
  "He knows you heard the market gossip — confront Nib with his blessing, not idle whispers.":
    'Ví, že jsi slyšel zvěsti z trhu. Za Nibem se vydej s Caldusovým pověřením, samotné řeči nestačí.',
  "He says little about the altar, but his disappointment shows.":
    'O oltáři toho moc neřekne. Zklamání ale neskrývá.',
  "He seems steadier knowing you left the pilgrims' offering.":
    'Uklidňuje ho, že zlato poutníků zůstalo na místě.',
  "Caldus pleads softly: the shrine bell was stolen. Ask him about the bell to accept the recovery quest.":
    'Caldus tě tiše prosí o pomoc. Někdo ukradl chrámový zvon. Zeptej se na něj, pokud se chceš pustit do pátrání.',
  "He warns that market rumors alone cannot replace the shrine's trust — ask him about the market brass rumor to sanction the recovery and cool Nib's heat.":
    'Samotné pověsti z trhu důvěru svatyně nenahradí. Zeptej se na mosaz z trhu. Caldus tě může pátráním pověřit a zmírnit Nibovo podezření.',
  "He seems to trust you a little more for leaving the pilgrims' gold.":
    'Zdá se, že ti důvěřuje o něco víc, protože jsi nesáhl na zlato poutníků.',
  "Mara lowers her voice: something tracks the flooded corridor. Follow the current into the Underground River if you mean to see what dragged the ferry chain.":
    'Mara ztiší hlas. V zatopené chodbě něco slídí. Jestli chceš zjistit, co trhlo řetězem přívozu, vydej se po proudu k Podzemní řece.',
  'Mara nods at the wet trail you already logged — it climbs under the shrine doors while the waterway still pulls toward the river.':
    'Mara přikývne nad mokrou stopou, kterou sis zaznamenal — stoupá pod dveře svatyně, zatímco proud dál táhne k řece.',
  'Mara answers the scrapes you logged — return to the Vault before the Pit, or face Nib\'s abandon heat while those chains still answer.':
    'Mara odpoví na zaznamenané škrábance — vrať se k trezoru dřív než do Jámy, nebo počítej s Nibovým příplatkem za opuštěného vězně, dokud řetězy stále odpovídají.',
  'Mara turns the broken-moon brass token in her palm — Goblin Market fence stamp. Press Nib with it before the mark cools.':
    'Mara obrací v dlani mosazný žeton s rozlomeným měsícem — značka překupníka z Gobliního trhu. Ukaž ho Nibovi, než stopa vychladne.',
  'Mara holds her lantern still. Listen to the answering scrapes before deciding what makes them.':
    'Mara znehybní lucernu. Nejdřív naslouchej odpovídajícímu škrábání, než se rozhodneš, co ho způsobuje.',
  'Mara points to the silt. Look for a brass token before asking me what its stamp means.':
    'Mara ukáže na bahno. Nejdřív najdi mosazný žeton, pak se mě zeptej, co znamená jeho značka.',
  'Mara lifts her lantern toward the wet footprints. Study them first; do not follow a trail you cannot read.':
    'Mara pozvedne lucernu k mokrým stopám. Nejdřív je prozkoumej. Nesleduj stopu, které nerozumíš.',
  'Mara lowers her voice. She fears whatever tracks the current — keep the lantern between you and the water.':
    'Mara ztiší hlas. Bojí se toho, co sleduje proud — drž lucernu mezi sebou a vodou.',
  'Persuasion vs DC 12; one attempt. Failure leaves the bell here, but proof and other approaches remain.':
    'Přesvědčování proti SO 12; jeden pokus. Při neúspěchu si Nib zvon nechá, ale můžeš zkusit důkaz nebo jiný přístup.',
  'Deception vs DC 12; one attempt. A failed bluff costs any later ledger bargain with Nib.':
    'Klamání proti SO 12; jeden pokus. Neúspěšný blaf zruší možnost pozdější dohody s Nibem o účetní knize.',
  'Intimidation vs DC 12; one attempt. The threat closes any later ledger bargain, even if Nib resists.':
    'Zastrašování proti SO 12; jeden pokus. Hrozbou přijdeš o pozdější dohodu s Nibem o účetní knize, i když jí odolá.',
  'No roll: Nib gives you the bell, but keeps the ledger Caldus could study for Bell Chorus preparation.':
    'Bez hodu: Nib ti dá zvon, ale nechá si účetní knihu, kterou by Caldus mohl prostudovat k přípravě na Sbor zvonů.',
  'Use the Bandit Camp bounty notice — Nib admits the shrine-goods fence route.':
    'Předlož plakát s odměnou z Tábora banditů — Nib přizná cestu, kterou putovalo ukradené zboží ze svatyně.',
  'Use the corridor broken-moon brass token — Nib admits the shrine-goods fence route.':
    'Předlož mosazný žeton s rozlomeným měsícem z chodby — Nib přizná cestu, kterou putovalo ukradené zboží ze svatyně.',
  'Use the shrine green hand fence brand — Nib admits the stolen-brass crate route.':
    'Předlož značku zelené ruky ze svatyně — Nib přizná cestu, kterou putovaly ukradené chrámové věci.',
  'Trade the Shrine goods ledger for the bell to skip a roll; Caldus then cannot study it to prepare for the Bell Chorus.':
    'Vyměň účetní knihu svatyně za zvon bez hodu; Caldus ji pak nebude moci prostudovat a připravit tě na Sbor zvonů.',
  'Nib accepts your honest appeal and slides the shrine bell across the counter.':
    'Nib uvěří tvé upřímné prosbě a posune chrámový zvon přes pult.',
  'Nib believes your story long enough to slide the shrine bell across the counter.':
    'Nib uvěří tvému příběhu natolik, aby posunul chrámový zvon přes pult.',
  'Nib flinches and slides the shrine bell across the counter; the threat ends any later ledger bargain with him.':
    'Nib sebou trhne a posune chrámový zvon přes pult; hrozba zrušila možnost pozdější dohody o účetní knize.',
  'Nib keeps the bell back, but a different appeal or proof may still change his mind.':
    'Nib si zvon nechá, ale jiná prosba nebo důkaz ho ještě mohou přesvědčit.',
  'Nib sees through the bluff. That approach is spent, and the lie will cost you any later ledger bargain.':
    'Nib prohlédne tvůj blaf. Tento přístup je vyčerpaný a lež zruší možnost pozdější dohody o účetní knize.',
  'Nib holds his ground. The threat is spent and closes any later ledger bargain, but proof can still force the truth.':
    'Nib neustoupí. Hrozba je vyčerpaná a zruší pozdější dohodu o účetní knize, ale pravdu může stále vynutit důkaz.',
  'The evidence settles the question without another risky appeal.':
    'Důkaz věc vyřeší bez dalšího nejistého přesvědčování.',
  'Nib keeps the Shrine goods ledger and gives you the shrine bell.':
    'Nib si nechá účetní knihu svatyně a dá ti chrámový zvon.',
  'The pages are gone — Caldus cannot study them to ease your first Wisdom save against the Bell Chorus.':
    'Stránky jsou pryč — Caldus je nemůže prostudovat a usnadnit ti první záchranný hod na Moudrost proti Sboru zvonů.',
  'Nib turns the bell away. Your social approaches are spent; only proof from the corridor, shrine, or Bandit Camp can change his mind.':
    'Nib zvon odtáhne. Sociální přístupy jsou vyčerpané; jeho názor může změnit už jen důkaz z chodby, svatyně nebo Tábora banditů.',
  'Nib turns the bell away. That honest appeal and your bluff are spent. You can threaten him or show proof from the corridor, shrine, or Bandit Camp.':
    'Nib zvon odtáhne. Upřímná prosba i blaf jsou vyčerpané. Můžeš mu pohrozit nebo předložit důkaz z chodby, svatyně či Tábora banditů.',
  'Nib turns the bell away. That honest appeal and your threat are spent. You can bluff him or show proof from the corridor, shrine, or Bandit Camp.':
    'Nib zvon odtáhne. Upřímná prosba i hrozba jsou vyčerpané. Můžeš blafovat nebo předložit důkaz z chodby, svatyně či Tábora banditů.',
  'Nib turns the bell away. That honest appeal is spent. You can still bluff him, threaten him, or show proof from the corridor, shrine, or Bandit Camp.':
    'Nib zvon odtáhne. Upřímná prosba je vyčerpaná. Můžeš stále blafovat, pohrozit mu nebo předložit důkaz z chodby, svatyně či Tábora banditů.',
  'Nib keeps his distance. The shrine bell affair is closed.':
    'Nib si drží odstup. Záležitost chrámového zvonu je uzavřená.',
  'He kept the Shrine goods ledger for the bell; those pages never reached Caldus.':
    'Účetní knihu svatyně si nechal výměnou za zvon; stránky se ke Caldusovi nikdy nedostaly.',
  'He remembers your bluff — the ledger deal between you is gone.':
    'Pamatuje si tvůj blaf — dohoda o účetní knize už mezi vámi není možná.',
  'He remembers the threat — the ledger deal between you is gone.':
    'Pamatuje si hrozbu — dohoda o účetní knize už mezi vámi není možná.',
  'He remembers that you gave him room to hand over the bell.':
    'Pamatuje si, že jsi mu dal prostor, aby zvon předal.',
  'He still remembers the broken-moon token that proved where the bell passed.':
    'Stále si pamatuje žeton s rozlomeným měsícem, který prokázal, kudy zvon putoval.',
  'He still remembers the green-hand mark that proved where the bell passed.':
    'Stále si pamatuje značku zelené ruky, která prokázala, kudy zvon putoval.',
  'He still remembers the Bandit Camp bounty you put on his counter.':
    'Stále si pamatuje odměnu z Tábora banditů, kterou jsi položil na jeho pult.',
  'Your first appeal failed, but another piece of proof changed his mind.':
    'Tvá první prosba neuspěla, ale přesvědčil ho další důkaz.',
  'His gaze lingers on the cracked altar before he speaks.':
    'Jeho pohled spočine na popraskaném oltáři, než promluví.',
  'He knows Nib washed the pilgrim marks from the gold you took — the empty bowl still troubles him, even if the market heat is gone.':
    'Ví, že Nib smyl poutnické značky ze zlata, které sis vzal. Prázdná miska ho stále trápí, i když podezření na trhu pominulo.',
  'He seems reassured by the untouched offering bowl.':
    'Zdá se, že ho uklidňuje nedotčená miska s poutnickým darem.',
  'He knows Nib already paid pilgrim charity for the offering you left untouched — that market gift still steadies the shrine.':
    'Ví, že Nib už vyplatil dar poutníkům za zlato, které jsi nechal na oltáři. Tento příspěvek svatyni stále posiluje.',
  'He somehow already senses you mapped a flaw in the Vault bells — spend that Echo insight on your first strike.':
    'Už vycítil, že jsi odhalil slabinu zvonů v Komnatě ozvěn. Využij toto poznání při prvním útoku.',
  'He nods at the spent Echo tone still clinging to you — the first strike already used that flaw.':
    'Přikývne, když z tebe vyprchá tón střepu ozvěny. Slabinu už využil tvůj první útok.',
  'He still watches, offering a bow when you turn to leave.':
    'Stále tě pozoruje a na rozloučenou se ukloní.',
  "Caldus has heard Mara's ferry line holds — safer goods on the waterway. Nib softens healing potions at the Goblin Market while that route lasts.":
    'Caldus slyšel, že Mařina cesta přes vodu je bezpečná. Dokud průjezd drží, Nib zlevňuje léčivé lektvary na Gobliním trhu.',
  "Caldus glances at the damp prints you tracked from the flooded corridor — Mara's lantern already marked that same trail under these doors.":
    'Caldus se podívá na mokré stopy, které jsi sledoval Potopenou chodbou. Mařina lucerna už označila stejnou stopu pod těmito dveřmi.',
  'Caldus nods at the broken-moon brass token from the corridor silt — a Goblin Market fence stamp; press Nib with it or ask him to sanction the hunt.':
    'Caldus přikývne nad mosazným žetonem s rozlomeným měsícem z bahna Potopené chodby. Je to značka překupníka z Gobliního trhu; ukaž ji Nibovi, nebo požádej Calduse, aby ti povolil pátrání.',
  'Caldus heard you pressed Nib with the broken-moon brass token — the fence admission from that silt stamp still holds.':
    'Caldus slyšel, že jsi Niba přitlačil mosazným žetonem s rozlomeným měsícem. Překupníkovo přiznání potvrzené značkou z bahna stále platí.',
};

/** Localize known story clauses inside compound NPC lines without changing their facts. */
export function presentKnownNarrationLine(line: string, locale: Locale): string {
  if (locale !== 'cs' || !line.trim()) return line;
  let localized = line.trim();
  for (const [english, czech] of Object.entries(CHAPTER_ONE_KNOWN_LINES_CS).sort(
    ([left], [right]) => right.length - left.length,
  )) {
    if (localized.includes(english)) localized = localized.split(english).join(czech);
  }
  return localized;
}

/**
 * Localize a single engine mechanic line for journal/combat UI (facts unchanged in DB).
 */
export function localizeMechanicsLine(line: string, locale: Locale): string {
  if (locale !== 'cs') return line;
  let output = line.trim();
  const rangeDenial = localizeCombatRangeDenialLine(output, locale);
  if (rangeDenial) return rangeDenial;
  for (const [pattern, replacement] of MECHANIC_PATTERNS_CS) {
    if (!pattern.test(output)) continue;
    if (typeof replacement === 'string') {
      output = output.replace(pattern, replacement);
    } else {
      output = output.replace(pattern, (...args) => {
        const groups = args.slice(1, -2) as string[];
        return replacement(...groups);
      });
    }
    break;
  }
  output = output
    .replace(/\bsuccess\b/gi, 'úspěch')
    .replace(/\bfailure\b/gi, 'neúspěch')
    .replace(/\bd20\b/gi, 'k20')
    .replace(/\bhit\.?$/gi, 'zásah.')
    .replace(/\bmiss\.?$/gi, 'minutí.');
  output = output.replace(sceneNamePattern, (_, prefix: string, name: string) =>
    prefix + (sceneNames.get(name.toLowerCase()) ?? name));
  for (const [en, cs] of Object.entries(ITEM_LABEL_CS)) {
    const re = new RegExp(`\\b${en.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')}\\b`, 'gi');
    output = output.replace(re, cs);
  }
  return output;
}

export function localizeMechanicsBlob(text: string, locale: Locale): string {
  if (locale !== 'cs') return text;
  return text
    .split('\n')
    .map(line => (line.trim() ? localizeMechanicsLine(line, locale) : line))
    .join('\n');
}

import { describe, expect, it } from 'vitest';
import {
  displayCreature,
  displayInventoryLabel,
  displayLocation,
  displayLocationShort,
  displaySceneApproachesHeading,
  localizeMechanicsLine,
  presentEngineEventLine,
  presentKnownNarrationLine,
} from './gameDisplay';

describe('gameDisplay', () => {
  it('localizes a mixed active and spent preparation summary without changing English', () => {
    const line = 'Level 3+ boss fight. Ready: Bell Chorus DC 11 once. Already resolved: earlier Bell Chorus preparation; Echo shard first-strike advantage; abandonment guilt tremor.';
    expect(presentEngineEventLine(line, 'en')).toBe(line);
    const cs = presentEngineEventLine(line, 'cs');
    expect(cs).toContain('jednorázová záchrana proti Sboru zvonů se SO 11');
    expect(cs).toContain('Už vyhodnoceno');
    expect(cs).toContain('výhoda při prvním úderu ze střepu ozvěny');
    expect(cs).not.toMatch(/Ready|resolved|earlier|guilt|advantage/);
  });

  it('localizes Mara’s undiscovered echo guidance without changing English', () => {
    const line = 'Mara holds her lantern still. Listen to the answering scrapes before deciding what makes them.';
    expect(presentKnownNarrationLine(line, 'en')).toBe(line);
    expect(presentKnownNarrationLine(line, 'cs')).toContain('Nejdřív naslouchej');
  });

  it('keeps prose, locations and translated names intact when resolving creature aliases', () => {
    expect(localizeMechanicsLine('force the torch free', 'cs')).toBe('force the torch free');
    expect(localizeMechanicsLine('The Goblin Market', 'cs')).toBe(displayLocation('The Goblin Market', 'cs'));
    expect(localizeMechanicsLine('Goblin Market', 'cs')).toBe(displayLocation('The Goblin Market', 'cs'));
    expect(localizeMechanicsLine('Goblin scout, Gobliní zvěd, ORC!', 'cs'))
      .toBe('Gobliní zvěd, Gobliní zvěd, Orčí nájezdník!');
    expect(localizeMechanicsLine('Hobgoblin soldier', 'cs')).toBe('Hobgobliní voják');
  });

  it('localizes canonical locations for CS UI', () => {
    expect(displayLocation('The Sunken Corridor', 'cs')).toBe('Potopená chodba');
    expect(displayLocation('The Sunken Corridor', 'en')).toBe('The Sunken Corridor');
  });

  it('uses compact map names while preserving each full place name elsewhere', () => {
    const mapNames = [
      ['The Whispering Cellar', 'Cellar', 'Sklep'],
      ['The Sunken Corridor', 'Corridor', 'Chodba'],
      ['The Shrine of the Forgotten', 'Shrine', 'Svatyně'],
      ['The Goblin Market', 'Market', 'Trh'],
      ['The Bandit Camp', 'Camp', 'Tábor'],
      ['The Vault of Echoes', 'Vault', 'Ozvěny'],
      ['The Forgotten Crypt', 'Crypt', 'Krypta'],
      ['The Underground River', 'River', 'Řeka'],
      ["The Bell Warden's Pit", 'Pit', 'Jáma'],
    ] as const;

    for (const [canonical, english, czech] of mapNames) {
      expect(displayLocationShort(canonical, 'en')).toBe(english);
      expect(displayLocationShort(canonical, 'cs')).toBe(czech);
      expect(displayLocation(canonical, 'en')).toBe(canonical);
    }
  });

  it('localizes the scene decision heading consistently', () => {
    expect(displaySceneApproachesHeading('cs')).toBe('Možnosti postupu');
    expect(displaySceneApproachesHeading('en')).toBe('Ways forward');
  });

  it.each([
    [
      'Mara nods at the wet trail you already logged — it climbs under the shrine doors while the waterway still pulls toward the river.',
      'Mara přikývne nad mokrou stopou, kterou sis zaznamenal — stoupá pod dveře svatyně, zatímco proud dál táhne k řece.',
    ],
    [
      'Mara answers the scrapes you logged — return to the Vault before the Pit, or face Nib\'s abandon heat while those chains still answer.',
      'Mara odpoví na zaznamenané škrábance — vrať se k trezoru dřív než do Jámy, nebo počítej s Nibovým příplatkem za opuštěného vězně, dokud řetězy stále odpovídají.',
    ],
    [
      'Mara turns the broken-moon brass token in her palm — Goblin Market fence stamp. Press Nib with it before the mark cools.',
      'Mara obrací v dlani mosazný žeton s rozlomeným měsícem — značka překupníka z Gobliního trhu. Ukaž ho Nibovi, než stopa vychladne.',
    ],
    [
      'Mara lowers her voice. She fears whatever tracks the current — keep the lantern between you and the water.',
      'Mara ztiší hlas. Bojí se toho, co sleduje proud — drž lucernu mezi sebou a vodou.',
    ],
    [
      "Caldus has heard Mara's ferry line holds — safer goods on the waterway. Nib softens healing potions at the Goblin Market while that route lasts.",
      'Caldus slyšel, že Mařina cesta přes vodu je bezpečná. Dokud průjezd drží, Nib zlevňuje léčivé lektvary na Gobliním trhu.',
    ],
    [
      "Caldus glances at the damp prints you tracked from the flooded corridor — Mara's lantern already marked that same trail under these doors.",
      'Caldus se podívá na mokré stopy, které jsi sledoval Potopenou chodbou. Mařina lucerna už označila stejnou stopu pod těmito dveřmi.',
    ],
    [
      'Caldus nods at the broken-moon brass token from the corridor silt — a Goblin Market fence stamp; press Nib with it or ask him to sanction the hunt.',
      'Caldus přikývne nad mosazným žetonem s rozlomeným měsícem z bahna Potopené chodby. Je to značka překupníka z Gobliního trhu; ukaž ji Nibovi, nebo požádej Calduse, aby ti povolil pátrání.',
    ],
    [
      'Caldus heard you pressed Nib with the broken-moon brass token — the fence admission from that silt stamp still holds.',
      'Caldus slyšel, že jsi Niba přitlačil mosazným žetonem s rozlomeným měsícem. Překupníkovo přiznání potvrzené značkou z bahna stále platí.',
    ],
  ])('localizes the known Caldus report: %s', (english, czech) => {
    expect(presentEngineEventLine(english, 'cs')).toBe(czech);
    expect(presentEngineEventLine(english, 'en')).toBe(english);
  });

  it('localizes every repeated known clause in a compound NPC report', () => {
    const clause = 'He somehow already senses you mapped a flaw in the Vault bells — spend that Echo insight on your first strike.';
    const czech = 'Už vycítil, že jsi odhalil slabinu zvonů v Komnatě ozvěn. Využij toto poznání při prvním útoku.';

    expect(presentEngineEventLine(`${clause} ${clause}`, 'cs')).toBe(`${czech} ${czech}`);
  });

  it('localizes inventory labels', () => {
    expect(displayInventoryLabel('shortsword', 'cs')).toBe('krátký meč');
    expect(displayInventoryLabel('shortsword', 'en')).toBe('shortsword');
  });

  it('localizes attack fact lines without changing numbers', () => {
    const line = 'Attack with shortsword: 18 (d20+5) vs AC 13 — hit.';
    const cs = localizeMechanicsLine(line, 'cs');
    expect(cs).toContain('18');
    expect(cs).toContain('k20+5');
    expect(cs).toContain('13');
    expect(cs).toMatch(/zásah/i);
    expect(cs).toContain('krátkým mečem');
  });

  it('localizes semicolon damage lines with enemy HP', () => {
    const cs = localizeMechanicsLine(
      'Damage 6 (1d6 + modifier); Goblin scout has 1/7 HP.',
      'cs',
    );
    expect(cs).toMatch(/Poškození 6/);
    expect(cs).toMatch(/1\/7 životů/);
    expect(cs.toLowerCase()).not.toContain('modifier');
    expect(cs.toLowerCase()).not.toContain(' has ');
  });

  it('localizes exploration checks', () => {
    const cs = localizeMechanicsLine('Dexterity check: 14 vs DC 12 — success.', 'cs');
    expect(cs).toContain('obratnosti');
    expect(cs).toContain('úspěch');
  });

  it('localizes the Nib bell check, its stakes, and compound route memory', () => {
    const check = presentEngineEventLine(
      'Persuasion check: 7 vs DC 12 — failure.',
      'cs',
    );
    expect(check).toBe('Test Přesvědčování: 7 proti ST 12 — neúspěch.');

    expect(presentEngineEventLine(
      'Persuasion vs DC 12; one attempt. Failure leaves the bell here, but proof and other approaches remain.',
      'cs',
    )).toMatch(/Přesvědčování proti SO 12; jeden pokus.*zvon.*důkaz/i);
    expect(presentEngineEventLine(
      'Choose how to approach Nib: reason, bluff, threaten. A failed approach is spent; a bluff or threat ends any later ledger bargain.',
      'cs',
    )).toMatch(/přesvědčit, blafovat, zastrašit.*účetní knize/i);

    const memory = presentEngineEventLine(
      'Nib keeps his distance. The shrine bell affair is closed. He kept the Shrine goods ledger for the bell; those pages never reached Caldus.',
      'cs',
    );
    expect(memory).toContain('Nib si drží odstup. Záležitost chrámového zvonu je uzavřená.');
    expect(memory).toContain('Účetní knihu svatyně si nechal výměnou za zvon');
    expect(presentEngineEventLine('Persuasion check: 7 vs DC 12 — failure.', 'en'))
      .toBe('Persuasion check: 7 vs DC 12 — failure.');
  });

  it('localizes level-four progression events while preserving the English facts', () => {
    const levelUp = 'LEVEL UP! You are now level 4. Your maximum and current HP increase by 6.';
    const feature = 'New class features: Ability Score Improvement (choose +2 or +1/+1).';
    expect(presentEngineEventLine(levelUp, 'cs')).toBe(
      'POSTUP! Nyní jsi na 4. úrovni. Maximum i aktuální životy se zvýšily o 6.',
    );
    expect(presentEngineEventLine(feature, 'cs')).toBe(
      'Nová schopnost: můžeš rozdělit 2 body vlastností (+2 k jedné, nebo +1 ke dvěma).',
    );
    expect(presentEngineEventLine(levelUp, 'en')).toBe(levelUp);
    expect(presentEngineEventLine(feature, 'en')).toBe(feature);
  });

  it('localizes exploration gold and rest facts', () => {
    expect(localizeMechanicsLine('You find 3 gold pieces tucked beneath loose stones (a one-time find here).', 'cs')).toMatch(
      /3 zlatých/,
    );
    expect(localizeMechanicsLine('You pick over stones and debris, but this area has no loose coin left to find.', 'cs')).toMatch(
      /mince/,
    );
    expect(localizeMechanicsLine('You take a short rest and recover 4 HP. Your HP: 10/14.', 'cs')).toContain('4');
    expect(localizeMechanicsLine('Hit die: 1d10 + Constitution.', 'cs')).toContain('1k10');
    expect(localizeMechanicsLine('You cannot take a long rest here — the ruins are too exposed. Retreat to the Whispering Cellar, the shrine, or Nib\'s market.', 'cs')).toMatch(
      /Šeptajícího sklepa/,
    );
  });

  it('localizes expanded bestiary names', () => {
    expect(displayCreature('Kobold skirmisher', 'cs')).toBe('Koboldí záškodník');
  });

  it('localizes first-session travel/NPC rejection lines', () => {
    expect(
      presentEngineEventLine('That route is not open. Nearby destinations: The Sunken Corridor.', 'cs'),
    ).toMatch(/cesta není otevřená/i);
    expect(
      presentEngineEventLine(
        'No one here answers to that. Name an NPC (Caldus, Nib) or use a suggested conversation chip.',
        'cs',
      ),
    ).toMatch(/Nikdo tady/i);
    expect(presentEngineEventLine('That quest step cannot be resolved here.', 'cs')).toMatch(/úkolu/i);
    expect(
      presentEngineEventLine('Nib keeps his distance. The shrine bell affair is closed.', 'cs'),
    ).toMatch(/odstup|uzavřen/i);
    expect(
      presentEngineEventLine('Nib keeps his distance. The shrine bell affair is closed.', 'cs'),
    ).not.toMatch(/keeps his distance/i);
    expect(
      presentEngineEventLine('No enemy is in front of you. Explore the area or wait for a threat to appear.', 'cs'),
    ).toMatch(/nepřítel/i);
  });

  it('localizes Bell Warden level gate and pit travel messages', () => {
    const levelBlock =
      'Bell Warden is beyond your current experience (you are level 2; reach at least level 3 by winning fights and exploring before you attack).';
    const csLevel = presentEngineEventLine(levelBlock, 'cs');
    expect(csLevel).toMatch(/úroveň 2/);
    expect(csLevel).toMatch(/úrovně 3/);
    expect(csLevel).not.toMatch(/is here for you/i);

    const pit =
      "The Bell Warden waits in the Bell Warden's Pit. Travel to the pit before you challenge it.";
    expect(presentEngineEventLine(pit, 'cs')).toMatch(/Jámě strážce zvonu/i);

    const sealed = "The Bell Warden's Pit is sealed until you unlock the Vault route with Caldus.";
    expect(presentEngineEventLine(sealed, 'cs')).toMatch(/Calduse/i);
  });

  it('localizes exploration outcomes and discovery facts for CS journal', () => {
    expect(localizeMechanicsLine('Exploration roll: 6 on a six-sided die.', 'cs')).toMatch(/Průzkum: 6/);
    expect(presentEngineEventLine('You explore the area but find no immediate threat.', 'cs')).toMatch(/hrozbu/i);
    expect(presentEngineEventLine('You take a moment to catch your breath. No new threat appears.', 'cs')).toMatch(
      /oddychneš/i,
    );
    const discovery = presentEngineEventLine(
      'New discovery: Fresh tracks cross the dust and lead toward the sunken corridor.',
      'cs',
    );
    expect(discovery).toMatch(/^Nový nález:/);
    expect(discovery).toMatch(/stopy/i);
    expect(
      presentEngineEventLine(
        'Fresh tracks cross the wet stone toward the shrine light ahead.',
        'cs',
      ),
    ).toMatch(/Čerstvé stopy křižují mokrý kámen/i);
    expect(
      presentEngineEventLine(
        'Black water still whispers past the stone, but the corridor feels like a road already walked — the shrine light ahead no longer holds the chapter\'s question.',
        'cs',
      ),
    ).toMatch(/prošlá cesta/i);
    expect(presentEngineEventLine('You travel to The Sunken Corridor.', 'cs')).toMatch(
      /Cestuješ do místa Potopená chodba/i,
    );
    expect(
      presentEngineEventLine('Strength Drain: your Strength drops by 2 (now 10).', 'cs'),
    ).toMatch(/Vysátí Síly: Síla klesá o 2 \(teď 10\)/i);
    expect(presentEngineEventLine('Your strength returns to 12.', 'cs')).toMatch(
      /Tvoje Síla se vrací na 12/i,
    );
    expect(
      presentEngineEventLine(
        'The pit is quiet. Shackled bells hang still where the Bell Warden fell.',
        'cs',
      ),
    ).toMatch(/Jáma je tichá/i);
  });

  it.each([
    [
      'The ferry chain is already secured to the stone.',
      'Řetěz přívozu už je připevněný ke kameni.',
    ],
    [
      'The crossing is already open; lashing the ferry again will not change it.',
      'Přechod už je otevřený; další přivazování řetězu nic nezmění.',
    ],
    [
      'You lash the chain to a cracked pillar. The current still whispers, but the ferry line holds.',
      'Přivážeš řetěz k popraskanému sloupu. Proud dál ševelí, ale cesta přes vodu drží.',
    ],
    [
      'The secured crossing opens a safer path toward the Forgotten Crypt — Mara will want to hear this.',
      'Zajištěný přechod otevírá bezpečnější cestu do Zapomenuté krypty — Mara se o tom bude chtít dozvědět.',
    ],
    [
      'Your knot slips in the wet dark. You pull back soaked and shaken — the chain is still loose in the current.',
      'Uzel ti v mokré tmě povolí. Stáhneš se promočený a otřesený; řetěz zůstává v proudu volný.',
    ],
    [
      'The chain is still loose. Adjust the knot and try again, or choose another way across — Mara will remember that the ferry fought you.',
      'Řetěz zůstává volný. Uprav uzel a zkus to znovu, nebo zvol jinou cestu přes vodu — Mara si zapamatuje, že přívoz vzdoroval.',
    ],
    [
      'Another unassisted Athletics attempt will not hold the chain. Use Guidance once, balance across at 1d6 risk, or use an Echo shard if you carry one.',
      'Další pokus bez Vedení řetěz neudrží. Použij jednou Vedení, přejdi přes řetěz s rizikem zranění za 1k6, nebo použij střep ozvěny, pokud ho máš.',
    ],
    [
      'The Athletics approach is spent. Balance across at 1d6 risk or use an Echo shard if you carry one.',
      'Atletika už další pokus nemá. Přejdi po řetězu s rizikem zranění za 1k6, nebo použij střep ozvěny, pokud ho máš.',
    ],
    [
      'The chain is still loose. One Athletics retry with Guidance remains; a miss spends that approach. Balance across at 1d6 risk or use an Echo shard if you carry one. Mara will remember the setback.',
      'Řetěz zůstává volný. Zbývá jeden pokus Atletikou s Vedením; neúspěch tento postup vyčerpá. Přejít řetěz můžeš s rizikem zranění za 1k6, případně použij střep ozvěny, pokud ho máš. Mara si nezdar zapamatuje.',
    ],
    [
      'The chain is still loose. This Athletics approach is spent. Balance across at 1d6 risk or use an Echo shard if you carry one. Mara will remember the setback.',
      'Řetěz zůstává volný. Atletika už další pokus nemá. Přejít řetěz můžeš s rizikem zranění za 1k6, případně použij střep ozvěny, pokud ho máš. Mara si nezdar zapamatuje.',
    ],
    [
      'You edge along the slick links and reach the far stones without lashing the ferry down.',
      'Opatrně přejdeš po kluzkých článcích a dostaneš se na protější břeh, aniž bys řetěz zajišťoval.',
    ],
    [
      'The crypt side is reachable — Mara will recognize a careful crossing when she sees you dry.',
      'Cesta ke kryptě je volná — Mara pozná, že ses dostal na druhý břeh bezpečně.',
    ],
    [
      'You already balanced across the ferry chain — the crypt route is open to you.',
      'Po řetězu už jsi přešel — cesta do krypty je otevřená.',
    ],
    [
      'The crossing is already yours; another balance attempt will not change it.',
      'Přechod už máš za sebou; další pokus o přechod nic nezmění.',
    ],
    [
      'You haul yourself back to the near bank. You can try the balance again, secure the chain with Athletics, or find another way.',
      'Vytáhneš se zpět na bližší břeh. Můžeš přechod zkusit znovu, zajistit řetěz Atletikou, nebo najít jinou cestu.',
    ],
    [
      'You haul yourself back to the near bank. You can retry the balance (each slip deals 1d6 damage) or secure the chain with Athletics.',
      'Vytáhneš se zpět na bližší břeh. Můžeš přechod zkusit znovu (každé uklouznutí způsobí zranění za 1k6) nebo zajistit řetěz Atletikou.',
    ],
    [
      'You haul yourself back to the near bank. Retry the balance (each slip deals 1d6 damage) or use your one Guidance retry.',
      'Vytáhneš se zpět na bližší břeh. Zkus znovu balancovat (každé uklouznutí způsobí zranění za 1k6), nebo jednou použij Vedení.',
    ],
    [
      'You haul yourself back to the near bank. Retry the balance (each slip deals 1d6 damage) or spend an Echo shard.',
      'Vytáhneš se zpět na bližší břeh. Zkus znovu balancovat (každé uklouznutí způsobí zranění za 1k6), nebo spotřebuj střep ozvěny.',
    ],
    [
      'You haul yourself back to the near bank. You can retry the balance; each slip deals 1d6 damage.',
      'Vytáhneš se zpět na bližší břeh. Můžeš zkusit přechod znovu; každé uklouznutí způsobí zranění za 1k6.',
    ],
    [
      "The shard's resonance already parted this stretch — the insight is spent.",
      'Ozvěna střepu už tuto část řeky rozestoupila — jeho síla je vyčerpaná.',
    ],
    [
      'The crossing is already open; the echo shard is not needed here.',
      'Přechod už je otevřený; střep ozvěny tu nepotřebuješ.',
    ],
    [
      'You need an Echo shard in your pack to resonate with the black water.',
      'K rezonanci s černou vodou potřebuješ v batohu střep ozvěny.',
    ],
    [
      'You press the Echo shard to the ferry links. The water shudders aside in a brief corridor of silence.',
      'Přitiskneš střep ozvěny k řetězu přívozu. Voda se zachvěje a na okamžik ustoupí, až vznikne tichá cesta.',
    ],
    [
      "The Echo shard crumbles to dust — spent on the crossing rather than the vault's bells.",
      'Střep ozvěny se rozpadne na prach — spotřeboval jsi ho na přechod místo na zvony v kryptě.',
    ],
    [
      'The crypt side stands clear. Mara will hear how you parted the current.',
      'Cesta ke kryptě je volná. Mara se dozví, jak jsi rozestoupil proud.',
    ],
  ])('localizes Underground River outcome: %s', (english, czech) => {
    expect(presentEngineEventLine(english, 'cs')).toBe(czech);
    expect(presentEngineEventLine(english, 'en')).toBe(english);
  });

  it.each([
    [
      'Secure the ferry chain',
      'Zajistit přívozní řetěz',
    ],
    [
      'Carefully balance along the chain',
      'Opatrně přejít po řetězu',
    ],
    [
      'Part the water with the Echo shard',
      'Rozestoupit vodu střepem ozvěny',
    ],
    [
      'A failed Athletics attempt leaves the chain loose without damage. A balancing slip costs 1d6 damage.',
      'Neúspěšný pokus Atletikou nechá řetěz volný, ale nezpůsobí zranění. Uklouznutí při balancování způsobí zranění za 1k6.',
    ],
    [
      'Your last attempt left the chain loose; Mara will remember the setback. A balancing slip costs 1d6 damage.',
      'Po posledním pokusu zůstal řetěz volný; Mara si nezdar zapamatuje. Uklouznutí při balancování způsobí zranění za 1k6.',
    ],
    [
      'Athletics check: a miss leaves the chain loose without damage; you may try again. Success secures a safer crossing.',
      'Atletika: neúspěch nechá řetěz volný, ale nezpůsobí zranění; můžeš to zkusit znovu. Úspěch zajistí bezpečnější přechod.',
    ],
    [
      'Guidance adds 1d4 to Athletics and requires concentration; a miss leaves the chain loose without damage, success secures a safer crossing.',
      'Vedení přidá k Atletice 1k4 a vyžaduje soustředění; neúspěch nechá řetěz volný bez zranění, úspěch zajistí bezpečnější přechod.',
    ],
    [
      'An unassisted miss costs no HP; one retry with Guidance remains. A guided miss spends Athletics.',
      'Neúspěch bez Vedení tě nezraní; zbývá jeden pokus s Vedením. Neúspěch s Vedením Atletiku vyčerpá.',
    ],
    [
      'A miss with active Guidance costs no HP; this Athletics attempt is spent.',
      'Neúspěch s aktivním Vedením tě nezraní; tento pokus Atletikou je vyčerpaný.',
    ],
    [
      'A miss loosens the knot without HP loss; this Athletics attempt is spent.',
      'Neúspěch povolí uzel, ale nevezme životy; tento pokus Atletikou je vyčerpaný.',
    ],
    [
      'One retry with Guidance remains (+1d4; concentration). A miss spends Athletics.',
      'Zbývá jeden pokus s Vedením (+1k4; soustředění). Neúspěch Atletiku vyčerpá.',
    ],
    [
      'Guidance adds 1d4 and uses concentration. A miss spends Athletics.',
      'Vedení přidá 1k4 a vyžaduje soustředění. Neúspěch Atletiku vyčerpá.',
    ],
    [
      'Athletics miss costs no HP; if unassisted, one retry with Guidance remains. Balance slip costs 1d6 HP.',
      'Neúspěch Atletikou neubere životy; pokud neuspěješ bez Vedení, zbývá jeden pokus s Vedením. Uklouznutí při balancování způsobí zranění za 1k6.',
    ],
    [
      'Athletics miss costs no HP; if unassisted, one retry with Guidance remains. Balance slip costs 1d6 HP. Echo shard: consumed if used.',
      'Neúspěch Atletikou neubere životy; pokud neuspěješ bez Vedení, zbývá jeden pokus s Vedením. Uklouznutí při balancování způsobí zranění za 1k6. Použitý střep ozvěny se spotřebuje.',
    ],
    [
      'Athletics miss costs no HP; this approach is spent. Balance slip costs 1d6 HP.',
      'Neúspěch Atletikou neubere životy a tento postup je vyčerpaný. Uklouznutí při balancování způsobí zranění za 1k6.',
    ],
    [
      'Athletics miss costs no HP; this approach is spent. Balance slip costs 1d6 HP. Echo shard: consumed if used.',
      'Neúspěch Atletikou neubere životy a tento postup je vyčerpaný. Uklouznutí při balancování způsobí zranění za 1k6. Použitý střep ozvěny se spotřebuje.',
    ],
    [
      'Athletics miss with active Guidance costs no HP; this approach is spent. Balance slip costs 1d6 HP.',
      'Neúspěch Atletikou s aktivním Vedením neubere životy; tento postup je vyčerpaný. Uklouznutí při balancování způsobí zranění za 1k6.',
    ],
    [
      'Athletics miss with active Guidance costs no HP; this approach is spent. Balance slip costs 1d6 HP. Echo shard: consumed if used.',
      'Neúspěch Atletikou s aktivním Vedením neubere životy; tento postup je vyčerpaný. Uklouznutí při balancování způsobí zranění za 1k6. Použitý střep ozvěny se spotřebuje.',
    ],
    [
      'Chain loose; one Guidance retry remains. Balance slip costs 1d6 HP.',
      'Řetěz zůstává volný; zbývá jeden pokus s Vedením. Uklouznutí při balancování způsobí zranění za 1k6.',
    ],
    [
      'Chain loose; one Guidance retry remains. Balance slip costs 1d6 HP. Echo shard: consumed if used.',
      'Řetěz zůstává volný; zbývá jeden pokus s Vedením. Uklouznutí při balancování způsobí zranění za 1k6. Použitý střep ozvěny se spotřebuje.',
    ],
    [
      'Chain loose; Athletics spent. Balance slip costs 1d6 HP.',
      'Řetěz zůstává volný; Atletika už další pokus nemá. Uklouznutí při balancování způsobí zranění za 1k6.',
    ],
    [
      'Chain loose; Athletics spent. Balance slip costs 1d6 HP. Echo shard: consumed if used.',
      'Řetěz zůstává volný; Atletika už další pokus nemá. Uklouznutí při balancování způsobí zranění za 1k6. Použitý střep ozvěny se spotřebuje.',
    ],
    [
      'Acrobatics check crosses without securing the chain; a slip deals 1d6 damage. You can try again or choose another way.',
      'Akrobacií přejdeš bez zajištění řetězu; uklouznutí způsobí zranění za 1k6. Můžeš to zkusit znovu nebo zvolit jinou cestu.',
    ],
    [
      'No check is needed; the Echo shard is consumed to open the crossing.',
      'Není třeba házet; střep ozvěny se spotřebuje a otevře přechod.',
    ],
  ])('localizes river choice copy: %s', (english, czech) => {
    expect(presentEngineEventLine(english, 'cs')).toBe(czech);
    expect(presentEngineEventLine(english, 'en')).toBe(english);
  });

  it('localizes river skill rolls, spell/race notes, and slip damage without changing facts', () => {
    expect(presentEngineEventLine(
      'Athletics check 15 vs DC 13 — success.',
      'cs',
    )).toBe('Test Atletiky: 15 proti ST 13 — úspěch.');
    expect(presentEngineEventLine(
      'Acrobatics check 12 vs DC 14 — failure. Halfling Lucky: 1 → 8. Guidance +3 (the spell ends). (hermit insight — the broken chain\'s telltale grip)',
      'cs',
    )).toBe('Test Akrobacie: 12 proti ST 14 — neúspěch. Šťastný půlčík: 1 → 8. Vedení +3 (kouzlo končí). (poustevnický vhled — bezpečný úchop zlomeného řetězu)');

    const slip = presentEngineEventLine(
      'You slip into the current and slam against the stones. You take 4 damage. Your HP: 7/22.',
      'cs',
    );
    expect(slip).toBe('Proud tě strhne a udeříš o kameny. Utrpíš 4 poškození. Životy: 7/22.');
    expect(slip).not.toContain('damage');
    expect(presentEngineEventLine(
      'You slip into the current and slam against the stones. You take 4 damage. Your HP: 7/22.',
      'en',
    )).toBe('You slip into the current and slam against the stones. You take 4 damage. Your HP: 7/22.');
  });
});


describe('Chapter One aftermath Czech presentation', () => {
  it.each([["The ferry chain you secured strains against the current. Water breaks against the anchor stone, but the way across holds.","Řetěz přívozu, který jsi zajistil, se napíná v proudu. Voda se tříští o kotevní kámen, ale cesta na druhý břeh drží."],["Water beads on the slick stones where you found your footing. You recognize the narrow way across to the crypt.","Na kluzkých kamenech, kde jsi našel pevnou půdu pod nohama, se třpytí kapky vody. Poznáváš úzkou cestu ke kryptě."],["Pale traces of the Echo shard mark the crossing you opened. The black current murmurs beside the path to the crypt.","Bledé stopy střepu ozvěny značí přechod, který jsi otevřel. Černý proud ševelí podél cesty ke kryptě."],["The current claws at the broken ferry chain. The stones are still slick where you slipped; the far bank remains out of reach.","Proud lomcuje přetrženým řetězem přívozu. Kameny, na nichž jsi uklouzl, jsou stále kluzké; protější břeh zůstává nedosažitelný."],["The Bell Warden has fallen. Its bells are silent; no further battle preparation is needed.","Strážce zvonu padl. Jeho zvony umlkly; další příprava na boj už není potřeba."],["The Bell Warden has fallen. The silent bells mark your victory.","Strážce zvonu padl. Umlklé zvony připomínají tvé vítězství."],["The Bell Warden has fallen. The pit is quiet.","Strážce zvonu padl. V jámě vládne ticho."],["You do not know Detect Magic. The wards remain untouched.","Kouzlo Detekce magie neovládáš. Magické ochrany zůstávají nedotčené."]])('localizes %s', (english, czech) => {
    expect(presentEngineEventLine(english, 'cs')).toBe(czech);
    expect(presentEngineEventLine(english, 'en')).toBe(english);
  });
});

describe('cellar approach failure Czech presentation', () => {
  it.each([
    [
      'That approach is spent. Survey the cellar to learn how the tracks open the panel without a roll.',
      'Tento postup je vyčerpaný. Prozkoumej sklep a zjisti, jak desku otevřít podle stop bez hodu.',
    ],
    [
      'That approach is spent. Use the cellar tracks to open the panel without another roll.',
      'Tento postup je vyčerpaný. Použij stopy ve sklepě a otevři desku bez dalšího hodu.',
    ],
    [
      'The panel does not budge; the stone remains sealed. That approach is spent.',
      'Deska se ani nehne a kámen zůstává uzavřený. Tento postup je vyčerpaný.',
    ],
    [
      'The pins slip back into place — the panel remains closed. That approach is spent.',
      'Kolíky zapadnou zpět a deska zůstává zavřená. Tento postup je vyčerpaný.',
    ],
  ])('localizes %s', (english, czech) => {
    expect(presentEngineEventLine(english, 'cs')).toBe(czech);
    expect(presentEngineEventLine(english, 'en')).toBe(english);
  });
});

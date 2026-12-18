import type { Locale } from '../i18n';
import type { ScenePackageCampaignRecallFact } from '../types';

/** Player-facing Czech copy for the stable Chapter One fact IDs emitted by the engine. */
const CAMPAIGN_RECALL_CS: Record<string, string> = {
  'challenge:nib:bell_persuasion_failed': 'Nib odolal tvé prosbě o chrámový zvon. Tento přístup je vyčerpaný, ale důkaz nebo jiná cesta mohou stále uspět.',
  'bargain:nib:shrine_bell_persuaded': 'Získal jsi chrámový zvon přesvědčováním Niba — pamatuje si, že jsi mu dal prostor k jeho předání.',
  'bargain:nib:shrine_bell_bluff': 'Zkusil jsi Niba obelhat kvůli chrámovému zvonu — další dohoda o banditské účetní knize už není možná.',
  'bargain:nib:shrine_bell_threat': 'Kvůli chrámovému zvonu jsi Nibovi pohrozil — další dohoda o banditské účetní knize už není možná.',
  'bargain:nib:ledger_traded_for_shrine_bell': 'Vyměnil jsi u Niba účetní knihu svatyně za zvon — Caldus už tyto stránky nemůže použít k přípravě na Sbor zvonů.',
  'story:caldus:warden_victory_reported': 'Caldus si pamatuje, že jsi mu oznámil pád Strážce zvonu.',
  'moral:caldus:stole_altar_offering': 'Caldus si pamatuje, že sis vzal zlato z popraskané oltářní misky. Poutnické mince vzbudí podezření u Niba na Gobliním trhu.',
  'moral:caldus:respected_altar': 'Caldus si pamatuje, že jsi nechal dar poutníků na oltáři. Díky tomu může Nib na Gobliním trhu nabídnout pomoc potřebným.',
  'bargain:nib:pilgrim_favor_charity': 'Nib ti dal zlato na pomoc poutníkům poté, co jsi mu připomněl, že Caldus důvěřuje těm, kdo oltářní dar nechají na místě.',
  'bargain:nib:washed_pilgrim_coins': 'Nib smyl poutnické značky z oltářních mincí, které sis vzal, a zrušil přirážku na Gobliním trhu.',
  'evidence:caldus:bandit_ledger_shared': 'Caldus ti z účetní knihy překupníků vysvětlil Sbor zvonů. Až sestoupíš do Komnaty ozvěn, jeho rada ti pomůže ubránit se prvnímu úderu zvonů.',
  'evidence:hero:bandit_ledger_secured': 'Získal jsi důkaz, že bandité prodávali ukradené zboží ze Svatyně zapomenutých.',
  'clue:market:nib_stall_brass_rumor': 'Prohlédl sis Nibův stánek. Pověsti o ukradeném chrámovém kovu mu zvyšují ceny, dokud Caldus neposvětí návrat zvonu.',
  'clue:vault:shrine_tag_keyring': 'Na zrezivělém svazku klíčů z Komnaty ozvěn visí štítek ze Svatyně: „Vrať, co bylo ukradeno.“ Caldus čeká ve Svatyni zapomenutých na zprávu.',
  'clue:pit:captive_rim_echo': 'Na okraji jámy jsi vyslechl ozvěnu vězně. Písařovy křídové šipky, nebo řetězy vězně, kterého jsi nechal v Komnatě ozvěn, tě varovaly před Strážcem zvonu.',
  'clue:pit:warden_toll_carving': 'Nápis na stěně jámy říká: „Strážce vybírá mýto i po smrti.“ Až mu zbudou poloviny životů, Sbor zvonů tě podrobí zkoušce Moudrosti a může tě omráčit.',
  'lore:vault:warden_toll_chorus': 'Zjistil jsi, že když Strážci zbývá polovina životů, všechny zvony se rozezní najednou. Obstojíš-li ve zkoušce Moudrosti, omráčení odvrátíš.',
  'clue:crypt:claw_marks_lid': 'Na víku sarkofágu v Zapomenuté kryptě sis všiml stop po drápech. Něco se pokusilo dostat ven; ochranu kolem střepu ozvěny je třeba nejprve prozkoumat.',
  'clue:crypt:sarcophagus_opened': 'Otevřel jsi sarkofág v Zapomenuté kryptě. Za křehkou ochrannou vrstvou září střep ozvěny. Prozkoumej ochranu a pak dones střep ke zvonům v Komnatě ozvěn.',
  'loot:crypt:echo_shard_claimed': 'Ze Zapomenuté krypty sis vzal střep ozvěny. Dones ho ke zvonům v Komnatě ozvěn ještě před sestupem do jámy, nebo jím překonej řeku, pokud ti stále stojí v cestě.',
  'clue:bandit:bounty_market_fence': 'Ohořelý plakát v Táboře banditů sliboval zlato za důkaz, že ukradené zboží ze Svatyně zapomenutých skončilo na Gobliním trhu. Nib se ti stále musí zodpovídat.',
  'bargain:nib:camp_bounty_confronted': 'Předložil jsi Nibovi plakát s odměnou. Přiznal, že chrámový kov prodává přes své stánky; pověst mu dál kazí ceny.',
  'evidence:hero:green_hand_fence_brand': 'Rozpoznal jsi zelenou ruku jako značku překupníků z Gobliního trhu, kteří prodávají ukradený chrámový kov. Ukaž ji Nibovi, než z ní vyprchá význam.',
  'bargain:nib:green_hand_brand_pressed': 'Přitlačil jsi Niba důkazem zelené ruky. Přiznal, že chrámový kov proudí přes jeho stánky; pověst mu ochladila přivítání.',
  'evidence:hero:green_hand_smudged': 'Rozmazal jsi útržek mapy svatyně. Caldus stále dokáže určit, komu značka zelené ruky patří.',
  'moral:bandit_camp:helped_wounded_bandit': 'Pomohl jsi zraněnému banditovi v táboře. Zpráva o tvém milosrdenství dojde k Nibovi, Caldusovi i Maře.',
  'moral:bandit_camp:refused_wounded_bandit': 'Odmítl jsi pomoct zraněnému banditovi. Mara se o tvé tvrdé spravedlnosti doslechne v Potopené chodbě.',
  'evidence:hero:bandit_runner_packing_slip': 'Z uvolněné desky za Nibovým stánkem jsi vytáhl dodací lístek se značkou zelené ruky.',
  'bargain:nib:runner_packing_slip_pressed': 'Přitlačil jsi Niba dodacím lístkem běžce. Přiznal, že značku zelené ruky používá jeho překupnická síť.',
  'evidence:hero:bandit_refuse_iou': 'Od bandity, kterému jsi odmítl pomoc, sis vzal zakrvácený dlužní úpis. Je na něm Nibovo jméno.',
  'bargain:nib:refuse_iou_hush': 'Nib ti zaplatil za mlčení výměnou za zakrvácený dlužní úpis poté, co jsi odmítl pomoct raněnému běžci.',
  'moral:vault:freed_chained_scribe': 'Osvobodil jsi spoutaného písaře v Komnatě ozvěn. Jeho křídové šipky pomáhají proti Sboru zvonů, Mara ví o tvém milosrdenství a Nib zlevnil lektvary. Hlučné osvobození by slevu nepřineslo.',
  'prep:vault:scribe_chalk_chorus': 'Prozkoumal jsi křídové značky osvobozeného písaře. Jeho rada ke Sboru zvonů ti může pomoct v jámě.',
  'prep:vault:scribe_chalk_ruined': 'Hlučné osvobození zničilo písařovy křídové poznámky. Rada, jak čelit Sboru zvonů, je pro tuto kapitolu ztracená.',
  'prep:vault:detect_magic_chorus': 'Kouzlem Detekce magie sis zmapoval zvony v Komnatě ozvěn. Jejich rytmus ti může pomoct v jámě.',
  'loot:bandit_camp:captain_abandoned_stash': 'Vrátil ses do vypleněného Tábora banditů a prohledal opuštěnou skrýš jejich velitele.',
  'prep:vault:camp_captain_chorus': 'V kapse velitele jsi našel útržek o Sboru zvonů. Pomůže ti při první zkoušce Moudrosti v jámě.',
  'moral:vault:abandoned_chained_prisoner': 'Nechal jsi vězně v Komnatě ozvěn spoutaného. Jeho řetězy jsou slyšet až do Potopené chodby; Caldus ti odmítne léčení a Nib zdraží lektvary.',
  'clue:corridor:answering_chain_echo': 'V Potopené chodbě jsi prozkoumal odpověď řetězů. Vězeň, kterého jsi opustil v Komnatě ozvěn, stále naslouchá a Mara i Nib už znají cenu tvého rozhodnutí.',
  'bargain:nib:ledger_gold_buyout': 'Nib ti po konfrontaci s banditskou účetní knihou zaplatil za mlčení.',
  'bargain:nib:ledger_potion_discount': 'Nib ti za dohodu kolem účetní knihy dluží jednorázovou slevu na léčivý lektvar.',
  'trade:nib:healing_potion_purchased': 'Nib si pamatuje, že sis koupil léčivý lektvar. Další vyptávání na překupníky už bude obezřetnější.',
  'trade:nib:shortsword_plus_1_purchased': 'Nib si pamatuje, že očarovaný krátký meč odešel z jeho pultu. Dokud je ten prodej zapsaný na tebe, druhý meč nedostaneš.',
  'clue:corridor:wet_tracks_to_shrine': 'V Potopené chodbě jsi prozkoumal mokré stopy. Vedou pod dveře svatyně a Mařina lucerna zachytila stejnou cestu.',
  'clue:corridor:broken_moon_brass_token': 'V bahně Potopené chodby jsi našel mosazný žeton s rozlomeným měsícem. Mara i Nib poznají značku překupníků z Gobliního trhu. Ukaž ho Nibovi a žádej vysvětlení.',
  'bargain:nib:broken_moon_token_pressed': 'Přitlačil jsi Niba mosazným žetonem s rozlomeným měsícem. Přiznal, že přes jeho stánky putuje chrámový kov; pověst mu ochladila přivítání.',
  'warning:mara:waterway_danger': 'Mara tě varovala, že v podzemní vodní cestě něco číhá.',
  'challenge:river:ferry_chain_secured': 'Zajistil jsi řetěz přívozu v Podzemní řece. Mara ví, že je přechod bezpečný, a Nib zlevní lektvary, dokud tato cesta zůstane průjezdná.',
  'challenge:river:ferry_chain_slipped': 'Pokus zajistit řetěz přívozu v Podzemní řece se nepovedl. Mara si všimla tvých mokrých bot.',
  'challenge:corridor:stalker_trail_found': 'V Potopené chodbě jsi označil stopu tvora mířící ke svatyni. Mara ví, že ses mu postavil.',
  'challenge:corridor:stalker_spooked': 'Tvor v Potopené chodbě tě jednou vyděsil. Mara z tvého napětí pozná, co se stalo.',
  'challenge:river:acrobatics_crossed': 'Udržel ses na řetězu přívozu přes Podzemní řeku, aniž bys ho zajistil.',
  'challenge:river:acrobatics_slipped': 'Při přecházení řetězu přívozu jsi uklouzl. Proud čeká dál.',
  'challenge:river:echo_shard_parted': 'Střepem ozvěny jsi rozestoupil proud Podzemní řeky. Mara ví, co tě to stálo.',
  'prep:vault:echo_shard_bell_weakness': 'Střepem ozvěny jsi odhalil slabinu zvonů v trezoru. Caldus i Mara cítí, že sis za to poznání něco odřekl.',
  'story:hero:echo_ward_complete':
    'Urovnal jsi Ochranu ozvěny — mosazný strašidlo skončilo vázáním, tichem nebo ocelí.',
  'story:hero:echo_ward_bound':
    'Ochranu ozvěny jsi svázal tak, aby poutníci stále slyšeli varování v mosazném hučení — '
    + 'poutnický amulet varování to potvrzuje ve svatyni i na trhu.',
  'story:hero:echo_ward_silenced':
    'Ochranu ozvěny jsi umlčel — vzpomínka na znesvěcenou mosaz zhasla; '
    + 'Caldus truchlí nad chybějícím varováním, zatímco Nib cítí příležitost.',
  'story:hero:echo_ward_fought':
    'Strašidlo Ochrany ozvěny jsi roztříštil ocelí — na čepeli zůstala ztlumená mosazná prach; '
    + 'Caldus cítí chybějící varování a Nib cítí štěstí vykradačů.',
  'story:hero:echo_charm_shrine_blessing':
    'Poutnický amulet varování ozvěny jsi předložil ve svatyni — Caldus jeho hučení zapečetil do požehnání '
    + 'a naučil tě značku mlčení u Měkké účetní knihy.',
  'story:hero:soft_ledger_read':
    'Přečetl jsi kurýrovu měkkou účetní knihu — odtud se otevřely trasy mosazi zelené ruky z tržiště.',
  'story:hero:soft_ledger_pilgrim_door':
    'Značku poutnického mlčení jsi utratil v Měkké účetní knize — křídovou postranní cestu k tišším říčním lidem po ochladnutí mosazi zelené ruky.',
  'story:hero:mara_pilgrim_pier_tip':
    'Mara ti ukázala nízkou křídovou cestu k přívozu — tip k poutnickému můstku, když mosazné pověsti hřejí.',
};

const UNKNOWN_RECALL_CS = 'Svět si uchovává stopu tvého dřívějšího rozhodnutí.';

/** Quest / resume strip: prefer the active Echo or pilgrim beat over older Chapter One facts. */
export const QUEST_RESUME_RECALL_PRIORITY: readonly string[] = [
  'story:hero:mara_pilgrim_pier_tip',
  'story:hero:soft_ledger_pilgrim_door',
  'story:hero:echo_charm_shrine_blessing',
  'story:hero:echo_ward_fought',
  'story:hero:echo_ward_silenced',
  'story:hero:echo_ward_bound',
  'story:hero:echo_ward_complete',
  'story:hero:echo_ward_quest_accepted',
];

export function displayCampaignRecall(
  row: ScenePackageCampaignRecallFact,
  locale: Locale,
): string | null {
  const summary = String(row.summary || '').trim();
  if (!summary) return null;
  if (locale === 'en') return summary;
  const factId = String(row.fact_id || '').trim();
  return CAMPAIGN_RECALL_CS[factId] ?? UNKNOWN_RECALL_CS;
}

export function firstCampaignRecallSummary(
  rows: readonly ScenePackageCampaignRecallFact[] | undefined,
  locale: Locale,
): string | null {
  const list = rows ?? [];
  const byId = new Map(
    list
      .map(row => [String(row.fact_id || '').trim(), row] as const)
      .filter(([id]) => id.length > 0),
  );
  for (const factId of QUEST_RESUME_RECALL_PRIORITY) {
    const row = byId.get(factId);
    if (!row) continue;
    const summary = displayCampaignRecall(row, locale);
    if (summary) return summary;
  }
  for (let i = list.length - 1; i >= 0; i -= 1) {
    const summary = displayCampaignRecall(list[i], locale);
    if (summary) return summary;
  }
  return null;
}

export function displayCampaignRecallLine(
  text: string,
  rows: readonly ScenePackageCampaignRecallFact[],
  locale: Locale,
): string | null {
  const summary = text.trim();
  const row = rows.find(item => String(item.summary || '').trim() === summary);
  return row ? displayCampaignRecall(row, locale) : null;
}

import { describe, expect, it } from 'vitest';
import { formatJournalStreamResult } from '../journalFormat';
import { presentNarrationProse } from '../i18n/narrationPresent';

describe('narration presentation path', () => {
  const raw = 'You take a moment to catch your breath.\n\nV The Sunken Corridor je klid.';
  const facts = ['You explore the area but find no immediate threat.'];

  it('Adventure stream blob matches journal prose helper for CS', () => {
    const viaStream = formatJournalStreamResult(raw, facts, 'cs');
    const proseOnly = presentNarrationProse(raw, 'cs');
    expect(viaStream.startsWith(proseOnly)).toBe(true);
    expect(viaStream).toContain('Potopená chodba');
    expect(viaStream).not.toMatch(/catch your breath/i);
    expect(viaStream).toMatch(/hrozbu|Průzkum/i);
    expect(viaStream).not.toMatch(/no immediate threat/i);
  });

  it('EN path leaves narration unchanged', () => {
    const english = 'You take a moment to catch your breath.\n\nThe Sunken Corridor yawns ahead.';
    const viaStream = formatJournalStreamResult(english, facts, 'en');
    expect(viaStream).toContain('catch your breath');
    expect(viaStream).toContain('The Sunken Corridor');
  });

  it('localizes a known Caldus clue and suppresses unknown English prose in CS', () => {
    const knownReport =
      "Caldus glances at the damp prints you tracked from the flooded corridor — Mara's lantern already marked that same trail under these doors.";
    const unknownNarration =
      'He somehow already sees you mapped a floor in vaulted bells. Spend that echo inside on your first strike.';
    const viaStream = formatJournalStreamResult(
      `${knownReport}\n\n${unknownNarration}`,
      facts,
      'cs',
    );

    expect(viaStream).toContain(
      'Caldus se podívá na mokré stopy, které jsi sledoval Potopenou chodbou.',
    );
    expect(viaStream).not.toMatch(/Caldus glances|He somehow|Spend that echo/i);
    expect(viaStream).toMatch(/hrozbu/i);
  });

  it.each([
    [
      'His gaze lingers on the cracked altar before he speaks.',
      'Jeho pohled spočine na popraskaném oltáři, než promluví.',
    ],
    [
      'He knows Nib washed the pilgrim marks from the gold you took — the empty bowl still troubles him, even if the market heat is gone.',
      'Ví, že Nib smyl poutnické značky ze zlata, které sis vzal. Prázdná miska ho stále trápí, i když podezření na trhu pominulo.',
    ],
    [
      'He seems reassured by the untouched offering bowl.',
      'Zdá se, že ho uklidňuje nedotčená miska s poutnickým darem.',
    ],
    [
      'He knows Nib already paid pilgrim charity for the offering you left untouched — that market gift still steadies the shrine.',
      'Ví, že Nib už vyplatil dar poutníkům za zlato, které jsi nechal na oltáři. Tento příspěvek svatyni stále posiluje.',
    ],
    [
      'He somehow already senses you mapped a flaw in the Vault bells — spend that Echo insight on your first strike.',
      'Už vycítil, že jsi odhalil slabinu zvonů v Komnatě ozvěn. Využij toto poznání při prvním útoku.',
    ],
    [
      'He nods at the spent Echo tone still clinging to you — the first strike already used that flaw.',
      'Přikývne, když z tebe vyprchá tón střepu ozvěny. Slabinu už využil tvůj první útok.',
    ],
  ])('localizes Caldus engine response through the streamed journal: %s', (english, czech) => {
    const viaStream = formatJournalStreamResult('', [english], 'cs');
    expect(viaStream).toBe(czech);
    expect(formatJournalStreamResult('', [english], 'en')).toBe(english);
  });
});

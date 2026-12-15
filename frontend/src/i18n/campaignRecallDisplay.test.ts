import { describe, expect, it } from 'vitest';
import {
  displayCampaignRecall,
  displayCampaignRecallLine,
  firstCampaignRecallSummary,
} from './campaignRecallDisplay';

describe('campaign recall presentation', () => {
  const brokenMoonToken = {
    fact_id: 'clue:corridor:broken_moon_brass_token',
    summary:
      'You logged a brass token stamped with a broken moon in the corridor silt — a Goblin Market fence mark Mara and Nib both recognize.',
  };
  const caldusWardenReport = {
    fact_id: 'story:caldus:warden_victory_reported',
    summary: 'Caldus remembers you brought word that the Bell Warden fell.',
  };

  it('explains a known Chapter One memory in Czech by its stable fact ID', () => {
    const line = displayCampaignRecall(brokenMoonToken, 'cs');
    expect(line).toContain('mosazný žeton');
    expect(line).toContain('rozlomeným měsícem');
    expect(line).not.toContain('You logged');
  });

  it('preserves the engine summary verbatim in English', () => {
    expect(displayCampaignRecall(brokenMoonToken, 'en')).toBe(brokenMoonToken.summary);
  });

  it('localizes Caldus’s chapter coda by stable fact ID and keeps its English source line', () => {
    expect(displayCampaignRecall(caldusWardenReport, 'cs'))
      .toBe('Caldus si pamatuje, že jsi mu oznámil pád Strážce zvonu.');
    expect(displayCampaignRecall(caldusWardenReport, 'en')).toBe(caldusWardenReport.summary);
  });

  it('uses a readable Czech fallback for unknown recall IDs without leaking English', () => {
    const unknown = { fact_id: 'future:unknown:memory', summary: 'You opened a hidden door.' };
    expect(displayCampaignRecall(unknown, 'cs')).toBe('Svět si uchovává stopu tvého dřívějšího rozhodnutí.');
  });

  it('localizes a scene fact only when it matches a campaign recall row', () => {
    expect(displayCampaignRecallLine(brokenMoonToken.summary, [brokenMoonToken], 'cs'))
      .toContain('mosazný žeton');
    expect(displayCampaignRecallLine('The altar is cracked.', [brokenMoonToken], 'cs')).toBeNull();
  });

  it('selects the first non-empty recall in the current locale', () => {
    expect(firstCampaignRecallSummary([
      { fact_id: 'empty', summary: '  ' },
      brokenMoonToken,
    ], 'cs')).toContain('rozlomeným měsícem');
  });
});

import { describe, expect, it } from 'vitest';
import { clarifyOptionsFromMessage } from './clarifyOptions';

describe('clarifyOptionsFromMessage', () => {
  it('offers listen vs peek chips for cellar crack clarification', () => {
    const options = clarifyOptionsFromMessage(
      'Do you want to press an ear and listen, or try to peer through the crack?',
      'en',
    );
    expect(options.map(o => o.action)).toEqual([
      'listen at the stone panel crack',
      'peer through the crack',
    ]);
  });

  it('offers panel approach chips for multi-choice clarification', () => {
    const options = clarifyOptionsFromMessage(
      'How do you approach the panel — inspect, listen, pry, force it, or look for a brace?',
      'en',
    );
    expect(options.map(o => o.action)).toContain('inspect the stone panel');
    expect(options.map(o => o.action)).toContain('listen at the stone panel crack');
  });

  it('returns nothing for vague non-cellar clarification', () => {
    expect(clarifyOptionsFromMessage('Who do you want to talk to?', 'en')).toEqual([]);
  });

  it('does not offer cellar crack chips for a corridor listen-or-water clarification', () => {
    expect(clarifyOptionsFromMessage(
      'What exactly do you want to try in the corridor: study the wet footprints, or listen to the water?',
      'en',
    )).toEqual([]);
    expect(clarifyOptionsFromMessage(
      'Listening at the water is no longer available — try Mara or the stalker.',
      'en',
    )).toEqual([]);
  });
});

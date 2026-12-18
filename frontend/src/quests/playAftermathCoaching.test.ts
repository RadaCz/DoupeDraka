import { describe, expect, it } from 'vitest';
import type { Character } from '../types';
import { firstActionablePlayLead } from './playAftermathCoaching';

function hero(partial: Partial<Character>): Character {
  return {
    id: 'c1',
    name: 'Vela',
    character_class: 'rogue',
    location: 'The Forgotten Crypt',
    quest_flags: {},
    inventory: [],
    ...partial,
  } as Character;
}

describe('firstActionablePlayLead', () => {
  it('returns the first actionable optional lead for Play coaching', () => {
    const lead = firstActionablePlayLead(
      hero({
        quest_flags: {
          green_hand_campaign_complete: true,
          echo_ward_complete: true,
          echo_ward_silenced: true,
        },
        inventory: ['Muted brass dust'],
      }),
    );
    expect(lead?.label).toBeTruthy();
    expect(lead?.hint).toMatch(/muted brass dust/i);
  });
});
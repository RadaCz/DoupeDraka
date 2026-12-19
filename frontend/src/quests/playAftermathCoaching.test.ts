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

  it('coaches Mara pier after Soft Ledger hush-sign is spent', () => {
    const lead = firstActionablePlayLead(
      hero({
        quest_flags: {
          green_hand_campaign_complete: true,
          echo_ward_complete: true,
          echo_ward_bound: true,
          echo_charm_shrine_blessing: true,
          echo_pilgrim_hush_used: true,
          soft_ledger_pilgrim_door: true,
        },
      }),
    );
    expect(lead?.hint).toMatch(/ask Mara/i);
    expect(lead?.hint).not.toMatch(/carry the pilgrim hush-sign/i);
  });
});
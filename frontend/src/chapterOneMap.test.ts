import { describe, expect, it } from 'vitest';
import {
  firstHopToward,
  levelGateXpQuestTarget,
  mapNodeState,
  routeOpen,
} from './chapterOneMap';
import type { Character, LocationReference } from './types';

const locations: LocationReference[] = [
  { name: 'The Whispering Cellar', connections: ['The Sunken Corridor'] },
  { name: 'The Sunken Corridor', connections: ['The Whispering Cellar', 'The Vault of Echoes'] },
  { name: 'The Vault of Echoes', connections: ['The Sunken Corridor'] },
];

const hero = {
  id: '1',
  location: 'The Whispering Cellar',
  visited_locations: ['The Whispering Cellar'],
  quest_flags: {},
} as Character;

describe('chapterOneMap', () => {
  it('locks the vault until Caldus reveals the route', () => {
    expect(routeOpen('The Vault of Echoes', {})).toBe(false);
    expect(routeOpen('The Vault of Echoes', { vault_hint_given: true })).toBe(false);
    expect(routeOpen('The Vault of Echoes', { vault_unlocked: true })).toBe(true);
  });

  it('marks the next corridor as adjacent', () => {
    expect(mapNodeState('The Sunken Corridor', hero, locations)).toBe('adjacent');
  });

  it('opens the Bell Warden pit for travel once the vault is unlocked (level is boss-only)', () => {
    const flags = { vault_unlocked: true };
    expect(routeOpen("The Bell Warden's Pit", flags)).toBe(true);
    const atVault = {
      ...hero,
      level: 2,
      location: 'The Vault of Echoes',
      visited_locations: ['The Whispering Cellar', 'The Vault of Echoes'],
      quest_flags: { vault_unlocked: true },
    } as Character;
    const vaultLocations: LocationReference[] = [
      { name: 'The Whispering Cellar', connections: ['The Sunken Corridor'] },
      { name: 'The Sunken Corridor', connections: ['The Whispering Cellar', 'The Vault of Echoes'] },
      { name: 'The Vault of Echoes', connections: ['The Sunken Corridor', "The Bell Warden's Pit"] },
      { name: "The Bell Warden's Pit", connections: ['The Vault of Echoes'] },
    ];
    expect(mapNodeState("The Bell Warden's Pit", atVault, vaultLocations)).toBe('adjacent');
  });

  it('firstHopToward matches Play XP staging from the shrine', () => {
    const flags = { vault_unlocked: true };
    expect(firstHopToward('The Shrine of the Forgotten', 'The Forgotten Crypt', flags)).toBe(
      'The Vault of Echoes',
    );
    expect(firstHopToward('The Shrine of the Forgotten', 'The Bandit Camp', flags)).toBe(
      'The Goblin Market',
    );
    expect(firstHopToward('The Vault of Echoes', 'The Forgotten Crypt', flags)).toBe(
      'The Forgotten Crypt',
    );
  });

  it('levelGateXpQuestTarget keeps Quests/Map on an adjacent hop', () => {
    const flags = { vault_unlocked: true, vault_first_descent_story_awarded: true };
    expect(levelGateXpQuestTarget('The Shrine of the Forgotten', flags).location).toBe(
      'The Vault of Echoes',
    );
    expect(levelGateXpQuestTarget('The Vault of Echoes', flags).location).toBe(
      'The Forgotten Crypt',
    );
    expect(
      levelGateXpQuestTarget('The Shrine of the Forgotten', {
        ...flags,
        crypt_relic_claimed: true,
      }).location,
    ).toBe('The Goblin Market');
  });
});

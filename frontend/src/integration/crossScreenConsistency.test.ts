import { describe, expect, it } from 'vitest';
import { questStepsFromCatalog, visibleQuestTimelineForCharacter } from '../questProgress';
import { buildTravelAction, travelEligibility } from '../map/worldMap';
import type { Character, LocationReference } from '../types';

const locations: LocationReference[] = [
  { name: 'The Whispering Cellar', connections: ['The Sunken Corridor'] },
  { name: 'The Sunken Corridor', connections: ['The Whispering Cellar'] },
];

const newHero = {
  id: 'h1',
  location: 'The Whispering Cellar',
  visited_locations: ['The Whispering Cellar'],
  quest_flags: {},
} as Character;

describe('cross-screen quest consistency', () => {
  it('Overview, Quest and Adventure share spoiler-safe first objective', () => {
    const timeline = visibleQuestTimelineForCharacter(newHero, questStepsFromCatalog());
    expect(timeline.active?.label).toBe('Find out what happened to the shrine bell');
    expect(timeline.active?.label).not.toMatch(/Caldus|Nib/i);
    expect(timeline.active?.hint).toMatch(/cellar|underground/i);
  });

  it('replaces the cellar objective after the hero reaches the shrine', () => {
    const atShrine = {
      ...newHero,
      location: 'The Shrine of the Forgotten',
      visited_locations: ['The Whispering Cellar', 'The Sunken Corridor', 'The Shrine of the Forgotten'],
    };
    const timeline = visibleQuestTimelineForCharacter(atShrine, questStepsFromCatalog());
    expect(timeline.active?.hint).not.toMatch(/explore the cellar/i);
    expect(timeline.active?.label).toBe('Ask about the stolen shrine bell');
  });

  it('Map travel uses the same action pipeline wording as Play chips', () => {
    const destination = 'The Sunken Corridor';
    expect(buildTravelAction(destination)).toBe(`travel to ${destination}`);
    expect(travelEligibility(destination, newHero, locations).canTravel).toBe(true);
  });
});

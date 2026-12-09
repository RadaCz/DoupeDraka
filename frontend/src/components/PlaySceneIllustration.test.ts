import { describe, expect, it } from 'vitest';
import { locationPlateSrc, sceneKindFromLocation } from './PlaySceneIllustration';

/** Chapter One map nodes — inventory for location art commission (see design/location-art/README.md). */
const CHAPTER_ONE_PLAY_INVENTORY: Array<{
  location: string;
  sceneKind: ReturnType<typeof sceneKindFromLocation>;
  plate: string | null;
}> = [
  {
    location: 'The Whispering Cellar',
    sceneKind: 'cellar',
    plate: '/locations/whispering-cellar.webp',
  },
  { location: 'The Sunken Corridor', sceneKind: 'river', plate: null },
  { location: 'The Underground River', sceneKind: 'river', plate: null },
  { location: 'The Shrine of the Forgotten', sceneKind: 'shrine', plate: null },
  { location: 'The Goblin Market', sceneKind: 'market', plate: null },
  { location: 'The Bandit Camp', sceneKind: 'bandit', plate: null },
  { location: 'The Vault of Echoes', sceneKind: 'crypt', plate: null },
  { location: 'The Forgotten Crypt', sceneKind: 'crypt', plate: null },
  { location: "The Bell Warden's Pit", sceneKind: 'crypt', plate: null },
];

describe('locationPlateSrc', () => {
  it('maps Whispering Cellar to the painted WebP plate', () => {
    expect(sceneKindFromLocation('The Whispering Cellar')).toBe('cellar');
    expect(locationPlateSrc('The Whispering Cellar')).toBe('/locations/whispering-cellar.webp');
    expect(locationPlateSrc('Šepotící sklep')).toBe('/locations/whispering-cellar.webp');
  });

  it('chapter inventory: one painted plate, grouped SVG silhouettes otherwise', () => {
    for (const row of CHAPTER_ONE_PLAY_INVENTORY) {
      expect(sceneKindFromLocation(row.location)).toBe(row.sceneKind);
      expect(locationPlateSrc(row.location)).toBe(row.plate);
    }
    const painted = CHAPTER_ONE_PLAY_INVENTORY.filter(row => row.plate);
    expect(painted).toHaveLength(1);
  });

  it('prefers a canonical location-name plate over the shared sceneKind fallback', () => {
    expect(locationPlateSrc('The Whispering Cellar')).toBe('/locations/whispering-cellar.webp');
    expect(locationPlateSrc('The Sunken Corridor')).toBeNull();
  });
});
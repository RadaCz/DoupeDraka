import { describe, expect, it } from 'vitest';
import { locationPlateSrc, sceneKindFromLocation } from './PlaySceneIllustration';

describe('locationPlateSrc', () => {
  it('maps Whispering Cellar to the painted WebP plate', () => {
    expect(sceneKindFromLocation('The Whispering Cellar')).toBe('cellar');
    expect(locationPlateSrc('The Whispering Cellar')).toBe('/locations/whispering-cellar.webp');
    expect(locationPlateSrc('Šepotící sklep')).toBe('/locations/whispering-cellar.webp');
  });

  it('keeps SVG fallback for locations without shipped plates', () => {
    expect(locationPlateSrc('Goblin Market')).toBeNull();
    expect(locationPlateSrc('Sunken Corridor')).toBeNull();
  });
});

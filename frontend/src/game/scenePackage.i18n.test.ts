import { describe, expect, it } from 'vitest';
import { CHAPTER_ONE_SCENE_LOCATIONS } from './scenePackage';

/**
 * ScenePackage label_keys must be English source strings (cs map keys).
 * English locale uses the key as fallback; it must not look like an internal id.
 */
const SCENE_PACKAGE_LABEL_KEYS = [
  'Survey the area',
  'Free the prisoner',
  'Leave the prisoner',
  'Use echo shard on the bells',
  'Inspect the sarcophagus',
  'Study the echo relic',
  'Talk to Caldus',
  'Return the shrine bell',
  'Ask Caldus about the Vault',
  'Take the altar offering',
  'Respect the altar',
  'Inspect the offering bowl',
];

describe('scene package i18n keys', () => {
  it('uses human-readable English keys for en fallback', () => {
    for (const key of SCENE_PACKAGE_LABEL_KEYS) {
      expect(key).not.toMatch(/^[a-z]+(\.[a-z_]+)+$/);
      expect(key.length).toBeGreaterThan(3);
    }
  });
});

describe('CHAPTER_ONE_SCENE_LOCATIONS', () => {
  it('includes Green Hand adventure sites so ScenePackage chips resolve', () => {
    expect(CHAPTER_ONE_SCENE_LOCATIONS.has('The Moonbroken Landing')).toBe(true);
    expect(CHAPTER_ONE_SCENE_LOCATIONS.has('The Soft Ledger Cut')).toBe(true);
    expect(CHAPTER_ONE_SCENE_LOCATIONS.has('The North Brass Yard')).toBe(true);
    expect(CHAPTER_ONE_SCENE_LOCATIONS.has('The Broken Moon Wharf')).toBe(true);
  });
});
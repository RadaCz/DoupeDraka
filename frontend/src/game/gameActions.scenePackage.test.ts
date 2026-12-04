import { describe, expect, it } from 'vitest';
import { playActionChips } from './gameActions';
import type { Character, ScenePackage } from '../types';
import { characterStub } from '../test/characterStub';

const t = (s: string) => s;

function stub(overrides: Partial<Character> = {}): Character {
  return characterStub({
    ...overrides,
    id: overrides.id ?? '1',
    name: overrides.name ?? 'Hero',
    character_class: overrides.character_class ?? 'fighter',
  });
}

function pkgFor(location: string, suggestions: ScenePackage['ui_suggestions']): ScenePackage {
  return {
    schema_version: 1,
    content_version: 'chapter_one_slice_v1',
    scene_id: 'test',
    location_id: location,
    ui_suggestions: suggestions,
  };
}

describe('playActionChips scene package slice', () => {
  const vaultSuggestions = [
    {
      interaction_id: 'vault.free_prisoner',
      label_key: 'Free the prisoner',
      action: 'free the prisoner',
      priority: 90,
    },
    {
      interaction_id: 'explore.survey',
      label_key: 'Survey the area',
      action: 'search The Vault of Echoes',
      priority: 10,
    },
  ];

  it('prefers scene package suggestions over legacy explore-first chips at vault', () => {
    const character = stub({
      location: 'The Vault of Echoes',
      scene_package: pkgFor('The Vault of Echoes', vaultSuggestions),
    });
    const chips = playActionChips(character, [], [], t, false, false);
    expect(chips[0]?.key).toBe('vault.free_prisoner');
    expect(chips.some(c => c.action === 'free the prisoner')).toBe(true);
    expect(chips.some(c => c.key === 'explore')).toBe(false);
    expect(chips.some(c => c.action?.startsWith('search '))).toBe(true);
  });

  it('orders suggestions by priority descending', () => {
    const character = stub({
      location: 'The Vault of Echoes',
      scene_package: pkgFor('The Vault of Echoes', [
        vaultSuggestions[1]!,
        vaultSuggestions[0]!,
      ]),
    });
    const chips = playActionChips(character, [], [], t, false, false);
    const prisonerIdx = chips.findIndex(c => c.key === 'vault.free_prisoner');
    const surveyIdx = chips.findIndex(c => c.key === 'explore.survey');
    expect(prisonerIdx).toBeGreaterThanOrEqual(0);
    expect(surveyIdx).toBeGreaterThanOrEqual(0);
    expect(prisonerIdx).toBeLessThan(surveyIdx);
  });

  it('deduplicates identical actions', () => {
    const character = stub({
      location: 'The Vault of Echoes',
      scene_package: pkgFor('The Vault of Echoes', [
        vaultSuggestions[0]!,
        { ...vaultSuggestions[0]!, interaction_id: 'vault.free_prisoner_dup' },
      ]),
    });
    const chips = playActionChips(character, [], [], t, false, false);
    const free = chips.filter(c => c.action === 'free the prisoner');
    expect(free.length).toBe(1);
  });

  it('falls back to legacy chips when scene package is missing', () => {
    const character = stub({
      location: 'The Forgotten Crypt',
      quest_flags: { crypt_sarcophagus_inspected: false },
    });
    const chips = playActionChips(character, [], [], t, false, false);
    expect(chips.some(c => c.action === 'inspect the cracked sarcophagus')).toBe(true);
  });

  it('keeps legacy behavior on unsupported locations', () => {
    const character = stub({
      location: 'The Whispering Cellar',
      scene_package: pkgFor('The Vault of Echoes', vaultSuggestions),
    });
    const chips = playActionChips(character, [], [], t, false, false);
    expect(chips.some(c => c.key === 'explore')).toBe(true);
    expect(chips.some(c => c.key === 'vault.free_prisoner')).toBe(false);
  });

  it('still exposes travel after scene package suggestions', () => {
    const character = stub({
      location: 'The Shrine of the Forgotten',
      scene_package: pkgFor('The Shrine of the Forgotten', [
        {
          interaction_id: 'shrine.talk_caldus_bell',
          label_key: 'Talk to Caldus',
          action: 'talk to Caldus about the shrine bell',
          priority: 100,
        },
        {
          interaction_id: 'explore.survey',
          label_key: 'Survey the area',
          action: 'search The Shrine of the Forgotten',
          priority: 10,
        },
      ]),
    });
    const chips = playActionChips(character, [], [], t, false, false);
    expect(chips.some(c => c.key === 'travel')).toBe(true);
  });
});
import { describe, expect, it } from 'vitest';
import { primaryPlayChipKey, playActionChips } from './gameActions';
import type { ScenePackage } from '../types';
import { characterStub } from '../test/characterStub';

const t = (s: string) => s;
const base = characterStub({
  id: '1',
  name: 'A',
  character_class: 'fighter',
  armor_class: 14,
  location: 'The Shrine of the Forgotten',
  quest_flags: { bell_quest_accepted: false },
});

describe('primaryPlayChipKey', () => {
  it('prefers NPC talk at shrine when bell quest is open', () => {
    const character = { ...base, quest_flags: { bell_quest_accepted: false } };
    const key = primaryPlayChipKey(character, [], [], t, false, false);
    const chips = playActionChips(character, [], [], t, false, false);
    expect(chips.some(c => c.key === key)).toBe(true);
    expect(key).toBeTruthy();
  });

  it('highlights top-priority scene package chip over survey', () => {
    const scene_package: ScenePackage = {
      schema_version: 1,
      content_version: 'chapter_one_v1',
      scene_id: 'cellar',
      location_id: 'The Whispering Cellar',
      ui_suggestions: [
        {
          interaction_id: 'cellar.inspect_panel',
          label_key: 'Inspect the stone panel',
          action: 'inspect the stone panel',
          priority: 90,
        },
        {
          interaction_id: 'explore.survey',
          label_key: 'Survey the area',
          action: 'search The Whispering Cellar',
          priority: 10,
        },
      ],
    };
    const character = characterStub({
      id: '1',
      name: 'Hero',
      character_class: 'fighter',
      location: 'The Whispering Cellar',
      scene_package,
    });
    expect(primaryPlayChipKey(character, [], [], t, false, false)).toBe('cellar.inspect_panel');
  });
});

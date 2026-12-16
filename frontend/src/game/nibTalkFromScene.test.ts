import { describe, expect, it } from 'vitest';
import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';
import type { ScenePackage } from '../types';
import { characterStub } from '../test/characterStub';
import {
  nibTalkActionHintFromScene,
  nibTalkChipFromSceneHint,
} from './nibTalkFromScene';
import { resolveNpcTalkAction } from './gameActions';

const t = (value: string) => value;

function marketPkg(overrides: Partial<ScenePackage> = {}): ScenePackage {
  return {
    schema_version: 1,
    content_version: 'chapter_one_v1',
    scene_id: 'market.test',
    location_id: 'The Goblin Market',
    ui_suggestions: [],
    npcs_present: [
      {
        npc_id: 'nib',
        display_name: 'Nib',
        role: 'trader',
        talk_available: true,
        talk_action_hint: 'ask Nib about the shrine bell',
      },
    ],
    interactions: [
      {
        interaction_id: 'market.bluff_nib_bell',
        label: 'Bluff Nib',
        category: 'talk',
        suggested_action_text: 'ask Nib about the shrine bell; bluff',
        outcomes_summary: 'Deception vs DC 12; one attempt.',
      },
    ],
    ...overrides,
  };
}

describe('nibTalkFromScene', () => {
  it('reads talk_action_hint from scene package', () => {
    const character = characterStub({
      id: '1',
      name: 'Hero',
      character_class: 'rogue',
      location: 'The Goblin Market',
      scene_package: marketPkg(),
    });
    expect(nibTalkActionHintFromScene(character)).toBe('ask Nib about the shrine bell');
  });

  it('uses interaction label and outcomes_summary when present', () => {
    const character = characterStub({
      id: '1',
      name: 'Hero',
      character_class: 'rogue',
      location: 'The Goblin Market',
      quest_flags: { bell_quest_accepted: true },
      scene_package: marketPkg({
        npcs_present: [
          {
            npc_id: 'nib',
            display_name: 'Nib',
            role: 'trader',
            talk_available: true,
            talk_action_hint: 'ask Nib about the shrine bell; bluff',
          },
        ],
      }),
    });
    const chip = nibTalkChipFromSceneHint(
      character,
      nibTalkActionHintFromScene(character)!,
      t,
    );
    expect(chip).toMatchObject({
      label: 'Bluff Nib',
      action: 'ask Nib about the shrine bell; bluff',
      blurb: 'Deception vs DC 12; one attempt.',
    });
    expect(resolveNpcTalkAction(character, t)?.action).toBe(chip.action);
  });
});

describe('nib bell frontend contract', () => {
  it('does not reintroduce preferredNibBellSocialAction decision tree in gameActions', () => {
    const root = dirname(fileURLToPath(import.meta.url));
    const gameActions = readFileSync(join(root, 'gameActions.ts'), 'utf8');
    expect(gameActions).not.toMatch(/preferredNibBellSocialAction/);
    expect(gameActions).not.toMatch(/nib_bell_persuasion_failed/);
    expect(gameActions).not.toMatch(/nib_bell_deception_used/);
    expect(gameActions).not.toMatch(/nib_bell_intimidation_used/);
  });

  it('keeps nibTalkFromScene free of quest-flag branching', () => {
    const root = dirname(fileURLToPath(import.meta.url));
    const source = readFileSync(join(root, 'nibTalkFromScene.ts'), 'utf8');
    expect(source).not.toMatch(/quest_flags/);
    expect(source).not.toMatch(/nib_bell_/);
    expect(source).not.toMatch(/skill_proficiencies/);
  });
});
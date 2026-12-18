import { describe, expect, it } from 'vitest';
import type { ScenePackage } from '../types';
import { playChipRowsFromScenePackage } from './scenePackage';

describe('playChipRowsFromScenePackage', () => {
  it('falls back to interactions when ui_suggestions is empty', () => {
    const pkg: ScenePackage = {
      schema_version: 1,
      content_version: 'chapter_one_slice_v1',
      scene_id: 'crypt',
      location_id: 'The Forgotten Crypt',
      ui_suggestions: [],
      interactions: [
        {
          interaction_id: 'crypt.revisit_claw_marks_after_echo',
          label: 'Study the claw marks on the lid',
          category: 'inspect',
          suggested_action_text: 'inspect the claw marks on the sarcophagus lid',
        },
      ],
    };
    const rows = playChipRowsFromScenePackage(pkg);
    expect(rows).toHaveLength(1);
    expect(rows[0]?.interaction_id).toBe('crypt.revisit_claw_marks_after_echo');
  });
});
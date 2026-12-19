import { describe, expect, it } from 'vitest';
import { chapterOneQuestProgress, visibleQuestTimeline } from './questProgress';

describe('chapterOneQuestProgress', () => {
  it('starts with the Caldus quest', () => {
    const { next } = chapterOneQuestProgress({});
    expect(next?.id).toBe('bell_quest_accepted');
  });

  it('treats bell_found as acquired', () => {
    const { next } = chapterOneQuestProgress({
      bell_quest_accepted: true,
      bell_found: true,
    });
    expect(next?.id).toBe('bell_quest_complete');
  });

  it('keeps the Caldus report open after the Warden falls', () => {
    const { next, steps } = chapterOneQuestProgress({ chapter_one_complete: true });
    expect(next?.id).toBe('caldus_warden_victory_reported');
    expect(next?.label).toMatch(/Tell Caldus/i);
    const chapterCoreDone = steps.filter(
      step => !step.id.startsWith('green_hand_')
        && !step.id.startsWith('broken_moon_')
        && !step.id.startsWith('river_brass_')
        && !step.id.startsWith('echo_ward_'),
    );
    expect(
      chapterCoreDone
        .filter(step => step.id !== 'caldus_warden_victory_reported')
        .every(step => step.status === 'done'),
    ).toBe(true);
  });

  it('opens the Green Hand quest after reporting the Warden fall to Caldus', () => {
    const { next } = chapterOneQuestProgress({
      chapter_one_complete: true,
      caldus_warden_victory_reported: true,
    });
    expect(next?.id).toBe('green_hand_quest_accepted');
  });
});

describe('visibleQuestTimeline', () => {
  it('hides Nib/Caldus spoilers before the quest is accepted', () => {
    const { active, done, teaser } = visibleQuestTimeline({});
    expect(done).toHaveLength(0);
    expect(active?.label).toMatch(/shrine bell/i);
    expect(active?.label).not.toMatch(/Nib|Caldus/i);
    expect(active?.hint).toMatch(/cellar|underground/i);
    expect(teaser).toBeTruthy();
  });

  it('replaces the cellar survey once the hero has reached the shrine', () => {
    const { active } = visibleQuestTimeline({}, undefined, {
      location: 'The Shrine of the Forgotten',
      visitedLocations: ['The Whispering Cellar', 'The Shrine of the Forgotten'],
    });
    expect(active?.label).toBe('Ask about the stolen shrine bell');
    expect(active?.hint).toMatch(/reached the shrine/i);
    expect(active?.hint).not.toMatch(/explore the cellar/i);
    expect(active?.location).toBe('The Shrine of the Forgotten');
  });

  it('points onward after leaving the cellar and before the shrine', () => {
    const { active } = visibleQuestTimeline({}, undefined, {
      location: 'The Sunken Corridor',
      visitedLocations: ['The Whispering Cellar', 'The Sunken Corridor'],
    });
    expect(active?.hint).toMatch(/behind you/i);
    expect(active?.hint).not.toMatch(/explore the cellar/i);
  });

  it('prefers engine silt-heart objective over stale Caldus Warden coda on Overview', () => {
    const { active } = visibleQuestTimeline(
      {
        chapter_one_complete: true,
        green_hand_campaign_complete: true,
        echo_ward_complete: true,
        silt_heart_echo_settled: true,
      },
      undefined,
      {
        main_quest_step_id: 'caldus_warden_victory_reported',
        objective_label: 'Tell Caldus the silt-heart stilled',
        objective_hint:
          'Return to the Shrine of the Forgotten — Caldus closes the river ledger.',
        objective_location: 'The Shrine of the Forgotten',
      },
    );
    expect(active?.label).toMatch(/silt-heart stilled/i);
    expect(active?.label).not.toMatch(/Warden fell/i);
  });

  it('shows packaged objective after continuation spine is complete', () => {
    const { active } = visibleQuestTimeline(
      {
        chapter_one_complete: true,
        caldus_warden_victory_reported: true,
        green_hand_quest_accepted: true,
        green_hand_quest_complete: true,
        green_hand_courier_met: true,
        green_hand_north_yard_known: true,
        green_hand_adventure_complete: true,
        broken_moon_wharf_complete: true,
        green_hand_camp_fallout_complete: true,
        river_brass_scavenge_complete: true,
        green_hand_coda_ready: true,
        green_hand_campaign_complete: true,
        echo_ward_quest_accepted: true,
        echo_ward_complete: true,
        silt_heart_echo_settled: true,
        waterway_river_ledger_closed: true,
        waterway_pilgrim_watch_complete: true,
        soft_ledger_silt_crossing_hush: true,
      },
      undefined,
      {
        objective_label: "Collect the Soft Ledger hush at Nib's stall",
        objective_hint: 'Talk to Nib at the Goblin Market.',
        objective_location: 'The Goblin Market',
      },
    );
    expect(active?.label).toMatch(/Soft Ledger hush/i);
    expect(active?.hint).toMatch(/Nib/i);
  });

  it('prefers ScenePackage objective copy over the cellar fallback', () => {
    const { active } = visibleQuestTimeline({}, undefined, {
      location: 'The Shrine of the Forgotten',
      objective_label: 'Ask about the stolen shrine bell',
      objective_hint: 'You reached the shrine. Ask what happened to the bell.',
      objective_location: 'The Shrine of the Forgotten',
    });
    expect(active?.label).toBe('Ask about the stolen shrine bell');
    expect(active?.hint).not.toMatch(/explore the cellar/i);
  });

  it('prefers engine yard objective over stale JSON when Vex persuade failed', () => {
    const { active } = visibleQuestTimeline(
      {
        chapter_one_complete: true,
        caldus_warden_victory_reported: true,
        green_hand_quest_accepted: true,
        green_hand_quest_complete: true,
        green_hand_courier_met: true,
        green_hand_north_yard_known: true,
        green_hand_brass_yard_arrived: true,
        green_hand_vex_persuade_failed: true,
        green_hand_customer_rate: true,
      },
      undefined,
      {
        main_quest_step_id: 'green_hand_adventure_complete',
        objective_label: "End Vex's brass racket",
        objective_hint:
          'Vex already refused persuasion at the North Brass Yard. Pay 12 gp hush, investigate the manifests, or fight — words will not work again.',
        objective_location: 'The North Brass Yard',
      },
    );
    expect(active?.hint).toMatch(/refused persuasion/i);
    expect(active?.hint).not.toMatch(/travel to the north brass yard/i);
    expect(active?.hint).not.toMatch(/negotiate/i);
  });

  it('shows vault descent after vault is unlocked', () => {
    const { active } = visibleQuestTimeline({
      bell_quest_accepted: true,
      bell_acquired: true,
      bell_quest_complete: true,
      vault_hint_given: true,
      vault_unlocked: true,
    }, undefined, null, 3);
    expect(active?.id).toBe('vault_first_descent');
    expect(active?.location).toBe('The Vault of Echoes');
    expect(active?.hint).toMatch(/from the shrine/i);
    expect(active?.hint).toMatch(/level 3/i);
  });

  it('under level 3 right after vault unlock points Overview at crypt prep, not descend-only', () => {
    const { active } = visibleQuestTimeline({
      bell_quest_accepted: true,
      bell_acquired: true,
      bell_quest_complete: true,
      vault_hint_given: true,
      vault_unlocked: true,
    }, undefined, { location: 'The Shrine of the Forgotten' }, 1);
    expect(active?.label).toMatch(/Reach level 3/i);
    expect(active?.hint).toMatch(/crypt relic|Forgotten Crypt/i);
    expect(active?.hint).not.toMatch(/^Descend into the Vault of Echoes for the first descent/i);
  });

  it('rewrites the Warden objective under level 3 to name XP paths', () => {
    const { active } = visibleQuestTimeline({
      bell_quest_accepted: true,
      bell_acquired: true,
      bell_quest_complete: true,
      vault_hint_given: true,
      vault_unlocked: true,
      vault_first_descent_story_awarded: true,
    }, undefined, { location: 'The Vault of Echoes' }, 2);
    expect(active?.id).toBe('chapter_one_complete');
    expect(active?.label).toMatch(/Reach level 3/i);
    expect(active?.location).toBe('The Forgotten Crypt');
    expect(active?.hint).toMatch(/crypt relic|Forgotten Crypt/i);
  });

  it('under level 3 from the shrine aims Map/Quests at the Vault first hop toward the crypt', () => {
    const { active } = visibleQuestTimeline({
      bell_quest_accepted: true,
      bell_acquired: true,
      bell_quest_complete: true,
      vault_hint_given: true,
      vault_unlocked: true,
      vault_first_descent_story_awarded: true,
    }, undefined, { location: 'The Shrine of the Forgotten' }, 2);
    expect(active?.location).toBe('The Vault of Echoes');
    expect(active?.hint).toMatch(/Vault of Echoes|crypt relic/i);
    expect(active?.location).not.toBe('The Forgotten Crypt');
  });

  it('under level 3 from the shrine aims bandit prep at the Market first hop', () => {
    const { active } = visibleQuestTimeline({
      bell_quest_accepted: true,
      bell_acquired: true,
      bell_quest_complete: true,
      vault_hint_given: true,
      vault_unlocked: true,
      vault_first_descent_story_awarded: true,
      crypt_relic_claimed: true,
    }, undefined, { location: 'The Shrine of the Forgotten' }, 2);
    expect(active?.location).toBe('The Goblin Market');
    expect(active?.hint).toMatch(/Goblin Market|Bandit Camp/i);
  });

  it('mirrors chronicle coaching after Green Hand brass war closes', () => {
    const { active } = visibleQuestTimeline({
      chapter_one_complete: true,
      green_hand_campaign_complete: true,
    });
    expect(active?.label).toMatch(/Green Hand brass war closed/i);
    expect(active?.hint).toMatch(/Echo Ward/i);
  });

  it('names Echo Ward offer on Play after GH complete', () => {
    const { active } = visibleQuestTimeline({
      chapter_one_complete: true,
      green_hand_campaign_complete: true,
      echo_ward_quest_offered: true,
    });
    expect(active?.label).toMatch(/Ask Caldus about the Echo Ward/i);
    expect(active?.hint).toMatch(/Ask Caldus about the Echo Ward/i);
  });

  it('does not tell the player to travel when already in the Forgotten Crypt', () => {
    const { active } = visibleQuestTimeline(
      {
        chapter_one_complete: true,
        green_hand_campaign_complete: true,
        echo_ward_quest_accepted: true,
      },
      undefined,
      { location: 'The Forgotten Crypt' },
    );
    expect(active?.label).toMatch(/Face the Echo Ward/i);
    expect(active?.hint).toMatch(/Study it|Study the Echo Ward/i);
    expect(active?.hint).not.toMatch(/Travel to the Forgotten Crypt/i);
  });

  it('points to Caldus for the vault step after the bell is returned', () => {
    const { active } = visibleQuestTimeline({
      bell_quest_accepted: true,
      bell_acquired: true,
      bell_quest_complete: true,
    });
    expect(active?.id).toBe('vault_hint_given');
    expect(active?.location).toBe('The Shrine of the Forgotten');
    expect(active?.hint).toMatch(/Caldus/i);
    expect(active?.hint).not.toMatch(/Sunken Corridor/i);
  });
});

import { fireEvent, render, screen } from '@testing-library/react';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { LocaleProvider } from '../i18n';
import { LevelUpModal } from '../components/TurnMoments';
import type { Character } from '../types';
import { noticeFromLevelUp } from './turnMoments';

const character = (overrides: Partial<Character> = {}): Character => ({
  id: 'hero-1',
  name: 'Rada',
  race: 'halfling',
  character_class: 'cleric',
  level: 4,
  abilities: {
    strength: 10,
    dexterity: 14,
    constitution: 14,
    intelligence: 10,
    wisdom: 16,
    charisma: 12,
  },
  pending_ability_score_improvement: true,
  ...overrides,
} as Character);

function renderChoice(hero = character(), locale: 'en' | 'cs' = 'en') {
  localStorage.setItem('app_locale', locale);
  const onChoose = vi.fn();
  const onDismiss = vi.fn();
  render(
    <LocaleProvider>
      <LevelUpModal
        notice={null}
        character={hero}
        busy={false}
        choiceSaving={false}
        onChoose={onChoose}
        onDismiss={onDismiss}
      />
    </LocaleProvider>,
  );
  return { onChoose, onDismiss };
}

describe('LevelUpModal ability improvement', () => {
  beforeEach(() => localStorage.clear());

  it('restores a pending choice and submits a focused +2 through the action pipeline', () => {
    const { onChoose, onDismiss } = renderChoice();

    expect(screen.getByRole('dialog')).toBeInTheDocument();
    expect(screen.getByRole('heading', { name: 'Level 4' })).toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Apply growth' })).toBeDisabled();
    expect(screen.getByRole('button', { name: /Strength, score 10/ })).toBeEnabled();
    const wisdom = screen.getByRole('button', { name: 'Wisdom, score 16, modifier +3' });
    fireEvent.click(wisdom);
    expect(wisdom).toHaveAttribute('aria-pressed', 'true');
    fireEvent.click(screen.getByRole('button', { name: 'Apply growth' }));

    expect(onChoose).toHaveBeenCalledWith('Improve Wisdom by 2');
    expect(onDismiss).not.toHaveBeenCalled();
  });

  it('supports two distinct +1 choices in Czech and respects the score cap', () => {
    const { onChoose } = renderChoice(character({
      abilities: {
        strength: 20,
        dexterity: 14,
        constitution: 14,
        intelligence: 10,
        wisdom: 15,
        charisma: 12,
      },
    }), 'cs');

    fireEvent.click(screen.getByRole('button', { name: 'Rozvíjej dvě (+1 ke každé)' }));
    expect(screen.getByRole('button', { name: /Síla, hodnota 20/ })).toBeDisabled();
    fireEvent.click(screen.getByRole('button', { name: 'Moudrost, hodnota 15, modifikátor +2' }));
    expect(screen.getByRole('button', { name: 'Potvrdit růst' })).toBeDisabled();
    fireEvent.click(screen.getByRole('button', { name: 'Obratnost, hodnota 14, modifikátor +2' }));
    fireEvent.click(screen.getByRole('button', { name: 'Potvrdit růst' }));

    expect(onChoose).toHaveBeenCalledWith('Zvyš Moudrost a Obratnost o 1');
  });

  it('shows the engine-confirmed stat and derived-resource changes', () => {
    localStorage.setItem('app_locale', 'en');
    render(
      <LocaleProvider>
        <LevelUpModal
          notice={{
            level: 4,
            hpGained: 4,
            levelUpGained: false,
            abilityScoreImprovements: [{
              ability: 'wisdom',
              before_score: 16,
              after_score: 18,
              before_modifier: 3,
              after_modifier: 4,
            }],
            constitutionHpGain: 4,
            armorClassBefore: 16,
            armorClassAfter: 17,
          }}
          character={character({ pending_ability_score_improvement: false })}
          busy={false}
          choiceSaving={false}
          onChoose={() => {}}
          onDismiss={() => {}}
        />
      </LocaleProvider>,
    );

    expect(screen.getByRole('heading', { name: 'Growth applied' })).toBeInTheDocument();
    expect(screen.getByText('Wisdom increased from 16 (+3) to 18 (+4).')).toBeInTheDocument();
    expect(screen.getByText('Constitution increased maximum and current HP by 4.')).toBeInTheDocument();
    expect(screen.getByText('Defense changed from 16 to 17.')).toBeInTheDocument();
  });
});

describe('noticeFromLevelUp', () => {
  it('creates a confirmation notice for a persisted ability choice without another level', () => {
    const before = character({ pending_ability_score_improvement: true, max_hp: 24 });
    const after = character({
      pending_ability_score_improvement: false,
      max_hp: 28,
      max_spell_slots: { '1': 4 },
    });
    const notice = noticeFromLevelUp(before, after, {
      ability_score_improvements: [{
        ability: 'constitution',
        before_score: 14,
        after_score: 16,
        before_modifier: 2,
        after_modifier: 3,
      }],
      constitution_hp_gain: 4,
      armor_class_before: 16,
      armor_class_after: 16,
    });

    expect(notice).toMatchObject({
      level: 4,
      levelUpGained: false,
      hpGained: 4,
      constitutionHpGain: 4,
      abilityScoreImprovements: [{ ability: 'constitution', before_score: 14, after_score: 16 }],
    });
    expect(notice).not.toHaveProperty('spellSlotSummary');
  });

  it('does not make a turn-moment notice for a pending choice alone', () => {
    const hero = character();
    expect(noticeFromLevelUp(hero, hero)).toBeNull();
  });
});

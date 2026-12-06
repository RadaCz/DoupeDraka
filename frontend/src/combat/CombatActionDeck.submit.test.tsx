import { describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen } from '@testing-library/react';
import { CombatActionDeck } from './CombatUI';
import { LocaleProvider } from '../i18n';
import type { Character, Spell } from '../types';

function renderDeck(ui: React.ReactElement) {
  return render(<LocaleProvider>{ui}</LocaleProvider>);
}

const spells: Spell[] = [
  {
    name: 'Fire Bolt',
    level: 0,
    school: 'Evocation',
    casting_time: '1 action',
    range: '120 feet',
    components: 'V, S',
    duration: 'Instantaneous',
    description: 'Ranged spell attack.',
    effect_modeled: true,
  },
];

const wizard: Character = {
  id: '1',
  name: 'Zap',
  race: 'human',
  character_class: 'wizard',
  abilities: { strength: 8, dexterity: 14, constitution: 12, intelligence: 16, wisdom: 10, charisma: 10 },
  level: 1,
  hp: 8,
  max_hp: 8,
  armor_class: 12,
  mana: 0,
  max_mana: 0,
  xp: 0,
  gold: 0,
  inventory: [],
  location: 'The Whispering Cellar',
  in_combat: true,
  combat_turn: 'player',
  combatant: {
    name: 'Goblin scout',
    hp: 6,
    max_hp: 6,
    armor_class: 13,
    attack_bonus: 4,
    damage: '1d6',
  },
  spell_slots: { '1': 2 },
  max_spell_slots: { '1': 2 },
  known_spells: ['Fire Bolt'],
  prepared_spells: ['Fire Bolt'],
  spellcasting_ability: 'intelligence',
  quest_flags: {},
  difficulty: 'normal',
  tone: 'balanced',
  humor: 'serious',
  verbose: false,
};

describe('CombatActionDeck submit contract', () => {
  it('sends canonical cast string and disables while busy', () => {
    const onAction = vi.fn();
    const { rerender } = renderDeck(
      <CombatActionDeck character={wizard} spells={spells} busy={false} onAction={onAction} />,
    );
    fireEvent.click(screen.getByRole('button', { name: /Cast spell/i }));
    fireEvent.click(screen.getByRole('button', { name: 'Fire Bolt' }));
    expect(onAction).toHaveBeenCalledWith('cast Fire Bolt at Goblin scout');

    rerender(
      <LocaleProvider>
        <CombatActionDeck character={wizard} spells={spells} busy onAction={onAction} />
      </LocaleProvider>,
    );
    expect(screen.getByRole('button', { name: /Cast spell/i })).toBeDisabled();
  });
});
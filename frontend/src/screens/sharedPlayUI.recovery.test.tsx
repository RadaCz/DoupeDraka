import { fireEvent, render, screen } from '@testing-library/react';
import { describe, expect, it, vi } from 'vitest';
import { LocaleProvider } from '../i18n';
import type { Character } from '../types';
import '../styles.css';
import { PlayJournal } from './sharedPlayUI';

const sampleCharacter: Character = {
  id: 'hero-1',
  name: 'Rada',
  race: 'human',
  character_class: 'ranger',
  level: 1,
  abilities: { strength: 10, dexterity: 15, constitution: 14, intelligence: 8, wisdom: 13, charisma: 12 },
  hp: 12,
  max_hp: 12,
  armor_class: 14,
  mana: 3,
  max_mana: 3,
  xp: 0,
  gold: 0,
  inventory: [],
  location: 'The Whispering Cellar',
  in_combat: false,
  combatant: null,
  spell_slots: {},
  max_spell_slots: {},
  known_spells: [],
  prepared_spells: [],
  spellcasting_ability: '',
  difficulty: 'normal',
  tone: 'balanced',
  humor: 'rare',
  verbose: true,
};

const PENDING_TURN_RECOVERY_CS =
  'Poslední akce se možná nedokončila. Zkus to znovu – nic se nezapočítá dvakrát.';

describe('PlayJournal action outcome vs narrator wait', () => {
  it('hides narrator thinking strip while Action Outcome panel is active', () => {
    render(
      <LocaleProvider>
        <PlayJournal
          character={sampleCharacter}
          economy={null}
          events={[{ id: 1, created_at: '2026-01-01T00:00:00.000Z', action: 'leave', result: 'x' }]}
          busy
          turnPhase="resolved"
          narrationStatus={null}
          actionFeedback={{ status: 'clarification', message: 'The captive is still chained.' }}
          locations={[]}
          onAction={vi.fn()}
        />
      </LocaleProvider>,
    );
    expect(screen.queryByText(/narrator is shaping|vypravěč/i)).not.toBeInTheDocument();
  });
});

describe('PlayJournal pending recovery', () => {
  it('shows Czech recovery copy and Zkusit znovu without idempotency jargon', () => {
    localStorage.setItem('app_locale', 'cs');
    const onResume = vi.fn();
    render(
      <LocaleProvider>
        <PlayJournal
          character={sampleCharacter}
          economy={null}
          events={[]}
          busy={false}
          turnPhase="recovering"
          narrationStatus={null}
          locations={[]}
          onAction={vi.fn()}
          onResumePending={onResume}
        />
      </LocaleProvider>,
    );

    expect(screen.getByText(PENDING_TURN_RECOVERY_CS)).toBeInTheDocument();
    expect(PENDING_TURN_RECOVERY_CS).toContain('\u2013');
    expect(screen.queryByText(/klíčem|klicem|idempotenc/i)).not.toBeInTheDocument();
    const retry = screen.getByRole('button', { name: 'Zkusit znovu' });
    expect(retry).toHaveClass('ghost');
    expect(retry.closest('.pending-turn-recovery-actions')).toBeTruthy();
    fireEvent.click(retry);
    expect(onResume).toHaveBeenCalledTimes(1);
  });
});
import type { ReactElement } from 'react';
import { describe, expect, it } from 'vitest';
import { render, screen } from '@testing-library/react';
import { LocaleProvider } from '../i18n';
import { QuestChronicle } from './QuestChronicle';
import type { Character } from '../types';

const pitReadyFlags = {
  bell_quest_accepted: true,
  bell_acquired: true,
  bell_found: true,
  bell_quest_complete: true,
  vault_hint_given: true,
  vault_unlocked: true,
  vault_first_descent_story_awarded: true,
};

function hero(level: number): Character {
  return {
    id: '1',
    name: 'Test',
    level,
    location: 'The Vault of Echoes',
    quest_flags: pitReadyFlags,
  } as unknown as Character;
}

function renderQuest(ui: ReactElement) {
  return render(<LocaleProvider>{ui}</LocaleProvider>);
}

function withQuestContext(
  character: Character,
  quest_context: NonNullable<Character['scene_package']>['quest_context'],
): Character {
  return {
    ...character,
    scene_package: {
      schema_version: 1,
      content_version: 'test',
      scene_id: 'test',
      location_id: character.location ?? '',
      ui_suggestions: [],
      quest_context,
    },
  };
}

describe('QuestChronicle Bell Warden objective', () => {
  it('shows the level-prep goal and level gate for a level-2 hero', () => {
    renderQuest(<QuestChronicle character={hero(2)} />);
    expect(screen.getByTestId('quest-resume-card')).toBeInTheDocument();
    expect(screen.getByTestId('quest-resume-location')).toHaveTextContent(/Vault of Echoes|Komnata/i);
    expect(screen.getByRole('heading', { level: 2, name: /Reach level 3 before the Bell Warden/i })).toBeInTheDocument();
    expect(screen.getByRole('status')).toHaveTextContent(/Bell Warden requires at least level/i);
    expect(screen.getByRole('status')).toHaveTextContent(/level 2/i);
  });

  it('orients mid-fight interrupt with Return to the fight above objectives', () => {
    const fighting = {
      ...hero(3),
      in_combat: true,
      combat_round: 1,
      combatant: { name: 'Goblin scout', hp: 7, max_hp: 7, armor_class: 13 },
    } as Character;
    renderQuest(
      <QuestChronicle character={fighting} onContinueAdventure={() => undefined} />,
    );
    expect(screen.getByTestId('quest-combat-interrupt')).toHaveAttribute('data-in-combat', 'true');
    expect(screen.getByTestId('quest-combat-interrupt')).toHaveTextContent(/Goblin scout/i);
    expect(screen.getByTestId('quest-continue-adventure')).toHaveAttribute('data-action', 'return-to-fight');
    expect(screen.getByTestId('quest-continue-adventure')).toHaveTextContent(/Return to the fight|Vrátit se do boje/i);
    expect(screen.getByTestId('quest-still-open-objective')).toHaveAttribute('data-still-open', 'true');
  });

  it('surfaces Echo Ward steel recall on quest continue path', () => {
    localStorage.setItem('app_locale', 'cs');
    const echoFoughtRecall = {
      ...hero(3),
      location: 'The Shrine of the Forgotten',
      quest_flags: { echo_ward_complete: true, echo_ward_fought: true },
      scene_package: {
        schema_version: 1,
        content_version: 'chapter_one_v1',
        scene_id: 'the_shrine_of_the_forgotten.default',
        location_id: 'The Shrine of the Forgotten',
        description_facts: [],
        npcs_present: [],
        objects: [],
        interactions: [],
        clues: [],
        quest_context: {},
        risks: [],
        ui_suggestions: [],
        campaign_recall: [
          {
            fact_id: 'story:hero:echo_ward_fought',
            summary:
              'You shattered the Echo Ward haunt in steel — muted brass dust marks the blade-work; '
              + 'Caldus feels the missing warning, and Nib smells scavenger luck.',
          },
        ],
      },
    } as Character;
    renderQuest(
      <QuestChronicle character={echoFoughtRecall} onContinueAdventure={() => undefined} />,
    );
    expect(screen.getByTestId('quest-resume-echo')).toHaveTextContent(/ocelí/);
    expect(screen.getByTestId('quest-resume-echo')).toHaveTextContent('Pamatují si');
  });

  it('surfaces living campaign recall on quest continue path', () => {
    localStorage.setItem('app_locale', 'cs');
    const withRecall = {
      ...hero(1),
      location: 'The Goblin Market',
      quest_flags: { bell_quest_accepted: true },
      scene_package: {
        schema_version: 1,
        content_version: 'chapter_one_v1',
        scene_id: 'the_goblin_market.default',
        location_id: 'The Goblin Market',
        description_facts: [],
        npcs_present: [],
        objects: [],
        interactions: [],
        clues: [],
        quest_context: {},
        risks: [],
        ui_suggestions: [],
        campaign_recall: [
          {
            fact_id: 'bargain:nib:green_hand_brand_pressed',
            summary: 'You pressed Nib with the green hand fence brand — he admitted shrine brass crates.',
          },
        ],
      },
    } as Character;
    renderQuest(
      <QuestChronicle character={withRecall} onContinueAdventure={() => undefined} />,
    );
    expect(screen.getByTestId('quest-resume-echo')).toHaveTextContent(/Přitlačil jsi Niba důkazem zelené ruky/);
    expect(screen.getByTestId('quest-resume-echo')).toHaveTextContent('Pamatují si');
  });

  it('shows the boss goal without level gate at level 3', () => {
    renderQuest(<QuestChronicle character={hero(3)} />);
    expect(screen.getByRole('heading', { level: 2, name: /Defeat the Bell Warden/i })).toBeInTheDocument();
    expect(screen.queryByText(/Bell Warden requires at least level/i)).not.toBeInTheDocument();
  });

  it('shows the Bell Warden pit hint in Czech', () => {
    localStorage.setItem('app_locale', 'cs');
    renderQuest(<QuestChronicle character={hero(3)} />);
    expect(
      screen.getByText('Do Jámy strážce zvonu se vydej, až dosáhneš alespoň 3. úrovně. Potom se Strážci postav.'),
    ).toBeInTheDocument();
    expect(screen.queryByText(/Enter the Bell Warden's Pit/i)).not.toBeInTheDocument();
  });
});

describe('QuestChronicle adventure sections', () => {
  it('shows optional leads and preparations without spoiling early main quest', () => {
    const character = withQuestContext(
      {
        ...hero(3),
        inventory: ['Shrine goods ledger'],
        quest_flags: {
          ...pitReadyFlags,
          bandit_shrine_evidence: true,
        },
      } as Character,
      { caldus_ledger_prep_eligible: true },
    );
    renderQuest(<QuestChronicle character={character} />);
    expect(screen.getByRole('heading', { name: /Optional leads|Volitelné stopy/i })).toBeInTheDocument();
    expect(
      screen.getByRole('heading', { name: /Preparation for the Bell Warden|Příprava na Strážce zvonu/i }),
    ).toBeInTheDocument();
    expect(screen.queryByText(/nib_ledger_/i)).not.toBeInTheDocument();
  });

  it('shows consumed discount state in chronicle copy', () => {
    const character = withQuestContext(
      {
        ...hero(2),
        inventory: ['Shrine goods ledger'],
        quest_flags: {
          bandit_shrine_evidence: true,
          bell_quest_complete: true,
          vault_hint_given: true,
          nib_ledger_bargain_resolved: true,
          nib_ledger_bargain_discount: true,
          nib_ledger_discount_consumed: true,
        },
      } as Character,
      { nib_ledger_bargain_outcome: 'discount_consumed' },
    );
    renderQuest(<QuestChronicle character={character} />);
    expect(screen.getByText(/honored your potion discount|slevu na lektvar/i)).toBeInTheDocument();
    expect(screen.queryByText(/discount is still available|stále dluží.*slevu/i)).not.toBeInTheDocument();
  });
});

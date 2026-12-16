import type { ReactElement } from 'react';
import { describe, expect, it } from 'vitest';
import { fireEvent, render, screen, within } from '@testing-library/react';
import { MapScreen } from './MapScreen';
import { LocaleProvider } from '../i18n';
import type { Character, LocationReference } from '../types';

const locations: LocationReference[] = [
  { name: 'The Whispering Cellar', connections: ['The Sunken Corridor'], arrival_beat: 'A cold draft.' },
  { name: 'The Sunken Corridor', connections: ['The Whispering Cellar'], arrival_beat: 'Mara warns you.' },
];

const hero = {
  id: '1',
  name: 'Test',
  location: 'The Whispering Cellar',
  visited_locations: ['The Whispering Cellar'],
  quest_flags: {},
} as Character;

const pitReadyFlags = {
  bell_quest_accepted: true,
  bell_acquired: true,
  bell_found: true,
  bell_quest_complete: true,
  vault_hint_given: true,
  vault_unlocked: true,
  vault_first_descent_story_awarded: true,
};

const allLocations: LocationReference[] = [
  { name: 'The Whispering Cellar', connections: ['The Sunken Corridor'], arrival_beat: 'A cold draft.' },
  {
    name: 'The Sunken Corridor',
    connections: ['The Whispering Cellar', 'The Shrine of the Forgotten', 'The Vault of Echoes', 'The Underground River'],
    arrival_beat: 'Mara warns you.',
  },
  {
    name: 'The Shrine of the Forgotten',
    connections: ['The Goblin Market', 'The Sunken Corridor', 'The Vault of Echoes'],
    arrival_beat: 'Caldus waits.',
  },
  {
    name: 'The Goblin Market',
    connections: ['The Shrine of the Forgotten', 'The Bandit Camp'],
    arrival_beat: 'Nib watches.',
  },
  { name: 'The Bandit Camp', connections: ['The Goblin Market'], arrival_beat: 'Campfires.' },
  {
    name: 'The Vault of Echoes',
    connections: ['The Sunken Corridor', "The Bell Warden's Pit", 'The Forgotten Crypt', 'The Shrine of the Forgotten'],
    arrival_beat: 'Damp stone.',
  },
  { name: 'The Forgotten Crypt', connections: ['The Vault of Echoes', 'The Underground River'], arrival_beat: 'Bone dust.' },
  { name: 'The Underground River', connections: ['The Sunken Corridor', 'The Forgotten Crypt'], arrival_beat: 'Black water.' },
  { name: "The Bell Warden's Pit", connections: ['The Vault of Echoes'], arrival_beat: 'Chains rattle.' },
];

function renderMap(ui: ReactElement) {
  return render(<LocaleProvider>{ui}</LocaleProvider>);
}

describe('MapScreen', () => {
  it('renders current location and reachable route', () => {
    renderMap(
      <MapScreen character={hero} locations={locations} onTravel={() => undefined} />,
    );
    expect(screen.getByRole('heading', { level: 2, name: /Whispering Cellar/i })).toBeInTheDocument();
    expect(screen.getByTestId('map-resume-card')).toBeInTheDocument();
    expect(screen.getByTestId('map-resume-location')).toHaveTextContent(/Whispering Cellar/i);
    expect(screen.getByTestId('map-node-current')).toBeInTheDocument();
    expect(screen.getByTestId('map-explored-count')).toHaveTextContent(/1|Explored/i);
    expect(screen.getByText(/Reachable from here/i)).toBeInTheDocument();
    expect(screen.getAllByRole('button', { name: /Sunken Corridor/i }).length).toBeGreaterThan(0);
  });

  it('orients the player before the map and keeps reference details secondary', () => {
    renderMap(
      <MapScreen character={hero} locations={locations} onTravel={() => undefined} />,
    );

    const map = screen.getByTestId('map-fantasy-screen');
    const orientation = screen.getByTestId('map-orientation');
    const graph = screen.getByRole('region', { name: 'Campaign map' });
    const resumeCard = screen.getByTestId('map-resume-card');
    const routeDetails = screen.getByText(/Reachable from here/i).closest('details');
    const knownPlaces = screen.getByText(/Known places/i).closest('details');
    const legend = screen.getByText('Map legend').closest('details');
    const orientationIndex = Array.from(map.children).indexOf(orientation);
    const graphIndex = Array.from(map.children).indexOf(graph);
    const resumeIndex = Array.from(map.children).indexOf(resumeCard);

    expect(orientation).toHaveTextContent('You are here');
    expect(orientation).toHaveTextContent('The Whispering Cellar');
    expect(orientationIndex).toBeGreaterThan(-1);
    expect(orientationIndex).toBeLessThan(graphIndex);
    expect(graphIndex).toBeGreaterThan(-1);
    expect(graphIndex).toBeLessThan(resumeIndex);
    expect(graphIndex).toBeLessThan(Array.from(map.children).indexOf(routeDetails!));
    expect(routeDetails).not.toHaveAttribute('open');
    expect(knownPlaces).not.toHaveAttribute('open');
    expect(legend).not.toHaveAttribute('open');
    expect(within(graph).getByRole('button', { name: 'The Sunken Corridor · Available route' })).toBeInTheDocument();
    fireEvent.click(within(legend!).getByText('Map legend'));
    expect(within(legend!).getByText('Toward the quest')).toBeVisible();
    expect(screen.getByTestId('map-node-current')).toHaveAttribute(
      'aria-label',
      'The Whispering Cellar · You are here',
    );
  });

  it('localizes available routes and the quest direction in Czech', () => {
    localStorage.setItem('app_locale', 'cs');
    renderMap(
      <MapScreen character={hero} locations={locations} onTravel={() => undefined} />,
    );

    const graph = screen.getByRole('region', { name: 'Mapa kampaně' });
    expect(screen.getByTestId('map-orientation')).toHaveTextContent(/Jsi tady.*Šeptající sklep/i);
    expect(within(graph).getByRole('button', { name: /Dostupná cesta/i })).toBeInTheDocument();
    fireEvent.click(screen.getByText('Legenda mapy'));
    expect(screen.getByText('Směr k úkolu')).toBeVisible();
  });

  it('keeps full accessible place names while using compact labels on the map', () => {
    renderMap(
      <MapScreen character={hero} locations={allLocations} onTravel={() => undefined} />,
    );

    const graph = screen.getByRole('region', { name: 'Campaign map' });
    const corridor = within(graph).getByRole('button', { name: 'The Sunken Corridor · Available route' });
    expect(corridor).toHaveTextContent('Corridor');
    expect(corridor).not.toHaveTextContent('Sunken Corridor');
    expect(within(graph).queryByRole('button', { name: /Forgotten Crypt/i })).not.toBeInTheDocument();
  });

  it('keeps sealed destinations informative without exposing the arrival or a travel command', () => {
    const onTravel = vi.fn();
    renderMap(<MapScreen character={hero} locations={allLocations} onTravel={onTravel} />);
    const graph = within(screen.getByRole('region', { name: 'Campaign map' }));
    const locked = graph.getByRole('button', { name: /Vault of Echoes.*Locked route/ });
    expect(locked.querySelector('.map-node-art')).toBeNull();
    fireEvent.click(locked);
    const sheet = within(screen.getByRole('dialog', { name: 'The Vault of Echoes' }));
    expect(sheet.getByText(/complete the shrine bell quest first/i)).toBeVisible();
    expect(screen.queryByText('Damp stone.')).not.toBeInTheDocument();
    expect(sheet.queryByRole('button', { name: /Set out|Next stop/ })).not.toBeInTheDocument();
    expect(onTravel).not.toHaveBeenCalled();
  });

  it('previews a known route without travelling past the first legal stop', () => {
    const atShrine = {
      ...hero,
      location: 'The Shrine of the Forgotten',
      visited_locations: ['The Whispering Cellar', 'The Sunken Corridor', 'The Shrine of the Forgotten'],
    };
    const onTravel = vi.fn();
    renderMap(<MapScreen character={atShrine} locations={allLocations} onTravel={onTravel} />);
    const graph = within(screen.getByRole('region', { name: 'Campaign map' }));
    fireEvent.click(graph.getByRole('button', { name: /Whispering Cellar.*Visited/ }));
    const cellar = within(screen.getByRole('dialog', { name: 'The Whispering Cellar' }));
    expect(cellar.queryByRole('button', { name: 'Set out' })).not.toBeInTheDocument();
    fireEvent.click(cellar.getByRole('button', { name: 'Next stop · The Sunken Corridor' }));
    expect(onTravel).not.toHaveBeenCalled();
    const corridor = within(screen.getByRole('dialog', { name: 'The Sunken Corridor' }));
    expect(corridor.getByText(/Visited.*Available route/)).toBeVisible();
    fireEvent.click(corridor.getByRole('button', { name: 'Set out' }));
    expect(onTravel).toHaveBeenCalledTimes(1);
    expect(onTravel).toHaveBeenCalledWith('travel to The Sunken Corridor');
    expect(screen.queryByRole('dialog')).not.toBeInTheDocument();
  });

  it('surfaces living campaign recall on map continue path', () => {
    localStorage.setItem('app_locale', 'cs');
    const withRecall = {
      ...hero,
      location: 'The Goblin Market',
      visited_locations: ['The Whispering Cellar', 'The Goblin Market'],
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
    const marketLocations: LocationReference[] = [
      { name: 'The Goblin Market', connections: ['The Shrine of the Forgotten'], arrival_beat: 'Crowded stalls.' },
      { name: 'The Shrine of the Forgotten', connections: ['The Goblin Market'], arrival_beat: 'Quiet stone.' },
    ];
    renderMap(
      <MapScreen
        character={withRecall}
        locations={marketLocations}
        onTravel={() => undefined}
        onContinueAdventure={() => undefined}
      />,
    );
    expect(screen.getByTestId('map-resume-echo')).toHaveTextContent(/zelené ruky|Niba/i);
    expect(screen.getByTestId('map-resume-echo')).toHaveTextContent('Pamatují si');
  });

  it('orients mid-fight interrupt with enemy and Return to the fight', () => {
    const fighting = {
      ...hero,
      in_combat: true,
      combat_round: 1,
      combatant: { name: 'Goblin scout', hp: 7, max_hp: 7, armor_class: 13 },
      quest_flags: { bell_quest_accepted: true },
    } as Character;
    const onContinue = () => undefined;
    renderMap(
      <MapScreen
        character={fighting}
        locations={locations}
        onTravel={() => undefined}
        onContinueAdventure={onContinue}
      />,
    );
    expect(screen.getByTestId('map-combat-interrupt')).toHaveAttribute('data-in-combat', 'true');
    expect(screen.getByTestId('map-combat-interrupt')).toHaveTextContent(/Goblin scout/i);
    expect(screen.getByTestId('map-combat-interrupt')).toHaveTextContent(/7\/7/);
    expect(screen.getByTestId('map-continue-adventure')).toHaveAttribute('data-action', 'return-to-fight');
    expect(screen.queryByTestId('map-next-step-travel')).not.toBeInTheDocument();
    fireEvent.click(within(screen.getByRole('region', { name: 'Campaign map' })).getByRole('button', { name: /Sunken Corridor/ }));
    const sheet = within(screen.getByRole('dialog'));
    expect(sheet.getByText(/return to Play to finish it/i)).toBeVisible();
    expect(sheet.queryByRole('button', { name: /Set out|Next stop/ })).not.toBeInTheDocument();
    expect(screen.getByTestId('map-continue-adventure')).toHaveTextContent(/Return to the fight|Vrátit se do boje/i);
    expect(screen.getByTestId('map-still-open-objective')).toHaveAttribute('data-still-open', 'true');
  });

  it('shows empty guidance without catalog data', () => {
    renderMap(
      <MapScreen character={hero} locations={[]} onTravel={() => undefined} />,
    );
    expect(screen.getByText(/Location data is not available/i)).toBeInTheDocument();
  });

  it('orients under-level vault heroes to level prep before the pit', () => {
    const preBoss = {
      ...hero,
      level: 2,
      location: 'The Vault of Echoes',
      visited_locations: ['The Whispering Cellar', 'The Vault of Echoes'],
      quest_flags: pitReadyFlags,
    } as Character;
    renderMap(
      <MapScreen character={preBoss} locations={allLocations} onTravel={() => undefined} />,
    );
    expect(screen.getByTestId('map-still-open-objective')).toHaveTextContent(
      /Reach level 3 before the Bell Warden/i,
    );
    expect(screen.getByTestId('map-still-open-objective')).toHaveTextContent(
      /Forgotten Crypt|crypt relic/i,
    );
    expect(screen.getByText(/Bell Warden requires at least level/i)).toBeInTheDocument();
    expect(screen.getByText(/Od 3\. úrovně|From level 3/i)).toBeInTheDocument();
  });

  it('from the shrine under level 3 highlights Vault hop not non-adjacent Crypt', () => {
    const atShrine = {
      ...hero,
      level: 2,
      location: 'The Shrine of the Forgotten',
      visited_locations: [
        'The Whispering Cellar',
        'The Sunken Corridor',
        'The Shrine of the Forgotten',
      ],
      quest_flags: pitReadyFlags,
    } as Character;
    renderMap(
      <MapScreen character={atShrine} locations={allLocations} onTravel={() => undefined} />,
    );
    const objective = screen.getByTestId('map-still-open-objective');
    expect(objective).toHaveTextContent(/Reach level 3 before the Bell Warden/i);
    expect(objective).toHaveTextContent(/Vault of Echoes|Komnat/i);
    expect(objective).not.toHaveTextContent(/Head to.*Forgotten Crypt|Head to.*Zapomenut/i);
  });

  it('offers the next legal map hop toward the active quest and travels through the engine action', () => {
    const atShrine = {
      ...hero,
      level: 3,
      location: 'The Shrine of the Forgotten',
      visited_locations: [
        'The Whispering Cellar',
        'The Sunken Corridor',
        'The Shrine of the Forgotten',
        'The Vault of Echoes',
      ],
      quest_flags: pitReadyFlags,
    } as Character;
    const onTravel = vi.fn();

    renderMap(
      <MapScreen character={atShrine} locations={allLocations} onTravel={onTravel} />,
    );

    expect(screen.getByTestId('map-orientation')).toHaveTextContent(/The Shrine of the Forgotten/i);
    expect(screen.getByTestId('map-orientation')).toHaveTextContent(/The Vault of Echoes/i);
    expect(screen.getByTestId('map-next-step')).toHaveTextContent(/Vault of Echoes|Komnat/i);
    expect(screen.getByTestId('map-next-step')).toHaveTextContent(/Bell Warden|Strážce zvonu/i);
    expect(screen.getByTestId('map-node-next-step')).toHaveTextContent('Vault');
    expect(screen.getByTestId('map-node-next-step')).toHaveClass('quest-next-step');
    expect(screen.getByTestId('map-node-next-step')).toHaveAccessibleName(
      'The Vault of Echoes · Visited · Next stop',
    );
    expect(within(screen.getByRole('region', { name: 'Campaign map' })).getByRole('button', {
      name: /The Bell Warden's Pit.*Quest destination/i,
    })).toBeInTheDocument();
    expect(screen.getByTestId('map-edge-next-step')).toHaveClass('quest-next-step-route');
    expect(document.querySelectorAll('.map-edge.quest-next-step-route')).toHaveLength(1);
    fireEvent.click(screen.getByTestId('map-next-step-travel'));
    expect(onTravel).toHaveBeenCalledWith('travel to The Vault of Echoes');
  });

  it('hides the level tag on the pit node when the hero is level 3', () => {
    const ready = {
      ...hero,
      level: 3,
      location: 'The Vault of Echoes',
      visited_locations: ['The Whispering Cellar', 'The Vault of Echoes'],
      quest_flags: pitReadyFlags,
    } as Character;
    renderMap(
      <MapScreen character={ready} locations={allLocations} onTravel={() => undefined} />,
    );
    expect(screen.queryByText(/Od 3\. úrovně|From level 3/i)).not.toBeInTheDocument();
  });
});

import { levelGateXpQuestTarget } from './chapterOneMap';
import chapterOneQuestStepsJson from './game/chapterOneQuestSteps.json';
import type { QuestCatalog, ScenePackageQuestContext } from './types';

export type QuestStepId =
  | 'bell_quest_accepted'
  | 'bell_acquired'
  | 'bell_quest_complete'
  | 'vault_hint_given'
  | 'vault_first_descent'
  | 'chapter_one_complete'
  | 'caldus_warden_victory_reported';

export interface QuestStep {
  id: QuestStepId | string;
  label: string;
  hint: string;
  location?: string;
}

/** Engine `/reference` + `chapterOneQuestSteps.json` (pytest-synced to `quest_catalog`). */
export const ENGINE_CHAPTER_ONE_QUEST_STEPS: QuestStep[] = chapterOneQuestStepsJson as QuestStep[];

export function questStepsFromCatalog(questCatalog?: QuestCatalog): QuestStep[] | undefined {
  const campaign = questCatalog?.campaigns?.[0];
  if (!campaign?.steps?.length) return undefined;
  return campaign.steps.map(step => ({
    id: step.id,
    label: step.label,
    hint: step.hint,
    location: step.location ?? undefined,
  }));
}

function resolveStepSource(stepSource?: QuestStep[]): QuestStep[] {
  return stepSource?.length ? stepSource : ENGINE_CHAPTER_ONE_QUEST_STEPS;
}

function stepDone(
  id: QuestStepId | string,
  flags: Record<string, boolean>,
  completedStepIds?: string[] | null,
) {
  if (completedStepIds?.includes(id)) return true;
  if (id === 'caldus_warden_victory_reported') {
    return Boolean(flags.caldus_warden_victory_reported);
  }
  if (flags.chapter_one_complete) return true;
  if (id === 'bell_acquired') return Boolean(flags.bell_acquired || flags.bell_found);
  if (id === 'vault_hint_given') {
    return Boolean(flags.vault_hint_given || flags.vault_unlocked || flags.chapter_one_complete);
  }
  if (id === 'vault_first_descent') {
    return Boolean(flags.vault_first_descent_story_awarded || flags.chapter_one_complete);
  }
  return Boolean(flags[id]);
}

function findEngineNextStepId(flags: Record<string, boolean>, steps: QuestStep[]): QuestStep | null {
  if (flags.chapter_one_complete && !flags.caldus_warden_victory_reported) {
    return steps.find(step => step.id === 'caldus_warden_victory_reported') ?? null;
  }
  if (flags.chapter_one_complete) return null;
  for (const step of steps) {
    if (!stepDone(step.id, flags)) return step;
  }
  return null;
}

export function chapterOneQuestProgress(
  flags: Record<string, boolean> = {},
  stepSource?: QuestStep[],
  completedStepIds?: string[] | null,
) {
  const source = resolveStepSource(stepSource);
  const steps = source.map(step => ({
    ...step,
    status: stepDone(step.id, flags, completedStepIds) ? 'done' as const : 'open' as const,
  }));
  const next = findEngineNextStepId(flags, source);
  return { steps, next };
}

const CELLAR = 'The Whispering Cellar';
const SHRINE = 'The Shrine of the Forgotten';

/** Location + ScenePackage quest_context the Mini App already has on the hero. */
export interface QuestObjectiveSource {
  location?: string;
  visitedLocations?: string[];
  objective_label?: string | null;
  objective_hint?: string | null;
  objective_location?: string | null;
  main_quest_step_id?: string | null;
  completed_step_ids?: string[] | null;
  nib_ledger_bargain_outcome?: string | null;
  caldus_ledger_prep_eligible?: boolean | null;
  chapter_one_travel_gates?: Record<string, { allowed?: boolean; lock_reason?: string | null }> | null;
}

export type ChapterOneTravelGate = { allowed: boolean; lockReason: string | null };

export function chapterOneTravelGate(
  character: QuestTimelineCharacter,
  destination: string,
): ChapterOneTravelGate | null {
  const row = character.scene_package?.quest_context?.chapter_one_travel_gates?.[destination];
  if (row?.allowed === undefined) return null;
  return {
    allowed: Boolean(row.allowed),
    lockReason: row.lock_reason?.trim() || null,
  };
}

export interface QuestTimelineCharacter {
  location?: string;
  visited_locations?: string[];
  level?: number;
  quest_flags?: Record<string, boolean>;
  scene_package?: { quest_context?: ScenePackageQuestContext | null } | null;
}

export function questObjectiveSource(character: QuestTimelineCharacter): QuestObjectiveSource {
  const quest = character.scene_package?.quest_context;
  return {
    location: character.location,
    visitedLocations: character.visited_locations,
    objective_label: quest?.objective_label,
    objective_hint: quest?.objective_hint,
    objective_location: quest?.objective_location,
    main_quest_step_id: quest?.main_quest_step_id,
    completed_step_ids: quest?.completed_step_ids,
    nib_ledger_bargain_outcome: quest?.nib_ledger_bargain_outcome,
    caldus_ledger_prep_eligible: quest?.caldus_ledger_prep_eligible,
    chapter_one_travel_gates: quest?.chapter_one_travel_gates,
  };
}

/** Mirrors ``opening_bell_objective`` when the package has not arrived yet. */
function openingBellCopy(source?: QuestObjectiveSource | null): Pick<QuestStep, 'label' | 'hint' | 'location'> {
  const packagedLabel = source?.objective_label?.trim();
  const packagedHint = source?.objective_hint?.trim();
  if (packagedLabel && packagedHint) {
    const place = source?.objective_location?.trim();
    return { label: packagedLabel, hint: packagedHint, location: place || undefined };
  }
  const place = source?.location ?? '';
  const visited = new Set(source?.visitedLocations ?? []);
  if (place) visited.add(place);
  if (visited.has(SHRINE)) {
    return {
      label: 'Ask about the stolen shrine bell',
      hint: 'You reached the shrine. Ask what happened to the bell.',
      location: SHRINE,
    };
  }
  if (place && place !== CELLAR) {
    return {
      label: 'Find out what happened to the shrine bell',
      hint: 'The cellar is behind you. Continue toward the shrine.',
      location: SHRINE,
    };
  }
  return {
    label: 'Find out what happened to the shrine bell',
    hint: 'Explore the cellar and follow clues deeper underground.',
  };
}

/** Player-visible steps only — no spoilers for future objectives. */
export function visibleQuestTimeline(
  flags: Record<string, boolean> = {},
  stepSource?: QuestStep[],
  objectiveSource?: QuestObjectiveSource | null,
  level = 1,
) {
  const completedStepIds = objectiveSource?.completed_step_ids;
  const resolvedSteps = resolveStepSource(stepSource);
  const { steps } = chapterOneQuestProgress(flags, resolvedSteps, completedStepIds);
  const engineStepId = objectiveSource?.main_quest_step_id;
  const scannedNext = findEngineNextStepId(flags, resolvedSteps);
  const nextId = engineStepId ?? scannedNext?.id ?? null;
  const next = nextId ? steps.find(step => step.id === nextId) ?? scannedNext : null;
  const done = steps.filter(step => step.status === 'done');
  if (!next) {
    return { done, active: null as QuestStep | null, teaser: null as string | null };
  }
  const quests = flags;
  let active = { ...next };
  let teaser: string | null = null;
  // Spoiler-safe opening copy only before Caldus accepts — never rewrite the coda.
  if (
    !quests.bell_quest_accepted
    && !quests.chapter_one_complete
    && next.id !== 'caldus_warden_victory_reported'
  ) {
    const opening = openingBellCopy(objectiveSource);
    active = {
      ...next,
      label: opening.label,
      hint: opening.hint,
      location: opening.location,
    };
    teaser = 'Further objectives unlock as you meet people along the way.';
  } else if (
    next.id === 'vault_hint_given' &&
    quests.bell_quest_complete &&
    !quests.vault_hint_given &&
    !quests.vault_unlocked
  ) {
    active = {
      ...next,
      hint: 'Return to the Shrine of the Forgotten and speak with Caldus again. After the bell is returned, he reveals the path to the Vault of Echoes.',
      location: 'The Shrine of the Forgotten',
    };
  } else if (
    level < 3
    && quests.vault_unlocked
    && !quests.chapter_one_complete
    && (next.id === 'chapter_one_complete' || next.id === 'vault_first_descent')
  ) {
    // Soft-lock break: match Play XP first-hop chips — Map/Quests must not aim past adjacency.
    const target = levelGateXpQuestTarget(objectiveSource?.location, quests, {
      preferVaultDescent: next.id === 'vault_first_descent',
    });
    active = {
      ...next,
      label: 'Reach level 3 before the Bell Warden',
      hint: target.hint,
      location: target.location,
    };
  }
  return { done, active, teaser };
}

export function visibleQuestTimelineForCharacter(
  character: QuestTimelineCharacter,
  stepSource?: QuestStep[],
) {
  return visibleQuestTimeline(
    character.quest_flags ?? {},
    stepSource,
    questObjectiveSource(character),
    character.level ?? 1,
  );
}